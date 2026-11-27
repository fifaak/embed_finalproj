"""SleepGuardian Gateway Server (Docker / Laptop / Raspberry Pi 5).

Works in ESP32-S3-only hardware mode (all sensors + SG90 flag on ESP32-S3,
Docker server handles MQTT broker ingest, SQLite WAL, closed-loop policy,
remote SG90 commands, ThingSpeak MQTT TLS :8883, Telegram HTTPS, and SMTP email).

Writes directly to the unified `dashboard/db/schema.sql` SQLite WAL database
so the Next.js dashboard works in BOTH `DATA_SOURCE=sqlite` and `DATA_SOURCE=gateway`.
"""
from __future__ import annotations

import json
import math
import os
import random
import smtplib
import sqlite3
import ssl
import threading
import time
import urllib.request
import uuid
from collections import deque
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import paho.mqtt.client as mqtt

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / ".env")
except Exception:
    pass

# ---------------------------------------------------------------- config
MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USER = os.getenv("MQTT_USER", "")
MQTT_PASS = os.getenv("MQTT_PASS", "")
DB_PATH = os.getenv("DB_PATH", str(Path(__file__).resolve().parents[1] / "data" / "gateway.db"))
SCHEMA_PATH = os.getenv(
    "SCHEMA_PATH",
    str(Path(__file__).resolve().parents[1] / "dashboard" / "db" / "schema.sql"),
)
API_PORT = int(os.getenv("API_PORT", "8000"))
NODE_ALLOW = set(filter(None, os.getenv("NODE_ALLOW", "node-01,node-02,node-03,node-sim-01,node-sim-02").split(",")))

CLOUD_PERIOD_S = max(15.0, float(os.getenv("CLOUD_PERIOD_S", "20")))
EVENT_CONF_MIN = float(os.getenv("EVENT_CONF_MIN", "0.80"))
EVENT_WINDOW_S = float(os.getenv("EVENT_WINDOW_S", "30"))
EVENT_MIN_HITS = int(os.getenv("EVENT_MIN_HITS", "20"))
EVENT_COOLDOWN_S = float(os.getenv("EVENT_COOLDOWN_S", "600"))
REQUIRE_PRESENCE = os.getenv("REQUIRE_PRESENCE", "0") == "1"
SIM_ENV_FALLBACK = os.getenv("SIM_ENV_FALLBACK", "0") == "1"

# ThingSpeak MQTT TLS :8883 (E5)
TS_CHANNEL = os.getenv("THINGSPEAK_CHANNEL_ID", "")
TS_CLIENT_ID = os.getenv("THINGSPEAK_MQTT_CLIENT_ID", "")
TS_USER = os.getenv("THINGSPEAK_MQTT_USERNAME", "")
TS_PASS = os.getenv("THINGSPEAK_MQTT_PASSWORD", "")

# Discord Bot API (M6 — SleepGuardian)
DISCORD_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL = os.getenv("DISCORD_CHANNEL_ID", "")

# Telegram HTTPS (optional)
TG_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.getenv("TELEGRAM_CHAT_ID", "")

# SMTP Email over TLS (M6 alternative / companion)
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_FROM = os.getenv("SMTP_FROM", "") or SMTP_USER
SMTP_TO = os.getenv("SMTP_TO", "")

TOPIC_TELEMETRY = "sg/v1/node/+/telemetry"
TOPIC_STATUS = "sg/v1/node/+/status"
SOUND_LABELS = {"snore", "talking_alarm", "ambient"}

db_lock = threading.RLock()
started_at = time.time()
ack_latencies: dict[str, deque[float]] = {}
last_event_at: dict[tuple[str, str], float] = {}
mqtt_client_ref: mqtt.Client | None = None
last_env_ts_ms: int = 0


def now_ms() -> int:
    return int(time.time() * 1000)


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), "[gateway]", msg, flush=True)


def percentile(vals: list[float], p: float) -> float | None:
    if not vals:
        return None
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[idx], 2)


# ---------------------------------------------------------------- storage (unified schema.sql)
def db_connect() -> sqlite3.Connection:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=3000")
    if Path(SCHEMA_PATH).exists():
        conn.executescript(Path(SCHEMA_PATH).read_text(encoding="utf-8"))
    # Ensure new columns exist if migrating an older gateway.db
    for alter in (
        "ALTER TABLE node_telemetry ADD COLUMN presence INTEGER NOT NULL DEFAULT 0",
        "ALTER TABLE gateway_env ADD COLUMN eco2_ppm INTEGER",
        "ALTER TABLE gateway_env ADD COLUMN tvoc_ppb INTEGER",
        "ALTER TABLE gateway_env ADD COLUMN aqi INTEGER",
        "ALTER TABLE uplink_queue ADD COLUMN attempts INTEGER NOT NULL DEFAULT 0",
    ):
        try:
            conn.execute(alter)
        except sqlite3.OperationalError:
            pass
    return conn


db = db_connect()


def q(sql: str, args: tuple = ()) -> list[dict]:
    with db_lock:
        rows = db.execute(sql, args).fetchall()
        return [dict(r) for r in rows]


def set_state(key: str, value: str) -> None:
    with db_lock:
        db.execute(
            "INSERT INTO gateway_state (key, value) VALUES (?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )


def get_state(key: str, default: str = "") -> str:
    rows = q("SELECT value FROM gateway_state WHERE key=?", (key,))
    return str(rows[0]["value"]) if rows else default


def ensure_delivery_row(node_id: str) -> None:
    db.execute("INSERT OR IGNORE INTO delivery_counters (node_id) VALUES (?)", (node_id,))


# ---------------------------------------------------------------- actuator control via MQTT cmd
def send_flag_command(node_id: str, up: bool, event_id: str | None = None, reason: str = "") -> None:
    state_str = "raised" if up else "down"
    set_state("flag_state", state_str)
    set_state("flag_since", str(now_ms()))
    set_state("flag_event_id", event_id or "")
    set_state("flag_reason", reason)

    if mqtt_client_ref is not None:
        target_nodes = [node_id] if node_id and node_id != "gateway" else sorted(NODE_ALLOW)
        payload = json.dumps({"action": "flag_up" if up else "flag_down", "event_id": event_id, "reason": reason})
        for nid in target_nodes:
            mqtt_client_ref.publish(f"sg/v1/node/{nid}/cmd", payload, qos=1)
    log(f"flag -> {state_str} (node={node_id}, reason={reason})")


# ---------------------------------------------------------------- cloud + notifications (ThingSpeak TLS / Discord / Telegram / SMTP)
def cloud_mode() -> str:
    return "live" if (TS_CHANNEL and TS_USER and TS_PASS) else "unconfigured"


def discord_mode() -> str:
    return "live" if (DISCORD_TOKEN and DISCORD_CHANNEL) else "unconfigured"


def telegram_mode() -> str:
    return "live" if (TG_TOKEN and TG_CHAT) else "unconfigured"


def smtp_mode() -> str:
    return "live" if (SMTP_HOST and SMTP_USER and SMTP_PASS and SMTP_TO) else "unconfigured"


def notify_mode() -> str:
    return "live" if ("live" in (discord_mode(), telegram_mode(), smtp_mode())) else "unconfigured"


def send_discord_message(title: str, text: str) -> bool:
    """Send alert via Discord Bot API v10 (POST /channels/{id}/messages)."""
    if discord_mode() != "live":
        return False
    body = json.dumps({
        "embeds": [{
            "title": title,
            "description": text,
            "color": 0xE11D48,
            "footer": {"text": "SleepGuardian G31 · No raw audio recorded"},
        }]
    }).encode("utf-8")
    req = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{DISCORD_CHANNEL}/messages",
        data=body,
        headers={
            "Authorization": f"Bot {DISCORD_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "SleepGuardianBot (https://github.com/fifaak/embed_finalproj, 2.1)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return 200 <= r.status < 300


def enqueue_uplink(target: str, payload: dict) -> None:
    with db_lock:
        db.execute(
            "INSERT INTO uplink_queue (target, created, payload) VALUES (?,?,?)",
            (target, now_ms(), json.dumps(payload)),
        )


ts_client: mqtt.Client | None = None
ts_connected = False


def ts_connect() -> mqtt.Client | None:
    """ThingSpeak MQTT over TLS 1.2+ port 8883 with CA verification (E5)."""
    global ts_client, ts_connected
    if cloud_mode() != "live":
        return None
    if ts_client is not None and ts_connected:
        return ts_client
    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=TS_CLIENT_ID or "sg-gw")
        c.username_pw_set(TS_USER, TS_PASS)
        ctx = ssl.create_default_context()
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.verify_mode = ssl.CERT_REQUIRED
        c.tls_set_context(ctx)

        def _on_conn(_c, _u, _f, rc, _p=None):
            global ts_connected
            ts_connected = (rc == 0)

        def _on_disc(_c, _u, _f, _rc, _p=None):
            global ts_connected
            ts_connected = False

        c.on_connect = _on_conn
        c.on_disconnect = _on_disc
        c.connect("mqtt3.thingspeak.com", 8883, keepalive=60)
        c.loop_start()
        deadline = time.monotonic() + 5.0
        while not ts_connected and time.monotonic() < deadline:
            time.sleep(0.1)
        ts_client = c
        return c if ts_connected else None
    except Exception as exc:
        log(f"ThingSpeak TLS connect error: {exc}")
        ts_connected = False
        return None


def send_smtp_email(subject: str, body: str) -> bool:
    """Send alert email via SMTP over STARTTLS (587) or SMTPS (465)."""
    if smtp_mode() != "live":
        return True
    msg = EmailMessage()
    msg["From"] = SMTP_FROM
    msg["To"] = SMTP_TO
    msg["Subject"] = subject
    msg.set_content(body)

    ctx = ssl.create_default_context()
    if SMTP_PORT == 465:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx, timeout=10) as s:
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
    else:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as s:
            s.starttls(context=ctx)
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
    return True


def send_outbox_item(item: dict) -> bool:
    payload = json.loads(item["payload"])
    target = item["target"]

    if target == "thingspeak":
        if cloud_mode() != "live":
            return False
        c = ts_connect()
        if c is None:
            return False
        body = "&".join(f"field{k}={v}" for k, v in payload.items() if v is not None)
        info = c.publish(f"channels/{TS_CHANNEL}/publish", body, qos=0)
        return info.rc == mqtt.MQTT_ERR_SUCCESS

    if target == "discord":
        return send_discord_message(
            payload.get("title", "SleepGuardian Alert"),
            payload.get("text", ""),
        )

    if target == "telegram":
        if telegram_mode() != "live":
            return False
        data = json.dumps({"chat_id": TG_CHAT, "text": payload["text"]}).encode()
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200

    if target == "smtp":
        if smtp_mode() != "live":
            return False
        return send_smtp_email(payload.get("subject", "SleepGuardian Alert"), payload.get("text", ""))

    return False


def forwarder_loop() -> None:
    """Store-and-forward with strict 20 s ThingSpeak throttle and 2^n backoff."""
    backoff = 1.0
    last_ts_send = 0.0
    while True:
        items = q("SELECT * FROM uplink_queue WHERE sent_ts IS NULL ORDER BY id ASC LIMIT 20")
        ok_all = True
        for it in items:
            if it["target"] == "thingspeak" and (time.monotonic() - last_ts_send) < CLOUD_PERIOD_S:
                continue
            try:
                ok = send_outbox_item(it)
            except Exception as exc:
                ok = False
                log(f"forward {it['target']} failed: {type(exc).__name__}")
            with db_lock:
                if ok:
                    db.execute("UPDATE uplink_queue SET sent_ts=? WHERE id=?", (now_ms(), it["id"]))
                    if it["target"] == "thingspeak":
                        last_ts_send = time.monotonic()
                        set_state("cloud_connected", "1")
                    elif it["target"] in ("discord", "telegram", "smtp"):
                        set_state("telegram_reachable", "1")
                        evt_id = json.loads(it["payload"]).get("event_id")
                        if evt_id:
                            db.execute("UPDATE events SET telegram='sent' WHERE id=?", (evt_id,))
                else:
                    db.execute("UPDATE uplink_queue SET attempts=attempts+1 WHERE id=?", (it["id"],))
                    if it["target"] == "thingspeak":
                        set_state("cloud_connected", "0")
                    elif it["target"] in ("discord", "telegram", "smtp"):
                        set_state("telegram_reachable", "0")
            if not ok:
                ok_all = False
                break
        backoff = 1.0 if ok_all else min(backoff * 2, 60.0)
        time.sleep(backoff)


# ---------------------------------------------------------------- policy (Step 3.3)
def evaluate_policy(node_id: str, label: str, p_snore: float, p_alarm: float, presence: int, muted: bool) -> None:
    if muted:
        return
    now_s = time.time()
    ts_ms = now_ms()

    # Snore: marker only, NEVER raises the servo flag (Step 3.3.5)
    if label == "snore" and p_snore >= 0.70:
        if now_s - last_event_at.get((node_id, "snore_marker"), 0) >= 300:
            last_event_at[(node_id, "snore_marker")] = now_s
            evt_id = f"snore-{node_id}-{uuid.uuid4().hex[:6]}"
            with db_lock:
                db.execute(
                    "INSERT INTO events (id,ts,node_id,type,label,confidence,detail,telegram,servo) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (evt_id, ts_ms, node_id, "snore_marker", "snore", round(p_snore, 3), "Informational marker", "not_applicable", "none"),
                )
        return

    # Talking/alarm: p >= 0.80 for >= 20 of last 30 s while presence = 1 (Step 3.3.4)
    if label == "talking_alarm" and p_alarm >= EVENT_CONF_MIN:
        if REQUIRE_PRESENCE and presence != 1:
            return
        since_ms = ts_ms - int(EVENT_WINDOW_S * 1000)
        hits = q(
            "SELECT COUNT(*) c FROM node_telemetry "
            "WHERE node_id=? AND received_ts>=? AND label='talking_alarm' AND p_talking_alarm>=?",
            (node_id, since_ms, EVENT_CONF_MIN),
        )[0]["c"]
        if hits < EVENT_MIN_HITS:
            return

        if now_s - last_event_at.get((node_id, "sound_alert"), 0) < EVENT_COOLDOWN_S:
            return
        last_event_at[(node_id, "sound_alert")] = now_s

        evt_id = f"evt-{node_id}-{uuid.uuid4().hex[:6]}"
        detail = f"talking_alarm ({hits}/{int(EVENT_WINDOW_S)}s, conf {p_alarm:.2f})"
        tg_state = "queued" if notify_mode() == "live" else "not_applicable"
        with db_lock:
            db.execute(
                "INSERT INTO events (id,ts,node_id,type,label,confidence,detail,telegram,servo) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (evt_id, ts_ms, node_id, "sound_alert", "talking_alarm", round(p_alarm, 3), detail, tg_state, "raised"),
            )
        send_flag_command(node_id, up=True, event_id=evt_id, reason=detail)

        alert_text = (
            f"SleepGuardian Alert ({node_id}): Alarm or loud talking detected ({detail}). "
            f"Flag raised. Open dashboard to acknowledge. (No raw audio recorded.)"
        )
        if discord_mode() == "live":
            enqueue_uplink("discord", {"event_id": evt_id, "title": f"Sound Alert @ {node_id}", "text": alert_text})
        if telegram_mode() == "live":
            enqueue_uplink("telegram", {"event_id": evt_id, "text": alert_text})
        if smtp_mode() == "live":
            enqueue_uplink("smtp", {"event_id": evt_id, "subject": f"[SleepGuardian] Sound Alert @ {node_id}", "text": alert_text})
        log(f"EVENT sound_alert {evt_id}: {detail}")


# ---------------------------------------------------------------- MQTT ingest (supports 27 Nov flat + legacy nested)
def parse_telemetry(raw_bytes: bytes, topic_node: str) -> tuple[dict | None, str | None]:
    if len(raw_bytes) == 0 or len(raw_bytes) > 4096:
        return None, "bad payload size"
    try:
        p = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        return None, "malformed JSON"
    if not isinstance(p, dict):
        return None, "payload not object"
    for forbidden in ("waveform", "pcm", "raw_audio"):
        if forbidden in p:
            return None, f"privacy violation: {forbidden}"

    node_id = p.get("node_id")
    if node_id != topic_node:
        return None, "node_id/topic mismatch"
    if topic_node not in NODE_ALLOW:
        return None, "node not in allow-list"
    if not isinstance(p.get("seq"), int) or p["seq"] < 0:
        return None, "bad seq"
    if not p.get("boot_id"):
        return None, "missing boot_id"

    # Support both new flat 27 Nov contract and legacy nested checkpoint format
    if "audio" in p and isinstance(p["audio"], dict):
        a = p["audio"]
        m = p.get("imu", {}) if isinstance(p.get("imu"), dict) else {}
        label = a.get("label", "ambient")
        conf = float(a.get("conf", 0.0))
        rest = max(0.0, (1.0 - conf) / 2.0)
        p_snore = conf if label == "snore" else rest
        p_alarm = conf if label == "talking_alarm" else rest
        p_amb = conf if label == "ambient" else rest
        rms_dbfs = float(a.get("rms_db", a.get("rms_dbfs", -60.0)))
        ax, ay, az = float(m.get("ax", 0)), float(m.get("ay", 0)), float(m.get("az", 1))
        mot_cnt = int(m.get("motion_count", 0))
        mot_rms = float(m.get("motion_rms_g", 0.0))
        model_ver = str(a.get("model", "checkpoint-v1"))
    else:
        label = p.get("label", "ambient")
        p_snore = float(p.get("p_snore", 0.0))
        p_alarm = float(p.get("p_talking_alarm", 0.0))
        p_amb = float(p.get("p_ambient", 0.0))
        rms_dbfs = float(p.get("rms_dbfs", -60.0))
        ax, ay, az = float(p.get("ax", 0)), float(p.get("ay", 0)), float(p.get("az", 1))
        mot_cnt = int(p.get("motion_count", 0))
        mot_rms = float(p.get("motion_rms_g", 0.0))
        model_ver = str(p.get("model_version", "sg-dsp-v2"))

    if label not in SOUND_LABELS:
        return None, f"bad label {label}"
    for v in (p_snore, p_alarm, p_amb):
        if not math.isfinite(v) or not (0.0 <= v <= 1.05):
            return None, "probability out of range"

    raw_ts = p.get("ts")
    ts_ms = int(raw_ts) if isinstance(raw_ts, (int, float)) and raw_ts > 1e12 else (
        int(raw_ts * 1000) if isinstance(raw_ts, (int, float)) and raw_ts > 1e9 else now_ms()
    )

    return {
        "node_id": node_id,
        "boot_id": str(p["boot_id"]),
        "seq": int(p["seq"]),
        "ts": ts_ms,
        "muted": 1 if p.get("muted") else 0,
        "label": label,
        "p_snore": p_snore,
        "p_talking_alarm": p_alarm,
        "p_ambient": p_amb,
        "rms_dbfs": rms_dbfs,
        "presence": 1 if p.get("presence") else 0,
        "ax": ax, "ay": ay, "az": az,
        "motion_count": mot_cnt,
        "motion_rms_g": mot_rms,
        "replayed": 1 if p.get("replayed") else 0,
        "rssi": int(p["rssi"]) if isinstance(p.get("rssi"), (int, float)) else None,
        "free_heap_kb": int(p["free_heap_kb"]) if isinstance(p.get("free_heap_kb"), (int, float)) else None,
        "fw_version": str(p.get("fw_version", "2.1.0")),
        "model_version": model_ver,
        "kind": "simulator" if p.get("sim") or "sim" in node_id else "physical",
        "env": p.get("env") if isinstance(p.get("env"), dict) else None,
        "hw": p.get("hw") if isinstance(p.get("hw"), dict) else None,
    }, None


def on_message(client: mqtt.Client, _ud, msg: mqtt.MQTTMessage) -> None:
    try:
        _handle_message(client, msg)
    except Exception as exc:
        log(f"on_message error on {msg.topic}: {exc!r}")


def _handle_message(client: mqtt.Client, msg: mqtt.MQTTMessage) -> None:
    global last_env_ts_ms
    t_rx = time.monotonic()
    parts = msg.topic.split("/")
    if len(parts) < 5:
        return
    node_id = parts[3]

    if parts[-1] == "status":
        raw = msg.payload.decode(errors="ignore")
        try:
            st = json.loads(raw) if raw.startswith("{") else {"state": raw}
        except Exception:
            st = {"state": raw}
        with db_lock:
            if "backlog" in st or "muted" in st:
                db.execute(
                    "UPDATE nodes SET muted=COALESCE(?,muted), backlog=COALESCE(?,backlog), rssi_dbm=COALESCE(?,rssi_dbm) WHERE node_id=?",
                    (st.get("muted"), st.get("backlog"), st.get("rssi"), node_id),
                )
        log(f"{node_id} status: {st}")
        return

    rec, err = parse_telemetry(msg.payload, node_id)
    if err or rec is None:
        with db_lock:
            ensure_delivery_row(node_id)
            db.execute("UPDATE delivery_counters SET malformed_rejected=malformed_rejected+1 WHERE node_id=?", (node_id,))
        log(f"reject from {node_id}: {err}")
        return

    rx_ms = now_ms()
    with db_lock:
        ensure_delivery_row(node_id)
        prev = db.execute("SELECT boot_id, last_seq FROM nodes WHERE node_id=?", (node_id,)).fetchone()
        cur = db.execute(
            """
            INSERT OR IGNORE INTO node_telemetry (
                node_id, boot_id, seq, ts, received_ts, muted, label,
                p_snore, p_talking_alarm, p_ambient, rms_dbfs, presence,
                ax, ay, az, motion_count, motion_rms_g, replayed
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                rec["node_id"], rec["boot_id"], rec["seq"], rec["ts"], rx_ms, rec["muted"],
                rec["label"], rec["p_snore"], rec["p_talking_alarm"], rec["p_ambient"],
                rec["rms_dbfs"], rec["presence"], rec["ax"], rec["ay"], rec["az"],
                rec["motion_count"], rec["motion_rms_g"], rec["replayed"],
            ),
        )
        inserted = cur.rowcount == 1

        if inserted:
            gap = 0
            ooo = 0
            if prev and prev["boot_id"] == rec["boot_id"] and prev["last_seq"] is not None:
                if rec["seq"] > prev["last_seq"] + 1:
                    gap = rec["seq"] - prev["last_seq"] - 1
                elif rec["seq"] < prev["last_seq"]:
                    ooo = 1
            db.execute(
                """
                INSERT INTO nodes (
                    node_id, label, kind, fw_version, model_version, boot_id, boot_ts,
                    last_seen, last_seq, muted, rssi_dbm, free_heap_kb, backlog
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,0)
                ON CONFLICT(node_id) DO UPDATE SET
                    fw_version=excluded.fw_version,
                    model_version=excluded.model_version,
                    boot_ts=CASE WHEN nodes.boot_id != excluded.boot_id THEN excluded.boot_ts ELSE nodes.boot_ts END,
                    boot_id=excluded.boot_id,
                    last_seen=excluded.last_seen,
                    last_seq=CASE WHEN nodes.boot_id = excluded.boot_id THEN MAX(COALESCE(nodes.last_seq,0), excluded.last_seq) ELSE excluded.last_seq END,
                    muted=excluded.muted,
                    rssi_dbm=COALESCE(excluded.rssi_dbm, nodes.rssi_dbm),
                    free_heap_kb=COALESCE(excluded.free_heap_kb, nodes.free_heap_kb)
                """,
                (
                    node_id, f"ESP32-S3 ({node_id})" if rec["kind"] == "physical" else f"Sim ({node_id})",
                    rec["kind"], rec["fw_version"], rec["model_version"], rec["boot_id"], rx_ms,
                    rx_ms, rec["seq"], rec["muted"], rec["rssi"], rec["free_heap_kb"],
                ),
            )
            db.execute(
                """
                UPDATE delivery_counters
                SET packets_received=packets_received+1,
                    store_forward_replayed=store_forward_replayed+?,
                    seq_gaps=seq_gaps+?,
                    out_of_order=out_of_order+?
                WHERE node_id=?
                """,
                (rec["replayed"], gap, ooo, node_id),
            )
            if rec["hw"]:
                set_state(f"hw:{node_id}", json.dumps(rec["hw"], separators=(",", ":")))
            # Ingest room env sensors attached directly to ESP32-S3 (ENS160 + AHT21 + BH1750)
            env = rec["env"]
            if env and any(env.get(k) is not None for k in ("temp_c", "rh_pct", "lux", "eco2_ppm", "tvoc_ppb")):
                eco2 = env.get("eco2_ppm")
                db.execute(
                    """
                    INSERT OR REPLACE INTO gateway_env
                    (ts, temp_c, rh_pct, pressure_hpa, lux, co2_ppm, eco2_ppm, tvoc_ppb, aqi)
                    VALUES (?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        rx_ms, env.get("temp_c"), env.get("rh_pct"), None,
                        env.get("lux"), eco2, eco2, env.get("tvoc_ppb"), env.get("aqi"),
                    ),
                )
                last_env_ts_ms = rx_ms
        else:
            db.execute(
                "UPDATE delivery_counters SET duplicates_dropped=duplicates_dropped+1 WHERE node_id=?",
                (node_id,),
            )

    # E4: Publish cumulative ACK ONLY AFTER SQLite commit succeeds
    max_seq = q(
        "SELECT COALESCE(MAX(seq), ?) s FROM node_telemetry WHERE node_id=? AND boot_id=?",
        (rec["seq"], node_id, rec["boot_id"]),
    )[0]["s"]
    client.publish(
        f"sg/v1/node/{node_id}/ack",
        json.dumps({"boot_id": rec["boot_id"], "seq": max_seq, "status": "committed", "dup": not inserted}),
        qos=1,
    )
    lat_ms = (time.monotonic() - t_rx) * 1000.0
    buf = ack_latencies.setdefault(node_id, deque(maxlen=200))
    buf.append(lat_ms)
    with db_lock:
        db.execute(
            "UPDATE delivery_counters SET acks_sent=acks_sent+1, ack_latency_p50_ms=?, ack_latency_p95_ms=? WHERE node_id=?",
            (percentile(list(buf), 50), percentile(list(buf), 95), node_id),
        )

    if inserted:
        evaluate_policy(
            node_id, rec["label"], rec["p_snore"], rec["p_talking_alarm"], rec["presence"], bool(rec["muted"])
        )


# ---------------------------------------------------------------- background loops
def background_loop() -> None:
    """Watches dashboard event acknowledgements, optional fallback env, and ThingSpeak cadence."""
    last_cloud = 0.0
    while True:
        # 1. Watch events.acked_at: lower SG90 flag on ESP32-S3 when all open alerts are acked!
        if get_state("flag_state", "down") == "raised":
            open_cnt = q(
                "SELECT COUNT(*) c FROM events WHERE type='sound_alert' AND servo='raised' AND acked_at IS NULL"
            )[0]["c"]
            if open_cnt == 0:
                send_flag_command("gateway", up=False, event_id=None, reason="acknowledged")

        # 2. Optional simulated env fallback if SIM_ENV_FALLBACK=1 and no ESP32 env arrived recently
        if SIM_ENV_FALLBACK and (now_ms() - last_env_ts_ms) > 6000:
            t = time.time()
            eco2 = int(round(780 + 260 * (0.5 + 0.5 * math.sin(t / 60)) + random.uniform(-10, 10)))
            tvoc = int(round(90 + 60 * (0.5 + 0.5 * math.sin(t / 90))))
            with db_lock:
                db.execute(
                    "INSERT OR REPLACE INTO gateway_env (ts,temp_c,rh_pct,pressure_hpa,lux,co2_ppm,eco2_ppm,tvoc_ppb,aqi) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (
                        now_ms(),
                        round(26.2 + 0.8 * math.sin(t / 300), 2),
                        round(58.0 + 3.0 * math.cos(t / 420), 1),
                        None,
                        round(max(0.0, 8.0 + 3.0 * math.sin(t / 90)), 1),
                        eco2, eco2, tvoc, 2 if eco2 > 1000 else 1,
                    ),
                )

        # 3. Enqueue ThingSpeak 8-field numeric snapshot ONLY when ThingSpeak is configured
        now_s = time.time()
        if cloud_mode() == "live" and now_s - last_cloud >= CLOUD_PERIOD_S:
            last_cloud = now_s
            env = q("SELECT * FROM gateway_env ORDER BY ts DESC LIMIT 1")
            e = env[0] if env else {}
            pres = q("SELECT MAX(presence) p FROM node_telemetry WHERE received_ts >= ?", (now_ms() - 15000,))
            evts_15m = q("SELECT COUNT(*) c FROM events WHERE type='sound_alert' AND ts >= ?", (now_ms() - 900_000,))[0]["c"]
            online_n = q("SELECT COUNT(*) c FROM nodes WHERE last_seen >= ?", (now_ms() - 15000,))[0]["c"]
            if e or online_n:
                enqueue_uplink("thingspeak", {
                    1: e.get("eco2_ppm") or e.get("co2_ppm"),
                    2: e.get("tvoc_ppb"),
                    3: e.get("temp_c"),
                    4: e.get("rh_pct"),
                    5: e.get("lux"),
                    6: pres[0]["p"] if pres and pres[0]["p"] is not None else 0,
                    7: evts_15m,
                    8: online_n,
                })

        time.sleep(1.0)


# ---------------------------------------------------------------- REST API (:8000)
class Api(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code: int, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        if self.path.startswith("/api/health"):
            self._send(200, {
                "ok": True,
                "uptime_s": round(time.time() - started_at),
                "cloud": cloud_mode(),
                "discord": discord_mode(),
                "telegram": telegram_mode(),
                "smtp": smtp_mode(),
                "flag": get_state("flag_state", "down"),
            })
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except Exception:
            body = {}

        if self.path.startswith("/api/events/") and self.path.endswith("/ack"):
            evt_id = self.path.split("/")[3]
            with db_lock:
                db.execute("UPDATE events SET acked_at=? WHERE id=? AND acked_at IS NULL", (now_ms(), evt_id))
            send_flag_command("gateway", up=False, event_id=None, reason=f"acked {evt_id}")
            self._send(200, {"ok": True, "id": evt_id})
        elif self.path.startswith("/api/flag"):
            action = str(body.get("action", "down")).lower()
            node_id = str(body.get("node_id", "node-01"))
            if action not in ("up", "down"):
                self._send(400, {"ok": False, "error": "action must be 'up' or 'down'"})
                return
            send_flag_command(node_id, up=(action == "up"), event_id=None, reason="manual dashboard test")
            self._send(200, {"ok": True, "flag": "raised" if action == "up" else "down", "node_id": node_id})
        elif self.path.startswith("/api/notify/test"):
            if notify_mode() != "live":
                self._send(400, {
                    "ok": False,
                    "error": "No notification bot configured. Set DISCORD_BOT_TOKEN & DISCORD_CHANNEL_ID in gateway/.env.",
                })
                return
            msg = "Test alert from SleepGuardian Dashboard — real gateway notification path verified."
            if discord_mode() == "live":
                enqueue_uplink("discord", {"title": "SleepGuardian Test Alert", "text": msg})
            elif smtp_mode() == "live":
                enqueue_uplink("smtp", {"subject": "[SleepGuardian] Test Alert", "text": msg})
            elif telegram_mode() == "live":
                enqueue_uplink("telegram", {"text": msg})
            self._send(200, {"ok": True, "queued": True})
        else:
            self._send(404, {"error": "not found"})


def main() -> None:
    set_state("cloud_mode", cloud_mode())
    set_state("cloud_connected", "1" if cloud_mode() == "live" else "0")
    set_state("notify_mode", notify_mode())
    set_state("telegram_reachable", "1" if notify_mode() == "live" else "0")
    set_state("flag_state", get_state("flag_state", "down") or "down")
    log(
        f"db={DB_PATH} broker={MQTT_HOST}:{MQTT_PORT} "
        f"cloud={cloud_mode()} discord={discord_mode()} telegram={telegram_mode()} smtp={smtp_mode()}"
    )
    global mqtt_client_ref
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="sg-docker-gateway", clean_session=False)
    if MQTT_USER:
        c.username_pw_set(MQTT_USER, MQTT_PASS)

    def _on_connect(cl, _u, _f, rc, _p=None):
        if rc == 0:
            cl.subscribe([(TOPIC_TELEMETRY, 1), (TOPIC_STATUS, 1)])
            set_state("broker_connected", "1")
            log("MQTT connected & subscribed (QoS 1)")
        else:
            set_state("broker_connected", "0")
            log(f"MQTT connect failed rc={rc}")

    def _on_disconnect(_cl, _u, _f, _rc, _p=None):
        set_state("broker_connected", "0")

    c.on_connect = _on_connect
    c.on_disconnect = _on_disconnect
    c.on_message = on_message
    c.reconnect_delay_set(1, 30)
    mqtt_client_ref = c

    for fn in (background_loop, forwarder_loop):
        threading.Thread(target=fn, daemon=True).start()
    threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", API_PORT), Api).serve_forever, daemon=True).start()
    log(f"REST API listening on :{API_PORT}")

    c.connect_async(MQTT_HOST, MQTT_PORT, keepalive=30)
    c.loop_forever(retry_first_connection=True)


if __name__ == "__main__":
    main()

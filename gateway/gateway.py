"""SleepGuardian gateway (Raspberry Pi 5).

Pipeline: sensor nodes --MQTT QoS1--> this gateway --SQLite (WAL)--> app ACK
          + local sensors (BME280, BH1750, SCD41) + event policy -> servo flag
          + store-and-forward outbox -> ThingSpeak (MQTT TLS 8883) + Telegram
          + REST API for the Next.js dashboard.

Run with SIM_GATEWAY_SENSORS=1 / SIM_SERVO=1 when the hardware is not attached.
Secrets (THINGSPEAK_*, TELEGRAM_*) come from environment / .env, never from Git.
"""
from __future__ import annotations

import json
import math
import os
import random
import sqlite3
import ssl
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import paho.mqtt.client as mqtt

# ---------------------------------------------------------------- config
MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "sleepguardian.db"))
API_PORT = int(os.getenv("API_PORT", "8000"))
NODE_ALLOW = set(filter(None, os.getenv("NODE_ALLOW", "node-01,node-02,node-03").split(",")))
LOCAL_PERIOD_S = float(os.getenv("LOCAL_PERIOD_S", "2"))
CLOUD_PERIOD_S = float(os.getenv("CLOUD_PERIOD_S", "15"))  # ThingSpeak free tier: >= 15 s
EVENT_COOLDOWN_S = float(os.getenv("EVENT_COOLDOWN_S", "600"))
EVENT_CONF_MIN = float(os.getenv("EVENT_CONF_MIN", "0.70"))
CO2_ALERT_PPM = float(os.getenv("CO2_ALERT_PPM", "1200"))
NODE_STALE_S = float(os.getenv("NODE_STALE_S", "10"))
SIM_SENSORS = os.getenv("SIM_GATEWAY_SENSORS", "1") == "1"
SIM_SERVO = os.getenv("SIM_SERVO", "1") == "1"
TS_CHANNEL = os.getenv("THINGSPEAK_CHANNEL_ID", "")
TS_CLIENT_ID = os.getenv("THINGSPEAK_MQTT_CLIENT_ID", "")
TS_USER = os.getenv("THINGSPEAK_MQTT_USERNAME", "")
TS_PASS = os.getenv("THINGSPEAK_MQTT_PASSWORD", "")
TG_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.getenv("TELEGRAM_CHAT_ID", "")

TOPIC_TELEMETRY = "sg/v1/node/+/telemetry"
TOPIC_STATUS = "sg/v1/node/+/status"
SCHEMA_VERSION = 1
SOUND_LABELS = {"snore", "talking_alarm", "ambient"}

db_lock = threading.Lock()
started_at = time.time()
stats = {"rx": 0, "committed": 0, "duplicates": 0, "rejected": 0, "acks": 0}


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), "[gateway]", msg, flush=True)


# ---------------------------------------------------------------- storage
def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS node_packets (
            node_id TEXT NOT NULL, boot_id TEXT NOT NULL, seq INTEGER NOT NULL,
            sensor_ts REAL, rx_ts REAL NOT NULL,
            label TEXT, conf REAL, rms_db REAL,
            ax REAL, ay REAL, az REAL, motion_count INTEGER,
            rssi INTEGER, simulated INTEGER, raw TEXT,
            PRIMARY KEY (node_id, boot_id, seq)
        );
        CREATE TABLE IF NOT EXISTS gateway_readings (
            ts REAL PRIMARY KEY, temp_c REAL, rh REAL, pressure_hpa REAL,
            lux REAL, co2_ppm REAL, simulated INTEGER
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, node_id TEXT,
            kind TEXT, detail TEXT, conf REAL, notified INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, target TEXT,
            payload TEXT, attempts INTEGER DEFAULT 0, sent_ts REAL
        );
        CREATE TABLE IF NOT EXISTS actuator_log (
            ts REAL, angle INTEGER, reason TEXT
        );
        CREATE TABLE IF NOT EXISTS node_status (
            node_id TEXT PRIMARY KEY, state TEXT, ts REAL
        );
        """
    )
    return conn


db = db_connect()


def q(sql: str, args: tuple = ()) -> list[dict]:
    with db_lock:
        cur = db.execute(sql, args)
        cols = [c[0] for c in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


# ---------------------------------------------------------------- actuator
class ServoFlag:
    """SG90 on PCA9685 channel 0. 0 deg = down (OK), 70 deg = up (attention)."""

    DOWN, UP = 0, 70

    def __init__(self) -> None:
        self.angle = self.DOWN
        self.reason = "boot"
        self.since = time.time()
        self._pca = None
        if not SIM_SERVO:
            from adafruit_servokit import ServoKit  # type: ignore

            self._pca = ServoKit(channels=16)

    def set(self, angle: int, reason: str) -> None:
        if angle == self.angle:
            return
        self.angle, self.reason, self.since = angle, reason, time.time()
        if self._pca is not None:
            self._pca.servo[0].angle = angle
        with db_lock:
            db.execute("INSERT INTO actuator_log VALUES (?,?,?)", (time.time(), angle, reason))
        log(f"servo flag -> {angle} deg ({reason})")


flag = ServoFlag()
last_event_at: dict[tuple[str, str], float] = {}
latest_local: dict = {}


# ---------------------------------------------------------------- cloud + alerts
def enqueue(target: str, payload: dict) -> None:
    with db_lock:
        db.execute(
            "INSERT INTO outbox (ts, target, payload) VALUES (?,?,?)",
            (time.time(), target, json.dumps(payload)),
        )


def cloud_mode() -> str:
    return "live" if (TS_CHANNEL and TS_USER and TS_PASS) else "dry-run"


def telegram_mode() -> str:
    return "live" if (TG_TOKEN and TG_CHAT) else "dry-run"


ts_client: mqtt.Client | None = None


def ts_connect() -> mqtt.Client | None:
    """ThingSpeak MQTT over TLS 8883 with device credentials (E5)."""
    global ts_client
    if cloud_mode() != "live":
        return None
    if ts_client is None:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=TS_CLIENT_ID)
        c.username_pw_set(TS_USER, TS_PASS)
        c.tls_set(cert_reqs=ssl.CERT_REQUIRED, tls_version=ssl.PROTOCOL_TLS_CLIENT)
        c.connect("mqtt3.thingspeak.com", 8883, keepalive=60)
        c.loop_start()
        ts_client = c
    return ts_client


def send_outbox_item(item: dict) -> bool:
    payload = json.loads(item["payload"])
    if item["target"] == "thingspeak":
        if cloud_mode() != "live":
            return True  # dry-run: record as delivered locally
        c = ts_connect()
        body = "&".join(f"field{k}={v}" for k, v in payload.items() if v is not None)
        info = c.publish(f"channels/{TS_CHANNEL}/publish", body, qos=0)
        return info.rc == mqtt.MQTT_ERR_SUCCESS
    if item["target"] == "telegram":
        if telegram_mode() != "live":
            return True
        data = json.dumps({"chat_id": TG_CHAT, "text": payload["text"]}).encode()
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    return True


def forwarder_loop() -> None:
    """Store-and-forward: rows stay in outbox until delivered; backoff 2^n."""
    backoff = 1.0
    while True:
        items = q("SELECT * FROM outbox WHERE sent_ts IS NULL ORDER BY id LIMIT 20")
        ok_all = True
        for it in items:
            try:
                ok = send_outbox_item(it)
            except Exception as e:  # network down -> keep in outbox
                ok = False
                log(f"forward {it['target']} failed: {e}")
            with db_lock:
                if ok:
                    db.execute("UPDATE outbox SET sent_ts=? WHERE id=?", (time.time(), it["id"]))
                else:
                    db.execute("UPDATE outbox SET attempts=attempts+1 WHERE id=?", (it["id"],))
            if not ok:
                ok_all = False
                break
        backoff = 1.0 if ok_all else min(backoff * 2, 60)
        time.sleep(backoff)


# ---------------------------------------------------------------- policy (real-time, local)
def raise_event(node_id: str, kind: str, detail: str, conf: float | None) -> None:
    key = (node_id, kind)
    now = time.time()
    if now - last_event_at.get(key, 0) < EVENT_COOLDOWN_S:
        return
    last_event_at[key] = now
    with db_lock:
        db.execute(
            "INSERT INTO events (ts,node_id,kind,detail,conf,notified) VALUES (?,?,?,?,?,1)",
            (now, node_id, kind, detail, conf),
        )
    enqueue("telegram", {"text": f"SleepGuardian: {kind} @ {node_id} - {detail}"})
    log(f"EVENT {kind} {node_id} {detail}")


def evaluate_flag() -> None:
    now = time.time()
    recent = q(
        "SELECT COUNT(*) n FROM node_packets WHERE rx_ts>? AND label IN ('snore','talking_alarm') AND conf>=?",
        (now - 10, EVENT_CONF_MIN),
    )[0]["n"]
    co2 = latest_local.get("co2_ppm", 0)
    if recent > 0:
        flag.set(ServoFlag.UP, "sound event (AI)")
    elif co2 >= CO2_ALERT_PPM:
        flag.set(ServoFlag.UP, f"CO2 {co2:.0f} ppm")
    else:
        flag.set(ServoFlag.DOWN, "room OK")


# ---------------------------------------------------------------- node link
def validate(p: dict, topic_node: str) -> str | None:
    if p.get("v") != SCHEMA_VERSION:
        return "bad version"
    if p.get("node_id") != topic_node:
        return "node_id/topic mismatch"
    if topic_node not in NODE_ALLOW:
        return "node not in allow-list"
    if not isinstance(p.get("seq"), int) or p["seq"] < 0:
        return "bad seq"
    if not p.get("boot_id"):
        return "missing boot_id"
    a = p.get("audio", {})
    if a.get("label") not in SOUND_LABELS:
        return "bad label"
    if not (0 <= float(a.get("conf", -1)) <= 1):
        return "bad conf"
    return None


def on_message(client: mqtt.Client, _ud, msg: mqtt.MQTTMessage) -> None:
    parts = msg.topic.split("/")
    node_id = parts[3]
    if parts[-1] == "status":
        state = msg.payload.decode(errors="ignore")
        with db_lock:
            db.execute("INSERT OR REPLACE INTO node_status VALUES (?,?,?)", (node_id, state, time.time()))
        log(f"{node_id} status: {state}")
        return
    stats["rx"] += 1
    try:
        p = json.loads(msg.payload)
    except json.JSONDecodeError:
        stats["rejected"] += 1
        return
    err = validate(p, node_id)
    if err:
        stats["rejected"] += 1
        log(f"reject from {node_id}: {err}")
        return
    a, m = p.get("audio", {}), p.get("imu", {})
    with db_lock:
        cur = db.execute(
            "INSERT OR IGNORE INTO node_packets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                node_id, p["boot_id"], p["seq"], p.get("ts"), time.time(),
                a.get("label"), a.get("conf"), a.get("rms_db"),
                m.get("ax"), m.get("ay"), m.get("az"), m.get("motion_count"),
                p.get("rssi"), 1 if p.get("sim") else 0, msg.payload.decode(),
            ),
        )
        inserted = cur.rowcount == 1
    if inserted:
        stats["committed"] += 1
    else:
        stats["duplicates"] += 1
    # Application ACK only after the row is committed (or was already committed).
    client.publish(
        f"sg/v1/node/{node_id}/ack",
        json.dumps({"v": 1, "boot_id": p["boot_id"], "seq": p["seq"], "status": "committed", "dup": not inserted}),
        qos=1,
    )
    stats["acks"] += 1
    if inserted and a.get("label") in ("snore", "talking_alarm") and a.get("conf", 0) >= EVENT_CONF_MIN:
        raise_event(node_id, a["label"], f"conf {a['conf']:.2f}", a["conf"])
        evaluate_flag()


# ---------------------------------------------------------------- local sensors
def read_local() -> dict:
    if SIM_SENSORS:
        t = time.time()
        return {
            "temp_c": round(27.5 + 1.2 * math.sin(t / 300) + random.uniform(-0.1, 0.1), 2),
            "rh": round(62 + 4 * math.sin(t / 420) + random.uniform(-0.5, 0.5), 1),
            "pressure_hpa": round(1009.8 + random.uniform(-0.2, 0.2), 1),
            "lux": round(max(0.0, 3 + 2 * math.sin(t / 90) + random.uniform(0, 0.6)), 1),
            "co2_ppm": round(820 + 330 * (0.5 + 0.5 * math.sin(t / 60)) + random.uniform(-15, 15)),
        }
    # Hardware path (Pi 5): BME280 @0x76, BH1750 @0x23, SCD41 @0x62 on I2C-1.
    import board  # type: ignore
    import adafruit_bme280.basic as bme  # type: ignore
    import adafruit_bh1750  # type: ignore
    import adafruit_scd4x  # type: ignore

    global _i2c
    if "_i2c" not in globals():
        i2c = board.I2C()
        _i2c = (bme.Adafruit_BME280_I2C(i2c, 0x76), adafruit_bh1750.BH1750(i2c), adafruit_scd4x.SCD4X(i2c))
        _i2c[2].start_periodic_measurement()
    b, l, s = _i2c
    return {
        "temp_c": b.temperature, "rh": b.relative_humidity, "pressure_hpa": b.pressure,
        "lux": l.lux, "co2_ppm": s.CO2 if s.data_ready else latest_local.get("co2_ppm"),
    }


def local_loop() -> None:
    last_cloud = 0.0
    while True:
        r = read_local()
        latest_local.update(r)
        now = time.time()
        with db_lock:
            db.execute(
                "INSERT OR REPLACE INTO gateway_readings VALUES (?,?,?,?,?,?,?)",
                (now, r["temp_c"], r["rh"], r["pressure_hpa"], r["lux"], r["co2_ppm"], 1 if SIM_SENSORS else 0),
            )
        if r["co2_ppm"] and r["co2_ppm"] >= CO2_ALERT_PPM:
            raise_event("gateway", "co2_high", f"{r['co2_ppm']:.0f} ppm", None)
        evaluate_flag()
        if now - last_cloud >= CLOUD_PERIOD_S:
            last_cloud = now
            n = q("SELECT label, conf, ax, ay, az, motion_count FROM node_packets ORDER BY rx_ts DESC LIMIT 1")
            n = n[0] if n else {}
            enqueue("thingspeak", {
                1: r["temp_c"], 2: r["rh"], 3: r["pressure_hpa"], 4: r["lux"], 5: r["co2_ppm"],
                6: {"ambient": 0, "snore": 1, "talking_alarm": 2}.get(n.get("label"), None),
                7: n.get("conf"), 8: n.get("motion_count"),
            })
        time.sleep(LOCAL_PERIOD_S)


# ---------------------------------------------------------------- REST API for dashboard
def api_state() -> dict:
    now = time.time()
    nodes = []
    for nid in sorted(NODE_ALLOW):
        last = q("SELECT * FROM node_packets WHERE node_id=? ORDER BY rx_ts DESC LIMIT 1", (nid,))
        if not last:
            continue
        last = last[0]
        boot = last["boot_id"]
        agg = q(
            "SELECT COUNT(*) n, MIN(seq) mn, MAX(seq) mx FROM node_packets WHERE node_id=? AND boot_id=?",
            (nid, boot),
        )[0]
        expected = (agg["mx"] - agg["mn"] + 1) if agg["n"] else 0
        st = q("SELECT state FROM node_status WHERE node_id=?", (nid,))
        age = now - last["rx_ts"]
        nodes.append({
            "node_id": nid, "boot_id": boot, "seq": last["seq"], "last_seen_s": round(age, 1),
            "online": age < NODE_STALE_S and (not st or st[0]["state"] != "offline"),
            "label": last["label"], "conf": last["conf"], "rms_db": last["rms_db"],
            "motion_count": last["motion_count"], "rssi": last["rssi"], "simulated": bool(last["simulated"]),
            "delivery_pct": round(100 * agg["n"] / expected, 2) if expected else None,
            "packets": agg["n"],
        })
    local = q("SELECT * FROM gateway_readings ORDER BY ts DESC LIMIT 1")
    outbox = q(
        "SELECT target, SUM(sent_ts IS NULL) pending, SUM(sent_ts IS NOT NULL) sent, MAX(sent_ts) last_sent FROM outbox GROUP BY target"
    )
    return {
        "now": now,
        "uptime_s": round(now - started_at),
        "stats": stats,
        "nodes": nodes,
        "local": local[0] if local else None,
        "flag": {"angle": flag.angle, "reason": flag.reason, "since": flag.since},
        "cloud": {"thingspeak": cloud_mode(), "telegram": telegram_mode(), "outbox": outbox},
        "events": q("SELECT * FROM events ORDER BY ts DESC LIMIT 12"),
        "recent_packets": [
            json.loads(r["raw"]) | {"rx_ts": r["rx_ts"]}
            for r in q("SELECT raw, rx_ts FROM node_packets ORDER BY rx_ts DESC LIMIT 6")
        ],
    }


def api_history(minutes: float) -> dict:
    since = time.time() - minutes * 60
    local = q("SELECT ts, temp_c, rh, lux, co2_ppm FROM gateway_readings WHERE ts>? ORDER BY ts", (since,))
    sound = q(
        "SELECT CAST(rx_ts/10 AS INT)*10 bucket, node_id, label, COUNT(*) n FROM node_packets WHERE rx_ts>? GROUP BY bucket, node_id, label ORDER BY bucket",
        (since,),
    )
    return {"local": local, "sound": sound}


class Api(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    def do_GET(self):  # noqa: N802
        if self.path.startswith("/api/state"):
            body = api_state()
        elif self.path.startswith("/api/history"):
            mins = 15.0
            if "minutes=" in self.path:
                mins = float(self.path.split("minutes=")[1].split("&")[0])
            body = api_history(mins)
        elif self.path.startswith("/api/health"):
            body = {"ok": True}
        else:
            self.send_response(404)
            self.end_headers()
            return
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main() -> None:
    log(f"db={DB_PATH} sim_sensors={SIM_SENSORS} sim_servo={SIM_SERVO} cloud={cloud_mode()} telegram={telegram_mode()}")
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="sg-gateway", clean_session=False)
    c.on_message = on_message
    c.on_connect = lambda cl, *_: (cl.subscribe([(TOPIC_TELEMETRY, 1), (TOPIC_STATUS, 1)]), log("subscribed"))
    c.reconnect_delay_set(1, 30)
    c.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
    for fn in (local_loop, forwarder_loop):
        threading.Thread(target=fn, daemon=True).start()
    threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", API_PORT), Api).serve_forever, daemon=True).start()
    log(f"REST API on :{API_PORT}")
    c.loop_forever(retry_first_connection=True)


if __name__ == "__main__":
    main()

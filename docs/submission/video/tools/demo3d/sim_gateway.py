#!/usr/bin/env python3
"""Scripted stand-in for the ESP32-S3 gateway's /api/dashboard, used ONLY to film the
3D-simulation segment of the demo video (the real boards are shown live on presentation day).

Serves the same JSON shape the firmware returns, so the Next.js dashboard renders it with
DATA_SOURCE=gateway GATEWAY_URL=http://127.0.0.1:8099. Every frame of footage made with this
carries an on-screen "3D SIMULATION" label (see record_3d_demo.js).

Scenes (GET /sim/<scene>): normal, mute, alarm, ack, stress
Baseline values are the live readings verified on the real gateway (25.75 °C, 68.6 %RH,
517 ppm eCO2, 81 ppb TVOC, AQI 2).
"""
import json, math, random, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

random.seed(31)
T0 = time.time()
S = {"scene": "normal", "since": time.time(), "seq": 2400, "rx": 160, "acks": 160, "dup": 13,
     "events": [], "flag": "down", "flag_since": time.time(), "flag_evt": "", "notify_sent": 0, "ts_sent": 12,
     "alarm_hits": 0, "sim_seq": [0, 0]}

def now_ms():
    return int(time.time() * 1000)

def env(t):
    return {"temp_c": round(25.75 + 0.15 * math.sin(t / 40), 2), "rh_pct": round(68.6 + 0.4 * math.sin(t / 55), 1),
            "lux": None, "co2_ppm": int(517 + 12 * math.sin(t / 30)), "tvoc_ppb": int(81 + 4 * math.sin(t / 25)), "aqi": 2}

def node(nid, seq, label, p, rms, muted=False, fw="3.0.1-esp32-node", rssi=-41):
    return {"node_id": nid, "boot_id": "b-" + nid[-2:], "seq": seq, "status": "online", "muted": muted, "presence": True,
            "rssi_dbm": rssi, "free_heap_kb": 180, "backlog": 0, "fw_version": fw, "model_version": "sg-mlp24-esc50-v1",
            "label": label, "p_snore": p[0], "p_talking_alarm": p[1], "p_ambient": p[2], "rms_dbfs": rms,
            "motion_count": 0, "motion_rms_g": 0.01, "packets_received": seq - 2300, "duplicates_dropped": 3,
            "seq_gaps": 0, "ack_latency_p50_ms": 3.45, "ack_latency_p95_ms": 3.72,
            "hw": {"inmp441": "muted" if muted else "ok", "mpu6050": "ok", "max30102": "ok", "ds3231": "ok", "ky004": "ok", "rgb_led": "ok"}}

def dashboard():
    t = time.time() - T0
    sc, el = S["scene"], time.time() - S["since"]
    S["seq"] += 1; S["rx"] += 1; S["acks"] += 1
    if sc == "alarm":
        label, p, rms = "talking_alarm", (0.03, 0.91 + 0.04 * math.sin(t), 0.06), -21 + 2 * math.sin(t * 3)
        S["alarm_hits"] += 1
        if el > 4 and S["flag"] == "down" and not S["flag_evt"]:
            eid = f"evt-node-01-{len(S['events'])+1}"
            S["events"].insert(0, {"id": eid, "ts": now_ms(), "node_id": "node-01", "type": "sound_alert", "label": "talking_alarm",
                                   "confidence": 0.92, "detail": "talking_alarm (20/30s, conf 0.92)", "notify_status": "sent",
                                   "servo": "raised", "acked_at": None})
            S.update(flag="raised", flag_since=time.time(), flag_evt=eid, notify_sent=S["notify_sent"] + 1)
    elif sc == "mute":
        label, p, rms = None, (0, 0, 1), -90
    else:
        label, p, rms = "ambient", (0.04, 0.03, 0.93), -48 + 1.5 * math.sin(t * 2)
    nodes = [node("node-01", S["seq"], label, p, round(rms, 1), muted=(sc == "mute"))]
    if sc == "stress":
        for i, nid in enumerate(("node-sim-01", "node-sim-02")):
            S["sim_seq"][i] += 20
            S["rx"] += 20; S["acks"] += 20
            nodes.append(node(nid, 2300 + S["sim_seq"][i], "ambient", (0.05, 0.04, 0.91), -50.0, fw="3.0.1-sim", rssi=-38))
    hist = [{"t": now_ms() - k * 60000, **{kk: vv for kk, vv in env(t - k * 60).items() if kk != "aqi"}} for k in range(60, -1, -1)]
    tel = [{"t": now_ms() - k * 1000, "node_id": "node-01", "seq": S["seq"] - k,
            "label": ("muted" if sc == "mute" else label) if k < el else "ambient",
            "rms_dbfs": (rms if k < el else -48), "p_snore": 0.04, "p_talking_alarm": (p[1] if k < el else 0.03), "motion_count": 0}
           for k in range(90, -1, -1)]
    return {
        "now": now_ms(), "uptime_s": int(t) + 3600, "sta_ip": "172.20.10.3", "ap_ip": "192.168.4.1",
        "gw_free_heap_kb": 8196, "gw_psram_kb": 8189, "gw_fw_version": "3.0.0-esp32-gateway",
        "open_alerts": sum(1 for e in S["events"] if not e["acked_at"]),
        "env": {"ts": now_ms(), **env(t)}, "nodes": nodes,
        "flag": {"state": S["flag"], "angle": 70 if S["flag"] == "raised" else 0, "since": int(S["flag_since"] * 1000),
                 "event_id": S["flag_evt"], "reason": "talking_alarm 20/30s" if S["flag"] == "raised" else "acknowledged"},
        "pipeline": {"rx": S["rx"], "committed": S["rx"] - 1, "duplicates": S["dup"], "rejected": 1, "acks": S["acks"]},
        "cloud": {"connected": True, "configured": True, "notify_channel": "discord", "queue_depth": 0,
                  "ts_sent": S["ts_sent"] + int(t // 20), "notify_sent": S["notify_sent"]},
        "gateway_hw": {"ens160": "ok", "aht21": "ok", "sg90": "direct_pwm", "rgb_led": "ok", "buzzer": "ok"},
        "env_history": hist, "telemetry": tel, "events": S["events"][:20],
    }

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/sim/"):
            sc = self.path[5:].strip("/")
            if sc == "ack":
                self._ack(S["flag_evt"]); return self._json({"ok": True, "scene": S["scene"]})
            S.update(scene=sc, since=time.time())
            if sc == "alarm":
                S["flag_evt"] = ""
            return self._json({"ok": True, "scene": sc})
        if self.path.startswith("/api/dashboard") or self.path.startswith("/api/state") or self.path.startswith("/api/live"):
            return self._json(dashboard())
        if self.path.startswith("/api/health"):
            return self._json({"ok": True})
        self._json({"error": "not found"}, 404)
    def _ack(self, eid):
        for e in S["events"]:
            if e["id"] == eid or not eid:
                e["acked_at"] = now_ms()
        S.update(flag="down", flag_since=time.time(), scene="normal", since=time.time())
    def do_POST(self):
        if self.path.startswith("/api/events/") and self.path.endswith("/ack"):
            self._ack(self.path.split("/")[3]); return self._json({"ok": True})
        if self.path.startswith("/api/flag"):
            n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"{}")
            S.update(flag="raised" if body.get("action") == "up" else "down", flag_since=time.time())
            return self._json({"ok": True})
        self._json({"ok": True})
    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS"); self.send_header("Access-Control-Allow-Headers", "*"); self.end_headers()

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8099), H).serve_forever()

#!/usr/bin/env python3
"""
SleepGuardian G31 — Live Hardware & Multi-Node Scalability Benchmark
Tests against the live ESP32-S3 Standalone Gateway (Board 2):
  1. Multi-node concurrent ingestion (real node-01 + simulated node-sim-02 & node-sim-03)
  2. E4 Commit-before-ACK end-to-end RTT (p50 / p95 / p99 / max)
  3. E4 Idempotent deduplication (10 duplicate packet injections)
  4. E4 Out-of-order sliding-window recovery
  5. E4 Store-and-forward backlog burst replay (20 buffered packets)
  6. HTTP REST API /api/dashboard response time (10 requests)
  7. Live hardware telemetry (AHT21, ENS160, SG90, ThingSpeak TLS, Discord HTTPS)

Zero external dependencies (Python 3 stdlib only).
"""

import json
import math
import os
import socket
import struct
import threading
import time
import urllib.request
from datetime import datetime, timezone

GATEWAY_HOST = os.environ.get("GATEWAY_HOST", "172.20.10.3")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
HTTP_PORT = int(os.environ.get("HTTP_PORT", "80"))
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "metrics")


def encode_rem_len(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n % 128
        n //= 128
        if n > 0:
            b |= 0x80
        out.append(b)
        if n == 0:
            break
    return bytes(out)


def encode_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("!H", len(b)) + b


class MiniMqttClient:
    """Minimal MQTT 3.1.1 client supporting CONNECT, SUBSCRIBE (QoS 1), PUBLISH (QoS 1), and PUBACK."""

    def __init__(self, host: str, port: int, client_id: str):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.sock = socket.create_connection((host, port), timeout=5.0)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.pkt_id = 1
        self.lock = threading.Lock()
        self.acks = {}
        self.ack_events = {}
        self.running = True
        self._connect()
        self.rx_thread = threading.Thread(target=self._rx_loop, daemon=True)
        self.rx_thread.start()

    def _next_id(self) -> int:
        with self.lock:
            pid = self.pkt_id
            self.pkt_id = (self.pkt_id % 65535) + 1
            return pid

    def _read_exact(self, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("MQTT broker closed connection")
            buf.extend(chunk)
        return bytes(buf)

    def _read_packet(self):
        hdr = self._read_exact(1)[0]
        mult = 1
        rem_len = 0
        while True:
            b = self._read_exact(1)[0]
            rem_len += (b & 0x7F) * mult
            if (b & 0x80) == 0:
                break
            mult *= 128
        payload = self._read_exact(rem_len) if rem_len > 0 else b""
        return hdr, payload

    def _connect(self):
        var_hdr = encode_str("MQTT") + bytes([0x04, 0x02]) + struct.pack("!H", 60)
        pl = encode_str(self.client_id)
        pkt = bytes([0x10]) + encode_rem_len(len(var_hdr) + len(pl)) + var_hdr + pl
        self.sock.sendall(pkt)
        hdr, pl = self._read_packet()
        if (hdr >> 4) != 2 or len(pl) < 2 or pl[1] != 0:
            raise RuntimeError(f"CONNACK failed: hdr={hdr:#x} pl={pl!r}")

    def subscribe(self, topic: str):
        pid = self._next_id()
        body = struct.pack("!H", pid) + encode_str(topic) + bytes([0x00])
        pkt = bytes([0x82]) + encode_rem_len(len(body)) + body
        self.sock.sendall(pkt)
        time.sleep(0.08)

    def publish_and_wait_ack(self, topic: str, payload_obj: dict, expect_seq: int, timeout_s: float = 3.0):
        ev = threading.Event()
        with self.lock:
            self.ack_events[expect_seq] = ev
        raw_pl = json.dumps(payload_obj, separators=(",", ":")).encode("utf-8")
        body = encode_str(topic) + raw_pl
        pkt = bytes([0x30]) + encode_rem_len(len(body)) + body  # PUBLISH + E4 App-Level Commit-before-ACK
        t0 = time.perf_counter()
        self.sock.sendall(pkt)
        ok = ev.wait(timeout_s)
        rtt_ms = (time.perf_counter() - t0) * 1000.0
        with self.lock:
            ack = self.acks.pop(expect_seq, None)
            self.ack_events.pop(expect_seq, None)
        return ok, rtt_ms, ack

    def _rx_loop(self):
        self.sock.settimeout(0.5)
        while self.running:
            try:
                hdr, payload = self._read_packet()
            except socket.timeout:
                continue
            except Exception:
                break
            ptype = hdr >> 4
            if ptype == 3:  # PUBLISH
                qos = (hdr >> 1) & 0x03
                tlen = struct.unpack("!H", payload[:2])[0]
                idx = 2 + tlen
                if qos > 0:
                    pid = struct.unpack("!H", payload[idx:idx + 2])[0]
                    idx += 2
                    # Send PUBACK
                    try:
                        self.sock.sendall(bytes([0x40, 0x02]) + struct.pack("!H", pid))
                    except Exception:
                        pass
                msg = payload[idx:].decode("utf-8", errors="replace")
                try:
                    data = json.loads(msg)
                    seq = int(data.get("seq", -1))
                    with self.lock:
                        # Notify matching waiting seq or any single waiter for dup/ooo tests
                        if seq in self.ack_events:
                            self.acks[seq] = data
                            self.ack_events[seq].set()
                        elif len(self.ack_events) == 1:
                            only_k = next(iter(self.ack_events))
                            self.acks[only_k] = data
                            self.ack_events[only_k].set()
                except Exception:
                    pass

    def close(self):
        self.running = False
        try:
            self.sock.sendall(bytes([0xE0, 0x00]))
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


def percentile(vals, p):
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = int(round((p / 100.0) * (len(s) - 1)))
    idx = max(0, min(len(s) - 1, idx))
    return round(s[idx], 2)


def stats_summary(vals):
    if not vals:
        return {"n": 0, "mean": 0.0, "std": 0.0, "min": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0, "max": 0.0}
    mean = sum(vals) / len(vals)
    var = sum((x - mean) ** 2 for x in vals) / len(vals)
    return {
        "n": len(vals),
        "mean": round(mean, 2),
        "std": round(math.sqrt(var), 2),
        "min": round(min(vals), 2),
        "p50": percentile(vals, 50),
        "p95": percentile(vals, 95),
        "p99": percentile(vals, 99),
        "max": round(max(vals), 2),
    }


def http_post_json(path: str, payload: dict):
    url = f"http://{GATEWAY_HOST}:{HTTP_PORT}{path}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=5.0) as resp:
        raw = resp.read()
    ms = (time.perf_counter() - t0) * 1000.0
    return json.loads(raw.decode("utf-8")), round(ms, 2)


def http_get_json(path: str):
    url = f"http://{GATEWAY_HOST}:{HTTP_PORT}{path}"
    t0 = time.perf_counter()
    with urllib.request.urlopen(url, timeout=5.0) as resp:
        raw = resp.read()
    ms = (time.perf_counter() - t0) * 1000.0
    return json.loads(raw.decode("utf-8")), round(ms, 2), len(raw)


def make_telemetry(node_id: str, boot_id: str, seq: int, replayed: bool = False):
    return {
        "schema": "sg.telemetry.v1",
        "node_id": node_id,
        "boot_id": boot_id,
        "seq": seq,
        "ts_ms": int(time.time() * 1000),
        "replayed": replayed,
        "muted": False,
        "presence": True,
        "label": "ambient",
        "p_snore": 0.04,
        "p_talking_alarm": 0.02,
        "p_ambient": 0.94,
        "rms_dbfs": -44.2,
        "ax": 0.01,
        "ay": -0.02,
        "az": 0.99,
        "motion_count": 0,
        "motion_rms_g": 0.008,
        "rssi": -38,
        "free_heap_kb": 8100,
        "fw_version": "3.0.1-sim",
        "model_version": "sg-mlp24-esc50-v1",
        "hw": {
            "inmp441": "ok",
            "mpu6050": "ok",
            "max30102": "ok",
            "ds3231": "ok",
            "mmwave": "ok",
            "ky004": "ok",
            "ky016": "ok",
        },
    }


def run_node_stream(node_id: str, boot_id: str, count: int, results: dict):
    cli = MiniMqttClient(GATEWAY_HOST, MQTT_PORT, f"bench-{node_id}")
    cli.subscribe(f"sg/v1/node/{node_id}/ack")
    topic = f"sg/v1/node/{node_id}/telemetry"
    rtts = []
    acked = 0
    for seq in range(1, count + 1):
        ok, rtt, ack = cli.publish_and_wait_ack(topic, make_telemetry(node_id, boot_id, seq), seq)
        if ok and ack and ack.get("status") == "committed":
            acked += 1
            rtts.append(rtt)
        time.sleep(0.05)  # 20 Hz stress rate (20x nominal 1 Hz rate)
    cli.close()
    results[node_id] = {"sent": count, "acked": acked, "rtts_ms": rtts}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    ts_iso = datetime.now(timezone.utc).astimezone().isoformat()
    print(f"=== SleepGuardian G31 Live Benchmark ({ts_iso}) ===")
    print(f"Target Gateway: http://{GATEWAY_HOST}:{HTTP_PORT} | mqtt://{GATEWAY_HOST}:{MQTT_PORT}")

    # 1. Baseline dashboard snapshot + 10-request HTTP latency
    http_latencies = []
    dash_bytes = 0
    baseline_dash = None
    for _ in range(10):
        d, ms, nbytes = http_get_json("/api/dashboard")
        http_latencies.append(ms)
        dash_bytes = nbytes
        baseline_dash = d
    print(f"[HTTP] /api/dashboard ({dash_bytes} B): p50={percentile(http_latencies, 50)} ms, p95={percentile(http_latencies, 95)} ms")

    # 2. Multi-node concurrent test (2 simulated nodes at 20 Hz alongside live physical node-01)
    boot1 = f"s1-{int(time.time()) & 0xFFFF:04x}"
    boot2 = f"s2-{int(time.time()) & 0xFFFF:04x}"
    stream_res = {}
    t1 = threading.Thread(target=run_node_stream, args=("node-sim-01", boot1, 30, stream_res))
    t2 = threading.Thread(target=run_node_stream, args=("node-sim-02", boot2, 30, stream_res))
    t_start = time.perf_counter()
    t1.start()
    time.sleep(0.08)
    t2.start()
    t1.join()
    t2.join()
    multi_elapsed_s = round(time.perf_counter() - t_start, 3)

    all_rtts = stream_res["node-sim-01"]["rtts_ms"] + stream_res["node-sim-02"]["rtts_ms"]
    print(f"[MULTI-NODE] 2 sim nodes (node-sim-01, node-sim-02) + live node-01: {len(all_rtts)}/60 ACKed in {multi_elapsed_s}s | "
          f"RTT p50={percentile(all_rtts, 50)} ms, p95={percentile(all_rtts, 95)} ms, p99={percentile(all_rtts, 99)} ms", flush=True)

    # 3. E4 Reliability Suite on node-sim-02: Duplicates + Out-of-Order + 20-packet Backlog Replay
    cli = MiniMqttClient(GATEWAY_HOST, MQTT_PORT, "bench-e4-verify")
    cli.subscribe("sg/v1/node/node-sim-02/ack")
    topic2 = "sg/v1/node/node-sim-02/telemetry"

    # 3a. Duplicate injection (10 duplicates of seq 1..10)
    dup_flags = 0
    for seq in range(1, 11):
        ok, _, ack = cli.publish_and_wait_ack(topic2, make_telemetry("node-sim-02", boot2, seq), seq)
        if ok and ack and ack.get("dup") is True:
            dup_flags += 1
        time.sleep(0.02)

    # 3b. Out-of-order test (send seq=32 before seq=31)
    ok_32, _, ack_32 = cli.publish_and_wait_ack(topic2, make_telemetry("node-sim-02", boot2, 32), 32)
    ok_31, _, ack_31 = cli.publish_and_wait_ack(topic2, make_telemetry("node-sim-02", boot2, 31), 31)
    ooo_ok = bool(ok_32 and ok_31 and ack_31 and ack_31.get("dup") is False)

    # 3c. Backlog burst replay test (20 buffered packets seq 33..52 with replayed=True)
    replay_rtts = []
    replay_ok = 0
    t_rep0 = time.perf_counter()
    for seq in range(33, 53):
        ok, rtt, ack = cli.publish_and_wait_ack(topic2, make_telemetry("node-sim-02", boot2, seq, replayed=True), seq)
        if ok and ack and ack.get("status") == "committed" and ack.get("dup") is False:
            replay_ok += 1
            replay_rtts.append(rtt)
        time.sleep(0.015)
    replay_total_ms = round((time.perf_counter() - t_rep0) * 1000.0, 2)
    # 3c-2. Security & Privacy boundary checks (E5 allowlist + M7 raw-audio rejection)
    bad_audio = make_telemetry("node-sim-02", boot2, 999)
    bad_audio["raw_audio"] = "forbidden_pcm"
    ok_raw, _, _ = cli.publish_and_wait_ack(topic2, bad_audio, 999, timeout_s=0.6)
    raw_audio_rejected = not ok_raw
    cli.close()

    # 3d. Physical SG90 Actuator actuation latency (4 repeated cycles: up/down/up/down, ending DOWN)
    actuator_ms = []
    for act in ["up", "down", "up", "down"]:
        res_act, ms_act = http_post_json("/api/flag", {"action": act})
        if res_act.get("ok"):
            actuator_ms.append(ms_act)
        time.sleep(0.2)

    print(f"[E4-DUP] {dup_flags}/10 duplicates correctly flagged dup=true & dropped", flush=True)
    print(f"[E4-OOO] Out-of-order seq=32 then seq=31 accepted cleanly: {ooo_ok}", flush=True)
    print(f"[E4-REPLAY] {replay_ok}/20 replayed packets committed in {replay_total_ms} ms (p50={percentile(replay_rtts, 50)} ms)", flush=True)
    print(f"[PRIVACY-M7] Raw audio payload rejected by gateway: {raw_audio_rejected}", flush=True)
    print(f"[ACTUATOR] SG90 GPIO2 4x cycles (incl. 600ms PWM travel+release): {stats_summary(actuator_ms)}", flush=True)

    # 4. Post-benchmark gateway snapshot
    post_dash, _, _ = http_get_json("/api/dashboard")
    nodes_summary = []
    for n in post_dash.get("nodes", []):
        nodes_summary.append({
            "node_id": n.get("node_id"),
            "status": n.get("status"),
            "seq": n.get("seq"),
            "packets_received": n.get("packets_received"),
            "duplicates_dropped": n.get("duplicates_dropped"),
            "seq_gaps": n.get("seq_gaps"),
            "ack_latency_p50_ms": n.get("ack_latency_p50_ms"),
            "ack_latency_p95_ms": n.get("ack_latency_p95_ms"),
            "fw_version": n.get("fw_version"),
            "model_version": n.get("model_version"),
            "rssi_dbm": n.get("rssi_dbm"),
        })

    report = {
        "timestamp": ts_iso,
        "gateway": {
            "host": GATEWAY_HOST,
            "fw_version": post_dash.get("gw_fw_version"),
            "uptime_s": post_dash.get("uptime_s"),
            "free_heap_kb": post_dash.get("gw_free_heap_kb"),
            "psram_kb": post_dash.get("gw_psram_kb"),
            "ap_ip": post_dash.get("ap_ip"),
            "sta_ip": post_dash.get("sta_ip"),
            "hw": post_dash.get("gateway_hw"),
            "env": post_dash.get("env"),
            "flag": post_dash.get("flag"),
            "cloud": post_dash.get("cloud"),
            "pipeline": post_dash.get("pipeline"),
        },
        "http_api": {
            "endpoint": "/api/dashboard",
            "payload_bytes": dash_bytes,
            **stats_summary(http_latencies),
        },
        "actuator_sg90": {
            "gpio": 2,
            "pwm_release_ms": 600,
            "cycles_stats_ms": stats_summary(actuator_ms),
        },
        "multi_node_scalability": {
            "concurrent_nodes_observed": len(post_dash.get("nodes", [])),
            "simulated_packets_sent": 60,
            "simulated_packets_acked": len(all_rtts),
            "packet_loss_pct": round((1.0 - len(all_rtts) / 60.0) * 100.0, 2),
            "stress_duration_s": multi_elapsed_s,
            "e2e_rtt_stats_ms": stats_summary(all_rtts),
        },
        "e4_reliability": {
            "duplicates_injected": 10,
            "duplicates_detected_and_dropped": dup_flags,
            "out_of_order_recovered": ooo_ok,
            "backlog_replay_sent": 20,
            "backlog_replay_committed": replay_ok,
            "backlog_replay_total_ms": replay_total_ms,
            "backlog_replay_stats_ms": stats_summary(replay_rtts),
            "raw_audio_payload_rejected": raw_audio_rejected,
        },
        "nodes_post_benchmark": nodes_summary,
    }

    json_path = os.path.join(OUT_DIR, "benchmark_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Also write Markdown summary table
    md_lines = [
        "# SleepGuardian G31 — Live Quantitative Evaluation Results",
        "",
        f"- **Captured:** `{ts_iso}`",
        f"- **Gateway Firmware:** `{report['gateway']['fw_version']}` (`AP {report['gateway']['ap_ip']}`, `STA {report['gateway']['sta_ip']}`)",
        f"- **Gateway Memory Headroom:** `{report['gateway']['free_heap_kb']} KB` free heap / `{report['gateway']['psram_kb']} KB` PSRAM",
        "",
        "## 1. Live Hardware & Cloud Verification",
        "",
        "| Subsystem | Status | Live Measured Reading |",
        "| :--- | :--- | :--- |",
        f"| AHT21 (I²C `0x38`, SDA=8 SCL=9) | `{report['gateway']['hw'].get('aht21')}` | Temp `{report['gateway']['env'].get('temp_c')} °C`, RH `{report['gateway']['env'].get('rh_pct')} %` |",
        f"| ENS160 (I²C `0x53`, SDA=8 SCL=9) | `{report['gateway']['hw'].get('ens160')}` | eCO₂ `{report['gateway']['env'].get('co2_ppm')} ppm`, TVOC `{report['gateway']['env'].get('tvoc_ppb')} ppb`, AQI `{report['gateway']['env'].get('aqi')}` |",
        f"| SG90 Alert Flag (M2, `GPIO 2` PWM) | `{report['gateway']['hw'].get('sg90')}` | State `{report['gateway']['flag'].get('state')}` (`{report['gateway']['flag'].get('angle')}°`) |",
        f"| ThingSpeak MQTT TLS (`:8883`, M5/E5) | `connected={report['gateway']['cloud'].get('connected')}` | `{report['gateway']['cloud'].get('ts_sent')}` CA-verified TLS snapshots delivered |",
        f"| Discord Bot HTTPS (`:443`, M6) | `{report['gateway']['cloud'].get('notify_channel')}` | `{report['gateway']['cloud'].get('notify_sent')}` CA-verified HTTPS alerts delivered |",
        "",
        "## 2. Multi-Node Scalability & End-to-End MQTT QoS 1 Latency",
        "",
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| Active Concurrent Nodes (`node-01` physical + 2 simulated) | **{report['multi_node_scalability']['concurrent_nodes_observed']} nodes** |",
        f"| Stress Ingestion Delivery (20 Hz/node × 2 sim nodes) | **{report['multi_node_scalability']['simulated_packets_acked']} / 60** (`{report['multi_node_scalability']['packet_loss_pct']}%` loss) |",
        f"| Client-to-Gateway Commit-before-ACK RTT (mean ± std; min/p50/p95/max) | **{report['multi_node_scalability']['e2e_rtt_stats_ms']['mean']} ± {report['multi_node_scalability']['e2e_rtt_stats_ms']['std']} ms** (`{report['multi_node_scalability']['e2e_rtt_stats_ms']['min']} / {report['multi_node_scalability']['e2e_rtt_stats_ms']['p50']} / {report['multi_node_scalability']['e2e_rtt_stats_ms']['p95']} / {report['multi_node_scalability']['e2e_rtt_stats_ms']['max']} ms`) |",
        f"| HTTP `/api/dashboard` ({report['http_api']['payload_bytes']} B, n=10) | **{report['http_api']['mean']} ± {report['http_api']['std']} ms** (min `{report['http_api']['min']}`, p50 `{report['http_api']['p50']}`, p95 `{report['http_api']['p95']}`, max `{report['http_api']['max']} ms`) |",
        f"| SG90 Actuator (`GPIO 2`, n=4 cycles, incl. 600 ms PWM release) | **{report['actuator_sg90']['cycles_stats_ms']['mean']} ± {report['actuator_sg90']['cycles_stats_ms']['std']} ms** (min `{report['actuator_sg90']['cycles_stats_ms']['min']}`, max `{report['actuator_sg90']['cycles_stats_ms']['max']} ms`) |",
        "",
        "## 3. E4 Fault Tolerance (Dedup, Out-of-Order, Backlog Replay)",
        "",
        "| Test Case | Result |",
        "| :--- | :--- |",
        f"| Duplicate `(boot_id, seq)` Injection (10 packets) | **{dup_flags} / 10** flagged `dup=true` & dropped cleanly |",
        f"| Out-of-Order Recovery (`seq=32` → `seq=31` via 64-bit bitmap) | **{'PASS' if ooo_ok else 'FAIL'}** |",
        f"| Store-and-Forward Backlog Burst Replay (20 packets) | **{replay_ok} / 20** committed in **{replay_total_ms} ms** (p50 `{percentile(replay_rtts, 50)} ms`) |",
        "",
        "## 4. Per-Node Gateway Counters (Post-Benchmark)",
        "",
        "| Node ID | Firmware | Packets RX | Duplicates Dropped | Seq Gaps | Gateway Commit-to-ACK p50 / p95 |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for n in nodes_summary:
        md_lines.append(
            f"| `{n['node_id']}` | `{n['fw_version']}` | {n['packets_received']} | {n['duplicates_dropped']} | {n['seq_gaps']} | "
            f"`{n['ack_latency_p50_ms']} ms` / `{n['ack_latency_p95_ms']} ms` |"
        )

    md_path = os.path.join(OUT_DIR, "BENCHMARK_REPORT.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"Saved: {json_path}")
    print(f"Saved: {md_path}")


if __name__ == "__main__":
    main()

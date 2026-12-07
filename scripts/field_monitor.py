#!/usr/bin/env python3
"""SleepGuardian field / robustness monitor (stdlib only).

Polls the gateway's GET /api/dashboard every few seconds and records what
actually happened on the real boards, so field tests (rubric III Field Testing)
and power-cut / Wi-Fi-drop tests (rubric III Robustness) leave hard evidence.

Outputs (in --out, default docs/metrics/field_<start>/):
  samples.csv    one row per poll per node (+ gateway/env/cloud columns)
  incidents.csv  gateway outages and reboots, node reboots / offline spells,
                 cloud (ThingSpeak) disconnects, each with its recovery time
  events.csv     alert events seen on the gateway (sound_alert, eco2 ...)
  summary.json + summary.md  written on Ctrl-C or when --duration ends

Usage (laptop joined to the gateway SoftAP, or to the same Wi-Fi as its STA IP):
  python3 scripts/field_monitor.py                         # until Ctrl-C
  python3 scripts/field_monitor.py --duration 8h --period 10
  python3 scripts/field_monitor.py --url http://192.168.1.50 --label dorm-night-1

Nothing here changes the gateway: it only reads /api/dashboard.
"""
from __future__ import annotations

import argparse
import csv
import json
import signal
import socket
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

NODE_COLS = ["node_id", "node_status", "boot_id", "seq", "packets_received", "seq_gaps",
             "duplicates_dropped", "backlog", "rssi_dbm", "muted", "presence", "label",
             "p_talking_alarm", "p_snore", "ack_p50_ms", "ack_p95_ms"]
GW_COLS = ["wall_time", "epoch_s", "gw_reachable", "http_ms", "gw_uptime_s", "gw_free_heap_kb",
           "sta_ip", "cloud_connected", "ts_sent", "notify_sent", "open_alerts", "flag",
           "temp_c", "rh_pct", "co2_ppm", "tvoc_ppb", "aqi", "lux"]


def parse_duration(text: str | None) -> float | None:
    if not text:
        return None
    text = text.strip().lower()
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}
    if text[-1] in mult:
        return float(text[:-1]) * mult[text[-1]]
    return float(text)


def fmt_s(sec: float) -> str:
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h {m:02d}m {s:02d}s" if h else f"{m}m {s:02d}s"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class Monitor:
    def __init__(self, args: argparse.Namespace):
        self.url = args.url.rstrip("/") + "/api/dashboard"
        self.period = args.period
        self.timeout = args.timeout
        self.label = args.label
        self.deadline = None
        dur = parse_duration(args.duration)
        self.t0 = time.time()
        if dur:
            self.deadline = self.t0 + dur
        stamp = datetime.now().strftime("%Y%m%d_%H%M")
        self.out = Path(args.out or f"docs/metrics/field_{stamp}")
        self.out.mkdir(parents=True, exist_ok=True)

        self.samples_f = open(self.out / "samples.csv", "w", newline="")
        self.samples = csv.writer(self.samples_f)
        self.samples.writerow(GW_COLS + NODE_COLS)
        self.inc_f = open(self.out / "incidents.csv", "w", newline="")
        self.inc = csv.writer(self.inc_f)
        self.inc.writerow(["start", "end", "kind", "subject", "duration_s", "detail"])
        self.ev_f = open(self.out / "events.csv", "w", newline="")
        self.ev = csv.writer(self.ev_f)
        self.ev.writerow(["first_seen", "event_id", "type", "node_id", "label", "confidence",
                          "notify_status", "servo", "detail"])

        # state
        self.polls = 0
        self.ok_polls = 0
        self.http_ms: list[float] = []
        self.gw_down_since: float | None = None
        self.last_uptime: int | None = None
        self.cloud_down_since: float | None = None
        self.node_last: dict[str, dict] = {}
        self.node_off_since: dict[str, float] = {}
        self.node_online_polls: dict[str, int] = {}
        self.node_polls: dict[str, int] = {}
        self.node_acc: dict[str, dict[str, int]] = {}  # counters summed across gateway reboots
        self.seen_events: set[str] = set()
        self.event_types: dict[str, int] = {}
        self.incidents: list[dict] = []
        self.env: dict[str, list[float]] = {k: [] for k in ("temp_c", "rh_pct", "co2_ppm", "tvoc_ppb", "lux")}
        self.max_backlog: dict[str, int] = {}
        self.ts_first: int | None = None
        self.ts_last: int | None = None
        self.stop = False

    # ------------------------------------------------------------------ I/O
    def fetch(self) -> tuple[dict | None, float]:
        t = time.perf_counter()
        try:
            with urllib.request.urlopen(self.url, timeout=self.timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
            return data, (time.perf_counter() - t) * 1000.0
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError,
                json.JSONDecodeError):
            return None, (time.perf_counter() - t) * 1000.0

    def incident(self, start: float, end: float, kind: str, subject: str, detail: str = "") -> None:
        row = {"start": datetime.fromtimestamp(start).astimezone().isoformat(timespec="seconds"),
               "end": datetime.fromtimestamp(end).astimezone().isoformat(timespec="seconds"),
               "kind": kind, "subject": subject, "duration_s": round(end - start, 1), "detail": detail}
        self.incidents.append(row)
        self.inc.writerow(list(row.values()))
        self.inc_f.flush()
        print(f"[{now_iso()}] INCIDENT {kind} {subject}: {fmt_s(end - start)} {detail}", flush=True)

    # ------------------------------------------------------------------ poll
    def poll(self) -> None:
        self.polls += 1
        ts = time.time()
        data, ms = self.fetch()
        base = [now_iso(), round(ts, 1)]
        if data is None:
            if self.gw_down_since is None:
                self.gw_down_since = ts
                print(f"[{now_iso()}] gateway unreachable ...", flush=True)
            self.samples.writerow(base + [0, round(ms, 1)] + [""] * (len(GW_COLS) - 4) + [""] * len(NODE_COLS))
            self.samples_f.flush()
            return

        self.ok_polls += 1
        self.http_ms.append(ms)
        uptime = int(data.get("uptime_s") or 0)
        if self.gw_down_since is not None:
            rebooted = self.last_uptime is not None and uptime < self.last_uptime
            self.incident(self.gw_down_since, ts, "gateway_unreachable", "gateway",
                          "gateway rebooted (uptime reset)" if rebooted else "same boot (network only)")
            self.gw_down_since = None
        elif self.last_uptime is not None and uptime + self.period < self.last_uptime:
            self.incident(ts, ts, "gateway_reboot", "gateway", f"uptime {self.last_uptime}s -> {uptime}s")
        self.last_uptime = uptime

        cloud = data.get("cloud") or {}
        cloud_ok = bool(cloud.get("connected"))
        if cloud.get("configured"):
            if not cloud_ok and self.cloud_down_since is None:
                self.cloud_down_since = ts
            elif cloud_ok and self.cloud_down_since is not None:
                self.incident(self.cloud_down_since, ts, "cloud_disconnected", "thingspeak")
                self.cloud_down_since = None
        tss = cloud.get("ts_sent")
        if isinstance(tss, int):
            self.ts_first = tss if self.ts_first is None else self.ts_first
            self.ts_last = tss

        env = data.get("env") or {}
        for k in self.env:
            v = env.get(k)
            if isinstance(v, (int, float)):
                self.env[k].append(float(v))

        for e in data.get("events") or []:
            eid = str(e.get("id"))
            if eid and eid not in self.seen_events:
                self.seen_events.add(eid)
                if self.polls > 1:  # events already present at start are history, not new
                    t = str(e.get("type"))
                    self.event_types[t] = self.event_types.get(t, 0) + 1
                    print(f"[{now_iso()}] EVENT {t} {e.get('node_id')} {e.get('label')} "
                          f"conf={e.get('confidence')} notify={e.get('notify_status')}", flush=True)
                self.ev.writerow([now_iso(), eid, e.get("type"), e.get("node_id"), e.get("label"),
                                  e.get("confidence"), e.get("notify_status"), e.get("servo"), e.get("detail")])
        self.ev_f.flush()

        gw_row = base + [1, round(ms, 1), uptime, data.get("gw_free_heap_kb"), data.get("sta_ip"),
                         int(cloud_ok), tss, cloud.get("notify_sent"), data.get("open_alerts"),
                         (data.get("flag") or {}).get("state"), env.get("temp_c"), env.get("rh_pct"),
                         env.get("co2_ppm"), env.get("tvoc_ppb"), env.get("aqi"), env.get("lux")]
        nodes = data.get("nodes") or []
        if not nodes:
            self.samples.writerow(gw_row + [""] * len(NODE_COLS))
        seen_ids = set()
        for n in nodes:
            nid = str(n.get("node_id"))
            seen_ids.add(nid)
            status = n.get("status")
            self.node_polls[nid] = self.node_polls.get(nid, 0) + 1
            if status == "online":
                self.node_online_polls[nid] = self.node_online_polls.get(nid, 0) + 1
            prev = self.node_last.get(nid)
            acc = self.node_acc.setdefault(nid, {"packets_received": 0, "seq_gaps": 0, "duplicates_dropped": 0})
            if prev:
                for k in acc:
                    cur, old = int(n.get(k) or 0), int(prev.get(k) or 0)
                    acc[k] += cur - old if cur >= old else cur  # counter reset = gateway reboot
            if prev and prev.get("boot_id") and n.get("boot_id") != prev.get("boot_id"):
                self.incident(ts, ts, "node_reboot", nid, f"boot_id {prev.get('boot_id')} -> {n.get('boot_id')}")
            if status != "online" and nid not in self.node_off_since:
                self.node_off_since[nid] = ts
            elif status == "online" and nid in self.node_off_since:
                bl = self.max_backlog.get(nid, 0)
                self.incident(self.node_off_since.pop(nid), ts, "node_offline", nid,
                              f"back online, seq={n.get('seq')}, gaps={n.get('seq_gaps')}, max backlog seen={bl}")
            self.max_backlog[nid] = max(self.max_backlog.get(nid, 0), int(n.get("backlog") or 0))
            self.node_last[nid] = dict(n)
            self.samples.writerow(gw_row + [nid, status, n.get("boot_id"), n.get("seq"),
                                            n.get("packets_received"), n.get("seq_gaps"),
                                            n.get("duplicates_dropped"), n.get("backlog"), n.get("rssi_dbm"),
                                            int(bool(n.get("muted"))), int(bool(n.get("presence"))),
                                            n.get("label"), n.get("p_talking_alarm"), n.get("p_snore"),
                                            n.get("ack_latency_p50_ms"), n.get("ack_latency_p95_ms")])
        self.samples_f.flush()

    # --------------------------------------------------------------- summary
    def summary(self) -> dict:
        end = time.time()
        # close open spells so they still count
        if self.gw_down_since is not None:
            self.incident(self.gw_down_since, end, "gateway_unreachable", "gateway", "STILL DOWN at end")
        for nid, since in list(self.node_off_since.items()):
            self.incident(since, end, "node_offline", nid, "STILL OFFLINE at end")
        dur = end - self.t0
        nodes = {}
        for nid in self.node_last:
            acc = self.node_acc.get(nid, {})
            d = lambda k: acc.get(k, 0)  # noqa: E731
            nodes[nid] = {
                "online_pct": round(100.0 * self.node_online_polls.get(nid, 0) / max(1, self.node_polls.get(nid, 1)), 2),
                "packets_received_delta": d("packets_received"),
                "seq_gaps_delta": d("seq_gaps"),
                "duplicates_dropped_delta": d("duplicates_dropped"),
                "max_backlog": self.max_backlog.get(nid, 0),
                "reboots": sum(1 for i in self.incidents if i["kind"] == "node_reboot" and i["subject"] == nid),
                "offline_spells": sum(1 for i in self.incidents if i["kind"] == "node_offline" and i["subject"] == nid),
            }
        rec = lambda kind: [i["duration_s"] for i in self.incidents if i["kind"] == kind]  # noqa: E731
        env = {k: {"min": round(min(v), 1), "mean": round(statistics.fmean(v), 1), "max": round(max(v), 1), "n": len(v)}
               for k, v in self.env.items() if v}
        s = {
            "label": self.label,
            "url": self.url,
            "start": datetime.fromtimestamp(self.t0).astimezone().isoformat(timespec="seconds"),
            "end": datetime.fromtimestamp(end).astimezone().isoformat(timespec="seconds"),
            "duration_s": round(dur, 1),
            "period_s": self.period,
            "polls": self.polls,
            "gateway_availability_pct": round(100.0 * self.ok_polls / max(1, self.polls), 2),
            "http_ms": ({"p50": round(statistics.median(self.http_ms), 1),
                         "max": round(max(self.http_ms), 1)} if self.http_ms else None),
            "gateway_outages_s": rec("gateway_unreachable"),
            "gateway_reboots": sum(1 for i in self.incidents if i["kind"] == "gateway_reboot")
                               + sum(1 for i in self.incidents if i["kind"] == "gateway_unreachable" and "rebooted" in i["detail"]),
            "cloud_outages_s": rec("cloud_disconnected"),
            "node_offline_recoveries_s": rec("node_offline"),
            "thingspeak_updates_sent": (self.ts_last - self.ts_first) if self.ts_first is not None else None,
            "new_events_by_type": self.event_types,
            "nodes": nodes,
            "env": env,
        }
        (self.out / "summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False))
        lines = [f"# SleepGuardian field log: {self.label}", "",
                 f"- Window: {s['start']} to {s['end']} ({fmt_s(dur)}), poll every {self.period} s, {self.polls} polls",
                 f"- Gateway reachable: {s['gateway_availability_pct']}% of polls; reboots seen: {s['gateway_reboots']}",
                 f"- Gateway outages (s): {s['gateway_outages_s'] or 'none'}",
                 f"- ThingSpeak disconnects (s): {s['cloud_outages_s'] or 'none'}; updates sent in window: {s['thingspeak_updates_sent']}",
                 f"- Node offline spells, time to recover (s): {s['node_offline_recoveries_s'] or 'none'}",
                 f"- New alert events: {self.event_types or 'none'}", "",
                 "| node | online % | packets | seq gaps | dups dropped | max backlog | reboots |",
                 "|---|---|---|---|---|---|---|"]
        for nid, n in nodes.items():
            lines.append(f"| {nid} | {n['online_pct']} | {n['packets_received_delta']} | {n['seq_gaps_delta']} | "
                         f"{n['duplicates_dropped_delta']} | {n['max_backlog']} | {n['reboots']} |")
        if env:
            lines += ["", "| env | min | mean | max | n |", "|---|---|---|---|---|"]
            lines += [f"| {k} | {v['min']} | {v['mean']} | {v['max']} | {v['n']} |" for k, v in env.items()]
        if self.incidents:
            lines += ["", "## Incidents", "", "| start | kind | subject | duration | detail |", "|---|---|---|---|---|"]
            lines += [f"| {i['start']} | {i['kind']} | {i['subject']} | {i['duration_s']} s | {i['detail']} |"
                      for i in self.incidents]
        (self.out / "summary.md").write_text("\n".join(lines) + "\n")
        return s

    def run(self) -> None:
        print(f"Polling {self.url} every {self.period}s -> {self.out}/  (Ctrl-C to stop)", flush=True)
        while not self.stop:
            t = time.time()
            self.poll()
            if self.polls % max(1, int(300 / self.period)) == 0:
                print(f"[{now_iso()}] {self.polls} polls, gateway up {100.0 * self.ok_polls / self.polls:.1f}%, "
                      f"nodes {[(k, v.get('status'), v.get('seq')) for k, v in self.node_last.items()]}", flush=True)
            if self.deadline and time.time() >= self.deadline:
                break
            time.sleep(max(0.0, self.period - (time.time() - t)))
        s = self.summary()
        for f in (self.samples_f, self.inc_f, self.ev_f):
            f.close()
        print((self.out / "summary.md").read_text())
        print(f"Saved {self.out}/ (samples.csv, incidents.csv, events.csv, summary.md/json)")
        _ = s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://192.168.4.1", help="gateway base URL (SoftAP or STA IP)")
    ap.add_argument("--period", type=float, default=5.0, help="seconds between polls (default 5)")
    ap.add_argument("--timeout", type=float, default=3.0, help="HTTP timeout per poll (s)")
    ap.add_argument("--duration", help="stop after e.g. 30m, 8h, 1d (default: until Ctrl-C)")
    ap.add_argument("--label", default="field-test", help="name written in the summary")
    ap.add_argument("--out", help="output folder (default docs/metrics/field_<YYYYmmdd_HHMM>)")
    m = Monitor(ap.parse_args())

    def _stop(*_):
        m.stop = True
    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)
    m.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())

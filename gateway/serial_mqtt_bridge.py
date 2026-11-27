#!/usr/bin/env python3
"""
Auto-reconnecting USB Serial <-> Docker Mosquitto MQTT Bridge for ESP32-S3.

Reads live `SG_JSON:{...}` telemetry frames from the USB-connected ESP32-S3
and publishes them with MQTT QoS 1 to the local Docker Mosquitto broker
(`sg/v1/node/<node_id>/telemetry`), and forwards `sg/v1/node/<node_id>/cmd`
(`flag_up` / `flag_down`) back down USB to the ESP32-S3!
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
import threading
import time

import paho.mqtt.client as mqtt
import serial


def find_port(preferred: str) -> str | None:
    if preferred and glob.glob(preferred):
        return preferred
    candidates = sorted(glob.glob("/dev/cu.usbmodem*") + glob.glob("/dev/cu.usbserial*"))
    return candidates[0] if candidates else None


def main() -> int:
    ap = argparse.ArgumentParser(description="ESP32-S3 USB Serial -> MQTT QoS 1 Bridge")
    ap.add_argument("--port", default="/dev/cu.usbmodem5CBC0627891")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--broker", default="127.0.0.1")
    ap.add_argument("--mqtt-port", type=int, default=1883)
    ap.add_argument("--node-id", default="node-01")
    args = ap.parse_args()

    ser_lock = threading.Lock()
    ser_holder: dict[str, serial.Serial | None] = {"ser": None}

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="sg-usb-bridge")

    def on_connect(c, _u, _f, rc, _p=None):
        if rc == 0:
            c.subscribe(f"sg/v1/node/{args.node_id}/cmd", qos=1)
            print(f"[bridge] Connected to MQTT {args.broker}:{args.mqtt_port}", flush=True)

    def on_message(_c, _u, msg):
        try:
            data = json.loads(msg.payload.decode("utf-8"))
            act = data.get("action", "")
            if act in ("flag_up", "flag_down"):
                with ser_lock:
                    s = ser_holder["ser"]
                    if s and s.is_open:
                        s.write(f"SG_CMD:{act}\n".encode("utf-8"))
                        print(f"[bridge] Forwarded USB cmd: {act}", flush=True)
        except Exception as exc:
            print(f"[bridge] cmd error: {exc}", flush=True)

    client.on_connect = on_connect
    client.on_message = on_message
    client.connect_async(args.broker, args.mqtt_port, keepalive=30)
    client.loop_start()

    try:
        while True:
            port = find_port(args.port)
            if not port:
                time.sleep(1.5)
                continue
            try:
                ser = serial.Serial(port, args.baud, timeout=0.5)
                with ser_lock:
                    ser_holder["ser"] = ser
                print(f"[bridge] Opened {port} @ {args.baud}", flush=True)
                while True:
                    line = ser.readline().decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    if line.startswith("SG_JSON:"):
                        raw = line[len("SG_JSON:"):]
                        try:
                            pkt = json.loads(raw)
                            nid = pkt.get("node_id", args.node_id)
                            client.publish(f"sg/v1/node/{nid}/telemetry", raw, qos=1)
                        except json.JSONDecodeError:
                            pass
                    else:
                        print(f"[esp32] {line}", flush=True)
            except (serial.SerialException, OSError) as exc:
                print(f"[bridge] USB disconnected ({exc}); waiting to reconnect...", flush=True)
                with ser_lock:
                    s = ser_holder["ser"]
                    ser_holder["ser"] = None
                    if s:
                        try:
                            s.close()
                        except Exception:
                            pass
                time.sleep(1.5)
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(main())

# SleepGuardian (CEDT Embedded, Team G31)

Room monitor for dorm students. ESP32-S3 sensor nodes (INMP441 mic, MPU6050 IMU, FreeRTOS, on-device Edge Impulse sound classifier: snore / talking-alarm / ambient) publish over MQTT QoS 1 to a Raspberry Pi 5 gateway (BME280, BH1750, SCD41, Mosquitto, SQLite, PCA9685 + SG90 flag servo), which forwards to ThingSpeak (MQTT TLS) and Telegram and serves a local web dashboard. Raw audio never leaves the node.

## Repository layout

| Path | What it is |
|---|---|
| [`dashboard/`](dashboard/) | Next.js 16 + shadcn/ui + Recharts web dashboard. Data source: `mock` (default), `gateway` (REST from `gateway/`), or `sqlite`. See [`dashboard/README.md`](dashboard/README.md). |
| [`dashboard/screenshots/`](dashboard/screenshots/) | Light and dark screenshots of every dashboard page. |
| [`gateway/`](gateway/) | Python gateway (`gateway.py`): paho-mqtt subscriber, SQLite WAL, app-level ACK, event policy, servo flag, store-and-forward to ThingSpeak/Telegram, REST API on :8000. Sample `/api/state` and `/api/history` responses included. |
| [`3d-model/`](3d-model/) | Interactive 3D model of the hardware and data flow (`sleepguardian-3d.html`, open in a browser) plus preview images. |
| [`docs/checkpoint/`](docs/checkpoint/) | 20 Nov checkpoint video script (Thai), subtitles and thumbnail. The video itself is not stored in Git. |

## Quick start

```bash
# Dashboard (mock data)
cd dashboard && npm install && npm run dev     # http://localhost:3000

# Gateway (simulated sensors/servo, needs an MQTT broker on 127.0.0.1:1883)
pip install paho-mqtt
SIM_GATEWAY_SENSORS=1 SIM_SERVO=1 python gateway/gateway.py
# then run the dashboard with DATA_SOURCE=gateway GATEWAY_URL=http://localhost:8000
```

Secrets (`THINGSPEAK_*`, `TELEGRAM_*`) are read from the environment or a local `.env` and must never be committed.

## Team

Pogus (architecture / integration), Atom (firmware), Ger (dashboard), Fifa (PM / test lead).

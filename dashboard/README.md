# SleepGuardian dashboard (Team G31)

Local web dashboard for the SleepGuardian dorm-room monitor: ESP32-S3 sensor nodes → MQTT (QoS 1) → Raspberry Pi 5 gateway (SQLite) → this dashboard on the LAN. It replaces the Streamlit layout from the implementation guide.

**Stack:** Next.js 16 (App Router, TypeScript) · Tailwind CSS 4 · shadcn/ui (Radix) · Recharts via shadcn charts · SWR polling · Node's built-in `node:sqlite`.

## Run it

```bash
npm install
npm run dev          # http://localhost:3000, uses the mock gateway
```

Production build: `npm run build && npm start`.

## Pages

| Page | What it shows |
|---|---|
| **Overview** `/` | Top strip (nodes online, MQTT, privacy mute, ThingSpeak queue, Telegram, flag servo + Acknowledge), room environment tiles (CO₂, temperature/RH, light, pressure), one card per node (current class, confidence per class, RMS level, last-hour class band, motion, backlog), sound level by node, recent events |
| **Night timeline** `/night` | 22:00 → 08:00 per node: per-minute sound class band with snore/alert markers, sound level, IMU motion, CO₂ and light through the night, event list. Per-night totals. No "sleep score" and no medical interpretation (per the guide) |
| **Environment** `/environment` | 1 h / 6 h / 24 h charts for CO₂ (1000/1500 ppm guides), temperature, humidity, light, pressure, plus a table view |
| **Alerts & events** `/events` | Full event log with filters, open-only switch, acknowledge, CSV export (useful for the test log) |
| **Devices & delivery** `/devices` | Data path status, node registry (fw, model, boot_id, seq, uptime, RSSI, heap, backlog), packets/min, gateway health, and E4 delivery counters (duplicates dropped, retries, ACK latency, store-and-forward replay, seq gaps) |

The bright theme is the default; the sun/moon button switches to dark. Layout follows the shadcn/ui `dashboard-01` block (inset sidebar, section cards with a soft primary gradient, gradient area charts).

## Data sources

The UI only talks to the API routes under `src/app/api/*`, which call a `DataSource` (`src/lib/types.ts`). Two implementations:

### 1. Mock (default) — `DATA_SOURCE=mock`

`src/lib/data/mock.ts` simulates 1 physical node + 2 simulators (the scalability plan), with realistic nights: CO₂ build-up with the door closed, snore episodes, a 06:30 alarm, IMU motion bursts, a daily simulator reboot. Signals are a pure function of time, so history is stable across reloads.

The **Demo** button in the header (mock mode only) lets you rehearse the checkpoint video without hardware:

- **Play talking / alarm sound** → class flips to talking/alarm, alert after 2 windows (~4 s), Telegram "sent", flag raised, then **Acknowledge** lowers it. Press twice within 10 min to show the cooldown.
- **Play snore for 60 s** → snore class + informational marker, no alert.
- **Mute switch on/off** → node shows "Mic off", no inference, alerts suppressed.
- **Drop / restore node Wi-Fi** → node goes stale (6 s) then offline (30 s), backlog fills the 120-record RAM ring, on restore it replays and the history has no gap (gap only if outage > 240 s).
- **Cut / restore Internet** → ThingSpeak queue grows and Telegram messages queue, local dashboard and flag keep working, queue drains after restore.

### 2. Python gateway REST API — `DATA_SOURCE=gateway`

`src/lib/data/gateway.ts` reads the checkpoint gateway (`gateway.py`) at `GATEWAY_URL` (default `http://127.0.0.1:8000`): `/api/state` for the live view (polled every second by the UI) and `/api/history?minutes=N` for charts.

```bash
# terminal 1: broker + gateway + simulated nodes (from the checkpoint source)
node broker/broker.js & python3 gateway/gateway.py & python3 simulator/sim_nodes.py
# terminal 2: this dashboard
npm run build && DATA_SOURCE=gateway npm start       # http://localhost:3000
```

Overview elements carry stable ids for video highlights: `#pipeline #stage-nodes #stage-gw #stage-cloud #stage-dash #room #flag #node-01 #node-02 #node-03 #charts #events #packets`.

### 3. Gateway SQLite file — `DATA_SOURCE=sqlite`

`src/lib/data/sqlite.ts` reads the Pi's SQLite database. Schema: [`db/schema.sql`](db/schema.sql). The Pi MQTT receiver (Python or Node) should:

1. Validate the packet, then `INSERT OR IGNORE INTO node_telemetry` (primary key `(node_id, boot_id, seq)` makes duplicates harmless) and update `nodes.last_seen/last_seq/muted/backlog`.
2. Commit, **then** publish the application ACK.
3. Write gateway sensor readings to `gateway_env`, policy decisions to `events`, counters to `delivery_counters`, uplink jobs to `uplink_queue`, and health keys to `gateway_state` (`broker_connected`, `broker_clients`, `cloud_connected`, `telegram_reachable`, `flag_state`, `flag_since`, `flag_event_id`).
4. Watch `events.acked_at`: when the dashboard acknowledges the open alert, lower the flag servo and set `flag_state=down`.

Try it without the Pi:

```bash
npm run seed -- --follow            # builds ./data/gateway.db from the simulation and keeps inserting packets every 2 s
npm run build && npm run start:sqlite   # in another terminal; SQLITE_PATH overrides the db path
```

On the Pi: Node ≥ 22.13, `SQLITE_PATH=/var/lib/sleepguardian/gateway.db DATA_SOURCE=sqlite npm start`. Keep it on the LAN only; don't expose it to the Internet.

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `DATA_SOURCE` | `mock` | `mock`, `gateway` or `sqlite` |
| `GATEWAY_URL` | `http://127.0.0.1:8000` | Python gateway REST API (gateway mode) |
| `SQLITE_PATH` | `./data/gateway.db` | gateway database path |
| `SG_TZ_OFFSET_MIN` | `420` | local time offset for night windows (Thailand, UTC+7) |

No secrets live in this app. ThingSpeak and Telegram keys stay on the gateway service.

## Project layout

```
src/app/            pages + API routes
src/components/     app shell, charts (Sparkline, ClassBand, TimeSeries), node card, events
src/components/ui/  shadcn/ui components
src/lib/types.ts    data contract shared by UI and data sources
src/lib/data/       mock.ts, gateway.ts, sqlite.ts, index.ts (picks one from DATA_SOURCE)
db/schema.sql       gateway SQLite schema
scripts/            seed-sqlite.mts
```

## Colour and accessibility notes

Node colours (blue / orange / aqua) and class colours (snore = violet, talking/alarm = pink, ambient = neutral) were checked for colour-blind separation in light and dark modes. Status always pairs an icon with a label. Muted or missing data uses a hatched texture, not a colour.

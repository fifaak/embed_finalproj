# SleepGuardian G31 — Live Quantitative Evaluation Results

- **Captured:** `2026-12-06T19:34:40.735764+07:00`
- **Gateway Firmware:** `3.0.0-esp32-gateway` (`AP 192.168.4.1`, `STA 172.20.10.3`)
- **Gateway Memory Headroom:** `8196 KB` free heap / `8189 KB` PSRAM

## 1. Live Hardware & Cloud Verification

| Subsystem | Status | Live Measured Reading |
| :--- | :--- | :--- |
| AHT21 (I²C `0x38`, SDA=8 SCL=9) | `ok` | Temp `25.75 °C`, RH `68.6 %` |
| ENS160 (I²C `0x53`, SDA=8 SCL=9) | `ok` | eCO₂ `517 ppm`, TVOC `81 ppb`, AQI `2` |
| SG90 Alert Flag (M2, `GPIO 2` PWM) | `ok` | State `down` (`0°`) |
| ThingSpeak MQTT TLS (`:8883`, M5/E5) | `connected=True` | `2` CA-verified TLS snapshots delivered |
| Discord Bot HTTPS (`:443`, M6) | `discord` | `0` CA-verified HTTPS alerts delivered |

## 2. Multi-Node Scalability & End-to-End MQTT QoS 1 Latency

| Metric | Value |
| :--- | :--- |
| Active Concurrent Nodes (`node-01` physical + 2 simulated) | **3 nodes** |
| Stress Ingestion Delivery (20 Hz/node × 2 sim nodes) | **60 / 60** (`0.0%` loss) |
| Client-to-Gateway Commit-before-ACK RTT (mean ± std; min/p50/p95/max) | **112.69 ± 114.31 ms** (`20.35 / 68.23 / 268.52 / 580.52 ms`) |
| HTTP `/api/dashboard` (13017 B, n=10) | **430.43 ± 285.93 ms** (min `189.91`, p50 `332.5`, p95 `1217.09`, max `1217.09 ms`) |
| SG90 Actuator (`GPIO 2`, n=4 cycles, incl. 600 ms PWM release) | **958.13 ± 269.1 ms** (min `684.91`, max `1234.15 ms`) |

## 3. E4 Fault Tolerance (Dedup, Out-of-Order, Backlog Replay)

| Test Case | Result |
| :--- | :--- |
| Duplicate `(boot_id, seq)` Injection (10 packets) | **10 / 10** flagged `dup=true` & dropped cleanly |
| Out-of-Order Recovery (`seq=32` → `seq=31` via 64-bit bitmap) | **PASS** |
| Store-and-Forward Backlog Burst Replay (20 packets) | **20 / 20** committed in **1979.66 ms** (p50 `37.99 ms`) |

## 4. Per-Node Gateway Counters (Post-Benchmark)

| Node ID | Firmware | Packets RX | Duplicates Dropped | Seq Gaps | Gateway Commit-to-ACK p50 / p95 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `node-01` | `3.0.1-esp32-node` | 71 | 3 | 1 | `3.45 ms` / `3.72 ms` |
| `node-sim-01` | `3.0.1-sim` | 30 | 0 | 0 | `3.45 ms` / `3.73 ms` |
| `node-sim-02` | `3.0.1-sim` | 52 | 10 | 1 | `3.44 ms` / `3.56 ms` |

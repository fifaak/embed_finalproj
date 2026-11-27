# SleepGuardian Implementation Guide (G31)

> Exported 27 Nov 2026 from the live doc: https://claude.ai/artifact/FdQ7S9CA9fePJPxBgdmMxQ. Diagrams appear there as interactive content and show here as placeholders.

Nov 27, 2026 · @Pattaradanai Akkharat

## 1. Overview

We build one sensor node beside the bed and one gateway on the desk, then connect them to ThingSpeak, Telegram and our dashboard, ready for the live demo on 8 Dec 2026. The node listens and classifies sound on the ESP32-S3 itself; only labels and numbers leave the board. The gateway stores everything in SQLite first, so the flag and the dashboard keep working when the Internet is down.

&#91;embedded content: system architecture · node, gateway, cloud\]

The node sends labels over MQTT and waits for an ACK; the Pi is the only device that talks to the Internet.

How to use this guide: work through Steps 0 to 7 in order. Each step ends with a **Done when** check. Do not start the next step until that check passes, because later bugs are much harder to trace across node, gateway and cloud at once.

| Rubric item | What proves it in our build | Where in this guide |
| --- | --- | --- |
| E1 RTOS | 5 FreeRTOS tasks on the node with queues and priorities | Step 2 |
| E2 Interrupt | IMU INT on GPIO4 and the mute key on GPIO10 wake tasks from an ISR | Step 2 |
| E4 Reliable comms | seq + boot\_id, dedup on the Pi, ACK only after SQLite commit, store-and-forward on node and Pi | Steps 2, 3, 7 |
| E5 Security | MQTT username/password + ACL, TLS 8883 to ThingSpeak, secrets in .env, no raw audio leaves the node | Steps 3, 4 |
| E7 On-device AI | Edge Impulse 3-class model running on the ESP32-S3 | Step 2 |

The interactive 3D model of the finished build is here: [SleepGuardian 3D](https://claude.ai/artifact/BgJFEnz5VQYx73E5DJRJMs).

## 2. Bill of materials

This is the final list agreed on 22 Nov 2026; it replaces the SCD41 and BME280 in the proposal with one ENS160+AHT21 module.

| Unit | Part | Job in the system | Bus / pins | Power |
| --- | --- | --- | --- | --- |
| Node | ESP32-S3 DevKitC-1 N16R8 | FreeRTOS, AI model, MQTT client | — | USB-C 5 V |
| Node | INMP441 | I2S microphone for the sound classifier | I2S | 3V3 |
| Node | 3-axis IMU (MPU6050 as backup) | Bump / tamper / bed motion, INT for E2 | I2C 0x69 + INT | 3V3 |
| Node | mmWave 24 GHz presence sensor | Someone in the bed or room | UART + OUT pin | 5 V or 3V3, check the module |
| Node | DS3231 RTC + CR2032 | Timestamps that survive Wi‑Fi loss and reboot | I2C 0x68 | 3V3 |
| Node | KY-004 key | Mute the microphone | GPIO + interrupt | 3V3 |
| Node | KY-016 RGB LED | Status colour | 3 × PWM | 3V3 |
| Node | USB phone charger + USB-C cable | Node power | — | 5 V ≥ 1 A |
| Gateway | Raspberry Pi 5 8 GB + Active Cooler | Broker, receiver, SQLite, dashboard, cloud | — | 27 W USB-C |
| Gateway | ENS160 + AHT21 | eCO2, TVOC, temperature, humidity | I2C 0x53 + 0x38 | 3V3 |
| Gateway | BH1750 | Light level in lux | I2C 0x23 | 3V3 |
| Gateway | PCA9685 | 50 Hz PWM for the servo | I2C 0x40 | logic 3V3, V+ 5 V |
| Gateway | SG90 + flag | Physical alert flag, 0° rest, 70° alert | PCA9685 ch 0 | 5 V from MP1584EN |
| Gateway | MP1584EN buck | 9–12 V down to 5 V for the servo only | — | in 12 V |
| Gateway | 12 V DC adapter + barrel jack | Servo supply | — | 12 V 1–2 A |
| Both | Enclosures, M2.5/M3 standoffs, Dupont wires, heat-shrink | Mounting and wiring | — | — |

Two parts are still open: the exact model of the new IMU, and the mmWave module (LD2410-type boards need 5 V on VCC). Atom should confirm both before Step 1.

## 3. Wiring the sensor node

The mic and the I2S pins follow the Implementation Guide; the new parts take free pins that avoid the ESP32-S3 strapping pins (0, 3, 45, 46), the USB pins (19, 20) and the octal PSRAM pins (35–37) used by the N16R8.

&#91;embedded content: sensor node wiring · 6 modules\]

The IMU and DS3231 share one I2C bus on GPIO8/9, so the IMU must move to 0x69.

| ESP32-S3 pin | Goes to | Notes |
| --- | --- | --- |
| 3V3 | INMP441 VDD, IMU VCC, DS3231 VCC, KY-004 +, KY-016 common (if common anode) | One 3V3 rail, short wires |
| 5V | mmWave VCC (only if the module needs 5 V) | Its TX is 3.3 V logic, safe for the ESP32 |
| GND | Every module GND, INMP441 L/R | L/R to GND = left channel |
| GPIO5 | INMP441 SCK (BCLK) | I2S bit clock |
| GPIO6 | INMP441 WS (LRCLK) | I2S word select |
| GPIO7 | INMP441 SD | I2S data in |
| GPIO8 | I2C SDA: IMU + DS3231 | 4.7 kΩ pull-ups are on most breakout boards; do not add more |
| GPIO9 | I2C SCL: IMU + DS3231 | 100 kHz first, 400 kHz once stable |
| GPIO4 | IMU INT | Input, rising edge; E2 evidence |
| GPIO17 | mmWave RX (ESP TX) | UART1 |
| GPIO18 | mmWave TX (ESP RX) | UART1, 256000 baud on LD2410-type |
| GPIO15 | mmWave OUT | High = presence |
| GPIO10 | KY-004 S | Input pull-up, falling edge interrupt, 50 ms debounce |
| GPIO11 / 12 / 13 | KY-016 R / G / B | LEDC PWM, 5 kHz |

**I2C address clash.** The MPU6050 defaults to 0x68, the same as the DS3231. Tie the MPU6050 AD0 pin to 3V3 so it moves to 0x69. Check the new IMU's address the same way before wiring it.

**Done when** an I2C scan on GPIO8/9 prints exactly 0x68 and 0x69 (plus 0x57 for the DS3231 board's EEPROM, which is normal).

## 4. Wiring the gateway

The gateway has two separate power paths that share only ground: the Pi runs from its 27 W supply, and the servo runs from the 12 V adapter through the MP1584EN. Never power the SG90 from a Pi pin.

&#91;embedded content: gateway power and I2C · 2 supplies\]

The dashed line is the only link between the two power paths.

| Pi 5 header pin | Signal | Goes to |
| --- | --- | --- |
| Pin 1 | 3V3 | ENS160+AHT21 VIN, BH1750 VCC, PCA9685 VCC (logic only) |
| Pin 3 | GPIO2 SDA | SDA of all three I2C boards |
| Pin 5 | GPIO3 SCL | SCL of all three I2C boards |
| Pin 6 | GND | All board GNDs + MP1584EN OUT− (common ground) |

| From | To | Notes |
| --- | --- | --- |
| 12 V adapter | Barrel jack → MP1584EN IN+ / IN− | Add a 1 A fuse or polyfuse on IN+ if you have one |
| MP1584EN OUT+ | PCA9685 V+ terminal | Set OUT to 5.0–5.2 V with the trim pot **before** connecting |
| MP1584EN OUT− | PCA9685 GND terminal + Pi GND | Shared ground so the PWM signal has a reference |
| PCA9685 channel 0 | SG90 (brown GND, red V+, orange signal) | Add a 470–1000 µF capacitor across V+ and GND near the servo |
| BH1750 ADDR | GND | Fixes the address at 0x23 |

Place the ENS160+AHT21 against the side vent, away from the Pi cooler outlet; otherwise temperature reads 3–5 °C high.

**Done when** `i2cdetect -y 1` shows 0x23, 0x38, 0x40, 0x53 (0x70 is the PCA9685 all-call address and is normal) and a multimeter shows 5.0–5.2 V on PCA9685 V+ with the servo unplugged.

## Step 0. Set up the repo, tools and the Pi

One team Git repo holds all code; the rubric (M8) checks every member's commits, and none exists yet.

1. Create the GitHub repo `sleepguardian-g31` and add all four members. Use this layout:

```
firmware/        ESP-IDF or PlatformIO project for the node
gateway/         Python receiver, sensors, servo, uplink (systemd units)
dashboard/       Next.js app (copy of project-files/dashboard)
ml/              Edge Impulse export, dataset notes, confusion matrix
docs/            wiring photos, test sheets, CSV logs
.env.example     names of every secret, no values
```

2. Node toolchain: PlatformIO with the `espressif32` platform, board `esp32-s3-devkitc-1`, Arduino framework on top of ESP-IDF (FreeRTOS is built in). Set `board_build.arduino.memory_type = qio_opi` so the 8 MB PSRAM works.
3. Flash Raspberry Pi OS Lite 64-bit (Bookworm) with Raspberry Pi Imager. Preset the hostname `sg-gateway`, SSH key login and the dorm Wi‑Fi.
4. On the Pi run:

```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y mosquitto mosquitto-clients i2c-tools python3-venv sqlite3 git
sudo raspi-config nonint do_i2c 0
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs
```

5. Freeze the MQTT contract below in `docs/contract.md`. Firmware and gateway code must match it exactly.

| Topic | Direction | QoS | Payload (JSON) |
| --- | --- | --- | --- |
| `sg/v1/node/<id>/telemetry` | node → Pi | 1 | node\_id, boot\_id, seq, ts, muted, label, p\_snore, p\_talking\_alarm, p\_ambient, rms\_dbfs, presence, motion\_count, motion\_rms\_g, replayed |
| `sg/v1/node/<id>/ack` | Pi → node | 1 | boot\_id, seq (highest committed) |
| `sg/v1/node/<id>/status` | node → Pi | 1, retained | online / offline (LWT), muted, rssi, fw\_version, backlog |

**Done when** every member can push to the repo, the node project builds an empty sketch, and `mosquitto_sub -t '#' -v` runs on the Pi.

## Step 1. Bench-test every part on its own

Wire one part at a time on a breadboard and keep a small test sketch or script per part in `firmware/bench/` and `gateway/bench/`. A part that fails here will look like a firmware bug later.

| Part | Test | Pass when | Owner |
| --- | --- | --- | --- |
| INMP441 | Read I2S at 16 kHz, 32-bit, print RMS dBFS once a second | Quiet room about −60 to −50 dBFS, clap rises above −20 dBFS | Atom |
| IMU | Read accel; toggle INT on motion threshold, count ISR hits | Flat board reads about 1 g on Z; a tap increments the ISR counter | Atom |
| mmWave | Read UART frames and the OUT pin | OUT goes high within 2 s of sitting on the bed, low after leaving | Atom |
| DS3231 | Set time from NTP once, power-cycle without Wi‑Fi | Time still correct to ±2 s after the reboot | Atom |
| KY-004 | Interrupt + debounce, print press count | One press = one count, 20 presses in a row | Atom |
| KY-016 | Cycle red, green, blue, amber | Each colour clearly distinct | Atom |
| ENS160+AHT21 | Python read every 5 s | eCO2 400–1000 ppm after 3 min warm-up; rises when you breathe on it | Pogus |
| BH1750 | Python read every 2 s | Lights on > 50 lx, covered < 5 lx | Pogus |
| PCA9685 + SG90 | Sweep 0° → 70° → 0° ten times | Smooth, no Pi reboot, no buzzing at rest | Pogus |

Use `adafruit-circuitpython-pca9685`, `adafruit-circuitpython-servokit`, `smbus2` and the `ens160` / `ahtx0` CircuitPython drivers on the Pi.

**Done when** every row passes and its photo + serial log is in `docs/bench/`.

## Step 2. Node firmware

The node runs five FreeRTOS tasks pinned to two cores; ISRs only notify tasks, they never touch I2C or the network.

| Task | Core | Priority | Period / trigger | Does |
| --- | --- | --- | --- | --- |
| `audio_task` | 1 | 5 | 1 s windows, continuous | I2S read → RMS dBFS → Edge Impulse classify → push result to `q_results` |
| `motion_task` | 0 | 4 | IMU INT notification + 1 s tick | Read IMU, count motion, read mmWave OUT/UART |
| `control_task` | 0 | 6 | Mute key notification | Toggle mute, stop/start I2S, set LED, publish status |
| `packer_task` | 0 | 3 | 1 s | Merge audio + motion into one packet, stamp DS3231 time + seq, append to the ring buffer |
| `net_task` | 0 | 2 | Event-driven | Wi‑Fi + MQTT, send oldest un-ACKed packets, drop them on ACK |

### 2.1 Interrupts (E2)

```cpp
static TaskHandle_t hMotion, hControl;
void IRAM_ATTR imu_isr() {
  BaseType_t woke = pdFALSE;
  vTaskNotifyGiveFromISR(hMotion, &woke);
  portYIELD_FROM_ISR(woke);
}
void IRAM_ATTR mute_isr() {
  static uint32_t last = 0; uint32_t now = xTaskGetTickCountFromISR();
  if (now - last < pdMS_TO_TICKS(50)) return;   // debounce
  last = now; BaseType_t woke = pdFALSE;
  vTaskNotifyGiveFromISR(hControl, &woke);
  portYIELD_FROM_ISR(woke);
}
// setup(): attachInterrupt(4, imu_isr, RISING); attachInterrupt(10, mute_isr, FALLING);
```

Log the ISR timestamp and the task wake timestamp with `esp_timer_get_time()`; the difference is your E2 latency evidence.

### 2.2 On-device AI (E7)

1. In Edge Impulse create the project with 3 classes: `snore`, `talking_alarm`, `ambient`. Collect at 16 kHz with the INMP441 itself (the Edge Impulse data forwarder), at least 10 minutes per class, using recordings everyone consented to.
2. Impulse: 1 s window, 500 ms stride, MFE block, small 1D CNN. Target ≥ 85 % on the test set; save the confusion matrix to `ml/`.
3. Deploy as an **Arduino library** with the EON compiler, add the zip to `firmware/lib/`, and call `run_classifier()` from `audio_task`. Keep the audio buffer in PSRAM.
4. Only send the label, three probabilities and RMS dBFS. Raw audio is never stored or sent.

### 2.3 Reliable delivery (E4)

1. On boot, generate `boot_id` (8 random hex chars) and start `seq` at 1.
2. `packer_task` writes every packet into a ring buffer of 600 slots in PSRAM (10 minutes at 1 packet/s).
3. `net_task` publishes from the oldest un-ACKed slot with QoS 1, at most 20 packets in flight. Packets sent from the backlog carry `replayed: 1`.
4. When `sg/v1/node/<id>/ack` arrives with seq N, free every slot ≤ N for that boot\_id.
5. MQTT LWT on `status` = `offline`; on connect publish `online` retained.
6. LED: green = ok, blue blink = sending, amber = sound event, yellow blink = Wi‑Fi down, red = muted.

&#91;embedded content: delivery sequence · normal send, then a Wi‑Fi drop\]

Because the ACK comes only after the commit, a crash at any point loses nothing: the node simply resends.

**Done when** the node runs 1 hour on the bench with `mosquitto_sub` showing seq without gaps, and turning the Wi‑Fi hotspot off for 2 minutes then on again delivers the backlog with `replayed: 1`.

## Step 3. Gateway software

The gateway reuses the checkpoint receiver (`sleepguardian-checkpoint/api/gateway.py`) and the dashboard's `db/schema.sql`, with the sensor code swapped for the final parts.

### 3.1 Secure the broker (E5)

```bash
sudo mosquitto_passwd -c /etc/mosquitto/passwd node-01
sudo mosquitto_passwd /etc/mosquitto/passwd gateway
sudo tee /etc/mosquitto/conf.d/sg.conf >/dev/null <<'EOF'
listener 1883 0.0.0.0
allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl
EOF
sudo tee /etc/mosquitto/acl >/dev/null <<'EOF'
user node-01
topic write sg/v1/node/node-01/telemetry
topic write sg/v1/node/node-01/status
topic read  sg/v1/node/node-01/ack
user gateway
topic readwrite sg/v1/#
EOF
sudo systemctl restart mosquitto
```

### 3.2 Update the database schema

1. In `gateway_env`, replace `pressure_hpa` and `co2_ppm` with `eco2_ppm INTEGER`, `tvoc_ppb INTEGER`, `aqi INTEGER`.
2. In `node_telemetry`, add `presence INTEGER`.
3. Update `src/lib/data/sqlite.ts` in the dashboard to read the new columns (Ger).

### 3.3 Receiver rules

1. Validate each packet: topic node\_id = payload node\_id, node is in the allow-list, all fields present and in range. Reject and count malformed packets.
2. `INSERT OR IGNORE` on primary key (node\_id, boot\_id, seq); a duplicate increments `duplicates_dropped` but is still ACKed.
3. Commit, **then** publish the ACK with the highest committed seq. Record the ACK latency for p50/p95.
4. Event policy: `talking_alarm` with p ≥ 0.80 for ≥ 20 of the last 30 s while presence = 1 → create an event, raise the flag, queue Telegram. Cooldown 10 minutes per node.
5. `snore` only creates a `snore_marker` for the night timeline; it never raises the flag.

### 3.4 Sensors and the flag

1. `env_loop` reads AHT21 every 5 s, passes temperature and humidity to the ENS160 for compensation, reads eCO2/TVOC/AQI and BH1750 lux, writes `gateway_env`.
2. `ServoFlag` uses ServoKit channel 0: 0° rest, 70° alert. It sets `flag_state` in `gateway_state` and lowers only when the dashboard writes `events.acked_at`.
3. Run each loop as a `systemd` service (`sg-receiver`, `sg-env`, `sg-uplink`) with `Restart=always`.

**Done when** the bench node's packets appear in SQLite, a replayed packet is counted as a duplicate, and playing an alarm clip at the node raises the flag within 3 s of the threshold being met.

## Step 4. Cloud and alerts

The Pi is the only device that talks to the Internet, and every upload goes through `uplink_queue` so nothing is lost while it is offline.

### 4.1 ThingSpeak over MQTT TLS

1. Create one channel with 8 fields: eCO2, TVOC, temperature, humidity, lux, presence, sound events (last 15 min), node online.
2. Create an MQTT device in ThingSpeak, allow it to publish to that channel, and copy its client ID, username and password into `/home/pi/sleepguardian/.env`.
3. Connect to `mqtt3.thingspeak.com:8883` with TLS (system CA bundle) and publish `field1=…&field2=…` to `channels/<CHANNEL_ID>/publish` every 20 s (the free tier allows one update per 15 s).
4. Rows stay in `uplink_queue` until the publish is confirmed; retry with backoff 1, 2, 4 … 60 s.

### 4.2 Telegram bot

1. Create a bot with @BotFather, put `BOT_TOKEN` and the team chat's `CHAT_ID` in `.env`. Never commit `.env`; commit `.env.example` only.
2. On an event, POST to `https://api.telegram.org/bot<TOKEN>/sendMessage` with text such as “Alarm or loud talking for 45 s. Flag raised. Open the dashboard to acknowledge.” No names or room numbers.
3. Respect the 10-minute cooldown from Step 3 so one long alarm sends one message.

**Done when** the ThingSpeak chart updates every 20 s, an event reaches the phone in under 10 s, and pulling the Pi's Internet for 5 minutes then restoring it fills the gap in ThingSpeak.

## Step 5. Dashboard on the Pi

The Next.js dashboard already exists in `project-files/dashboard/sleepguardian-dashboard`; this step points it at the real SQLite file and runs it on the Pi.

1. Copy the app into `dashboard/` in the repo.
2. On the Pi: `npm ci && npm run build`.
3. Create `dashboard/.env.local` with `DATA_SOURCE=sqlite` and `SQLITE_PATH=/home/pi/sleepguardian/sg.db`.
4. Add a `sg-dashboard` systemd service running `npm start -- -p 3000`.
5. Rename the environment cards from CO2 to eCO2 and add TVOC; remove pressure (Ger).
6. Protect it: either keep it on the dorm LAN only, or add HTTP basic auth in Next.js middleware with a password from `.env.local`.
7. Check the acknowledge button: it sets `events.acked_at`, and `sg-receiver` lowers the flag within 2 s.

**Done when** a phone on the same Wi‑Fi opens `http://sg-gateway.local:3000`, sees live values change every 5 s, and acknowledging an event lowers the flag.

## Step 6. Enclosures and installation

The rubric's top score needs neat wiring in a good-looking enclosure that can be moved easily; these sizes match the 3D model and are a starting point, not measured parts.

|  | Sensor node | Gateway |
| --- | --- | --- |
| Outer size | about 12.6 × 8.6 × 6.7 cm | about 22.6 × 15.8 × 9.3 cm |
| Material | White ABS project box or 3D-printed PLA | Grey ABS box with clear 3 mm acrylic lid |
| Front face | 2 mm mic hole facing the bed; thin (≤ 2 mm) plastic window over the mmWave | Label strip, power LED |
| Top | KY-004 key and KY-016 LED through the lid | BH1750 under the clear lid; SG90 screwed on the lid, flag arm 12 cm |
| Sides / back | USB-C cable exit | Vent slots by the ENS160, barrel jack + USB-C on the back |
| Mounting | Mic and mmWave boards hot-glued or screwed to the front wall; ESP32 on standoffs | Pi on M2.5 standoffs; ENS160 on the side wall by the vents |

Installation in the room:

1. Get written consent from the room owner and roommates before installing, as the Implementation Guide requires.
2. Put the node on the bedside table, front facing the bed, about 70 cm from the pillow, fixed so it cannot be knocked off.
3. Put the gateway on the desk, flag visible from the bed, at least 1 m from the window so the BH1750 reads room light, not direct sun.
4. Label every cable at both ends and photograph the inside of both boxes for the report.

**Done when** both boxes close with no loose wires, the node survives a 30 cm drop onto the bed, and a teammate who did not build it can set it up from the photos in 10 minutes.

## Step 7. Test plan and rubric evidence

Each test is run at least 3 times and saved as a CSV in `docs/tests/`, because the report needs repeated measurements, not one screenshot.

| ID | Test | How | Pass when | Evidence |
| --- | --- | --- | --- | --- |
| T1 | 24-hour soak | Node + gateway run untouched for 24 h | No reboot; seq gaps = 0 after replay | `delivery_counters` CSV, uptime log |
| T2 | Wi‑Fi drop (E4) | Turn the hotspot off 2 min and 10 min | All packets arrive, `replayed` = 1, no duplicates in SQLite | counters before/after |
| T3 | Duplicate injection (E4) | Re-publish 50 old packets with `mosquitto_pub` | `duplicates_dropped` += 50, row count unchanged | SQL query output |
| T4 | ACK latency (E4) | Log p50/p95 over 1 h | p95 < 500 ms on the dorm Wi‑Fi | counters CSV |
| T5 | ISR latency (E2) | 100 taps on the IMU, 100 mute presses | Task wakes < 1 ms after ISR; mute always toggles once | serial log CSV |
| T6 | Classifier accuracy (E7) | 30 clips per class played from a speaker at 1 m | ≥ 80 % per class on the device | confusion matrix |
| T7 | End-to-end alert | Play 45 s alarm clip | Flag up ≤ 3 s after threshold, Telegram ≤ 10 s | screen recording with clock |
| T8 | Internet loss on the Pi | Unplug WAN 5 min during an event | Flag still rises; Telegram + ThingSpeak catch up after | ThingSpeak chart, Telegram time |
| T9 | Security (E5) | Connect to the broker with no password and with node-01 creds to a wrong topic | Both refused | mosquitto log |
| T10 | Sensor sanity | Compare ENS160/AHT21/BH1750 with a reference meter or phone app | Temp ±1.5 °C, RH ±5 %, lux trend matches | side-by-side table |

Fifa owns this sheet and signs off each row; the owner of the part runs the test.

## Schedule and owners

The final demo and report are due 8 Dec 2026 (submit by 23:59); this plan is my proposal and the team should adjust the dates on Monday.

&#91;embedded content: build schedule · 27 Nov to 8 Dec 2026\]

The original guide planned a 24-hour run from 21 Nov; with hardware starting now, T1 runs over the night of 4–5 Dec, once the boxes are closed.

## Troubleshooting and risks

| Symptom or risk | Likely cause | Fix |
| --- | --- | --- |
| I2C scan shows nothing on the node | SDA/SCL swapped, or no pull-ups | Swap GPIO8/9 wires; confirm the breakout has 4.7 kΩ pull-ups |
| Only one of IMU / DS3231 appears | Both at 0x68 | MPU6050 AD0 to 3V3 → 0x69 |
| INMP441 reads all zeros or all −1 | L/R floating, wrong bit depth | L/R to GND, read 32-bit, use the top 24 bits |
| Board resets when Wi‑Fi starts | Weak USB charger or long cable | Use a ≥ 1 A charger and a short cable; add 470 µF on 5 V |
| PSRAM not found | Wrong memory type in PlatformIO | `board_build.arduino.memory_type = qio_opi` |
| Pi reboots when the flag moves | Servo powered from the Pi | Servo only on MP1584EN 5 V; common ground only |
| Servo jitters at rest | Noise on V+ | 470–1000 µF at the servo; detach PWM after the move |
| ENS160 eCO2 stuck at 400 | Still in warm-up, or no compensation | Wait 3 min after power-on; feed AHT21 values every read |
| Temperature 3–5 °C too high | Sensor sees Pi heat | Move to the side vent, away from the cooler exhaust |
| ThingSpeak refuses updates | Faster than 15 s, or wrong MQTT device credentials | Publish every 20 s; recreate the MQTT device |
| Live demo Wi‑Fi fails | Venue network | Bring a phone hotspot preset on both devices, plus the recorded backup clip |
| Model confuses talking and TV | Training data too narrow | Add TV/music clips to `ambient`; raise threshold to 0.85 |

# SleepGuardian · Business-logic sequence (Mermaid)

Rendered version: `business_logic_sequence.png` / `.pdf` (built by `build_sequence_diagram.py`). Values from `firmware/src/main.cpp`, `gateway_main.cpp`, `include/gateway_config.h`.

```mermaid
sequenceDiagram
    autonumber
    participant R as Room / Student
    participant N as Sensor Node (ESP32-S3 #1)
    participant G as Gateway (ESP32-S3 #2)
    participant A as SG90 + Buzzer
    participant W as Web Dashboard
    participant D as Discord (Bot API)
    participant T as ThingSpeak

    loop every 1 s (E1, E7)
        R->>N: sound (INMP441, I2S 16 kHz)
        N->>N: 20 features -> MLP (579 params) -> snore / talking_alarm / ambient
        N->>N: memset(0) PCM buffer (raw audio never leaves)
        N->>G: MQTT QoS1 sg/v1/node/<id>/telemetry {boot_id, seq, label, p_*}
        G->>G: allow-list -> dedup (node, boot_id, seq) -> commit PSRAM + LittleFS
        G-->>N: ACK status=committed (p50 3.45 ms)
    end

    alt talking_alarm >= 0.80 for >= 20 of 30 s (cooldown 600 s)
        G->>G: create sound_alert event
        G->>A: flag 70 deg + buzzer
        G->>D: "Sound Alert @ node-01" (HTTPS, CA-verified)
        D-->>R: phone notification
    else snore >= threshold (cooldown 300 s)
        G->>G: snore_marker on the timeline only (no flag)
    end

    opt eCO2 >= 1,200 ppm for 30 s (PR #1, not merged yet)
        G->>D: Air Quality Alert (30 min cooldown, no flag)
    end

    W->>G: GET /api/dashboard (polling)
    R->>W: press ACK
    W->>G: POST /api/events/{id}/ack
    G->>A: flag 0 deg (no open sound_alert left)

    loop every 20 s (M5)
        G->>T: MQTT/TLS :8883, 8 fields
    end

    opt Mute (E2)
        R->>N: press KY-004 (ISR GPIO 15, < 1 ms)
        N->>N: uninstall I2S driver, LED red
        N->>G: status muted=1 (retained)
    end

    opt Wi-Fi drop (E4)
        N->>N: buffer in 600-slot PSRAM ring (~10 min)
        N->>G: resend backlog, replayed=true (20/20 in 1.98 s)
        G-->>N: cumulative ACK (dedup 10/10)
    end
```

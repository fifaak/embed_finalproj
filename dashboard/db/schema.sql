-- SleepGuardian gateway database (Docker / Raspberry Pi gateway).
-- The MQTT receiver writes these tables; the Next.js dashboard reads them
-- (and updates events.acked_at on Acknowledge, which triggers flag_down on ESP32-S3).
-- Timestamps are epoch milliseconds (UTC).
PRAGMA journal_mode = WAL;

-- Node registry / allow-list
CREATE TABLE IF NOT EXISTS nodes (
  node_id        TEXT PRIMARY KEY,
  label          TEXT NOT NULL,
  kind           TEXT NOT NULL CHECK (kind IN ('physical','simulator')),
  fw_version     TEXT,
  model_version  TEXT,
  boot_id        TEXT,
  boot_ts        INTEGER,
  last_seen      INTEGER,
  last_seq       INTEGER,
  muted          INTEGER NOT NULL DEFAULT 0,
  rssi_dbm       INTEGER,
  free_heap_kb   INTEGER,
  backlog        INTEGER NOT NULL DEFAULT 0
);

-- One row per node packet (1 s audio window summary + IMU + mmWave presence).
-- Primary key (node_id, boot_id, seq) makes ingest strictly duplicate-safe (E4).
CREATE TABLE IF NOT EXISTS node_telemetry (
  node_id         TEXT NOT NULL,
  boot_id         TEXT NOT NULL,
  seq             INTEGER NOT NULL,
  ts              INTEGER NOT NULL,
  received_ts     INTEGER NOT NULL,
  muted           INTEGER NOT NULL DEFAULT 0,
  label           TEXT CHECK (label IN ('snore','talking_alarm','ambient')),
  p_snore         REAL,
  p_talking_alarm REAL,
  p_ambient       REAL,
  rms_dbfs        REAL,
  presence        INTEGER NOT NULL DEFAULT 0,
  ax REAL, ay REAL, az REAL,
  motion_count    INTEGER,
  motion_rms_g    REAL,
  replayed        INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (node_id, boot_id, seq)
);
CREATE INDEX IF NOT EXISTS idx_tel_node_ts ON node_telemetry (node_id, ts);

-- Room environmental sensors (ENS160 + AHT21 + BH1750, sent from ESP32-S3 or Pi)
-- Keeps co2_ppm / pressure_hpa nullable for backward compatibility with older datasets.
CREATE TABLE IF NOT EXISTS gateway_env (
  ts           INTEGER PRIMARY KEY,
  temp_c       REAL,
  rh_pct       REAL,
  pressure_hpa REAL,
  lux          REAL,
  co2_ppm      INTEGER,
  eco2_ppm     INTEGER,
  tvoc_ppb     INTEGER,
  aqi          INTEGER
);

CREATE TABLE IF NOT EXISTS events (
  id          TEXT PRIMARY KEY,
  ts          INTEGER NOT NULL,
  node_id     TEXT,
  type        TEXT NOT NULL CHECK (type IN ('sound_alert','snore_marker','motion','system')),
  label       TEXT NOT NULL,
  confidence  REAL,
  detail      TEXT,
  telegram    TEXT NOT NULL DEFAULT 'not_applicable',
  servo       TEXT NOT NULL DEFAULT 'none',
  acked_at    INTEGER
);
CREATE INDEX IF NOT EXISTS idx_events_ts ON events (ts);

-- Per-node delivery counters maintained by the receiver (E4 evidence)
CREATE TABLE IF NOT EXISTS delivery_counters (
  node_id                TEXT PRIMARY KEY,
  packets_received       INTEGER NOT NULL DEFAULT 0,
  duplicates_dropped     INTEGER NOT NULL DEFAULT 0,
  out_of_order           INTEGER NOT NULL DEFAULT 0,
  malformed_rejected     INTEGER NOT NULL DEFAULT 0,
  retries                INTEGER NOT NULL DEFAULT 0,
  acks_sent              INTEGER NOT NULL DEFAULT 0,
  ack_latency_p50_ms     REAL,
  ack_latency_p95_ms     REAL,
  store_forward_replayed INTEGER NOT NULL DEFAULT 0,
  seq_gaps               INTEGER NOT NULL DEFAULT 0
);

-- Uplink queue for ThingSpeak / Discord / Telegram / SMTP (store-and-forward)
CREATE TABLE IF NOT EXISTS uplink_queue (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  target    TEXT NOT NULL CHECK (target IN ('thingspeak','discord','telegram','smtp')),
  created   INTEGER NOT NULL,
  sent_ts   INTEGER,
  attempts  INTEGER NOT NULL DEFAULT 0,
  payload   TEXT NOT NULL
);

-- Small key/value table for gateway health (broker clients, flag state, etc.)
CREATE TABLE IF NOT EXISTS gateway_state (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

// Shared data contract between the gateway data source (mock or SQLite) and the UI.
// Field names follow the SleepGuardian message contract (Implementation Guide, Appendix D).

export type SoundClass = "snore" | "talking_alarm" | "ambient"
export const SOUND_CLASSES: SoundClass[] = ["snore", "talking_alarm", "ambient"]

export type NodeKind = "physical" | "simulator"
export type NodeStatus = "online" | "stale" | "offline"

export interface ClassScores {
  snore: number
  talking_alarm: number
  ambient: number
}

/** Latest reading of one ESP32-S3 sensor node, as stored by the Pi. */
export interface NodeLive {
  node_id: string
  label: string
  kind: NodeKind
  status: NodeStatus
  muted: boolean
  last_seen: string // ISO
  boot_id: string
  seq: number
  fw_version: string
  model_version: string
  rssi_dbm: number | null
  uptime_s: number
  free_heap_kb: number | null
  /** Sound inference for the last 1 s window. null when muted/offline. */
  sound: {
    label: SoundClass
    scores: ClassScores
    rms_dbfs: number
    low_confidence: boolean
  } | null
  motion: {
    ax: number
    ay: number
    az: number
    motion_count_1m: number
    rms_g: number
  } | null
  /** Records waiting in the node RAM ring buffer (store-and-forward, max 600). */
  backlog: number
  /** mmWave 24 GHz presence (true = person present in room/bed). */
  presence?: boolean
  /** % of expected seq numbers received since boot (gateway-computed) */
  delivery_pct?: number | null
}

export interface GatewayEnv {
  ts: string
  temp_c: number | null
  rh_pct: number | null
  pressure_hpa: number | null
  lux: number | null
  co2_ppm: number | null
  tvoc_ppb?: number | null
  aqi?: number | null
}

export type FlagState = "down" | "raised"

export interface SystemStatus {
  gateway_online: boolean
  data_source: "mock" | "sqlite" | "gateway"
  broker: { connected: boolean; clients: number }
  cloud: {
    connected: boolean
    queue_depth: number
    last_push: string | null
    interval_s: number
  }
  telegram: { reachable: boolean; queued: number; last_sent: string | null }
  flag: { state: FlagState; since: string; event_id: string | null; reason?: string; angle?: number }
  /** Gateway ingest counters (rx → validate/dedup → SQLite commit → app ACK) */
  pipeline: { rx: number; committed: number; duplicates: number; rejected: number; acks: number }
  cloud_mode?: { thingspeak: string; telegram: string }
  cloud_sent?: { thingspeak: number; telegram: number }
  db: { rows_today: number; size_mb: number; wal: boolean }
}

export interface PacketSummary {
  node_id: string
  boot_id: string
  seq: number
  rx_ts: string
  label: SoundClass | null
  conf: number | null
  rms_db: number | null
  simulated: boolean
}

export interface LiveSnapshot {
  now: string
  recent_packets: PacketSummary[]
  env: GatewayEnv
  nodes: NodeLive[]
  system: SystemStatus
  open_alerts: number
}

export type EventType = "sound_alert" | "snore_marker" | "motion" | "system"
export type TelegramStatus = "sent" | "queued" | "suppressed_cooldown" | "suppressed_muted" | "not_applicable"

export interface SgEvent {
  id: string
  ts: string
  node_id: string | null
  type: EventType
  label: string
  confidence: number | null
  detail: string
  telegram: TelegramStatus
  servo: "raised" | "none"
  acked_at: string | null
}

export type Range = "15m" | "1h" | "6h" | "24h"

export interface EnvPoint {
  t: number // epoch ms
  temp_c: number | null
  rh_pct: number | null
  pressure_hpa: number | null
  lux: number | null
  co2_ppm: number | null
  tvoc_ppb?: number | null
}

export interface NodePoint {
  t: number
  rms_dbfs: number | null
  p_snore: number | null
  p_talking_alarm: number | null
  label: SoundClass | "muted" | null
  motion_count: number | null
}

export interface History {
  range: Range
  step_s: number
  env: EnvPoint[]
  nodes: Record<string, NodePoint[]>
}

/** One minute bucket of the night timeline. */
export interface NightBucket {
  t: number
  label: SoundClass | "muted" | null // null = no data (gap)
  confidence: number | null
  rms_dbfs: number | null
  motion_count: number | null
  co2_ppm: number | null
  lux: number | null
}

export interface NightReport {
  node_id: string
  date: string // night starting date, YYYY-MM-DD
  start: number
  end: number
  buckets: NightBucket[]
  events: SgEvent[]
  totals: {
    snore_min: number
    talking_alarm_min: number
    ambient_min: number
    muted_min: number
    missing_min: number
    motion_events: number
    alerts: number
    co2_peak: number | null
  }
}

export interface DeliveryStats {
  node_id: string
  packets_received: number
  duplicates_dropped: number | null
  out_of_order: number | null
  malformed_rejected: number | null
  retries: number | null
  acks_sent: number
  ack_latency_p50_ms: number | null
  ack_latency_p95_ms: number | null
  store_forward_replayed: number
  seq_gaps: number
  last_boot: string
  packets_per_min: number[] // last 30 minutes
}

export interface HardwareComponent {
  id: string
  name: string
  role: string
  bus: string
  status: "working" | "unavailable" | "muted" | "ready" | "offline"
  detail: string
}

export interface RawNodeLog {
  ts: number
  node_id: string
  boot_id: string
  seq: number
  label: SoundClass | null
  rms_dbfs: number | null
  p_ambient: number | null
  p_snore: number | null
  p_talking_alarm: number | null
  ax: number | null
  ay: number | null
  az: number | null
  motion_count: number | null
  motion_rms_g: number | null
  presence: number
  muted: number
  replayed: number
}

export interface DevicesReport {
  now: string
  nodes: NodeLive[]
  delivery: DeliveryStats[]
  system: SystemStatus
  hardware?: HardwareComponent[]
  raw_node_logs?: RawNodeLog[]
  raw_env_logs?: EnvPoint[]
}

export type Scenario =
  | { kind: "trigger_alert"; node_id: string }
  | { kind: "trigger_snore"; node_id: string }
  | { kind: "set_mute"; node_id: string; muted: boolean }
  | { kind: "node_wifi"; node_id: string; up: boolean }
  | { kind: "internet"; up: boolean }
  | { kind: "reset" }

export interface DataSource {
  readonly kind: "mock" | "sqlite" | "gateway"
  live(): Promise<LiveSnapshot>
  history(range: Range): Promise<History>
  night(nodeId: string, date?: string): Promise<NightReport>
  events(opts: { limit?: number; since?: number }): Promise<SgEvent[]>
  ackEvent(id: string): Promise<SgEvent | null>
  devices(): Promise<DevicesReport>
  scenario?(s: Scenario): Promise<void>
}

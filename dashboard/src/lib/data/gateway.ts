import "server-only"
import type {
  DataSource,
  DeliveryStats,
  DevicesReport,
  EnvPoint,
  EventType,
  GatewayEnv,
  HardwareComponent,
  History,
  LiveSnapshot,
  NightBucket,
  NightReport,
  NodeLive,
  NodePoint,
  PacketSummary,
  Range,
  RawNodeLog,
  SgEvent,
  SoundClass,
  SystemStatus,
  TelegramStatus,
} from "@/lib/types"

const iso = (ms: number | null | undefined) =>
  new Date(ms && ms > 1e11 ? ms : Date.now()).toISOString()

interface RawGwNode {
  node_id: string
  boot_id?: string
  seq?: number
  status?: "online" | "stale" | "offline"
  muted?: boolean
  presence?: boolean
  rssi_dbm?: number | null
  free_heap_kb?: number | null
  backlog?: number
  fw_version?: string
  model_version?: string
  label?: SoundClass
  p_snore?: number
  p_talking_alarm?: number
  p_ambient?: number
  rms_dbfs?: number
  motion_count?: number
  motion_rms_g?: number
  packets_received?: number
  duplicates_dropped?: number
  seq_gaps?: number
  ack_latency_p50_ms?: number | null
  ack_latency_p95_ms?: number | null
  hw?: Record<string, string>
}

interface RawGwDashboard {
  now?: number
  uptime_s?: number
  sta_ip?: string
  ap_ip?: string
  gw_free_heap_kb?: number
  gw_psram_kb?: number
  gw_fw_version?: string
  open_alerts?: number
  env?: {
    ts?: number
    temp_c?: number | null
    rh_pct?: number | null
    lux?: number | null
    co2_ppm?: number | null
    tvoc_ppb?: number | null
    aqi?: number | null
  }
  nodes?: RawGwNode[]
  flag?: {
    state?: "down" | "raised"
    angle?: number
    since?: number
    event_id?: string
    reason?: string
  }
  pipeline?: {
    rx?: number
    committed?: number
    duplicates?: number
    rejected?: number
    acks?: number
  }
  cloud?: {
    connected?: boolean
    configured?: boolean
    notify_channel?: string
    queue_depth?: number
    ts_sent?: number
    notify_sent?: number
  }
  gateway_hw?: Record<string, string>
  env_history?: Array<{
    t: number
    temp_c: number | null
    rh_pct: number | null
    lux: number | null
    co2_ppm: number | null
    tvoc_ppb?: number | null
  }>
  telemetry?: Array<{
    t: number
    node_id: string
    seq: number
    label: SoundClass | "muted" | null
    rms_dbfs: number | null
    p_snore: number | null
    p_talking_alarm: number | null
    motion_count: number | null
  }>
  events?: Array<{
    id: string
    ts: number
    node_id: string | null
    type: EventType
    label: string
    confidence: number | null
    detail: string
    notify_status?: TelegramStatus
    telegram?: TelegramStatus
    servo: "raised" | "none"
    acked_at: number | null
  }>
}

function mapHwStatus(v: string | undefined): HardwareComponent["status"] {
  if (v === "ok" || v === "direct_pwm" || v === "online" || v === "live") return "working"
  if (v === "muted") return "muted"
  if (v === "ready" || v === "standby") return "ready"
  if (v === "unavailable") return "unavailable"
  return "offline"
}

/**
 * Direct HTTP data source for the Standalone ESP32-S3 Gateway (:80).
 * Enable via: DATA_SOURCE=gateway GATEWAY_URL=http://172.20.10.3 (or http://192.168.4.1)
 */
export class GatewayHttpSource implements DataSource {
  readonly kind = "gateway" as const
  private readonly baseUrl: string
  private cache: { at: number; res: { raw: RawGwDashboard; online: boolean } } | null = null
  private inflight: Promise<{ raw: RawGwDashboard; online: boolean }> | null = null

  constructor(baseUrl?: string) {
    this.baseUrl = (baseUrl ?? process.env.GATEWAY_URL ?? "http://172.20.10.3").replace(/\/$/, "")
  }

  private async getDashboard(): Promise<{ raw: RawGwDashboard; online: boolean }> {
    const now = Date.now()
    if (this.cache && now - this.cache.at < 1000) return this.cache.res
    if (this.inflight) return this.inflight
    this.inflight = (async () => {
      try {
        const res = await fetch(`${this.baseUrl}/api/dashboard`, {
          cache: "no-store",
          signal: AbortSignal.timeout(2500),
        })
        const out = res.ok ? { raw: (await res.json()) as RawGwDashboard, online: true } : { raw: {}, online: false }
        this.cache = { at: Date.now(), res: out }
        return out
      } catch {
        const out = this.cache ? { raw: this.cache.res.raw, online: false } : { raw: {}, online: false }
        this.cache = { at: Date.now(), res: out }
        return out
      } finally {
        this.inflight = null
      }
    })()
    return this.inflight
  }

  private mapStateToSystem(raw: RawGwDashboard, online: boolean): SystemStatus {
    const pipe = raw.pipeline ?? {}
    const flag = raw.flag ?? {}
    const cloud = raw.cloud ?? {}
    const tsLive = Boolean(cloud.configured || cloud.connected || (cloud.ts_sent ?? 0) > 0)
    const notifyLive = cloud.notify_channel === "discord" || cloud.notify_channel === "telegram"
    return {
      gateway_online: online,
      data_source: "gateway",
      broker: { connected: online, clients: (raw.nodes ?? []).filter((n) => n.status === "online").length },
      cloud: {
        connected: Boolean(cloud.connected || (cloud.ts_sent ?? 0) > 0),
        queue_depth: cloud.queue_depth ?? 0,
        last_push: null,
        interval_s: 20,
      },
      telegram: {
        reachable: online && notifyLive,
        queued: 0,
        last_sent: null,
      },
      flag: {
        state: flag.state === "raised" ? "raised" : "down",
        since: iso(flag.since),
        event_id: flag.event_id || null,
        reason: flag.reason,
        angle: flag.angle ?? (flag.state === "raised" ? 70 : 0),
      },
      pipeline: {
        rx: pipe.rx ?? 0,
        committed: pipe.committed ?? 0,
        duplicates: pipe.duplicates ?? 0,
        rejected: pipe.rejected ?? 0,
        acks: pipe.acks ?? 0,
      },
      cloud_mode: {
        thingspeak: tsLive ? "live" : "unconfigured",
        telegram: notifyLive ? "live" : "unconfigured",
      },
      cloud_sent: {
        thingspeak: cloud.ts_sent ?? 0,
        telegram: cloud.notify_sent ?? 0,
      },
      db: {
        rows_today: pipe.committed ?? 0,
        size_mb: 0,
        wal: false,
      },
    }
  }

  private mapNodes(rawNodes: RawGwNode[] | undefined, nowIso: string): NodeLive[] {
    return (rawNodes ?? []).map((n) => {
      const muted = Boolean(n.muted)
      const status = n.status ?? "offline"
      const scores = {
        snore: n.p_snore ?? 0,
        talking_alarm: n.p_talking_alarm ?? 0,
        ambient: n.p_ambient ?? 1,
      }
      const maxConf = Math.max(scores.snore, scores.talking_alarm, scores.ambient)
      const rx = n.packets_received ?? 0
      const gaps = n.seq_gaps ?? 0
      const deliveryPct = rx + gaps > 0 ? Math.round((rx / (rx + gaps)) * 1000) / 10 : null
      return {
        node_id: n.node_id,
        label: n.node_id.includes("sim") ? `Sim (${n.node_id})` : `ESP32-S3 (${n.node_id})`,
        kind: n.node_id.includes("sim") ? "simulator" : "physical",
        status,
        muted,
        last_seen: nowIso,
        boot_id: n.boot_id ?? "",
        seq: n.seq ?? 0,
        fw_version: n.fw_version ?? "3.0.1-esp32-node",
        model_version: n.model_version ?? "sg-mlp24-esc50-v1",
        rssi_dbm: n.rssi_dbm ?? null,
        uptime_s: 0,
        free_heap_kb: n.free_heap_kb ?? null,
        sound:
          muted || status === "offline"
            ? null
            : {
                label: n.label ?? "ambient",
                scores,
                rms_dbfs: n.rms_dbfs ?? -60,
                low_confidence: maxConf < 0.6,
              },
        motion:
          status === "offline"
            ? null
            : {
                ax: 0,
                ay: 0,
                az: 1,
                motion_count_1m: n.motion_count ?? 0,
                rms_g: n.motion_rms_g ?? 0,
              },
        backlog: n.backlog ?? 0,
        presence: Boolean(n.presence),
        delivery_pct: deliveryPct,
      }
    })
  }

  async live(): Promise<LiveSnapshot> {
    const { raw, online } = await this.getDashboard()
    const nowIso = iso(raw.now)
    const e = raw.env ?? {}
    const env: GatewayEnv = {
      ts: iso(e.ts),
      temp_c: e.temp_c ?? null,
      rh_pct: e.rh_pct ?? null,
      pressure_hpa: null,
      lux: e.lux ?? null,
      co2_ppm: e.co2_ppm ?? null,
      tvoc_ppb: e.tvoc_ppb ?? null,
      aqi: e.aqi ?? null,
    }

    const recent_packets: PacketSummary[] = (raw.telemetry ?? [])
      .slice(-12)
      .reverse()
      .map((t) => ({
        node_id: t.node_id,
        boot_id: raw.nodes?.[0]?.boot_id ?? "",
        seq: t.seq,
        rx_ts: iso(t.t),
        label: t.label === "muted" ? null : t.label,
        conf: Math.max(t.p_snore ?? 0, t.p_talking_alarm ?? 0),
        rms_db: t.rms_dbfs,
        simulated: t.node_id.includes("sim"),
      }))

    return {
      now: nowIso,
      recent_packets,
      env,
      nodes: this.mapNodes(raw.nodes, nowIso),
      system: this.mapStateToSystem(raw, online),
      open_alerts: raw.open_alerts ?? 0,
    }
  }

  async history(range: Range): Promise<History> {
    const { raw } = await this.getDashboard()
    const env: EnvPoint[] = (raw.env_history ?? []).map((p) => ({
      t: p.t,
      temp_c: p.temp_c ?? null,
      rh_pct: p.rh_pct ?? null,
      pressure_hpa: null,
      lux: p.lux ?? null,
      co2_ppm: p.co2_ppm ?? null,
      tvoc_ppb: p.tvoc_ppb ?? null,
    }))

    const nodes: Record<string, NodePoint[]> = {}
    for (const r of raw.telemetry ?? []) {
      const list = (nodes[r.node_id] ??= [])
      list.push({
        t: r.t,
        rms_dbfs: r.rms_dbfs ?? null,
        p_snore: r.p_snore ?? null,
        p_talking_alarm: r.p_talking_alarm ?? null,
        label: r.label ?? null,
        motion_count: r.motion_count ?? null,
      })
    }

    return { range, step_s: 5, env, nodes }
  }

  async events(opts: { limit?: number; since?: number } = {}): Promise<SgEvent[]> {
    const { raw } = await this.getDashboard()
    return (raw.events ?? [])
      .filter((e) => !opts.since || e.ts >= opts.since)
      .slice(0, opts.limit ?? 100)
      .map((e) => ({
        id: e.id,
        ts: iso(e.ts),
        node_id: e.node_id,
        type: e.type,
        label: e.label,
        confidence: e.confidence ?? null,
        detail: e.detail,
        telegram: e.notify_status ?? e.telegram ?? "not_applicable",
        servo: e.servo,
        acked_at: e.acked_at ? iso(e.acked_at) : null,
      }))
  }

  async ackEvent(id: string): Promise<SgEvent | null> {
    try {
      await fetch(`${this.baseUrl}/api/events/${encodeURIComponent(id)}/ack`, {
        method: "POST",
        signal: AbortSignal.timeout(2500),
      })
    } catch {
      return null
    }
    const all = await this.events({ limit: 50 })
    return all.find((e) => e.id === id) ?? null
  }

  async night(nodeId: string, date?: string): Promise<NightReport> {
    const [hist, evts] = await Promise.all([this.history("6h"), this.events({ limit: 100 })])
    const pts = hist.nodes[nodeId] ?? []
    const buckets: NightBucket[] = pts.map((p) => ({
      t: p.t,
      label: p.label,
      confidence: Math.max(p.p_snore ?? 0, p.p_talking_alarm ?? 0),
      rms_dbfs: p.rms_dbfs,
      motion_count: p.motion_count,
      co2_ppm: null,
      lux: null,
    }))
    const now = Date.now()
    const dStr = date ?? new Date(now).toISOString().slice(0, 10)
    const nodeEvts = evts.filter((e) => !e.node_id || e.node_id === nodeId)
    return {
      node_id: nodeId,
      date: dStr,
      start: pts[0]?.t ?? now - 3600_000,
      end: pts[pts.length - 1]?.t ?? now,
      buckets,
      events: nodeEvts,
      totals: {
        snore_min: buckets.filter((b) => b.label === "snore").length,
        talking_alarm_min: buckets.filter((b) => b.label === "talking_alarm").length,
        ambient_min: buckets.filter((b) => b.label === "ambient").length,
        muted_min: buckets.filter((b) => b.label === "muted").length,
        missing_min: 0,
        motion_events: buckets.reduce((acc, b) => acc + (b.motion_count ?? 0), 0),
        alerts: nodeEvts.filter((e) => e.type === "sound_alert").length,
        co2_peak: hist.env.reduce<number | null>(
          (m, e) => (e.co2_ppm != null && (m == null || e.co2_ppm > m) ? e.co2_ppm : m),
          null,
        ),
      },
    }
  }

  async devices(): Promise<DevicesReport> {
    const { raw, online } = await this.getDashboard()
    const nowIso = iso(raw.now)
    const nodes = this.mapNodes(raw.nodes, nowIso)
    const delivery: DeliveryStats[] = (raw.nodes ?? []).map((n) => ({
      node_id: n.node_id,
      packets_received: n.packets_received ?? 0,
      duplicates_dropped: n.duplicates_dropped ?? 0,
      out_of_order: 0,
      malformed_rejected: 0,
      retries: 0,
      acks_sent: n.packets_received ?? 0,
      ack_latency_p50_ms: n.ack_latency_p50_ms ?? null,
      ack_latency_p95_ms: n.ack_latency_p95_ms ?? null,
      store_forward_replayed: 0,
      seq_gaps: n.seq_gaps ?? 0,
      last_boot: n.boot_id ?? "",
      packets_per_min: Array(30).fill(0),
    }))

    const n0 = raw.nodes?.[0]
    const nhw = n0?.hw ?? {}
    const gwHw = raw.gateway_hw ?? {}
    const env = raw.env ?? {}

    const hardware: HardwareComponent[] = [
      // Box 1: Sensor Node (ESP32-S3 #1)
      { id: "node-esp32", name: "Box 1 · ESP32-S3 Sensor Node", role: "Edge AI MCU + 8 MB PSRAM", bus: "SoftAP MQTT :1883", status: mapHwStatus(n0?.status), detail: n0 ? `fw ${n0.fw_version} · RSSI ${n0.rssi_dbm ?? "--"} dBm` : "Offline" },
      { id: "node-inmp441", name: "Box 1 · INMP441 Digital Mic", role: "16 kHz I²S + On-MCU AI", bus: "SCK=6 · WS=4 · SD=5", status: mapHwStatus(nhw.inmp441), detail: n0 ? `${n0.label} (${n0.rms_dbfs?.toFixed(1) ?? "--"} dBFS)` : "--" },
      { id: "node-mpu6050", name: "Box 1 · MPU-6050 IMU", role: "3-Axis Bed Motion", bus: "I²C 0x69 (SDA=2, SCL=1)", status: mapHwStatus(nhw.mpu6050), detail: n0 ? `motion ${n0.motion_count ?? 0}/s` : "--" },
      { id: "node-max30102", name: "Box 1 · MAX30102 PPG", role: "Optical HR / SpO₂", bus: "I²C 0x57 (SDA=2, SCL=1)", status: mapHwStatus(nhw.max30102), detail: nhw.max30102 === "ok" ? "PartID 0x15 · active" : "Not detected" },
      { id: "node-ds3231", name: "Box 1 · DS3231 RTC + AT24C32", role: "Clock + EEPROM", bus: "I²C 0x68 / 0x56", status: mapHwStatus(nhw.ds3231), detail: nhw.ds3231 === "ok" ? "Synced via Gateway ACK" : "Not detected" },
      { id: "node-mmwave", name: "Box 1 · HLK-LD2410C mmWave", role: "24 GHz Presence", bus: "RX=18 TX=21 · OUT=10", status: n0?.presence ? "working" : mapHwStatus(nhw.mmwave), detail: `presence=${n0?.presence ? 1 : 0} (5V VCC)` },
      { id: "node-ky004", name: "Box 1 · KY-004 Mute + KY-016 LED", role: "Privacy ISR + Status LED", bus: "GPIO15 ISR · GPIO11-13", status: n0?.muted ? "muted" : mapHwStatus(nhw.ky004), detail: n0?.muted ? "MUTED (I²S stopped)" : "Armed" },
      // Box 2: Standalone Gateway (ESP32-S3 #2)
      { id: "gw-esp32", name: "Box 2 · ESP32-S3 Gateway", role: "SoftAP + PicoMQTT + HTTP", bus: `STA ${raw.sta_ip || "--"} · AP 192.168.4.1`, status: online ? "working" : "offline", detail: online ? `up ${raw.uptime_s ?? 0}s · heap ${raw.gw_free_heap_kb ?? "--"} KB` : "Unreachable" },
      { id: "gw-ens160", name: "Box 2 · ENS160 Air Quality", role: "eCO₂ / TVOC / AQI", bus: "I²C 0x53 (SDA=8, SCL=9)", status: mapHwStatus(gwHw.ens160), detail: env.co2_ppm != null ? `eCO₂ ${env.co2_ppm} ppm` : "Not wired to Board 2 yet" },
      { id: "gw-aht21", name: "Box 2 · AHT21 Temp & RH", role: "Room Climate", bus: "I²C 0x38 (SDA=8, SCL=9)", status: mapHwStatus(gwHw.aht21), detail: env.temp_c != null ? `${env.temp_c.toFixed(1)} °C · ${env.rh_pct?.toFixed(0) ?? "--"}%` : "Not wired to Board 2 yet" },
      { id: "gw-bh1750", name: "Box 2 · BH1750 Light", role: "Ambient Illuminance", bus: "I²C 0x23 (SDA=8, SCL=9)", status: mapHwStatus(gwHw.bh1750), detail: env.lux != null ? `${env.lux.toFixed(1)} lux` : "Not wired to Board 2 yet" },
      { id: "gw-sg90", name: "Box 2 · SG90 Alert Flag", role: "Physical Actuator (M2)", bus: "GPIO 2 (LEDC 50 Hz PWM)", status: mapHwStatus(gwHw.sg90 ?? "ok"), detail: `flag ${raw.flag?.state ?? "down"} (${raw.flag?.angle ?? 0}°)` },
      { id: "gw-rgb", name: "Box 2 · Gateway RGB LED", role: "Status Indicator", bus: "GPIO4(R) · 5(G) · 6(B)", status: mapHwStatus(gwHw.rgb_led ?? "ok"), detail: raw.flag?.state === "raised" ? "Alert blink" : "Online (Green)" },
      { id: "gw-buzzer", name: "Box 2 · Alert Buzzer", role: "Audible Alert", bus: "GPIO1 (LEDC 2.4 kHz)", status: mapHwStatus(gwHw.buzzer ?? "ok"), detail: "2× beep on alert" },
    ]

    const raw_node_logs: RawNodeLog[] = (raw.telemetry ?? [])
      .slice(-40)
      .reverse()
      .map((t) => ({
        ts: t.t,
        node_id: t.node_id,
        boot_id: n0?.boot_id ?? "",
        seq: t.seq,
        label: t.label === "muted" ? null : t.label,
        rms_dbfs: t.rms_dbfs,
        p_ambient: t.p_snore != null && t.p_talking_alarm != null ? Math.max(0, 1 - t.p_snore - t.p_talking_alarm) : null,
        p_snore: t.p_snore,
        p_talking_alarm: t.p_talking_alarm,
        ax: 0,
        ay: 0,
        az: 1,
        motion_count: t.motion_count,
        motion_rms_g: n0?.motion_rms_g ?? 0,
        presence: n0?.presence ? 1 : 0,
        muted: t.label === "muted" ? 1 : 0,
        replayed: 0,
      }))

    const raw_env_logs: EnvPoint[] = (raw.env_history ?? [])
      .slice(-40)
      .reverse()
      .map((p) => ({
        t: p.t,
        temp_c: p.temp_c ?? null,
        rh_pct: p.rh_pct ?? null,
        pressure_hpa: null,
        lux: p.lux ?? null,
        co2_ppm: p.co2_ppm ?? null,
        tvoc_ppb: p.tvoc_ppb ?? null,
      }))

    return {
      now: nowIso,
      nodes,
      delivery,
      system: this.mapStateToSystem(raw, online),
      hardware,
      raw_node_logs,
      raw_env_logs,
    }
  }
}

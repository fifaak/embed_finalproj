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
  Range,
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
}

interface RawGwState {
  now?: number
  uptime_s?: number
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
    queue_depth?: number
    ts_sent?: number
    notify_sent?: number
  }
  gateway_hw?: Record<string, string>
}

interface RawGwEvent {
  id: string
  ts: number
  node_id: string | null
  type: EventType
  label: string
  confidence: number | null
  detail: string
  telegram: TelegramStatus
  servo: "raised" | "none"
  acked_at: number | null
}

interface RawGwHistory {
  env?: Array<{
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
    presence?: number
  }>
}

function mapHwStatus(v: string | undefined): HardwareComponent["status"] {
  if (v === "ok" || v === "direct_pwm") return "working"
  if (v === "muted") return "muted"
  if (v === "ready") return "ready"
  if (v === "unavailable") return "unavailable"
  return "offline"
}

/**
 * Direct HTTP data source for the Standalone ESP32-S3 Gateway (:80).
 * Enable via: DATA_SOURCE=gateway GATEWAY_URL=http://192.168.4.1
 */
export class GatewayHttpSource implements DataSource {
  readonly kind = "gateway" as const
  private readonly baseUrl: string

  constructor(baseUrl?: string) {
    this.baseUrl = (baseUrl ?? process.env.GATEWAY_URL ?? "http://192.168.4.1").replace(/\/$/, "")
  }

  private async getJson<T>(path: string): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      cache: "no-store",
      signal: AbortSignal.timeout(4000),
    })
    if (!res.ok) throw new Error(`Gateway ${path} returned HTTP ${res.status}`)
    return (await res.json()) as T
  }

  private mapStateToSystem(raw: RawGwState, online: boolean): SystemStatus {
    const pipe = raw.pipeline ?? {}
    const flag = raw.flag ?? {}
    const cloud = raw.cloud ?? {}
    return {
      gateway_online: online,
      data_source: "gateway",
      broker: { connected: online, clients: (raw.nodes ?? []).filter((n) => n.status === "online").length },
      cloud: {
        connected: Boolean(cloud.connected),
        queue_depth: cloud.queue_depth ?? 0,
        last_push: null,
        interval_s: 20,
      },
      telegram: {
        reachable: online,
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
        fw_version: n.fw_version ?? "3.0.0-esp32-node",
        model_version: n.model_version ?? "sg-dsp-v2",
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
    let raw: RawGwState = {}
    let online = false
    try {
      raw = await this.getJson<RawGwState>("/api/state")
      online = true
    } catch {
      online = false
    }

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

    return {
      now: nowIso,
      recent_packets: [],
      env,
      nodes: this.mapNodes(raw.nodes, nowIso),
      system: this.mapStateToSystem(raw, online),
      open_alerts: raw.open_alerts ?? 0,
    }
  }

  async history(range: Range): Promise<History> {
    let raw: RawGwHistory = {}
    try {
      raw = await this.getJson<RawGwHistory>("/api/history")
    } catch {
      raw = {}
    }

    const env: EnvPoint[] = (raw.env ?? []).map((p) => ({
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
    let raw: { events?: RawGwEvent[] } = {}
    try {
      raw = await this.getJson<{ events?: RawGwEvent[] }>("/api/events")
    } catch {
      return []
    }
    const list = (raw.events ?? [])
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
        telegram: e.telegram,
        servo: e.servo,
        acked_at: e.acked_at ? iso(e.acked_at) : null,
      }))
    return list
  }

  async ackEvent(id: string): Promise<SgEvent | null> {
    await fetch(`${this.baseUrl}/api/events/${encodeURIComponent(id)}/ack`, {
      method: "POST",
      signal: AbortSignal.timeout(4000),
    })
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
    let raw: RawGwState = {}
    let online = false
    try {
      raw = await this.getJson<RawGwState>("/api/state")
      online = true
    } catch {
      online = false
    }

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
      packets_per_min: [],
    }))

    const gwHw = raw.gateway_hw ?? {}
    const hardware: HardwareComponent[] = [
      { id: "gw-ens160", name: "ENS160 Air Quality", role: "Gateway eCO2/TVOC/AQI", bus: "GW I2C 0x53", status: mapHwStatus(gwHw.ens160), detail: "ESP32-S3 #2 Gateway" },
      { id: "gw-aht21", name: "AHT21 Temp/RH", role: "Gateway Temp & Humidity", bus: "GW I2C 0x38", status: mapHwStatus(gwHw.aht21), detail: "ESP32-S3 #2 Gateway" },
      { id: "gw-bh1750", name: "BH1750 Light", role: "Gateway Ambient Lux", bus: "GW I2C 0x23", status: mapHwStatus(gwHw.bh1750), detail: "ESP32-S3 #2 Gateway" },
      { id: "gw-pca9685", name: "PCA9685 + SG90 Flag", role: "Local Physical Actuator", bus: "GW I2C 0x40 CH0", status: mapHwStatus(gwHw.pca9685), detail: "0°–70° clamped (5V buck)" },
    ]

    return {
      now: nowIso,
      nodes,
      delivery,
      system: this.mapStateToSystem(raw, online),
      hardware,
    }
  }
}

/**
 * Data source for the Python gateway REST API (gateway.py, port 8000):
 *   GET /api/state              live snapshot (nodes, local sensors, flag, stats, cloud, events, recent packets)
 *   GET /api/history?minutes=N  { local: [...], sound: [{bucket, node_id, label, n}] }
 *
 *   DATA_SOURCE=gateway GATEWAY_URL=http://127.0.0.1:8000 npm start
 *
 * The gateway has no acknowledge endpoint yet, so acknowledgements are kept in
 * this process (they lower the dashboard's view of the alert, not the servo).
 */
import type {
  DataSource,
  DeliveryStats,
  DevicesReport,
  EnvPoint,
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
} from "@/lib/types"
import { HOUR, MIN, nightWindow } from "@/lib/time"

/* ------------------------------------------------------------ gateway shapes */

interface GwNode {
  node_id: string
  boot_id: string
  seq: number
  last_seen_s: number
  online: boolean
  label: SoundClass | null
  conf: number | null
  rms_db: number | null
  motion_count: number | null
  rssi: number | null
  simulated: boolean
  delivery_pct: number | null
  packets: number
}
interface GwEvent { id: number; ts: number; node_id: string | null; kind: string; detail: string; conf: number | null; notified: number }
interface GwPacket {
  node_id: string
  boot_id: string
  seq: number
  rx_ts: number
  uptime_ms?: number
  sim?: boolean
  audio?: { label: SoundClass; conf: number; rms_db: number; model?: string }
  imu?: { ax: number; ay: number; az: number; motion_count: number }
}
interface GwState {
  now: number
  uptime_s: number
  stats: { rx: number; committed: number; duplicates: number; rejected: number; acks: number }
  nodes: GwNode[]
  local: { ts: number; temp_c: number | null; rh: number | null; pressure_hpa: number | null; lux: number | null; co2_ppm: number | null } | null
  flag: { angle: number; reason: string; since: number }
  cloud: { thingspeak: string; telegram: string; outbox: { target: string; pending: number; sent: number; last_sent: number | null }[] }
  events: GwEvent[]
  recent_packets: GwPacket[]
}
interface GwHistory {
  local: { ts: number; temp_c: number | null; rh: number | null; pressure_hpa?: number | null; lux: number | null; co2_ppm: number | null }[]
  sound: { bucket: number; node_id: string; label: SoundClass; n: number }[]
}

const RANGE_MIN: Record<Range, number> = { "15m": 15, "1h": 60, "6h": 360, "24h": 1440 }
const RANGE_STEP: Record<Range, number> = { "15m": 10_000, "1h": 30_000, "6h": 2 * MIN, "24h": 5 * MIN }
const iso = (s: number | null | undefined) => (s ? new Date(s * 1000).toISOString() : null)
const r = (v: number | null | undefined, d = 1) => (v == null ? null : Math.round(v * 10 ** d) / 10 ** d)

function scoresFor(label: SoundClass | null, conf: number | null) {
  const s = { snore: 0, talking_alarm: 0, ambient: 0 }
  if (!label || conf == null) return s
  const rest = (1 - conf) / 2
  s.snore = rest
  s.talking_alarm = rest
  s.ambient = rest
  s[label] = conf
  return s
}

function mapEvent(e: GwEvent, acks: Map<string, string>): SgEvent {
  const id = `gw-${e.id}`
  const type: SgEvent["type"] = e.kind === "talking_alarm" ? "sound_alert" : e.kind === "snore" ? "snore_marker" : e.kind.includes("motion") ? "motion" : "system"
  return {
    id,
    ts: iso(e.ts)!,
    node_id: e.node_id,
    type,
    label: e.kind,
    confidence: e.conf,
    detail: e.detail,
    telegram: e.notified ? "sent" : type === "sound_alert" ? "queued" : "not_applicable",
    servo: type === "sound_alert" ? "raised" : "none",
    acked_at: acks.get(id) ?? null,
  }
}

export class GatewaySource implements DataSource {
  readonly kind = "gateway" as const
  private base = (process.env.GATEWAY_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "")
  private acks = new Map<string, string>()
  private cache: { at: number; state: GwState } | null = null

  private async get<T>(path: string): Promise<T> {
    const res = await fetch(`${this.base}${path}`, { cache: "no-store", signal: AbortSignal.timeout(3000) })
    if (!res.ok) throw new Error(`gateway ${path} → ${res.status}`)
    return (await res.json()) as T
  }

  private async state(): Promise<GwState> {
    // several UI hooks poll at once; reuse a snapshot younger than 500 ms
    if (this.cache && Date.now() - this.cache.at < 500) return this.cache.state
    const state = await this.get<GwState>("/api/state")
    this.cache = { at: Date.now(), state }
    return state
  }

  private nodes(s: GwState): NodeLive[] {
    const nowMs = s.now * 1000
    return s.nodes.map((n) => {
      const pkt = s.recent_packets.find((p) => p.node_id === n.node_id)
      const status = n.online ? (n.last_seen_s < 6 ? "online" : "stale") : "offline"
      return {
        node_id: n.node_id,
        label: n.simulated ? "Simulated node" : "ESP32-S3 node",
        kind: n.simulated ? "simulator" : "physical",
        status,
        muted: false,
        last_seen: new Date(nowMs - n.last_seen_s * 1000).toISOString(),
        boot_id: n.boot_id,
        seq: n.seq,
        fw_version: "—",
        model_version: pkt?.audio?.model ?? "—",
        rssi_dbm: n.rssi,
        uptime_s: pkt?.uptime_ms ? Math.floor(pkt.uptime_ms / 1000) : s.uptime_s,
        free_heap_kb: null,
        sound:
          status !== "offline" && n.label
            ? { label: n.label, scores: scoresFor(n.label, n.conf), rms_dbfs: n.rms_db ?? 0, low_confidence: (n.conf ?? 1) < 0.7 }
            : null,
        motion:
          status !== "offline"
            ? { ax: pkt?.imu?.ax ?? 0, ay: pkt?.imu?.ay ?? 0, az: pkt?.imu?.az ?? 1, motion_count_1m: n.motion_count ?? 0, rms_g: 0 }
            : null,
        backlog: 0,
        delivery_pct: n.delivery_pct,
      }
    })
  }

  private system(s: GwState, nodes: NodeLive[], events: SgEvent[]): SystemStatus {
    const ob = (t: string) => s.cloud.outbox.find((o) => o.target === t)
    const ts = ob("thingspeak")
    const tg = ob("telegram")
    const raised = s.flag.angle > 0
    const openAlert = events.find((e) => e.type === "sound_alert" && !e.acked_at)
    return {
      gateway_online: true,
      data_source: "gateway",
      broker: { connected: true, clients: nodes.filter((n) => n.status !== "offline").length },
      cloud: { connected: s.cloud.thingspeak !== "offline", queue_depth: ts?.pending ?? 0, last_push: iso(ts?.last_sent), interval_s: 15 },
      telegram: { reachable: s.cloud.telegram !== "offline", queued: tg?.pending ?? 0, last_sent: iso(tg?.last_sent) },
      flag: { state: raised ? "raised" : "down", since: iso(s.flag.since)!, event_id: raised ? (openAlert?.id ?? null) : null, reason: s.flag.reason, angle: s.flag.angle },
      db: { rows_today: s.stats.committed, size_mb: 0, wal: true },
      pipeline: s.stats,
      cloud_mode: { thingspeak: s.cloud.thingspeak, telegram: s.cloud.telegram },
      cloud_sent: { thingspeak: ts?.sent ?? 0, telegram: tg?.sent ?? 0 },
    }
  }

  async live(): Promise<LiveSnapshot> {
    const s = await this.state()
    const nodes = this.nodes(s)
    const events = s.events.map((e) => mapEvent(e, this.acks))
    const l = s.local
    return {
      now: new Date(s.now * 1000).toISOString(),
      recent_packets: s.recent_packets.map((p) => ({
        node_id: p.node_id,
        boot_id: p.boot_id,
        seq: p.seq,
        rx_ts: iso(p.rx_ts)!,
        label: p.audio?.label ?? null,
        conf: p.audio?.conf ?? null,
        rms_db: p.audio?.rms_db ?? null,
        simulated: !!p.sim,
      })),
      env: {
        ts: iso(l?.ts) ?? new Date().toISOString(),
        temp_c: r(l?.temp_c, 2),
        rh_pct: r(l?.rh),
        pressure_hpa: r(l?.pressure_hpa),
        lux: r(l?.lux),
        co2_ppm: l?.co2_ppm == null ? null : Math.round(l.co2_ppm),
      },
      nodes,
      system: this.system(s, nodes, events),
      open_alerts: s.flag.angle > 0 ? events.filter((e) => e.type === "sound_alert" && !e.acked_at).length : 0,
    }
  }

  private async bucketed(fromMs: number, toMs: number, stepMs: number, nodeIds: string[]) {
    const minutes = Math.ceil((Date.now() - fromMs) / MIN) + 1
    const h = await this.get<GwHistory>(`/api/history?minutes=${minutes}`)
    const start = Math.floor(fromMs / stepMs) * stepMs
    const n = Math.floor((toMs - start) / stepMs) + 1
    const env = Array.from({ length: n }, () => ({ k: 0, temp: 0, rh: 0, p: 0, pk: 0, lux: 0, co2: 0 }))
    for (const row of h.local) {
      const i = Math.floor((row.ts * 1000 - start) / stepMs)
      if (i < 0 || i >= n) continue
      const b = env[i]
      b.k++
      b.temp += row.temp_c ?? 0
      b.rh += row.rh ?? 0
      b.lux += row.lux ?? 0
      b.co2 += row.co2_ppm ?? 0
      if (row.pressure_hpa != null) {
        b.p += row.pressure_hpa
        b.pk++
      }
    }
    const snd: Record<string, { snore: number; talking_alarm: number; ambient: number }[]> = {}
    for (const id of nodeIds) snd[id] = Array.from({ length: n }, () => ({ snore: 0, talking_alarm: 0, ambient: 0 }))
    for (const row of h.sound) {
      const i = Math.floor((row.bucket * 1000 - start) / stepMs)
      if (i < 0 || i >= n || !snd[row.node_id] || !(row.label in snd[row.node_id][i])) continue
      snd[row.node_id][i][row.label] += row.n
    }
    return { start, n, env, snd }
  }

  private static majority(c: { snore: number; talking_alarm: number; ambient: number }): SoundClass | null {
    const tot = c.snore + c.talking_alarm + c.ambient
    if (!tot) return null
    if (c.talking_alarm > 0 && c.talking_alarm >= tot * 0.1) return "talking_alarm"
    return c.snore >= c.ambient ? "snore" : "ambient"
  }

  async history(range: Range): Promise<History> {
    const s = await this.state()
    const ids = s.nodes.map((n) => n.node_id)
    const step = RANGE_STEP[range]
    const now = Date.now()
    const { start, n, env, snd } = await this.bucketed(now - RANGE_MIN[range] * MIN, now, step, ids)
    const envPts: EnvPoint[] = []
    const nodes: Record<string, NodePoint[]> = Object.fromEntries(ids.map((id) => [id, []]))
    for (let i = 0; i < n; i++) {
      const t = start + i * step
      const b = env[i]
      envPts.push({
        t,
        temp_c: b.k ? r(b.temp / b.k, 2) : null,
        rh_pct: b.k ? r(b.rh / b.k) : null,
        pressure_hpa: b.pk ? r(b.p / b.pk) : null,
        lux: b.k ? r(b.lux / b.k) : null,
        co2_ppm: b.k ? Math.round(b.co2 / b.k) : null,
      })
      for (const id of ids) {
        const c = snd[id][i]
        const tot = c.snore + c.talking_alarm + c.ambient
        nodes[id].push({
          t,
          rms_dbfs: null,
          p_snore: tot ? r(c.snore / tot, 3) : null,
          p_talking_alarm: tot ? r(c.talking_alarm / tot, 3) : null,
          label: GatewaySource.majority(c),
          motion_count: null,
        })
      }
    }
    return { range, step_s: step / 1000, env: envPts, nodes }
  }

  async night(nodeId: string, date?: string): Promise<NightReport> {
    const now = Date.now()
    const win = nightWindow(now, date)
    const totals = { snore_min: 0, talking_alarm_min: 0, ambient_min: 0, muted_min: 0, missing_min: 0, motion_events: 0, alerts: 0, co2_peak: null as number | null }
    const buckets: NightBucket[] = []
    const reachable = win.end > now - 24 * HOUR
    const data = reachable ? await this.bucketed(win.start, win.end - MIN, MIN, [nodeId]) : null
    for (let i = 0; i < 600; i++) {
      const t = win.start + i * MIN
      const c = data?.snd[nodeId]?.[i]
      const e = data?.env[i]
      const label = c ? GatewaySource.majority(c) : null
      const tot = c ? c.snore + c.talking_alarm + c.ambient : 0
      const co2 = e?.k ? Math.round(e.co2 / e.k) : null
      buckets.push({ t, label, confidence: label && tot ? r(c![label] / tot, 3) : null, rms_dbfs: null, motion_count: null, co2_ppm: co2, lux: e?.k ? r(e.lux / e.k) : null })
      if (t <= now) {
        if (label) totals[`${label}_min`]++
        else totals.missing_min++
      }
      if (co2 != null) totals.co2_peak = Math.max(totals.co2_peak ?? 0, co2)
    }
    const events = (await this.events({})).filter((e) => e.node_id === nodeId && Date.parse(e.ts) >= win.start && Date.parse(e.ts) < win.end)
    totals.alerts = events.filter((e) => e.type === "sound_alert" && e.telegram === "sent").length
    return { node_id: nodeId, date: win.date, start: win.start, end: win.end, buckets, events, totals }
  }

  async events({ limit = 200 }: { limit?: number }) {
    const s = await this.state()
    return s.events.map((e) => mapEvent(e, this.acks)).slice(0, limit)
  }

  async ackEvent(id: string) {
    const s = await this.state()
    const ev = s.events.find((e) => `gw-${e.id}` === id)
    if (!ev) return null
    this.acks.set(id, new Date().toISOString())
    return mapEvent(ev, this.acks)
  }

  async devices(): Promise<DevicesReport> {
    const s = await this.state()
    const nodes = this.nodes(s)
    const events = s.events.map((e) => mapEvent(e, this.acks))
    const now = Date.now()
    const { n, snd } = await this.bucketed(now - 30 * MIN, now, MIN, s.nodes.map((x) => x.node_id))
    const delivery: DeliveryStats[] = s.nodes.map((g) => {
      const expected = g.delivery_pct ? Math.round((g.packets * 100) / g.delivery_pct) : g.packets
      return {
        node_id: g.node_id,
        packets_received: g.packets,
        duplicates_dropped: null, // gateway reports duplicates only in total (see pipeline)
        out_of_order: null,
        malformed_rejected: null,
        retries: null,
        acks_sent: g.packets,
        ack_latency_p50_ms: null,
        ack_latency_p95_ms: null,
        store_forward_replayed: 0,
        seq_gaps: Math.max(0, expected - g.packets),
        last_boot: new Date(now - (nodes.find((x) => x.node_id === g.node_id)?.uptime_s ?? 0) * 1000).toISOString(),
        packets_per_min: Array.from({ length: 30 }, (_, i) => {
          const c = snd[g.node_id]?.[n - 30 + i]
          return c ? c.snore + c.talking_alarm + c.ambient : 0
        }),
      }
    })
    return { now: new Date(s.now * 1000).toISOString(), nodes, delivery, system: this.system(s, nodes, events) }
  }
}

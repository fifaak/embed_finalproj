/**
 * Mock gateway: a deterministic simulation of one Raspberry Pi 5 gateway and
 * three ESP32-S3 nodes (1 physical + 2 simulators, as in the scalability plan).
 *
 * Every signal is a pure function of time, so history is stable across reloads
 * and the "live" view is simply f(now). Demo scenarios (trigger alert, mute,
 * Wi-Fi outage, Internet outage) are kept as overlays in a process-wide store.
 *
 * Swap for the real feed with DATA_SOURCE=sqlite (see ./sqlite.ts).
 */
import type {
  ClassScores,
  DataSource,
  DeliveryStats,
  DevicesReport,
  EnvPoint,
  GatewayEnv,
  History,
  LiveSnapshot,
  NightBucket,
  NightReport,
  NodeLive,
  NodePoint,
  Range,
  Scenario,
  SgEvent,
  SoundClass,
  SystemStatus,
} from "@/lib/types"
import { HOUR, MIN, localHour, nightWindow } from "@/lib/time"

/* ------------------------------------------------------------------ noise */

function hash(n: number, seed: number) {
  let x = Math.imul((n | 0) ^ Math.imul(seed, 0x9e3779b1), 0x85ebca6b)
  x ^= x >>> 13
  x = Math.imul(x, 0xc2b2ae35)
  x ^= x >>> 16
  return (x >>> 0) / 4294967296
}

function smooth(t: number, periodMs: number, seed: number) {
  const x = t / periodMs
  const i = Math.floor(x)
  const f = x - i
  const s = f * f * (3 - 2 * f)
  return hash(i, seed) * (1 - s) + hash(i + 1, seed) * s
}

const round = (v: number, d = 1) => Math.round(v * 10 ** d) / 10 ** d
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v))

/* ------------------------------------------------------------------ nodes */

interface NodeDef {
  node_id: string
  label: string
  kind: "physical" | "simulator"
  seed: number
  fw_version: string
  bootHourOffset: number // daily reboot time for sims (local hours), physical boots once
}

const NODES: NodeDef[] = [
  { node_id: "node-01", label: "Bedside A (ESP32-S3)", kind: "physical", seed: 11, fw_version: "0.4.2", bootHourOffset: -1 },
  { node_id: "node-02", label: "Bedside B (sim)", kind: "simulator", seed: 23, fw_version: "0.4.2-sim", bootHourOffset: 3.2 },
  { node_id: "node-03", label: "Desk (sim)", kind: "simulator", seed: 37, fw_version: "0.4.2-sim", bootHourOffset: 15.5 },
]
const MODEL_VERSION = "ei-3class-v7-int8"
const WINDOW_MS = 2000

/* ------------------------------------------------------------ overlays */

interface Interval { start: number; end: number | null }
interface Store {
  forced: { node_id: string; cls: SoundClass; start: number; end: number }[]
  mute: Record<string, Interval[]>
  wifiDown: Record<string, Interval[]>
  internetDown: Interval[]
  extraEvents: SgEvent[]
  acks: Record<string, string>
  replayed: Record<string, number>
  lastAlertAt: Record<string, number>
}

const g = globalThis as unknown as { __sgStore?: Store }
function store(): Store {
  if (!g.__sgStore) g.__sgStore = freshStore()
  return g.__sgStore
}
function freshStore(): Store {
  return { forced: [], mute: {}, wifiDown: {}, internetDown: [], extraEvents: [], acks: {}, replayed: {}, lastAlertAt: {} }
}

function inIntervals(list: Interval[] | undefined, t: number, now: number) {
  return !!list?.some((i) => t >= i.start && t < (i.end ?? now + 1))
}
function openInterval(list: Interval[] | undefined) {
  return list?.find((i) => i.end === null) ?? null
}

/* ------------------------------------------------------------ gateway env */

function envAt(t: number): EnvPoint {
  const h = localHour(t)
  const lightsOff = h >= 23.5 || h < 6.5
  const temp = 27.6 + 1.3 * Math.cos(((h - 15) / 24) * 2 * Math.PI) + (smooth(t, 30 * MIN, 1) - 0.5) * 0.9 + (hash(t / 30000, 2) - 0.5) * 0.08
  const rh = 63 - (temp - 27.6) * 3.2 + (smooth(t, 45 * MIN, 3) - 0.5) * 6
  const pressure = 1008.8 + 1.4 * Math.sin((2 * Math.PI * (h - 10)) / 12) + (smooth(t, 2 * HOUR, 4) - 0.5) * 1.2

  let lux: number
  if (lightsOff) {
    const phone = hash(Math.floor(t / (5 * MIN)), 5) < 0.07 ? 12 + hash(t / 60000, 6) * 10 : 0
    const dawn = h >= 6 && h < 6.5 ? (h - 6) * 2 * 40 : 0
    lux = 0.4 + smooth(t, 10 * MIN, 7) * 0.6 + phone + dawn
  } else if (h < 18) {
    lux = 120 + 260 * Math.sin((Math.PI * (h - 6.5)) / 11.5) + (smooth(t, 8 * MIN, 8) - 0.5) * 60
  } else {
    lux = 230 + (smooth(t, 15 * MIN, 9) - 0.5) * 50
  }

  // CO2 builds up overnight with the door closed, flushes in the morning.
  const hoursIn = h >= 23.5 ? h - 23.5 : h < 6.5 ? h + 0.5 : 0
  let co2: number
  if (lightsOff) co2 = 640 + 760 * (1 - Math.exp(-hoursIn / 3.2))
  else if (h < 12) co2 = 560 + (640 + 760 * (1 - Math.exp(-7 / 3.2)) - 560) * Math.exp(-(h - 6.5) / 0.7)
  else co2 = 560 + (h - 12) * 18
  co2 += (smooth(t, 6 * MIN, 10) - 0.5) * 50

  return {
    t,
    temp_c: round(temp, 2),
    rh_pct: round(clamp(rh, 30, 95), 1),
    pressure_hpa: round(pressure, 1),
    lux: round(Math.max(0, lux), 1),
    co2_ppm: Math.round(co2),
  }
}

/* ------------------------------------------------------------ node signal */

function baseClass(node: NodeDef, t: number): SoundClass {
  const h = localHour(t)
  const night = h >= 23.5 || h < 6.5
  const s = node.seed

  // morning alarm
  const alarmAt = node.kind === "physical" ? 6.5 : node.seed === 23 ? 6.75 : 7.25
  if (h >= alarmAt && h < alarmAt + 2 / 60) return "talking_alarm"

  if (night && h < 6) {
    const b20 = Math.floor(t / (20 * MIN))
    if (hash(b20, s) < (node.seed === 37 ? 0.1 : 0.38)) {
      // breathing cycle: snore ~70% of windows inside an episode
      if (hash(Math.floor(t / WINDOW_MS), s + 1) < 0.72) return "snore"
    }
    const b5 = Math.floor(t / (5 * MIN))
    if (hash(b5, s + 2) < 0.025 && t % (5 * MIN) < 40_000) return "talking_alarm"
    return "ambient"
  }
  const b5 = Math.floor(t / (5 * MIN))
  const talkP = h >= 8 && h < 23 ? 0.012 : 0.01
  if (hash(b5, s + 3) < talkP && t % (5 * MIN) < 70_000) return "talking_alarm"
  return "ambient"
}

function classAt(node: NodeDef, t: number): SoundClass {
  const st = store()
  for (const f of st.forced) if (f.node_id === node.node_id && t >= f.start && t < f.end) return f.cls
  return baseClass(node, t)
}

function scoresFor(node: NodeDef, cls: SoundClass, t: number): { scores: ClassScores; low: boolean } {
  const w = Math.floor(t / WINDOW_MS)
  const low = hash(w, node.seed + 4) < 0.05
  const top = low ? 0.45 + hash(w, node.seed + 5) * 0.2 : 0.82 + hash(w, node.seed + 5) * 0.16
  const rest = 1 - top
  const split = hash(w, node.seed + 6)
  const others = (["snore", "talking_alarm", "ambient"] as SoundClass[]).filter((c) => c !== cls)
  const scores = { snore: 0, talking_alarm: 0, ambient: 0 } as ClassScores
  scores[cls] = round(top, 3)
  scores[others[0]] = round(rest * split, 3)
  scores[others[1]] = round(rest * (1 - split), 3)
  return { scores, low }
}

function rmsFor(node: NodeDef, cls: SoundClass, t: number) {
  const n = (hash(Math.floor(t / WINDOW_MS), node.seed + 7) - 0.5) * 6
  const base = cls === "ambient" ? -57 : cls === "snore" ? -39 : -28
  return round(base + n + (smooth(t, 3 * MIN, node.seed + 8) - 0.5) * 4, 1)
}

function motionCount(node: NodeDef, minuteStart: number) {
  const h = localHour(minuteStart)
  const night = h >= 23.5 || h < 6.5
  const m = Math.floor(minuteStart / MIN)
  const r = hash(m, node.seed + 9)
  if (night) {
    if (r < 0.06) return 3 + Math.floor(hash(m, node.seed + 10) * 7) // toss & turn
    return r < 0.3 ? 1 : 0
  }
  return Math.floor(hash(m, node.seed + 11) * 4)
}

function isMuted(node: NodeDef, t: number, now: number) {
  return inIntervals(store().mute[node.node_id], t, now)
}

/** Whether data for time t from this node ended up in the gateway DB. */
function hasData(node: NodeDef, t: number, now: number) {
  const downs = store().wifiDown[node.node_id] ?? []
  for (const d of downs) {
    if (t < d.start) continue
    const end = d.end ?? now + 1
    if (t >= end) continue
    if (d.end === null) return false // still buffered on the node
    // ring buffer keeps 120 records = 240 s; older windows were overwritten
    return t >= end - 120 * WINDOW_MS
  }
  return true
}

/* ------------------------------------------------------------ boot / uptime */

function lastBoot(node: NodeDef, now: number) {
  if (node.bootHourOffset < 0) return now - 3 * 24 * HOUR - 7 * HOUR - 13 * MIN
  const h = localHour(now)
  const delta = (h - node.bootHourOffset + 24) % 24
  return now - delta * HOUR
}
function bootId(node: NodeDef, now: number) {
  return Math.floor(lastBoot(node, now) / 1000).toString(16).slice(-8)
}

/* ------------------------------------------------------------ events */

const eventCache = new Map<string, SgEvent[]>() // node+hour -> events derived from base signal

function derivedEventsForHour(node: NodeDef, hourStart: number): SgEvent[] {
  const key = `${node.node_id}:${hourStart}`
  const hit = eventCache.get(key)
  if (hit) return hit
  const out: SgEvent[] = []
  let prevSnore = false
  let prevTalk = false
  for (let m = 0; m < 60; m++) {
    const t0 = hourStart + m * MIN
    let talk = 0
    let snore = 0
    for (let k = 0; k < 30; k += 3) {
      const c = baseClass(node, t0 + k * WINDOW_MS)
      if (c === "talking_alarm") talk++
      if (c === "snore") snore++
    }
    const isTalk = talk >= 2
    if (isTalk && !prevTalk) {
      const conf = round(0.82 + hash(t0, node.seed + 12) * 0.15, 2)
      out.push({
        id: `ev-${node.node_id.slice(-2)}-${Math.floor(t0 / 1000)}`,
        ts: new Date(t0 + 4000).toISOString(),
        node_id: node.node_id,
        type: "sound_alert",
        label: "talking_alarm",
        confidence: conf,
        detail: `p(talking_alarm) ≥ 0.80 for 2 consecutive windows`,
        telegram: "sent",
        servo: "raised",
        acked_at: null,
      })
    }
    const isSnore = snore >= 4
    if (isSnore && !prevSnore) {
      out.push({
        id: `sn-${node.node_id.slice(-2)}-${Math.floor(t0 / 1000)}`,
        ts: new Date(t0).toISOString(),
        node_id: node.node_id,
        type: "snore_marker",
        label: "snore",
        confidence: round(0.84 + hash(t0, node.seed + 13) * 0.12, 2),
        detail: "Snore episode started (informational marker, no alert)",
        telegram: "not_applicable",
        servo: "none",
        acked_at: null,
      })
    }
    prevSnore = isSnore
    prevTalk = isTalk
    const mc = motionCount(node, t0)
    if (mc >= 7) {
      out.push({
        id: `mo-${node.node_id.slice(-2)}-${Math.floor(t0 / 1000)}`,
        ts: new Date(t0 + 20000).toISOString(),
        node_id: node.node_id,
        type: "motion",
        label: "motion_burst",
        confidence: null,
        detail: `${mc} IMU motion interrupts in 1 min (MPU6050 INT → GPIO4)`,
        telegram: "not_applicable",
        servo: "none",
        acked_at: null,
      })
    }
  }
  // apply 10-minute alert cooldown
  let last = -Infinity
  for (const e of out) {
    if (e.type !== "sound_alert") continue
    const t = Date.parse(e.ts)
    if (t - last < 10 * MIN) {
      e.telegram = "suppressed_cooldown"
      e.servo = "none"
      e.detail += " · within 10 min cooldown"
    } else last = t
  }
  eventCache.set(key, out)
  if (eventCache.size > 400) eventCache.delete(eventCache.keys().next().value!)
  return out
}

function systemEvents(from: number, to: number, now: number): SgEvent[] {
  const out: SgEvent[] = []
  for (const node of NODES) {
    if (node.bootHourOffset < 0) continue
    for (let d = Math.floor(from / (24 * HOUR)) - 1; d <= Math.floor(to / (24 * HOUR)) + 1; d++) {
      const b = lastBoot(node, d * 24 * HOUR + 23.99 * HOUR)
      if (b >= from && b <= to && b <= now) {
        out.push({
          id: `sys-boot-${node.node_id.slice(-2)}-${Math.floor(b / 1000)}`,
          ts: new Date(b).toISOString(),
          node_id: node.node_id,
          type: "system",
          label: "node_reboot",
          confidence: null,
          detail: "New boot_id registered; seq reset to 0, gap logged",
          telegram: "not_applicable",
          servo: "none",
          acked_at: null,
        })
      }
    }
  }
  return out
}

function allEvents(from: number, to: number, now: number): SgEvent[] {
  const st = store()
  const out: SgEvent[] = []
  for (const node of NODES) {
    for (let h = Math.floor(from / HOUR) * HOUR; h <= to; h += HOUR) {
      for (const e of derivedEventsForHour(node, h)) {
        const t = Date.parse(e.ts)
        if (t < from || t > to || t > now) continue
        if (!hasData(node, t, now)) continue
        const copy = { ...e }
        if (isMuted(node, t, now)) continue
        // Older alerts were acknowledged by the user from the dashboard
        if (copy.type === "sound_alert" && now - t > 45 * MIN) {
          copy.acked_at = new Date(t + (3 + hash(t, 99) * 20) * MIN).toISOString()
        }
        if (st.acks[copy.id]) copy.acked_at = st.acks[copy.id]
        out.push(copy)
      }
    }
  }
  out.push(...systemEvents(from, to, now))
  for (const e of st.extraEvents) {
    const t = Date.parse(e.ts)
    if (t >= from && t <= to) out.push({ ...e, acked_at: st.acks[e.id] ?? e.acked_at })
  }
  out.sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts))
  return out
}

/* ------------------------------------------------------------ live */

function nodeLive(node: NodeDef, now: number): NodeLive {
  const st = store()
  const down = openInterval(st.wifiDown[node.node_id])
  const lastSeen = down ? down.start : now - (now % WINDOW_MS)
  const age = now - lastSeen
  const status = age < 6000 ? "online" : age < 30000 ? "stale" : "offline"
  const muted = isMuted(node, now, now)
  const boot = lastBoot(node, now)
  const seq = Math.floor((lastSeen - boot) / WINDOW_MS)

  let backlog = 0
  if (down) backlog = Math.min(120, Math.floor((now - down.start) / WINDOW_MS))
  else {
    const last = st.wifiDown[node.node_id]?.at(-1)
    if (last?.end) {
      const buffered = Math.min(120, Math.floor((last.end - last.start) / WINDOW_MS))
      const drained = Math.floor((now - last.end) / 100) // ~10 records/s replay
      backlog = Math.max(0, buffered - drained)
    }
  }

  let sound: NodeLive["sound"] = null
  let motion: NodeLive["motion"] = null
  if (status !== "offline") {
    const t = lastSeen
    if (!muted) {
      const cls = classAt(node, t)
      const { scores, low } = scoresFor(node, cls, t)
      sound = { label: cls, scores, rms_dbfs: rmsFor(node, cls, t), low_confidence: low }
    }
    const mc = motionCount(node, Math.floor(t / MIN) * MIN)
    const j = (k: number) => (hash(Math.floor(t / WINDOW_MS), node.seed + k) - 0.5) * (mc > 2 ? 0.3 : 0.03)
    motion = {
      ax: round(0.02 + j(20), 3),
      ay: round(-0.04 + j(21), 3),
      az: round(0.99 + j(22), 3),
      motion_count_1m: mc,
      rms_g: round(0.004 + mc * 0.012 + Math.abs(j(23)), 3),
    }
  }

  return {
    node_id: node.node_id,
    label: node.label,
    kind: node.kind,
    status,
    muted,
    last_seen: new Date(lastSeen).toISOString(),
    boot_id: bootId(node, now),
    seq,
    fw_version: node.fw_version,
    model_version: MODEL_VERSION,
    rssi_dbm: node.kind === "physical" ? Math.round(-58 - smooth(now, 2 * MIN, 30) * 10) : null,
    uptime_s: Math.floor((now - boot) / 1000),
    free_heap_kb: node.kind === "physical" ? Math.round(182 + smooth(now, MIN, 31) * 14) : null,
    sound,
    motion,
    backlog,
    delivery_pct: node.kind === "physical" ? 99.96 : 100,
  }
}

function systemStatus(now: number, events: SgEvent[]): SystemStatus {
  const st = store()
  const netDown = openInterval(st.internetDown)
  const lastNet = st.internetDown.at(-1)
  let queue = 0
  if (netDown) queue = Math.floor((now - netDown.start) / 15000) * 4
  else if (lastNet?.end) {
    const built = Math.floor((lastNet.end - lastNet.start) / 15000) * 4
    queue = Math.max(0, built - Math.floor((now - lastNet.end) / 15000) * 8)
  }
  const openAlert = events.find((e) => e.type === "sound_alert" && e.servo === "raised" && !e.acked_at)
  const lastPush = netDown ? netDown.start : now - (now % 15000)
  const lastTg = events.find((e) => e.telegram === "sent")
  // ingest counters since the earliest node boot
  let committed = 0
  for (const n of NODES) committed += Math.floor((now - lastBoot(n, now)) / WINDOW_MS)
  const duplicates = Math.floor(committed * 0.004)
  return {
    pipeline: { rx: committed + duplicates, committed, duplicates, rejected: Math.floor(committed * 0.0002), acks: committed + duplicates },
    cloud_mode: { thingspeak: netDown ? "offline" : "mqtt-tls", telegram: netDown ? "offline" : "https" },
    cloud_sent: { thingspeak: Math.floor((localHour(now) * HOUR) / 15000) * 4, telegram: events.filter((e) => e.telegram === "sent").length },
    gateway_online: true,
    data_source: "mock",
    broker: { connected: true, clients: NODES.length - NODES.filter((n) => openInterval(st.wifiDown[n.node_id])).length },
    cloud: { connected: !netDown, queue_depth: queue, last_push: new Date(lastPush).toISOString(), interval_s: 15 },
    telegram: {
      reachable: !netDown,
      queued: events.filter((e) => e.telegram === "queued").length,
      last_sent: lastTg?.ts ?? null,
    },
    flag: openAlert
      ? { state: "raised", since: openAlert.ts, event_id: openAlert.id, reason: `sound event (AI) · ${openAlert.node_id}`, angle: 90 }
      : { state: "down", since: new Date(now - 47 * MIN).toISOString(), event_id: null, reason: "room OK", angle: 0 },
    db: {
      rows_today: Math.floor(((localHour(now) * HOUR) / WINDOW_MS) * NODES.length + (localHour(now) * HOUR) / 5000),
      size_mb: round(38.4 + localHour(now) * 0.9, 1),
      wal: true,
    },
  }
}

/* ------------------------------------------------------------ data source */

const RANGE_CFG: Record<Range, { span: number; step: number }> = {
  "15m": { span: 15 * MIN, step: 10_000 },
  "1h": { span: HOUR, step: 30_000 },
  "6h": { span: 6 * HOUR, step: 2 * MIN },
  "24h": { span: 24 * HOUR, step: 5 * MIN },
}

function nodePoint(node: NodeDef, t: number, step: number, now: number): NodePoint {
  if (!hasData(node, t, now)) return { t, rms_dbfs: null, p_snore: null, p_talking_alarm: null, label: null, motion_count: null }
  if (isMuted(node, t, now)) return { t, rms_dbfs: null, p_snore: null, p_talking_alarm: null, label: "muted", motion_count: motionCount(node, t) }
  const samples = Math.min(10, Math.max(1, Math.floor(step / WINDOW_MS)))
  const counts = { snore: 0, talking_alarm: 0, ambient: 0 }
  let rms = 0
  let ps = 0
  let pt = 0
  for (let i = 0; i < samples; i++) {
    const ts = t + Math.floor((i * step) / samples)
    const c = classAt(node, ts)
    counts[c]++
    const { scores } = scoresFor(node, c, ts)
    ps += scores.snore
    pt += scores.talking_alarm
    rms += rmsFor(node, c, ts)
  }
  // a single talking/alarm window in the bucket is surfaced so short events stay visible
  const label: SoundClass =
    counts.talking_alarm > 0 && counts.talking_alarm >= samples * 0.2
      ? "talking_alarm"
      : counts.snore >= counts.ambient
        ? "snore"
        : "ambient"
  return {
    t,
    rms_dbfs: round(rms / samples, 1),
    p_snore: round(ps / samples, 3),
    p_talking_alarm: round(pt / samples, 3),
    label,
    motion_count: motionCount(node, Math.floor(t / MIN) * MIN),
  }
}

export class MockSource implements DataSource {
  readonly kind = "mock" as const

  async live(): Promise<LiveSnapshot> {
    const now = Date.now()
    const e = envAt(now - (now % 5000))
    const events = allEvents(now - 6 * HOUR, now, now)
    const env: GatewayEnv = { ts: new Date(e.t).toISOString(), temp_c: e.temp_c, rh_pct: e.rh_pct, pressure_hpa: e.pressure_hpa, lux: e.lux, co2_ppm: e.co2_ppm }
    const nodes = NODES.map((n) => nodeLive(n, now))
    const recent_packets = []
    for (let k = 0; k < 4; k++) {
      for (const n of nodes) {
        if (n.status === "offline") continue
        const t = Date.parse(n.last_seen) - k * WINDOW_MS
        const def = NODES.find((d) => d.node_id === n.node_id)!
        const cls = classAt(def, t)
        recent_packets.push({
          node_id: n.node_id,
          boot_id: n.boot_id,
          seq: n.seq - k,
          rx_ts: new Date(t + 40 + def.seed).toISOString(),
          label: n.muted ? null : cls,
          conf: n.muted ? null : scoresFor(def, cls, t).scores[cls],
          rms_db: n.muted ? null : rmsFor(def, cls, t),
          simulated: n.kind === "simulator",
        })
      }
    }
    recent_packets.sort((a, b) => Date.parse(b.rx_ts) - Date.parse(a.rx_ts))
    return {
      now: new Date(now).toISOString(),
      recent_packets: recent_packets.slice(0, 8),
      env,
      nodes,
      system: systemStatus(now, events),
      open_alerts: events.filter((x) => x.type === "sound_alert" && x.servo === "raised" && !x.acked_at).length,
    }
  }

  async history(range: Range): Promise<History> {
    const now = Date.now()
    const { span, step } = RANGE_CFG[range]
    const start = Math.floor((now - span) / step) * step
    const env: EnvPoint[] = []
    const nodes: Record<string, NodePoint[]> = {}
    for (const n of NODES) nodes[n.node_id] = []
    for (let t = start; t <= now; t += step) {
      env.push(envAt(t))
      for (const n of NODES) nodes[n.node_id].push(nodePoint(n, t, step, now))
    }
    return { range, step_s: step / 1000, env, nodes }
  }

  async night(nodeId: string, date?: string): Promise<NightReport> {
    const now = Date.now()
    const node = NODES.find((n) => n.node_id === nodeId) ?? NODES[0]
    const win = nightWindow(now, date)
    const buckets: NightBucket[] = []
    const totals = { snore_min: 0, talking_alarm_min: 0, ambient_min: 0, muted_min: 0, missing_min: 0, motion_events: 0, alerts: 0, co2_peak: null as number | null }
    for (let t = win.start; t < win.end; t += MIN) {
      if (t > now) {
        buckets.push({ t, label: null, confidence: null, rms_dbfs: null, motion_count: null, co2_ppm: null, lux: null })
        continue
      }
      const p = nodePoint(node, t, MIN, now)
      const e = envAt(t)
      const conf = p.label === "snore" ? p.p_snore : p.label === "talking_alarm" ? p.p_talking_alarm : p.label === "ambient" ? round(1 - (p.p_snore ?? 0) - (p.p_talking_alarm ?? 0), 3) : null
      buckets.push({ t, label: p.label, confidence: conf, rms_dbfs: p.rms_dbfs, motion_count: p.motion_count, co2_ppm: e.co2_ppm, lux: e.lux })
      if (p.label === null) totals.missing_min++
      else if (p.label === "muted") totals.muted_min++
      else totals[`${p.label}_min`]++
      if ((p.motion_count ?? 0) >= 3) totals.motion_events++
      totals.co2_peak = Math.max(totals.co2_peak ?? 0, e.co2_ppm ?? 0)
    }
    const events = allEvents(win.start, Math.min(win.end, now), now).filter((e) => e.node_id === node.node_id)
    totals.alerts = events.filter((e) => e.type === "sound_alert" && e.telegram === "sent").length
    return { node_id: node.node_id, date: win.date, start: win.start, end: win.end, buckets, events, totals }
  }

  async events({ limit = 200, since }: { limit?: number; since?: number }) {
    const now = Date.now()
    return allEvents(since ?? now - 36 * HOUR, now, now).slice(0, limit)
  }

  async ackEvent(id: string) {
    const now = Date.now()
    const st = store()
    st.acks[id] = new Date(now).toISOString()
    return allEvents(now - 48 * HOUR, now, now).find((e) => e.id === id) ?? null
  }

  async devices(): Promise<DevicesReport> {
    const now = Date.now()
    const st = store()
    const nodes = NODES.map((n) => nodeLive(n, now))
    const delivery: DeliveryStats[] = NODES.map((n) => {
      const boot = lastBoot(n, now)
      const pk = Math.floor((now - boot) / WINDOW_MS)
      const r = (k: number, f: number) => Math.floor(pk * f * (0.8 + hash(k, n.seed) * 0.4))
      const perMin: number[] = []
      for (let i = 29; i >= 0; i--) {
        const m0 = Math.floor(now / MIN) * MIN - i * MIN
        const down = inIntervals(st.wifiDown[n.node_id], m0 + 30000, now)
        const last = st.wifiDown[n.node_id]?.at(-1)
        const replay = last?.end && m0 <= last.end && last.end < m0 + MIN ? Math.min(120, Math.floor((last.end - last.start) / WINDOW_MS)) : 0
        perMin.push(down ? 0 : 30 + replay - (hash(m0 / MIN, n.seed) < 0.1 ? 1 : 0))
      }
      return {
        node_id: n.node_id,
        packets_received: pk,
        duplicates_dropped: r(1, 0.004),
        out_of_order: r(2, 0.0008),
        malformed_rejected: r(3, 0.0002),
        retries: r(4, 0.011),
        acks_sent: pk,
        ack_latency_p50_ms: Math.round(31 + hash(5, n.seed) * 14),
        ack_latency_p95_ms: Math.round(96 + hash(6, n.seed) * 60),
        store_forward_replayed: (st.replayed[n.node_id] ?? 0) + r(7, 0.002),
        seq_gaps: n.kind === "physical" ? 0 : 1,
        last_boot: new Date(boot).toISOString(),
        packets_per_min: perMin,
      }
    })
    return { now: new Date(now).toISOString(), nodes, delivery, system: systemStatus(now, allEvents(now - 6 * HOUR, now, now)) }
  }

  async scenario(s: Scenario) {
    const now = Date.now()
    const st = store()
    const node = "node_id" in s ? NODES.find((n) => n.node_id === s.node_id) : undefined
    switch (s.kind) {
      case "reset":
        g.__sgStore = freshStore()
        return
      case "trigger_snore":
        if (!node) return
        st.forced.push({ node_id: node.node_id, cls: "snore", start: now, end: now + 60_000 })
        return
      case "trigger_alert": {
        if (!node) return
        st.forced.push({ node_id: node.node_id, cls: "talking_alarm", start: now, end: now + 8000 })
        const muted = isMuted(node, now, now)
        const cooldown = now - (st.lastAlertAt[node.node_id] ?? 0) < 10 * MIN
        const netDown = !!openInterval(st.internetDown)
        const raise = !muted && !cooldown
        if (raise) st.lastAlertAt[node.node_id] = now
        st.extraEvents.push({
          id: `ev-demo-${Math.floor(now / 1000)}-${node.node_id.slice(-2)}`,
          ts: new Date(now + 4000).toISOString(), // 2 windows x 2 s
          node_id: node.node_id,
          type: "sound_alert",
          label: "talking_alarm",
          confidence: round(0.86 + Math.random() * 0.1, 2),
          detail: muted
            ? "Node muted: inference disabled, no action"
            : cooldown
              ? "p(talking_alarm) ≥ 0.80 for 2 windows · within 10 min cooldown"
              : "p(talking_alarm) ≥ 0.80 for 2 consecutive windows",
          telegram: muted ? "suppressed_muted" : cooldown ? "suppressed_cooldown" : netDown ? "queued" : "sent",
          servo: raise ? "raised" : "none",
          acked_at: null,
        })
        return
      }
      case "set_mute": {
        if (!node) return
        const list = (st.mute[node.node_id] ??= [])
        const open = openInterval(list)
        if (s.muted && !open) list.push({ start: now, end: null })
        if (!s.muted && open) open.end = now
        st.extraEvents.push(sysEvent(now, node.node_id, s.muted ? "mute_on" : "mute_off", s.muted ? "Physical mute switch ON: mic power cut, no inference" : "Mute switch OFF: inference resumed"))
        return
      }
      case "node_wifi": {
        if (!node) return
        const list = (st.wifiDown[node.node_id] ??= [])
        const open = openInterval(list)
        if (!s.up && !open) {
          list.push({ start: now, end: null })
          st.extraEvents.push(sysEvent(now, node.node_id, "node_offline", "No packets for > 10 s · node buffering to RAM ring (max 120 records)"))
        }
        if (s.up && open) {
          open.end = now
          const buffered = Math.min(120, Math.floor((now - open.start) / WINDOW_MS))
          const lost = Math.max(0, Math.floor((now - open.start) / WINDOW_MS) - 120)
          st.replayed[node.node_id] = (st.replayed[node.node_id] ?? 0) + buffered
          st.extraEvents.push(sysEvent(now, node.node_id, "node_online", `Reconnected · replaying ${buffered} buffered records (QoS1 + app ACK)${lost ? ` · ${lost} records overwritten, gap logged` : " · no data lost"}`))
        }
        return
      }
      case "internet": {
        const open = openInterval(st.internetDown)
        if (!s.up && !open) {
          st.internetDown.push({ start: now, end: null })
          st.extraEvents.push(sysEvent(now, null, "internet_down", "Uplink lost · ThingSpeak + Telegram queued in SQLite; local dashboard and servo continue"))
        }
        if (s.up && open) {
          open.end = now
          for (const e of st.extraEvents) if (e.telegram === "queued") e.telegram = "sent"
          st.extraEvents.push(sysEvent(now, null, "internet_up", "Uplink restored · draining cloud backlog at 15 s/channel rate limit"))
        }
        return
      }
    }
  }
}

function sysEvent(now: number, node_id: string | null, label: string, detail: string): SgEvent {
  return {
    id: `sys-${label}-${Math.floor(now / 1000)}-${node_id?.slice(-2) ?? "gw"}`,
    ts: new Date(now).toISOString(),
    node_id,
    type: "system",
    label,
    confidence: null,
    detail,
    telegram: "not_applicable",
    servo: "none",
    acked_at: null,
  }
}

/** Exposed for the SQLite seeder. */
export const __mockInternals = { NODES, envAt, nodePoint, WINDOW_MS, classAt, scoresFor, rmsFor, motionCount }

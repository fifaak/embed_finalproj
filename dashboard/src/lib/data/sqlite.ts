/**
 * Real data source: reads the gateway SQLite database written by the Pi's MQTT
 * receiver (schema in db/schema.sql). Uses Node's built-in `node:sqlite`
 * (Node >= 22.13), so there is no native module to compile on the Pi.
 *
 *   DATA_SOURCE=sqlite SQLITE_PATH=/var/lib/sleepguardian/gateway.db npm start
 */
import { DatabaseSync } from "node:sqlite"
import type {
  DataSource,
  DeliveryStats,
  DevicesReport,
  EnvPoint,
  HardwareComponent,
  History,
  LiveSnapshot,
  NightBucket,
  NightReport,
  NodeLive,
  NodePoint,
  Range,
  RawNodeLog,
  SgEvent,
  SoundClass,
  SystemStatus,
} from "@/lib/types"
import { HOUR, MIN, localMidnight, nightWindow } from "@/lib/time"

type Row = Record<string, unknown>
const num = (v: unknown) => (v === null || v === undefined ? null : Number(v))
const r1 = (v: unknown, d = 1) => (v === null || v === undefined ? null : Math.round(Number(v) * 10 ** d) / 10 ** d)

const RANGE_CFG: Record<Range, { span: number; step: number }> = {
  "15m": { span: 15 * MIN, step: 10_000 },
  "1h": { span: HOUR, step: 30_000 },
  "6h": { span: 6 * HOUR, step: 2 * MIN },
  "24h": { span: 24 * HOUR, step: 5 * MIN },
}

function majority(r: Row): SoundClass | null {
  const s = Number(r.n_snore ?? 0)
  const t = Number(r.n_talk ?? 0)
  const a = Number(r.n_amb ?? 0)
  const n = s + t + a
  if (!n) return null
  if (t > 0 && t >= n * 0.2) return "talking_alarm"
  return s >= a ? "snore" : "ambient"
}

function toEvent(r: Row): SgEvent {
  return {
    id: String(r.id),
    ts: new Date(Number(r.ts)).toISOString(),
    node_id: (r.node_id as string) ?? null,
    type: r.type as SgEvent["type"],
    label: String(r.label),
    confidence: num(r.confidence),
    detail: String(r.detail ?? ""),
    telegram: (r.telegram as SgEvent["telegram"]) ?? "not_applicable",
    servo: (r.servo as SgEvent["servo"]) ?? "none",
    acked_at: r.acked_at ? new Date(Number(r.acked_at)).toISOString() : null,
  }
}

export class SqliteSource implements DataSource {
  readonly kind = "sqlite" as const
  private db: DatabaseSync

  constructor(path = process.env.SQLITE_PATH ?? "./data/gateway.db") {
    this.db = new DatabaseSync(path)
    this.db.exec("PRAGMA busy_timeout = 2000;")
  }

  private all(sql: string, ...params: (string | number | null)[]) {
    return this.db.prepare(sql).all(...params) as Row[]
  }
  private get(sql: string, ...params: (string | number | null)[]) {
    return this.db.prepare(sql).get(...params) as Row | undefined
  }

  private state(): Record<string, string> {
    return Object.fromEntries(this.all("SELECT key, value FROM gateway_state").map((r) => [r.key, r.value]))
  }

  private nodes(now: number): NodeLive[] {
    return this.all("SELECT * FROM nodes ORDER BY node_id").map((n) => {
      const last = this.get(
        "SELECT * FROM node_telemetry WHERE node_id = ? ORDER BY ts DESC LIMIT 1",
        n.node_id as string
      )
      const lastSeen = Number(n.last_seen ?? last?.ts ?? 0)
      const age = now - lastSeen
      const status = age < 6000 ? "online" : age < 30000 ? "stale" : "offline"
      const muted = !!Number(n.muted ?? last?.muted ?? 0)
      const mc = this.get(
        "SELECT COALESCE(SUM(motion_count),0) c FROM node_telemetry WHERE node_id = ? AND ts > ?",
        n.node_id as string,
        now - MIN
      )
      const bootId = String(n.boot_id ?? last?.boot_id ?? "")
      const deliv = bootId
        ? this.get(
            "SELECT COUNT(*) n, MIN(seq) mn, MAX(seq) mx FROM node_telemetry WHERE node_id = ? AND boot_id = ?",
            n.node_id as string,
            bootId
          )
        : undefined
      const expected = deliv && Number(deliv.n) > 0 ? Number(deliv.mx) - Number(deliv.mn) + 1 : 0
      const deliveryPct = expected > 0 ? Math.round((10000 * Number(deliv!.n)) / expected) / 100 : null
      const p = last
        ? { snore: Number(last.p_snore ?? 0), talking_alarm: Number(last.p_talking_alarm ?? 0), ambient: Number(last.p_ambient ?? 0) }
        : null
      return {
        node_id: String(n.node_id),
        label: String(n.label),
        kind: n.kind as NodeLive["kind"],
        status,
        muted,
        last_seen: new Date(lastSeen).toISOString(),
        boot_id: String(n.boot_id ?? last?.boot_id ?? "—"),
        seq: Number(n.last_seq ?? last?.seq ?? 0),
        fw_version: String(n.fw_version ?? "?"),
        model_version: String(n.model_version ?? "?"),
        rssi_dbm: n.rssi_dbm != null && Number(n.rssi_dbm) > -120 ? Number(n.rssi_dbm) : null,
        uptime_s: n.boot_ts ? Math.floor((now - Number(n.boot_ts)) / 1000) : 0,
        free_heap_kb: num(n.free_heap_kb),
        backlog: Number(n.backlog ?? 0),
        presence: last ? !!Number(last.presence ?? 0) : false,
        delivery_pct: deliveryPct,
        sound:
          last && !muted && last.label && p && status !== "offline"
            ? {
                label: last.label as SoundClass,
                scores: p,
                rms_dbfs: Number(last.rms_dbfs ?? 0),
                low_confidence: Math.max(p.snore, p.talking_alarm, p.ambient) < 0.7,
              }
            : null,
        motion:
          last && status !== "offline"
            ? {
                ax: Number(last.ax ?? 0),
                ay: Number(last.ay ?? 0),
                az: Number(last.az ?? 0),
                motion_count_1m: Number(mc?.c ?? 0),
                rms_g: Number(last.motion_rms_g ?? 0),
              }
            : null,
      }
    })
  }

  private system(now: number, nodes: NodeLive[]): SystemStatus {
    const s = this.state()
    const q = (target: string) =>
      Number(this.get("SELECT COUNT(*) c FROM uplink_queue WHERE target = ? AND sent_ts IS NULL", target)?.c ?? 0)
    const lastSent = (target: string) => {
      const r = this.get("SELECT MAX(sent_ts) t FROM uplink_queue WHERE target = ?", target)
      return r?.t ? new Date(Number(r.t)).toISOString() : null
    }
    const today = localMidnight(now)
    const rows = Number(this.get("SELECT COUNT(*) c FROM node_telemetry WHERE ts >= ?", today)?.c ?? 0)
    const pages = this.get("PRAGMA page_count") as Row
    const psize = this.get("PRAGMA page_size") as Row
    const c = this.get(
      `SELECT COALESCE(SUM(packets_received),0) committed, COALESCE(SUM(duplicates_dropped),0) dup,
              COALESCE(SUM(malformed_rejected),0) rej, COALESCE(SUM(acks_sent),0) acks FROM delivery_counters`
    ) ?? {}
    const sent = (target: string) => Number(this.get("SELECT COUNT(*) c FROM uplink_queue WHERE target = ? AND sent_ts IS NOT NULL", target)?.c ?? 0)
    return {
      gateway_online: true,
      data_source: "sqlite",
      pipeline: {
        rx: Number(c.committed ?? 0) + Number(c.dup ?? 0) + Number(c.rej ?? 0),
        committed: Number(c.committed ?? 0),
        duplicates: Number(c.dup ?? 0),
        rejected: Number(c.rej ?? 0),
        acks: Number(c.acks ?? 0),
      },
      cloud_mode: {
        thingspeak: s.cloud_mode ?? "unconfigured",
        telegram: s.notify_mode ?? "unconfigured",
      },
      cloud_sent: {
        thingspeak: sent("thingspeak"),
        telegram: sent("discord") + sent("telegram") + sent("smtp"),
      },
      broker: {
        connected: s.broker_connected === "1",
        clients: Number(s.broker_clients ?? nodes.filter((n) => n.status !== "offline").length),
      },
      cloud: {
        connected: s.cloud_connected === "1",
        queue_depth: q("thingspeak"),
        last_push: lastSent("thingspeak"),
        interval_s: 20,
      },
      telegram: {
        reachable: s.telegram_reachable === "1",
        queued: q("discord") + q("telegram") + q("smtp"),
        last_sent: lastSent("discord") ?? lastSent("telegram") ?? lastSent("smtp"),
      },
      flag: {
        state: s.flag_state === "raised" ? "raised" : "down",
        since: s.flag_since ? new Date(Number(s.flag_since)).toISOString() : new Date(now).toISOString(),
        event_id: s.flag_event_id ?? null,
      },
      db: {
        rows_today: rows,
        size_mb: Math.round((Number(pages?.page_count ?? 0) * Number(psize?.page_size ?? 4096)) / 1e5) / 10,
        wal: true,
      },
    }
  }

  async live(): Promise<LiveSnapshot> {
    const now = Date.now()
    const env = this.get("SELECT * FROM gateway_env ORDER BY ts DESC LIMIT 1")
    const nodes = this.nodes(now)
    const open = this.get("SELECT COUNT(*) c FROM events WHERE type='sound_alert' AND servo='raised' AND acked_at IS NULL")
    const recent_packets = this.all("SELECT t.*, n.kind FROM node_telemetry t JOIN nodes n USING (node_id) ORDER BY t.received_ts DESC LIMIT 8").map((r) => ({
      node_id: String(r.node_id),
      boot_id: String(r.boot_id),
      seq: Number(r.seq),
      rx_ts: new Date(Number(r.received_ts)).toISOString(),
      label: (r.label as SoundClass) ?? null,
      conf: r.label ? Math.max(Number(r.p_snore ?? 0), Number(r.p_talking_alarm ?? 0), Number(r.p_ambient ?? 0)) : null,
      rms_db: num(r.rms_dbfs),
      simulated: r.kind === "simulator",
    }))
    return {
      now: new Date(now).toISOString(),
      recent_packets,
      env: {
        ts: new Date(Number(env?.ts ?? now)).toISOString(),
        temp_c: num(env?.temp_c),
        rh_pct: num(env?.rh_pct),
        pressure_hpa: num(env?.pressure_hpa),
        lux: num(env?.lux),
        co2_ppm: num(env?.eco2_ppm ?? env?.co2_ppm),
        tvoc_ppb: num(env?.tvoc_ppb),
        aqi: num(env?.aqi),
      },
      nodes,
      system: this.system(now, nodes),
      open_alerts: Number(open?.c ?? 0),
    }
  }

  private nodeBuckets(nodeId: string, from: number, to: number, step: number) {
    const rows = this.all(
      `SELECT (ts / ?) * ? AS b, AVG(rms_dbfs) rms, AVG(p_snore) ps, AVG(p_talking_alarm) pt,
              SUM(label='snore') n_snore, SUM(label='talking_alarm') n_talk, SUM(label='ambient') n_amb,
              SUM(muted) n_muted, COUNT(*) n, SUM(motion_count) mc
         FROM node_telemetry WHERE node_id = ? AND ts >= ? AND ts < ? GROUP BY b`,
      step, step, nodeId, from, to
    )
    return new Map(rows.map((r) => [Number(r.b), r]))
  }

  async history(range: Range): Promise<History> {
    const now = Date.now()
    const { span, step } = RANGE_CFG[range]
    const start = Math.floor((now - span) / step) * step
    const envRows = new Map(
      this.all(
        `SELECT (ts / ?) * ? AS b, AVG(temp_c) temp_c, AVG(rh_pct) rh_pct, AVG(pressure_hpa) pressure_hpa,
                AVG(lux) lux, AVG(COALESCE(eco2_ppm, co2_ppm)) co2_ppm, AVG(tvoc_ppb) tvoc_ppb FROM gateway_env WHERE ts >= ? GROUP BY b`,
        step, step, start
      ).map((r) => [Number(r.b), r])
    )
    const nodeIds = this.all("SELECT node_id FROM nodes ORDER BY node_id").map((r) => String(r.node_id))
    const nb = Object.fromEntries(nodeIds.map((id) => [id, this.nodeBuckets(id, start, now + 1, step)]))
    const env: EnvPoint[] = []
    const nodes: Record<string, NodePoint[]> = Object.fromEntries(nodeIds.map((id) => [id, []]))
    for (let t = start; t <= now; t += step) {
      const e = envRows.get(t)
      env.push({
        t,
        temp_c: r1(e?.temp_c, 2),
        rh_pct: r1(e?.rh_pct),
        pressure_hpa: r1(e?.pressure_hpa),
        lux: r1(e?.lux),
        co2_ppm: e?.co2_ppm != null ? Math.round(Number(e.co2_ppm)) : null,
        tvoc_ppb: e?.tvoc_ppb != null ? Math.round(Number(e.tvoc_ppb)) : null,
      })
      for (const id of nodeIds) {
        const r = nb[id].get(t)
        const allMuted = r && Number(r.n_muted) === Number(r.n)
        nodes[id].push({
          t,
          rms_dbfs: r && !allMuted ? r1(r.rms) : null,
          p_snore: r && !allMuted ? r1(r.ps, 3) : null,
          p_talking_alarm: r && !allMuted ? r1(r.pt, 3) : null,
          label: !r ? null : allMuted ? "muted" : majority(r),
          motion_count: r ? Number(r.mc ?? 0) : null,
        })
      }
    }
    return { range, step_s: step / 1000, env, nodes }
  }

  async night(nodeId: string, date?: string): Promise<NightReport> {
    const now = Date.now()
    const win = nightWindow(now, date)
    const nb = this.nodeBuckets(nodeId, win.start, win.end, MIN)
    const envRows = new Map(
      this.all(
        "SELECT (ts / 60000) * 60000 b, AVG(COALESCE(eco2_ppm, co2_ppm)) co2, AVG(lux) lux FROM gateway_env WHERE ts >= ? AND ts < ? GROUP BY b",
        win.start, win.end
      ).map((r) => [Number(r.b), r])
    )
    const totals = { snore_min: 0, talking_alarm_min: 0, ambient_min: 0, muted_min: 0, missing_min: 0, motion_events: 0, alerts: 0, co2_peak: null as number | null }
    const buckets: NightBucket[] = []
    for (let t = win.start; t < win.end; t += MIN) {
      const r = nb.get(t)
      const e = envRows.get(t)
      const allMuted = r && Number(r.n_muted) === Number(r.n)
      const label = !r ? null : allMuted ? "muted" : majority(r)
      const conf = r && label === "snore" ? r1(r.ps, 3) : r && label === "talking_alarm" ? r1(r.pt, 3) : r && label === "ambient" ? r1(1 - Number(r.ps) - Number(r.pt), 3) : null
      buckets.push({ t, label, confidence: conf, rms_dbfs: r && !allMuted ? r1(r.rms) : null, motion_count: r ? Number(r.mc ?? 0) : null, co2_ppm: e ? Math.round(Number(e.co2)) : null, lux: r1(e?.lux) })
      if (t <= now) {
        if (label === null) totals.missing_min++
        else if (label === "muted") totals.muted_min++
        else totals[`${label}_min`]++
      }
      if (r && Number(r.mc) >= 3) totals.motion_events++
      if (e) totals.co2_peak = Math.max(totals.co2_peak ?? 0, Math.round(Number(e.co2)))
    }
    const events = this.all("SELECT * FROM events WHERE node_id = ? AND ts >= ? AND ts < ? ORDER BY ts DESC", nodeId, win.start, win.end).map(toEvent)
    totals.alerts = events.filter((e) => e.type === "sound_alert" && e.telegram === "sent").length
    return { node_id: nodeId, date: win.date, start: win.start, end: win.end, buckets, events, totals }
  }

  async events({ limit = 200, since }: { limit?: number; since?: number }) {
    return this.all("SELECT * FROM events WHERE ts >= ? ORDER BY ts DESC LIMIT ?", since ?? Date.now() - 36 * HOUR, limit).map(toEvent)
  }

  /** Marks the event acknowledged; the gateway policy service lowers the flag when it sees no open alert. */
  async ackEvent(id: string) {
    this.db.prepare("UPDATE events SET acked_at = ? WHERE id = ? AND acked_at IS NULL").run(Date.now(), id)
    const r = this.get("SELECT * FROM events WHERE id = ?", id)
    return r ? toEvent(r) : null
  }

  async devices(): Promise<DevicesReport> {
    const now = Date.now()
    const nodes = this.nodes(now)
    const minuteStart = Math.floor(now / MIN) * MIN - 29 * MIN
    const delivery: DeliveryStats[] = nodes.map((n) => {
      const c = this.get("SELECT * FROM delivery_counters WHERE node_id = ?", n.node_id) ?? {}
      const pm = new Map(
        this.all(
          "SELECT (received_ts / 60000) * 60000 b, COUNT(*) c FROM node_telemetry WHERE node_id = ? AND received_ts >= ? GROUP BY b",
          n.node_id, minuteStart
        ).map((r) => [Number(r.b), Number(r.c)])
      )
      const boot = this.get("SELECT boot_ts FROM nodes WHERE node_id = ?", n.node_id)
      return {
        node_id: n.node_id,
        packets_received: Number(c.packets_received ?? 0),
        duplicates_dropped: Number(c.duplicates_dropped ?? 0),
        out_of_order: Number(c.out_of_order ?? 0),
        malformed_rejected: Number(c.malformed_rejected ?? 0),
        retries: Number(c.retries ?? 0),
        acks_sent: Number(c.acks_sent ?? 0),
        ack_latency_p50_ms: Number(c.ack_latency_p50_ms ?? 0),
        ack_latency_p95_ms: Number(c.ack_latency_p95_ms ?? 0),
        store_forward_replayed: Number(c.store_forward_replayed ?? 0),
        seq_gaps: Number(c.seq_gaps ?? 0),
        last_boot: new Date(Number(boot?.boot_ts ?? now)).toISOString(),
        packets_per_min: Array.from({ length: 30 }, (_, i) => pm.get(minuteStart + i * MIN) ?? 0),
      }
    })
    const s = this.state()
    const primary = nodes.find((n) => n.kind === "physical") ?? nodes[0]
    const nodeOnline = primary?.status === "online"
    let hw: Record<string, string> = {}
    if (primary && s[`hw:${primary.node_id}`]) {
      try {
        hw = JSON.parse(s[`hw:${primary.node_id}`]) as Record<string, string>
      } catch {
        hw = {}
      }
    }
    const mapHw = (key: string, fallbackOk = false): { status: HardwareComponent["status"]; detail: string } => {
      if (!nodeOnline) return { status: "offline", detail: "ESP32-S3 ออฟไลน์" }
      const v = hw[key]
      if (v === "ok") return { status: "working", detail: "ตรวจพบและทำงานปกติ" }
      if (v === "muted") return { status: "muted", detail: "ปิดไมค์อยู่ (สวิตช์ Mute)" }
      if (v === "direct_pwm") return { status: "working", detail: "ใช้ขา GPIO 2 PWM ตรง" }
      if (v === "ready") return { status: "ready", detail: "พร้อมรับสัญญาณดิจิทัล" }
      if (v === "unavailable") return { status: "unavailable", detail: "ไม่พบบนบัส I²C / ยังไม่ได้ต่อสาย" }
      return fallbackOk
        ? { status: "working", detail: "ทำงานปกติ" }
        : { status: "unavailable", detail: "ยังไม่พบข้อมูลอุปกรณ์ (แฟลชเฟิร์มแวร์ล่าสุด)" }
    }

    const hardware: HardwareComponent[] = [
      {
        id: "esp32-s3",
        name: "ESP32-S3 N16R8",
        role: "ไมโครคอนโทรลเลอร์หลัก + Edge AI + FreeRTOS",
        bus: "USB / Wi-Fi",
        status: nodeOnline ? "working" : "offline",
        detail: nodeOnline
          ? `ออนไลน์ · RAM ว่าง ${primary?.free_heap_kb ?? "—"} KB · seq ${primary?.seq ?? 0}`
          : primary ? `ออฟไลน์ (พบล่าสุด seq ${primary.seq})` : "ยังไม่เคยเชื่อมต่อ",
      },
      { id: "inmp441", name: "INMP441", role: "ไมโครโฟนดิจิทัล I²S (L/R→GND, ช่องซ้าย)", bus: "I²S · SD15/SCK16/WS17", ...mapHw("inmp441", !!primary?.sound) },
      { id: "mpu6050", name: "MPU-6050 IMU", role: "ตรวจจับแรงสั่น/ขยับตัว (AD0→3.3V)", bus: "I²C 0x69 · GPIO2/1", ...mapHw("mpu6050") },
      { id: "max30102", name: "MAX30102 (HW-058)", role: "เซนเซอร์ชีพจร/แสงอินฟราเรด (Optical)", bus: "I²C 0x57 · GPIO2/1", ...mapHw("max30102") },
      { id: "bh1750", name: "BH1750", role: "วัดความสว่างในห้อง (ADDR→GND)", bus: "I²C 0x23 · GPIO2/1", ...mapHw("bh1750") },
      { id: "ds3231", name: "DS3231 RTC", role: "นาฬิกาเวลาจริง (เก็บเวลาแม้ไฟดับ)", bus: "I²C 0x68 · GPIO2/1", ...mapHw("ds3231") },
      { id: "at24c32", name: "AT24C32 EEPROM", role: "หน่วยความจำบนโมดูล RTC (ลัด A0→0x56)", bus: "I²C 0x56 · GPIO2/1", ...mapHw("at24c32") },
      { id: "ens160", name: "ENS160", role: "วัดคุณภาพอากาศ eCO₂ / TVOC (เสริม)", bus: "I²C 0x53 · GPIO2/1", ...mapHw("ens160") },
      { id: "aht21", name: "AHT21", role: "วัดอุณหภูมิ/ความชื้น (เสริม)", bus: "I²C 0x38 · GPIO2/1", ...mapHw("aht21") },
      { id: "pca9685", name: "PCA9685", role: "บอร์ดขับ PWM 50 Hz สำหรับเซอร์โว", bus: "I²C 0x40 · GPIO2/1", ...mapHw("pca9685") },
      { id: "sg90", name: "SG90 Flag Servo", role: "แอคชูเอเตอร์ยกธงแจ้งเตือน (0°–70°)", bus: "GPIO 2 (LEDC 50 Hz PWM)", ...mapHw("sg90") },
      { id: "ky004", name: "KY-004 ปุ่ม Mute", role: "ปุ่มปิดไมโครโฟนแบบ Interrupt (E2 / M7)", bus: "GPIO10 · FALLING ISR", ...mapHw("ky004") },
      { id: "ky016", name: "KY-016 RGB LED", role: "ไฟแสดงสถานะระบบ (เขียว/ส้ม/เหลือง/แดง)", bus: "GPIO11/12/13 PWM", ...mapHw("ky016") },
    ]

    const raw_node_logs: RawNodeLog[] = this.all(
      `SELECT received_ts AS ts, node_id, boot_id, seq, label, rms_dbfs,
              p_ambient, p_snore, p_talking_alarm, ax, ay, az,
              motion_count, motion_rms_g, presence, muted, replayed
         FROM node_telemetry
        ORDER BY received_ts DESC
        LIMIT 60`
    ).map((r) => ({
      ts: Number(r.ts),
      node_id: String(r.node_id),
      boot_id: String(r.boot_id),
      seq: Number(r.seq),
      label: (r.label as SoundClass) ?? null,
      rms_dbfs: r1(r.rms_dbfs, 1),
      p_ambient: r1(r.p_ambient, 3),
      p_snore: r1(r.p_snore, 3),
      p_talking_alarm: r1(r.p_talking_alarm, 3),
      ax: r1(r.ax, 3),
      ay: r1(r.ay, 3),
      az: r1(r.az, 3),
      motion_count: num(r.motion_count),
      motion_rms_g: r1(r.motion_rms_g, 3),
      presence: Number(r.presence ?? 0),
      muted: Number(r.muted ?? 0),
      replayed: Number(r.replayed ?? 0),
    }))

    const raw_env_logs: EnvPoint[] = this.all(
      `SELECT ts, temp_c, rh_pct, pressure_hpa, lux, COALESCE(eco2_ppm, co2_ppm) AS co2_ppm, tvoc_ppb
         FROM gateway_env
        ORDER BY ts DESC
        LIMIT 60`
    ).map((r) => ({
      t: Number(r.ts),
      temp_c: r1(r.temp_c, 2),
      rh_pct: r1(r.rh_pct, 1),
      pressure_hpa: r1(r.pressure_hpa, 1),
      lux: r1(r.lux, 1),
      co2_ppm: r.co2_ppm != null ? Math.round(Number(r.co2_ppm)) : null,
      tvoc_ppb: r.tvoc_ppb != null ? Math.round(Number(r.tvoc_ppb)) : null,
    }))

    return {
      now: new Date(now).toISOString(),
      nodes,
      delivery,
      system: this.system(now, nodes),
      hardware,
      raw_node_logs,
      raw_env_logs,
    }
  }
}

import type { NodeStatus, SgEvent, SoundClass } from "@/lib/types"

export const TZ = "Asia/Bangkok"

export const CLASS_META: Record<SoundClass | "muted", { label: string; color: string }> = {
  snore: { label: "เสียงกรน", color: "var(--snore)" },
  talking_alarm: { label: "เสียงพูด / นาฬิกาปลุก", color: "var(--talk)" },
  ambient: { label: "เสียงปกติ", color: "var(--ambient)" },
  muted: { label: "ปิดไมค์", color: "var(--muted-foreground)" },
}

export const NODE_COLORS = ["var(--node-1)", "var(--node-2)", "var(--node-3)"]
export const nodeColor = (i: number) => NODE_COLORS[i % NODE_COLORS.length]
export const shortNode = (id: string | null) => (id ? id.replace(/^(sg-)?node-/, "N") : "Gateway")

const timeFmt = new Intl.DateTimeFormat("th-TH", { timeZone: TZ, hour: "2-digit", minute: "2-digit" })
const timeSecFmt = new Intl.DateTimeFormat("th-TH", { timeZone: TZ, hour: "2-digit", minute: "2-digit", second: "2-digit" })
const dateTimeFmt = new Intl.DateTimeFormat("th-TH", { timeZone: TZ, day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit" })
const dateFmt = new Intl.DateTimeFormat("th-TH", { timeZone: TZ, weekday: "short", day: "numeric", month: "short" })

export const fmtTime = (t: number | string) => timeFmt.format(new Date(t))
export const fmtTimeSec = (t: number | string) => timeSecFmt.format(new Date(t))
export const fmtDateTime = (t: number | string) => dateTimeFmt.format(new Date(t))
export const fmtDate = (t: number | string) => dateFmt.format(new Date(t))

export function ago(iso: string | number | null, now = Date.now()) {
  if (iso === null) return "ยังไม่มีข้อมูล"
  const s = Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000))
  if (s < 5) return "เมื่อสักครู่"
  if (s < 60) return `${s} วิ. ที่แล้ว`
  const m = Math.round(s / 60)
  if (m < 60) return `${m} นาทีที่แล้ว`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h} ชม. ${m % 60} นาทีที่แล้ว`
  return `${Math.floor(h / 24)} วันที่แล้ว`
}

export function duration(sec: number) {
  const d = Math.floor(sec / 86400)
  const h = Math.floor((sec % 86400) / 3600)
  const m = Math.floor((sec % 3600) / 60)
  if (d) return `${d} วัน ${h} ชม.`
  if (h) return `${h} ชม. ${m} น.`
  return `${m} น. ${sec % 60} วิ.`
}

export const STATUS_META: Record<NodeStatus, { label: string; tone: "good" | "warning" | "critical" }> = {
  online: { label: "ออนไลน์", tone: "good" },
  stale: { label: "ข้อมูลค้าง", tone: "warning" },
  offline: { label: "ออฟไลน์", tone: "critical" },
}

export function co2Level(ppm: number | null) {
  if (ppm === null) return { label: "ไม่มีข้อมูล", tone: "muted" as const }
  if (ppm < 1000) return { label: "ดี", tone: "good" as const }
  if (ppm < 1500) return { label: "เริ่มอับ", tone: "warning" as const }
  return { label: "ควรระบายอากาศ", tone: "serious" as const }
}

export const EVENT_TYPE_LABEL: Record<SgEvent["type"], string> = {
  sound_alert: "แจ้งเตือนเสียง",
  snore_marker: "บันทึกเสียงกรน",
  motion: "การเคลื่อนไหว",
  system: "ระบบ",
}

export const TELEGRAM_LABEL: Record<SgEvent["telegram"], string> = {
  sent: "ส่งแล้ว",
  queued: "รอส่ง (ออฟไลน์)",
  suppressed_cooldown: "อยู่ในช่วงคูลดาวน์",
  suppressed_muted: "ปิดไมค์อยู่",
  not_applicable: "—",
}

export const fmtNum = (v: number | null | undefined, d = 0) =>
  v === null || v === undefined ? "—" : v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })

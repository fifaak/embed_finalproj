import type { NodeStatus, SgEvent, SoundClass } from "@/lib/types"

export const TZ = "Asia/Bangkok"

export const CLASS_META: Record<SoundClass | "muted", { label: string; color: string }> = {
  snore: { label: "Snore", color: "var(--snore)" },
  talking_alarm: { label: "Talking / alarm", color: "var(--talk)" },
  ambient: { label: "Ambient", color: "var(--ambient)" },
  muted: { label: "Muted", color: "var(--muted-foreground)" },
}

export const NODE_COLORS = ["var(--node-1)", "var(--node-2)", "var(--node-3)"]
export const nodeColor = (i: number) => NODE_COLORS[i % NODE_COLORS.length]
export const shortNode = (id: string | null) => (id ? id.replace(/^(sg-)?node-/, "N") : "Gateway")

const timeFmt = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, hour: "2-digit", minute: "2-digit" })
const timeSecFmt = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, hour: "2-digit", minute: "2-digit", second: "2-digit" })
const dateTimeFmt = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit" })
const dateFmt = new Intl.DateTimeFormat("en-GB", { timeZone: TZ, weekday: "short", day: "numeric", month: "short" })

export const fmtTime = (t: number | string) => timeFmt.format(new Date(t))
export const fmtTimeSec = (t: number | string) => timeSecFmt.format(new Date(t))
export const fmtDateTime = (t: number | string) => dateTimeFmt.format(new Date(t))
export const fmtDate = (t: number | string) => dateFmt.format(new Date(t))

export function ago(iso: string | number | null, now = Date.now()) {
  if (iso === null) return "never"
  const s = Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000))
  if (s < 5) return "just now"
  if (s < 60) return `${s}s ago`
  const m = Math.round(s / 60)
  if (m < 60) return `${m} min ago`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h} h ${m % 60} min ago`
  return `${Math.floor(h / 24)} d ago`
}

export function duration(sec: number) {
  const d = Math.floor(sec / 86400)
  const h = Math.floor((sec % 86400) / 3600)
  const m = Math.floor((sec % 3600) / 60)
  if (d) return `${d}d ${h}h`
  if (h) return `${h}h ${m}m`
  return `${m}m ${sec % 60}s`
}

export const STATUS_META: Record<NodeStatus, { label: string; tone: "good" | "warning" | "critical" }> = {
  online: { label: "Online", tone: "good" },
  stale: { label: "Stale", tone: "warning" },
  offline: { label: "Offline", tone: "critical" },
}

export function co2Level(ppm: number | null) {
  if (ppm === null) return { label: "No data", tone: "muted" as const }
  if (ppm < 1000) return { label: "Good", tone: "good" as const }
  if (ppm < 1500) return { label: "Stuffy", tone: "warning" as const }
  return { label: "Ventilate", tone: "serious" as const }
}

export const EVENT_TYPE_LABEL: Record<SgEvent["type"], string> = {
  sound_alert: "Sound alert",
  snore_marker: "Snore marker",
  motion: "Motion",
  system: "System",
}

export const TELEGRAM_LABEL: Record<SgEvent["telegram"], string> = {
  sent: "Sent",
  queued: "Queued (offline)",
  suppressed_cooldown: "Cooldown",
  suppressed_muted: "Muted",
  not_applicable: "—",
}

export const fmtNum = (v: number | null | undefined, d = 0) =>
  v === null || v === undefined ? "—" : v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })

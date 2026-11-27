import { AlertTriangle, CheckCircle2, CircleSlash, OctagonAlert, type LucideIcon } from "lucide-react"
import { cn } from "@/lib/utils"

export type Tone = "good" | "warning" | "serious" | "critical" | "muted"

const ICON: Record<Tone, LucideIcon> = {
  good: CheckCircle2,
  warning: AlertTriangle,
  serious: AlertTriangle,
  critical: OctagonAlert,
  muted: CircleSlash,
}
const COLOR: Record<Tone, string> = {
  good: "text-good",
  warning: "text-warning",
  serious: "text-serious",
  critical: "text-critical",
  muted: "text-muted-foreground",
}

/** Status is always icon + label, never color alone. */
export function StatusPill({ tone, children, className }: { tone: Tone; children: React.ReactNode; className?: string }) {
  const Icon = ICON[tone]
  return (
    <span className={cn("inline-flex items-center gap-1 rounded-full border bg-background/40 px-2 py-0.5 text-xs font-medium", className)}>
      <Icon className={cn("size-3.5", COLOR[tone])} aria-hidden />
      {children}
    </span>
  )
}

export function ClassSwatch({ color, className }: { color: string; className?: string }) {
  return <span className={cn("inline-block size-2.5 shrink-0 rounded-[3px]", className)} style={{ background: color }} aria-hidden />
}

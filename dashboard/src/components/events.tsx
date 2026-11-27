"use client"
import { useState } from "react"
import { Activity, BellRing, Check, Flag, Info, Moon, Send, Server } from "lucide-react"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ackEvent } from "@/lib/api"
import { CLASS_META, EVENT_TYPE_LABEL, TELEGRAM_LABEL, ago, fmtDateTime, fmtTimeSec, shortNode } from "@/lib/format"
import type { SgEvent } from "@/lib/types"
import { cn } from "@/lib/utils"

export const EVENT_ICON = {
  sound_alert: BellRing,
  snore_marker: Moon,
  motion: Activity,
  system: Server,
} as const

export function AckButton({ ev, size = "sm" }: { ev: SgEvent; size?: "sm" | "xs" }) {
  const [busy, setBusy] = useState(false)
  if (ev.type !== "sound_alert" || (ev.servo !== "raised" && !ev.acked_at)) return null
  if (ev.acked_at)
    return (
      <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
        <Check className="size-3.5 text-good" /> รับทราบแล้ว {ago(ev.acked_at)}
      </span>
    )
  return (
    <Button
      size={size === "xs" ? "sm" : size}
      variant="outline"
      className={cn("gap-1", size === "xs" && "h-7 px-2 text-xs")}
      disabled={busy}
      onClick={async () => {
        setBusy(true)
        try {
          await ackEvent(ev.id)
          toast.success("รับทราบการแจ้งเตือนแล้ว", { description: ev.servo === "raised" ? "สั่งลดธง SG90 ลงสู่ตำแหน่งปกติแล้ว" : undefined })
        } catch {
          toast.error("ไม่สามารถบันทึกรับทราบได้")
        } finally {
          setBusy(false)
        }
      }}
    >
      <Check className="size-3.5" /> รับทราบ
    </Button>
  )
}

export function EventTitle({ ev }: { ev: SgEvent }) {
  if (ev.type === "sound_alert" || ev.type === "snore_marker") {
    const meta = CLASS_META[ev.label as keyof typeof CLASS_META]
    return (
      <span className="flex items-center gap-1.5">
        <span className="inline-block size-2.5 rounded-[3px]" style={{ background: meta?.color }} />
        {meta?.label ?? ev.label}
      </span>
    )
  }
  return <span>{ev.label.replaceAll("_", " ")}</span>
}

export function EventFeed({ events, limit = 8, compact = false }: { events: SgEvent[]; limit?: number; compact?: boolean }) {
  if (!events.length)
    return (
      <div className="flex flex-col items-center gap-2 py-10 text-center text-sm text-muted-foreground">
        <Info className="size-5" />
        ยังไม่มีเหตุการณ์ แจ้งเตือนจะปรากฏเมื่อตรวจพบเสียงพูด/ปลุก (p ≥ 0.80) ต่อเนื่องตามเกณฑ์
      </div>
    )
  return (
    <ul className="divide-y">
      {events.slice(0, limit).map((ev) => {
        const Icon = EVENT_ICON[ev.type]
        const open = ev.type === "sound_alert" && ev.servo === "raised" && !ev.acked_at
        return (
          <li key={ev.id} className={cn("flex items-start gap-3 first:pt-0 last:pb-0", compact ? "py-2" : "py-3")}>
            <div className={cn("mt-0.5 flex shrink-0 items-center justify-center rounded-lg border", compact ? "size-7" : "size-8", open ? "bg-talk/15" : "bg-muted")}>
              <Icon className="size-4" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm font-medium">
                <EventTitle ev={ev} />
                <Badge variant="secondary" className="font-mono text-[10px]">{shortNode(ev.node_id)}</Badge>
                {ev.confidence != null && <span className="tabular text-xs font-normal text-muted-foreground">{Math.round(ev.confidence * 100)}%</span>}
              </div>
              {!compact && <p className="mt-0.5 line-clamp-2 text-xs text-muted-foreground">{ev.detail}</p>}
              <div className={cn("mt-1 flex flex-wrap items-center gap-3 text-[11px] text-muted-foreground", compact && "mt-0.5")}>
                <span className="tabular">{compact ? fmtTimeSec(ev.ts) : fmtDateTime(ev.ts)}</span>
                {compact && ev.telegram === "sent" && <span className="flex items-center gap-1"><Send className="size-3" /> Discord</span>}
                {!compact && ev.telegram !== "not_applicable" && (
                  <span className="flex items-center gap-1"><Send className="size-3" /> {TELEGRAM_LABEL[ev.telegram]}</span>
                )}
                {!compact && ev.servo === "raised" && <span className="flex items-center gap-1"><Flag className="size-3" /> ยกธงแล้ว</span>}
              </div>
            </div>
            {!compact && <div className="shrink-0"><AckButton ev={ev} size="xs" /></div>}
          </li>
        )
      })}
    </ul>
  )
}

export { EVENT_TYPE_LABEL }

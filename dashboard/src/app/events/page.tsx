"use client"
import { useMemo, useState } from "react"
import { Download, Flag, Search } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Switch } from "@/components/ui/switch"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Skeleton } from "@/components/ui/skeleton"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { AckButton, EVENT_ICON, EventTitle } from "@/components/events"
import { useEvents } from "@/lib/api"
import { sectionCards } from "@/components/page-header"
import { EVENT_TYPE_LABEL, TELEGRAM_LABEL, fmtDateTime, shortNode } from "@/lib/format"
import type { EventType, SgEvent } from "@/lib/types"

const TYPES: (EventType | "all")[] = ["all", "sound_alert", "snore_marker", "motion", "system"]

export default function EventsPage() {
  const { data } = useEvents()
  const [type, setType] = useState<EventType | "all">("all")
  const [node, setNode] = useState("all")
  const [openOnly, setOpenOnly] = useState(false)
  const [q, setQ] = useState("")

  const rows = useMemo(
    () =>
      (data ?? []).filter(
        (e) =>
          (type === "all" || e.type === type) &&
          (node === "all" || (node === "gateway" ? e.node_id === null : e.node_id === node)) &&
          (!openOnly || (e.type === "sound_alert" && e.servo === "raised" && !e.acked_at)) &&
          (!q || `${e.label} ${e.detail} ${e.id}`.toLowerCase().includes(q.toLowerCase()))
      ),
    [data, type, node, openOnly, q]
  )

  const counts = useMemo(() => {
    const c: Record<string, number> = {}
    for (const e of data ?? []) c[e.type] = (c[e.type] ?? 0) + 1
    return c
  }, [data])
  const open = (data ?? []).filter((e) => e.type === "sound_alert" && e.servo === "raised" && !e.acked_at).length
  const sent = (data ?? []).filter((e) => e.telegram === "sent").length

  return (
    <>
      <section className={`${sectionCards} grid-cols-2 md:grid-cols-4`}>
        <Kpi label="Open alerts" value={open} hint="awaiting acknowledge" />
        <Kpi label="Sound alerts (36 h)" value={counts.sound_alert ?? 0} hint={`${sent} Telegram messages sent`} />
        <Kpi label="Snore markers" value={counts.snore_marker ?? 0} hint="informational, no alert" />
        <Kpi label="System events" value={counts.system ?? 0} hint="reboots, outages, mute" />
      </section>

      <Card>
        <CardHeader className="gap-3">
          <div>
            <CardTitle>Event log</CardTitle>
            <CardDescription>Stored in SQLite on the Pi. Telegram sends only the label, time and node ID, with a 10 minute cooldown.</CardDescription>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Select value={type} onValueChange={(v) => setType(v as EventType | "all")}>
              <SelectTrigger className="w-[160px]"><SelectValue /></SelectTrigger>
              <SelectContent>
                {TYPES.map((t) => <SelectItem key={t} value={t}>{t === "all" ? "All types" : EVENT_TYPE_LABEL[t]}</SelectItem>)}
              </SelectContent>
            </Select>
            <Select value={node} onValueChange={setNode}>
              <SelectTrigger className="w-[150px]"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All sources</SelectItem>
                {["sg-node-01", "sg-node-02", "sg-node-03"].map((n) => <SelectItem key={n} value={n}>{n}</SelectItem>)}
                <SelectItem value="gateway">Gateway</SelectItem>
              </SelectContent>
            </Select>
            <div className="relative">
              <Search className="absolute top-2.5 left-2.5 size-4 text-muted-foreground" />
              <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search…" className="w-[180px] pl-8" />
            </div>
            <label className="flex items-center gap-2 text-sm">
              <Switch checked={openOnly} onCheckedChange={setOpenOnly} /> Open only
            </label>
            <Button variant="outline" size="sm" className="ml-auto gap-1.5" onClick={() => downloadCsv(rows)}>
              <Download className="size-4" /> CSV
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {!data ? (
            <Skeleton className="h-96" />
          ) : (
            <div className="max-h-[68vh] overflow-auto rounded-lg border">
              <Table>
                <TableHeader className="sticky top-0 z-10 bg-card">
                  <TableRow>
                    <TableHead className="w-[150px]">Time</TableHead>
                    <TableHead>Source</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Event</TableHead>
                    <TableHead className="text-right">Conf.</TableHead>
                    <TableHead>Telegram</TableHead>
                    <TableHead>Flag</TableHead>
                    <TableHead className="text-right">Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {rows.map((e) => {
                    const Icon = EVENT_ICON[e.type]
                    return (
                      <TableRow key={e.id} className={e.type === "sound_alert" && e.servo === "raised" && !e.acked_at ? "bg-talk/10" : undefined}>
                        <TableCell className="tabular text-xs">{fmtDateTime(e.ts)}</TableCell>
                        <TableCell><Badge variant="secondary" className="font-mono text-[10px]">{shortNode(e.node_id)}</Badge></TableCell>
                        <TableCell><span className="flex items-center gap-1.5 text-xs"><Icon className="size-3.5" />{EVENT_TYPE_LABEL[e.type]}</span></TableCell>
                        <TableCell className="max-w-[380px]">
                          <div className="text-sm font-medium"><EventTitle ev={e} /></div>
                          <div className="truncate text-xs text-muted-foreground" title={e.detail}>{e.detail}</div>
                        </TableCell>
                        <TableCell className="tabular text-right">{e.confidence != null ? `${Math.round(e.confidence * 100)}%` : "—"}</TableCell>
                        <TableCell className="text-xs">{TELEGRAM_LABEL[e.telegram]}</TableCell>
                        <TableCell className="text-xs">{e.servo === "raised" ? <span className="flex items-center gap-1"><Flag className="size-3" />Raised</span> : "—"}</TableCell>
                        <TableCell className="text-right"><AckButton ev={e} size="xs" /></TableCell>
                      </TableRow>
                    )
                  })}
                  {!rows.length && (
                    <TableRow><TableCell colSpan={8} className="py-10 text-center text-muted-foreground">No events match these filters.</TableCell></TableRow>
                  )}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </>
  )
}

function Kpi({ label, value, hint }: { label: string; value: number; hint: string }) {
  return (
    <Card className="gap-1 py-4">
      <CardContent className="px-4">
        <div className="text-xs text-muted-foreground">{label}</div>
        <div className="mt-1 text-3xl font-semibold tracking-tight">{value}</div>
        <div className="text-[11px] text-muted-foreground">{hint}</div>
      </CardContent>
    </Card>
  )
}

function downloadCsv(rows: SgEvent[]) {
  const head = ["id", "ts", "node_id", "type", "label", "confidence", "telegram", "servo", "acked_at", "detail"]
  const esc = (v: unknown) => `"${String(v ?? "").replaceAll('"', '""')}"`
  const csv = [head.join(","), ...rows.map((r) => head.map((h) => esc(r[h as keyof SgEvent])).join(","))].join("\n")
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }))
  const a = document.createElement("a")
  a.href = url
  a.download = `sleepguardian-events-${new Date().toISOString().slice(0, 16)}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

"use client"
import { useMemo, useState } from "react"
import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from "recharts"
import { Info } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Skeleton } from "@/components/ui/skeleton"
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import { ClassBand, ClassLegend, TimeSeries } from "@/components/charts"
import { EventFeed } from "@/components/events"
import { sectionCards } from "@/components/page-header"
import { useLive, useNight } from "@/lib/api"
import { CLASS_META, fmtDate, fmtNum, fmtTime, fmtTimeSec, nodeColor } from "@/lib/format"
import { nightWindow } from "@/lib/time"

export default function NightPage() {
  const { data: live } = useLive()
  const [node, setNode] = useState("node-01")
  const [date, setDate] = useState<string | undefined>(undefined)
  const { data } = useNight(node, date)

  const liveNow = live ? Date.parse(live.now) : null
  const nightsKey = liveNow ? nightWindow(liveNow).date : null
  const nights = useMemo(() => {
    if (!nightsKey) return []
    const now = Date.parse(`${nightsKey}T23:00:00+07:00`)
    const cur = nightWindow(now)
    return Array.from({ length: 7 }, (_, i) => {
      const start = cur.start - i * 24 * 3600_000
      return { value: nightWindow(start + 3600_000).date, label: i === 0 ? `Latest · ${fmtDate(start)}` : fmtDate(start), start }
    })
  }, [nightsKey])

  const nodeIdx = Math.max(0, live?.nodes.findIndex((n) => n.node_id === node) ?? 0)
  const color = nodeColor(nodeIdx)
  const markers = data?.events.filter((e) => e.type === "sound_alert" || e.type === "snore_marker") ?? []
  const span = data ? data.end - data.start : 1
  const recorded = data ? data.buckets.filter((b) => b.label !== null || b.t <= (liveNow ?? 0)).length : 0
  const covered = data ? recorded - data.totals.missing_min : 0

  return (
    <>
      <div className="flex flex-wrap items-center gap-3">
        <Select value={node} onValueChange={setNode}>
          <SelectTrigger className="w-[220px]"><SelectValue /></SelectTrigger>
          <SelectContent>
            {(live?.nodes ?? []).map((n) => (
              <SelectItem key={n.node_id} value={n.node_id}>{n.node_id} · {n.label}</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={date ?? nights[0]?.value} onValueChange={(v) => setDate(v === nights[0]?.value ? undefined : v)}>
          <SelectTrigger className="w-[200px]"><SelectValue /></SelectTrigger>
          <SelectContent>
            {nights.map((n) => <SelectItem key={n.value} value={n.value}>{n.label}</SelectItem>)}
          </SelectContent>
        </Select>
        <span className="text-sm text-muted-foreground">22:00 → 08:00 local time</span>
      </div>

      <section className={`${sectionCards} grid-cols-2 md:grid-cols-3 xl:grid-cols-6`}>
        <Stat label="Snore" value={data ? `${data.totals.snore_min}` : "…"} unit="min" swatch={CLASS_META.snore.color} />
        <Stat label="Talking / alarm" value={data ? `${data.totals.talking_alarm_min}` : "…"} unit="min" swatch={CLASS_META.talking_alarm.color} />
        <Stat label="Alerts sent" value={data ? `${data.totals.alerts}` : "…"} />
        <Stat label="Restless minutes" value={data ? `${data.totals.motion_events}` : "…"} unit="≥3 IMU events" />
        <Stat label="CO₂ peak" value={data ? fmtNum(data.totals.co2_peak) : "…"} unit="ppm" />
        <Stat label="Data coverage" value={data && recorded ? `${Math.round((covered / recorded) * 100)}%` : "…"} unit={data ? `${data.totals.muted_min} min muted` : ""} />
      </section>

      <Card>
        <CardHeader>
          <CardTitle>Sound classes through the night</CardTitle>
          <CardDescription>
            One cell per minute (majority class of the 1 s inference windows). Markers show snore episodes and sound alerts.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-5">
          {!data ? (
            <Skeleton className="h-56" />
          ) : (
            <>
              <div className="relative pt-5">
                <div className="absolute inset-x-0 top-0 h-4">
                  {markers.map((e) => {
                    const x = ((Date.parse(e.ts) - data.start) / span) * 100
                    return (
                      <span
                        key={e.id}
                        title={`${fmtTimeSec(e.ts)} · ${e.type === "sound_alert" ? "Sound alert" : "Snore episode"}`}
                        className="absolute top-0 h-3.5 w-1 -translate-x-1/2 rounded-full ring-2 ring-card"
                        style={{ left: `${x}%`, background: e.type === "sound_alert" ? CLASS_META.talking_alarm.color : CLASS_META.snore.color }}
                      />
                    )
                  })}
                </div>
                <ClassBand points={data.buckets} height={44} showAxis />
              </div>
              <ClassLegend include={["snore", "talking_alarm", "ambient", "muted"]} />

              <div className="grid gap-5 lg:grid-cols-2">
                <div>
                  <h3 className="mb-1 text-sm font-medium">Sound level</h3>
                  <TimeSeries
                    data={data.buckets.map((b) => ({ t: b.t, rms: b.rms_dbfs }))}
                    series={[{ key: "rms", label: "RMS", color }]}
                    unit="dBFS"
                    height={170}
                    domain={[-70, -15]}
                    area
                  />
                </div>
                <div>
                  <h3 className="mb-1 text-sm font-medium">Motion (MPU6050 interrupts per minute)</h3>
                  <MotionBars data={data.buckets.map((b) => ({ t: b.t, motion: b.motion_count }))} color={color} />
                </div>
                <div>
                  <h3 className="mb-1 text-sm font-medium">CO₂</h3>
                  <TimeSeries
                    data={data.buckets.map((b) => ({ t: b.t, co2: b.co2_ppm }))}
                    series={[{ key: "co2", label: "CO₂", color: "var(--node-1)" }]}
                    unit="ppm"
                    height={170}
                    refLines={[{ y: 1000, label: "1000 ppm" }]}
                    area
                  />
                </div>
                <div>
                  <h3 className="mb-1 text-sm font-medium">Light</h3>
                  <TimeSeries
                    data={data.buckets.map((b) => ({ t: b.t, lux: b.lux }))}
                    series={[{ key: "lux", label: "Light", color: "var(--node-1)" }]}
                    unit="lux"
                    height={170}
                    area
                  />
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      <div className="grid gap-3 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Events this night</CardTitle>
            <CardDescription>{data ? `${fmtTime(data.start)} – ${fmtTime(data.end)} · ${data.events.length} events` : "Loading"}</CardDescription>
          </CardHeader>
          <CardContent className="max-h-[520px] overflow-y-auto">{data ? <EventFeed events={data.events} limit={60} /> : <Skeleton className="h-40" />}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Info className="size-4" /> How to read this</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-3 text-sm text-muted-foreground">
            <p>The model recognises sound patterns (snore, talking or alarm, ambient). It does not identify people and is not a medical or sleep-quality diagnosis.</p>
            <p>Sound alerts need p(talking_alarm) ≥ 0.80 for two consecutive windows, the node not muted, and 10 minutes since the last alert.</p>
            <p>Snore episodes are informational markers only. They never trigger Telegram or the flag.</p>
            <p>Hatched cells mean the mute switch was on or no data reached the gateway.</p>
          </CardContent>
        </Card>
      </div>
    </>
  )
}

function Stat({ label, value, unit, swatch }: { label: string; value: string; unit?: string; swatch?: string }) {
  return (
    <Card className="gap-1 py-4">
      <CardContent className="px-4">
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          {swatch && <span className="inline-block size-2.5 rounded-[3px]" style={{ background: swatch }} />}
          {label}
        </div>
        <div className="mt-1 text-2xl font-semibold tracking-tight">{value}</div>
        {unit && <div className="text-[11px] text-muted-foreground">{unit}</div>}
      </CardContent>
    </Card>
  )
}

function MotionBars({ data, color }: { data: { t: number; motion: number | null }[]; color: string }) {
  return (
    <ChartContainer config={{ motion: { label: "Motion events", color } }} className="aspect-auto h-[170px] w-full">
      <BarChart data={data} margin={{ top: 8, right: 12, bottom: 0, left: 0 }} barCategoryGap={0}>
        <CartesianGrid vertical={false} stroke="var(--grid)" />
        <XAxis dataKey="t" tickFormatter={(v) => fmtTime(v)} tickLine={false} axisLine={false} minTickGap={48} tickMargin={8} />
        <YAxis width={44} tickLine={false} axisLine={false} allowDecimals={false} />
        <ChartTooltip
          cursor={{ fill: "var(--muted)" }}
          content={<ChartTooltipContent labelFormatter={(_, p) => (p?.[0]?.payload?.t ? fmtTime(p[0].payload.t as number) : "")} />}
        />
        <Bar dataKey="motion" fill={color} radius={[2, 2, 0, 0]} isAnimationActive={false} />
      </BarChart>
    </ChartContainer>
  )
}

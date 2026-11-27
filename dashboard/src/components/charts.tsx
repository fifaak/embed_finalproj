"use client"
import { useId, useMemo, useRef, useState } from "react"
import { Area, AreaChart, CartesianGrid, Line, LineChart, ReferenceLine, XAxis, YAxis } from "recharts"
import { ChartContainer, ChartLegend, ChartLegendContent, ChartTooltip, ChartTooltipContent, type ChartConfig } from "@/components/ui/chart"
import { CLASS_META, fmtTime, fmtTimeSec } from "@/lib/format"
import type { SoundClass } from "@/lib/types"
import { cn } from "@/lib/utils"

/* ------------------------------------------------------------ sparkline */

export function Sparkline({
  data,
  dataKey,
  color = "var(--node-1)",
  className,
}: {
  data: Record<string, number | null>[]
  dataKey: string
  color?: string
  className?: string
}) {
  const id = `sp-${useId().replace(/:/g, "")}`
  return (
    <ChartContainer config={{ [dataKey]: { label: dataKey, color } }} className={cn("aspect-auto h-10 w-full", className)}>
      <AreaChart data={data} margin={{ top: 2, right: 0, bottom: 0, left: 0 }}>
        <defs>
          <linearGradient id={id} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.28} />
            <stop offset="100%" stopColor={color} stopOpacity={0} />
          </linearGradient>
        </defs>
        <YAxis hide domain={["dataMin", "dataMax"]} />
        <Area dataKey={dataKey} type="monotone" stroke={color} strokeWidth={1.5} fill={`url(#${id})`} isAnimationActive={false} connectNulls={false} />
      </AreaChart>
    </ChartContainer>
  )
}

/* ------------------------------------------------------------ class band */

export interface BandPoint {
  t: number
  label: SoundClass | "muted" | null
  confidence?: number | null
}

/** A continuous timeline band: one cell per bucket, colored by class, hatched for muted / missing. */
export function ClassBand({
  points,
  height = 28,
  showAxis = false,
  className,
  withSeconds = false,
}: {
  points: BandPoint[]
  height?: number
  showAxis?: boolean
  className?: string
  withSeconds?: boolean
}) {
  const [hover, setHover] = useState<number | null>(null)
  const ref = useRef<HTMLDivElement>(null)
  const n = points.length
  // merge consecutive equal labels into runs to keep the DOM light
  const runs = useMemo(() => {
    const out: { start: number; len: number; label: BandPoint["label"] }[] = []
    points.forEach((p, i) => {
      const last = out.at(-1)
      if (last && last.label === p.label) last.len++
      else out.push({ start: i, len: 1, label: p.label })
    })
    return out
  }, [points])

  const onMove = (e: React.PointerEvent) => {
    const r = ref.current?.getBoundingClientRect()
    if (!r || !n) return
    setHover(Math.min(n - 1, Math.max(0, Math.floor(((e.clientX - r.left) / r.width) * n))))
  }
  const hp = hover !== null ? points[hover] : null
  const ticks = useMemo(() => {
    if (!showAxis || !n) return []
    const idx: number[] = []
    points.forEach((p, i) => {
      const [hh, mm] = fmtTime(p.t).split(":").map(Number)
      if (mm === 0 && hh % 2 === 0) idx.push(i)
    })
    return idx.length >= 2 ? idx : [0, n - 1]
  }, [points, n, showAxis])

  return (
    <div className={cn("relative w-full select-none", className)}>
      <div
        ref={ref}
        className="relative flex w-full overflow-hidden rounded-md bg-muted"
        style={{ height }}
        onPointerMove={onMove}
        onPointerLeave={() => setHover(null)}
        role="img"
        aria-label="Sound class timeline"
      >
        {runs.map((r) => (
          <div
            key={r.start}
            className={cn("h-full", (r.label === null || r.label === "muted") && "hatch")}
            style={{
              width: `${(r.len / n) * 100}%`,
              background: r.label && r.label !== "muted" ? CLASS_META[r.label].color : undefined,
            }}
          />
        ))}
        {hover !== null && (
          <div className="pointer-events-none absolute inset-y-0 w-px bg-foreground/70" style={{ left: `${((hover + 0.5) / n) * 100}%` }} />
        )}
      </div>
      {hp && hover !== null && (
        <div
          className="pointer-events-none absolute -top-9 z-10 -translate-x-1/2 whitespace-nowrap rounded-md border bg-popover px-2 py-1 text-xs shadow-md"
          style={{ left: `${Math.min(92, Math.max(8, ((hover + 0.5) / n) * 100))}%` }}
        >
          <span className="tabular text-muted-foreground">{withSeconds ? fmtTimeSec(hp.t) : fmtTime(hp.t)}</span>{" "}
          <span className="font-medium">{hp.label ? CLASS_META[hp.label].label : "No data"}</span>
          {hp.confidence != null && <span className="tabular text-muted-foreground"> · {(hp.confidence * 100).toFixed(0)}%</span>}
        </div>
      )}
      {showAxis && (
        <div className="relative mt-1 h-4 text-[11px] text-muted-foreground tabular">
          {ticks.map((i, k) => (
            <span
              key={k}
              className={cn("absolute", i === 0 ? "" : i >= n - 1 ? "-translate-x-full" : "-translate-x-1/2")}
              style={{ left: `${(i / n) * 100}%` }}
            >
              {fmtTime(points[i].t)}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

export function ClassLegend({ include = ["snore", "talking_alarm", "ambient", "muted"], className }: { include?: (SoundClass | "muted" | "missing")[]; className?: string }) {
  return (
    <div className={cn("flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted-foreground", className)}>
      {include.map((k) => (
        <span key={k} className="flex items-center gap-1.5">
          {k === "muted" || k === "missing" ? (
            <span className="hatch inline-block size-2.5 rounded-[3px] border" />
          ) : (
            <span className="inline-block size-2.5 rounded-[3px]" style={{ background: CLASS_META[k].color }} />
          )}
          {k === "missing" ? "No data" : k === "muted" ? "Muted / no data" : CLASS_META[k].label}
        </span>
      ))}
    </div>
  )
}

/* ------------------------------------------------------------ time series */

export function TimeSeries({
  data,
  series,
  height = 220,
  unit,
  domain,
  refLines = [],
  area = false,
  tickFormat,
  showLegend,
  className,
}: {
  data: Record<string, number | null>[]
  series: { key: string; label: string; color: string }[]
  height?: number
  unit?: string
  domain?: [number | string, number | string]
  refLines?: { y: number; label: string }[]
  area?: boolean
  tickFormat?: (v: number) => string
  showLegend?: boolean
  className?: string
}) {
  const config = Object.fromEntries(series.map((s) => [s.key, { label: s.label, color: s.color }])) satisfies ChartConfig
  const legend = showLegend ?? series.length > 1
  const Chart = area ? AreaChart : LineChart
  const gid = useId().replace(/:/g, "")
  const ticks = useMemo(() => timeTicks(data), [data])
  return (
    <ChartContainer config={config} className={cn("aspect-auto w-full", className)} style={{ height }}>
      <Chart data={data} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
        {area && (
          <defs>
            {series.map((s) => (
              <linearGradient key={s.key} id={`${gid}-${s.key}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={s.color} stopOpacity={0.35} />
                <stop offset="95%" stopColor={s.color} stopOpacity={0.02} />
              </linearGradient>
            ))}
          </defs>
        )}
        <CartesianGrid vertical={false} stroke="var(--grid)" />
        <XAxis
          dataKey="t"
          type="number"
          scale="time"
          domain={["dataMin", "dataMax"]}
          tickFormatter={(v) => fmtTime(v)}
          ticks={ticks}
          tickLine={false}
          axisLine={false}
          minTickGap={24}
          tickMargin={8}
        />
        <YAxis
          width={44}
          tickLine={false}
          axisLine={false}
          domain={domain ?? ["auto", "auto"]}
          tickFormatter={tickFormat ?? ((v: number) => `${Math.round(v * 10) / 10}`)}
          tickCount={5}
        />
        {refLines.map((r) => (
          <ReferenceLine
            key={r.y}
            y={r.y}
            stroke="var(--muted-foreground)"
            strokeDasharray="4 4"
            strokeOpacity={0.6}
            label={{ value: r.label, position: "insideTopRight", fill: "var(--muted-foreground)", fontSize: 11 }}
          />
        ))}
        <ChartTooltip
          cursor={{ stroke: "var(--muted-foreground)", strokeWidth: 1 }}
          content={
            <ChartTooltipContent
              indicator="line"
              labelFormatter={(_, p) => (p?.[0]?.payload?.t ? fmtTimeSec(p[0].payload.t as number) : "")}
              formatter={(value, name, item) => (
                <div className="flex w-full items-center justify-between gap-3">
                  <span className="flex items-center gap-1.5 text-muted-foreground">
                    <span className="h-2.5 w-1 rounded-[2px]" style={{ background: item.color }} />
                    {config[name as string]?.label ?? name}
                  </span>
                  <span className="tabular font-medium text-foreground">
                    {typeof value === "number" ? value.toLocaleString("en-US", { maximumFractionDigits: 1 }) : "—"}
                    {unit ? ` ${unit}` : ""}
                  </span>
                </div>
              )}
            />
          }
        />
        {series.map((s) =>
          area ? (
            <Area
              key={s.key}
              dataKey={s.key}
              type="monotone"
              stroke={s.color}
              strokeWidth={2}
              fill={`url(#${gid}-${s.key})`}
              dot={false}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "var(--card)" }}
              isAnimationActive={false}
              connectNulls={false}
            />
          ) : (
            <Line
              key={s.key}
              dataKey={s.key}
              type="monotone"
              stroke={s.color}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "var(--card)" }}
              isAnimationActive={false}
              connectNulls={false}
            />
          )
        )}
        {legend && <ChartLegend content={<ChartLegendContent />} />}
      </Chart>
    </ChartContainer>
  )
}

/** Ticks on round local-clock times (every 5/10/15/30 min or 1/2/3 h), at most ~7. */
function timeTicks(data: Record<string, number | null>[]) {
  if (data.length < 2) return undefined
  const t0 = data[0].t as number
  const t1 = data[data.length - 1].t as number
  const span = t1 - t0
  const steps = [1, 2, 5, 10, 15, 30, 60, 120, 180, 360].map((m) => m * 60_000)
  const step = steps.find((s) => span / s <= 7) ?? steps[steps.length - 1]
  const offset = 7 * 3600_000 // ICT, so ticks land on local round hours
  const out: number[] = []
  for (let t = Math.ceil((t0 + offset) / step) * step - offset; t <= t1; t += step) out.push(t)
  return out
}

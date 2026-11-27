"use client"
import { useState } from "react"
import { Table2, LineChart as LineIcon } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { TimeSeries } from "@/components/charts"
import { StatusPill } from "@/components/status"
import { useHistory, useLive } from "@/lib/api"
import { co2Level, fmtNum, fmtTime } from "@/lib/format"
import type { EnvPoint, Range } from "@/lib/types"

const METRICS: {
  key: keyof Omit<EnvPoint, "t">
  title: string
  sensor: string
  unit: string
  digits: number
  refLines?: { y: number; label: string }[]
  domain?: [number | string, number | string]
}[] = [
  { key: "co2_ppm", title: "CO₂", sensor: "SCD41", unit: "ppm", digits: 0, refLines: [{ y: 1000, label: "1000 stuffy" }, { y: 1500, label: "1500 poor" }], domain: [400, "auto"] },
  { key: "temp_c", title: "Temperature", sensor: "BME280", unit: "°C", digits: 1 },
  { key: "rh_pct", title: "Relative humidity", sensor: "BME280", unit: "%", digits: 0 },
  { key: "lux", title: "Light", sensor: "BH1750", unit: "lux", digits: 0, domain: [0, "auto"] },
  { key: "pressure_hpa", title: "Pressure", sensor: "BME280", unit: "hPa", digits: 1 },
]

export default function EnvironmentPage() {
  const [range, setRange] = useState<Range>("6h")
  const [view, setView] = useState<"chart" | "table">("chart")
  const { data } = useHistory(range)
  const { data: live } = useLive()
  const co2 = co2Level(live?.env.co2_ppm ?? null)

  return (
    <>
      <div className="flex flex-wrap items-center gap-3">
        <ToggleGroup type="single" variant="outline" value={range} onValueChange={(v) => v && setRange(v as Range)}>
          <ToggleGroupItem value="1h" className="px-3">1 h</ToggleGroupItem>
          <ToggleGroupItem value="6h" className="px-3">6 h</ToggleGroupItem>
          <ToggleGroupItem value="24h" className="px-3">24 h</ToggleGroupItem>
        </ToggleGroup>
        <ToggleGroup type="single" variant="outline" value={view} onValueChange={(v) => v && setView(v as "chart" | "table")}>
          <ToggleGroupItem value="chart" aria-label="Charts"><LineIcon className="size-4" /></ToggleGroupItem>
          <ToggleGroupItem value="table" aria-label="Table"><Table2 className="size-4" /></ToggleGroupItem>
        </ToggleGroup>
        <span className="text-sm text-muted-foreground">
          {data ? `${data.env.length} points · ${data.step_s >= 60 ? `${data.step_s / 60} min` : `${data.step_s} s`} averages from local SQLite` : "Loading"}
        </span>
        <span className="ml-auto"><StatusPill tone={co2.tone}>CO₂ now: {co2.label}</StatusPill></span>
      </div>

      {view === "chart" ? (
        <section className="grid gap-3 lg:grid-cols-2">
          {METRICS.map((m, i) => {
            const v = live?.env[m.key] ?? null
            const vals = data?.env.map((p) => p[m.key]).filter((x): x is number => x !== null) ?? []
            return (
              <Card key={m.key} className={i === 0 ? "lg:col-span-2" : undefined}>
                <CardHeader>
                  <CardDescription>{m.title} · {m.sensor}</CardDescription>
                  <CardTitle className="flex items-baseline gap-1.5 text-2xl font-semibold">
                    {fmtNum(v, m.digits)}<span className="text-sm font-normal text-muted-foreground">{m.unit}</span>
                    {vals.length > 0 && (
                      <span className="ml-3 text-xs font-normal text-muted-foreground tabular">
                        min {fmtNum(Math.min(...vals), m.digits)} · max {fmtNum(Math.max(...vals), m.digits)}
                      </span>
                    )}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {data ? (
                    <TimeSeries
                      data={data.env as unknown as Record<string, number | null>[]}
                      series={[{ key: m.key, label: m.title, color: "var(--node-1)" }]}
                      unit={m.unit}
                      height={i === 0 ? 240 : 190}
                      refLines={m.refLines}
                      domain={m.domain}
                      area
                    />
                  ) : (
                    <Skeleton className="h-48" />
                  )}
                </CardContent>
              </Card>
            )
          })}
        </section>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Gateway readings</CardTitle>
            <CardDescription>Newest first. Empty cells are gaps where no reading was stored.</CardDescription>
          </CardHeader>
          <CardContent className="max-h-[70vh] overflow-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  {METRICS.map((m) => <TableHead key={m.key} className="text-right">{m.title} ({m.unit})</TableHead>)}
                </TableRow>
              </TableHeader>
              <TableBody>
                {[...(data?.env ?? [])].reverse().map((p) => (
                  <TableRow key={p.t}>
                    <TableCell className="tabular">{fmtTime(p.t)}</TableCell>
                    {METRICS.map((m) => <TableCell key={m.key} className="tabular text-right">{fmtNum(p[m.key], m.digits)}</TableCell>)}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}
    </>
  )
}

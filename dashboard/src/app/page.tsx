"use client"
import Link from "next/link"
import {
  ArrowRight,
  CloudUpload,
  Cpu,
  Database,
  Droplets,
  Flag,
  Gauge,
  LayoutDashboard,
  MicOff,
  Radio,
  Sun,
  Thermometer,
  Wind,
  WifiOff,
} from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { ClassBand, ClassLegend, Sparkline, TimeSeries } from "@/components/charts"
import { AckButton, EventFeed } from "@/components/events"
import { StatusPill } from "@/components/status"
import { useEvents, useHistory, useLive } from "@/lib/api"
import { CLASS_META, STATUS_META, ago, co2Level, fmtNum, fmtTimeSec, nodeColor } from "@/lib/format"
import type { LiveSnapshot, NodeLive, NodePoint } from "@/lib/types"
import { cn } from "@/lib/utils"

export default function OverviewPage() {
  const { data: live } = useLive()
  const { data: hist } = useHistory("15m")
  const { data: events } = useEvents()

  if (!live) return <OverviewSkeleton />
  const { system, nodes } = live
  const openAlert = events?.find((e) => e.id === system.flag.event_id)

  return (
    <div className="grid grid-cols-12 gap-3">
      <Pipeline live={live} />

      {/* ---------------- room ---------------- */}
      <Room live={live} history={hist?.env} />

      {/* ---------------- flag servo ---------------- */}
      <Card id="flag" className="col-span-12 gap-2 py-4 lg:col-span-4 xl:col-span-3">
        <CardHeader className="px-5">
          <CardDescription className="flex items-center gap-2"><Flag className="size-4" /> Flag servo · SG90</CardDescription>
          <CardAction>
            <StatusPill tone={system.flag.state === "raised" ? "serious" : "good"}>
              {system.flag.state === "raised" ? "Raised" : "Down"}
            </StatusPill>
          </CardAction>
        </CardHeader>
        <CardContent className="flex items-center gap-4 px-5">
          <FlagGlyph raised={system.flag.state === "raised"} />
          <div className="min-w-0 flex-1 space-y-1">
            <div className="line-clamp-1 text-sm font-medium" title={system.flag.reason}>{system.flag.reason ?? (system.flag.state === "raised" ? "Sound event (AI)" : "Room OK")}</div>
            <div className="text-xs text-muted-foreground tabular">
              {system.flag.angle ?? (system.flag.state === "raised" ? 90 : 0)}° · since {ago(system.flag.since)}
            </div>
            {openAlert ? <AckButton ev={openAlert} size="xs" /> : <div className="text-xs text-muted-foreground">No alert waiting</div>}
          </div>
        </CardContent>
      </Card>


      {/* ---------------- nodes ---------------- */}
      {nodes.map((n, i) => (
        <NodeTile key={n.node_id} node={n} color={nodeColor(i)} history={hist?.nodes[n.node_id]} />
      ))}

      {/* ---------------- trends ---------------- */}
      <Card id="charts" className="col-span-12 gap-3 py-4 xl:col-span-6">
        <CardHeader className="px-5">
          <CardTitle>Last 15 minutes</CardTitle>
                  </CardHeader>
        <CardContent className="flex flex-col gap-3 px-5">
          <TimeSeries
            data={(hist?.env ?? []) as unknown as Record<string, number | null>[]}
            series={[{ key: "co2_ppm", label: "CO₂", color: "var(--node-1)" }]}
            unit="ppm"
            height={96}
            refLines={[{ y: 1000, label: "1000 ppm" }]}
            area
          />
          <div className="grid gap-1.5">
            {nodes.map((n) => (
              <div key={n.node_id} className="grid grid-cols-[56px_1fr] items-center gap-2">
                <span className="font-mono text-[11px] text-muted-foreground">{n.node_id}</span>
                <ClassBand points={hist?.nodes[n.node_id] ?? []} height={12} withSeconds />
              </div>
            ))}
            <ClassLegend className="pl-[64px]" />
          </div>
        </CardContent>
      </Card>

      {/* ---------------- events ---------------- */}
      <Card id="events" className="col-span-12 gap-3 py-4 md:col-span-6 xl:col-span-3">
        <CardHeader className="px-5">
          <CardTitle>Events</CardTitle>
          <CardAction>
            <Button variant="ghost" size="sm" className="h-7 px-2 text-xs" asChild><Link href="/events">View all</Link></Button>
          </CardAction>
        </CardHeader>
        <CardContent className="px-5">{events ? <EventFeed events={events} limit={3} compact /> : <Skeleton className="h-48" />}</CardContent>
      </Card>

      {/* ---------------- packets ---------------- */}
      <Packets live={live} />
    </div>
  )
}

/* ================================================================ pipeline */

function Pipeline({ live }: { live: LiveSnapshot }) {
  const { system, nodes } = live
  const online = nodes.filter((n) => n.status === "online").length
  const p = system.pipeline
  const sim = nodes.filter((n) => n.kind === "simulator").length
  const stages = [
    {
      id: "stage-nodes",
      icon: Cpu,
      title: "Sensor nodes",
      sub: sim ? `${nodes.length - sim} real + ${sim} simulated` : "ESP32-S3, all physical",
      ok: online === nodes.length,
      stats: [
        ["online", `${online}/${nodes.length}`],
        ["simulated", `${sim}`],
      ],
    },
    {
      id: "stage-gw",
      icon: Database,
      title: "Pi 5 gateway",
      sub: "QoS 1 → dedup → SQLite → ACK",
      ok: system.broker.connected,
      stats: [
        ["rx", compact(p.rx)],
        ["commit", compact(p.committed)],
        ["dup", compact(p.duplicates)],
        ["ack", compact(p.acks)],
      ],
    },
    {
      id: "stage-cloud",
      icon: CloudUpload,
      title: "Cloud",
      sub: `ThingSpeak · Telegram (${system.cloud_mode?.thingspeak ?? "TLS"})`,
      ok: system.cloud.connected && system.cloud.queue_depth === 0,
      stats: [
        ["TS sent", compact(system.cloud_sent?.thingspeak ?? null)],
        ["queued", fmtNum(system.cloud.queue_depth + system.telegram.queued)],
        ["TG sent", fmtNum(system.cloud_sent?.telegram ?? null)],
      ],
    },
    {
      id: "stage-dash",
      icon: LayoutDashboard,
      title: "Dashboard",
      sub: `LAN · source: ${system.data_source}`,
      ok: true,
      stats: [
        ["poll", "1 s"],
        ["alerts", `${live.open_alerts}`],
      ],
    },
  ]
  return (
    <Card id="pipeline" className="col-span-12 gap-3 py-4">
      <CardHeader className="px-5">
        <CardTitle>Data pipeline</CardTitle>
        <CardAction className="flex items-center gap-2">
          {sim > 0 && <Badge variant="outline" className="border-dashed">Simulated data</Badge>}
          <StatusPill tone={stages.every((s) => s.ok) ? "good" : "warning"}>{stages.every((s) => s.ok) ? "All stages healthy" : "Check stages"}</StatusPill>
        </CardAction>
      </CardHeader>
      <CardContent className="px-5">
        <ol className="grid grid-cols-1 gap-2 sm:grid-cols-2 xl:grid-cols-4 xl:gap-5">
          {stages.map((s, i) => (
            <li key={s.id} className="relative">
              <div id={s.id} className="flex h-full flex-col gap-2 rounded-lg border bg-surface p-3">
                <div className="flex items-center gap-2">
                  <span className="flex size-7 items-center justify-center rounded-md bg-primary/10 text-primary"><s.icon className="size-4" /></span>
                  <div className="min-w-0">
                    <div className="flex items-center gap-1.5 text-sm font-medium">
                      {s.title}
                      <span className={cn("size-1.5 rounded-full", s.ok ? "bg-good" : "bg-warning")} aria-label={s.ok ? "healthy" : "attention"} />
                    </div>
                    <div className="truncate text-[11px] text-muted-foreground">{s.sub}</div>
                  </div>
                </div>
                <dl className="grid grid-cols-4 gap-x-2">
                  {s.stats.map(([k, v]) => (
                    <div key={k}>
                      <dt className="text-[10px] uppercase tracking-wide text-muted-foreground">{k}</dt>
                      <dd className="tabular truncate text-sm font-semibold">{v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
              {i < stages.length - 1 && (
                <div className="absolute top-1/2 -right-5 z-10 hidden w-5 -translate-y-1/2 items-center xl:flex" aria-hidden>
                  <div className="relative h-px flex-1 bg-border">
                    <span className="flow-dot" />
                  </div>
                  <ArrowRight className="-ml-1.5 size-3 text-muted-foreground" />
                </div>
              )}
            </li>
          ))}
        </ol>
      </CardContent>
    </Card>
  )
}

/* ================================================================ flag glyph */

function FlagGlyph({ raised }: { raised: boolean }) {
  return (
    <svg viewBox="0 0 64 64" className="size-12 shrink-0" role="img" aria-label={raised ? "Flag raised" : "Flag down"}>
      <rect x="4" y="54" width="56" height="6" rx="3" className="fill-muted" />
      <rect x="14" y="8" width="4" height="46" rx="2" className="fill-muted-foreground" />
      <path
        d="M18 10 h26 l-6 8 l6 8 h-26 z"
        fill={raised ? "var(--serious)" : "var(--muted-foreground)"}
        style={{ transform: `translateY(${raised ? 0 : 26}px)`, opacity: raised ? 1 : 0.45, transition: "transform 600ms cubic-bezier(.2,.8,.2,1), opacity 600ms" }}
      />
    </svg>
  )
}

/* ================================================================ room */

function Room({ live, history }: { live: LiveSnapshot; history?: Record<string, number | null>[] | { t: number }[] }) {
  const e = live.env
  const co2 = co2Level(e.co2_ppm)
  const tiles = [
    { k: "co2_ppm", icon: Wind, label: "CO₂", sensor: "SCD41", value: fmtNum(e.co2_ppm), unit: "ppm", extra: <StatusPill tone={co2.tone} className="text-[10px]">{co2.label}</StatusPill> },
    { k: "temp_c", icon: Thermometer, label: "Temperature", sensor: "BME280", value: fmtNum(e.temp_c, 1), unit: "°C" },
    { k: "rh_pct", icon: Droplets, label: "Humidity", sensor: "BME280", value: fmtNum(e.rh_pct, 0), unit: "%" },
    { k: "lux", icon: Sun, label: "Light", sensor: "BH1750", value: fmtNum(e.lux, e.lux !== null && e.lux < 10 ? 1 : 0), unit: "lux" },
    { k: "pressure_hpa", icon: Gauge, label: "Pressure", sensor: "BME280", value: fmtNum(e.pressure_hpa, 1), unit: "hPa" },
  ]
  return (
    <Card id="room" className="col-span-12 gap-0 overflow-hidden py-0 lg:col-span-8 xl:col-span-9">
      <div className="grid h-full grid-cols-2 divide-y sm:grid-cols-3 sm:divide-y-0 lg:grid-cols-5 lg:divide-x">
        {tiles.map((t) => (
          <div key={t.k} className="relative flex flex-col gap-1 px-5 pt-4 pb-0">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <t.icon className="size-3.5" /> {t.label} <span className="hidden text-[10px] opacity-70 2xl:inline">· {t.sensor}</span>
            </div>
            <div className="flex items-baseline gap-1.5">
              <span className="tabular text-2xl font-semibold tracking-tight">{t.value}</span>
              <span className="text-xs text-muted-foreground">{t.unit}</span>
              {t.extra && <span className="ml-auto">{t.extra}</span>}
            </div>
            <div className="-mx-5 mt-auto h-10">{history && <Sparkline data={history as Record<string, number | null>[]} dataKey={t.k} className="h-10" />}</div>
          </div>
        ))}
      </div>
    </Card>
  )
}

/* ================================================================ node tile */

function NodeTile({ node, color, history }: { node: NodeLive; color: string; history?: NodePoint[] }) {
  const st = STATUS_META[node.status]
  const cls = node.sound?.label
  const conf = cls ? node.sound!.scores[cls] : null
  return (
    <Card id={node.node_id.replace(/^sg-/, "")} className="col-span-12 gap-3 py-4 md:col-span-4">
      <CardHeader className="px-5">
        <CardTitle className="flex items-center gap-2 text-sm">
          <span className="inline-block size-2.5 rounded-full" style={{ background: color }} aria-hidden />
          <span className="font-mono">{node.node_id}</span>
          {node.kind === "simulator" ? (
            <Badge variant="outline" className="border-dashed text-[10px] font-normal">Simulated</Badge>
          ) : (
            <Badge variant="outline" className="text-[10px] font-normal">Physical</Badge>
          )}
        </CardTitle>
        <CardAction className="flex items-center gap-1">
          {node.muted && <StatusPill tone="muted"><MicOff className="size-3" /> Muted</StatusPill>}
          <StatusPill tone={st.tone}>{st.label}</StatusPill>
        </CardAction>
      </CardHeader>
      <CardContent className="flex flex-col gap-3 px-5">
        <div className="flex items-center justify-between gap-3">
          {node.status === "offline" ? (
            <div className="flex items-center gap-2 text-lg font-semibold text-muted-foreground"><WifiOff className="size-4" /> No signal</div>
          ) : node.muted ? (
            <div className="flex items-center gap-2 text-lg font-semibold text-muted-foreground"><MicOff className="size-4" /> Mic off</div>
          ) : cls ? (
            <div className="flex items-center gap-2">
              <span className="inline-block size-3.5 rounded-[4px]" style={{ background: CLASS_META[cls].color }} />
              <span className="text-xl font-semibold tracking-tight">{CLASS_META[cls].label}</span>
              <span className="tabular rounded-md bg-muted px-1.5 py-0.5 text-xs font-medium">{Math.round((conf ?? 0) * 100)}%</span>
            </div>
          ) : (
            <span className="text-muted-foreground">—</span>
          )}
          <div className="text-right text-xs text-muted-foreground">
            <div className="tabular font-medium text-foreground">seq {fmtNum(node.seq)}</div>
            <div>{ago(node.last_seen)}</div>
          </div>
        </div>
        <dl className="grid grid-cols-4 gap-2 text-[11px]">
          <Stat k="Level" v={node.sound ? `${node.sound.rms_dbfs.toFixed(1)} dB` : "—"} />
          <Stat k="Motion" v={node.motion ? `${node.motion.motion_count_1m}/min` : "—"} />
          <Stat k="Delivery" v={node.delivery_pct != null ? `${node.delivery_pct}%` : "—"} />
          <Stat k="Backlog" v={`${node.backlog}/120`} />
        </dl>
      </CardContent>
    </Card>
  )
}

const SHORT = { snore: "Snore", talking_alarm: "Talk/alarm", ambient: "Ambient" } as const
const compactFmt = new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 })
function compact(v: number | null) {
  if (v == null) return "—"
  return v >= 10_000 ? compactFmt.format(v) : v.toLocaleString("en-US")
}

function Stat({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <dt className="text-muted-foreground">{k}</dt>
      <dd className="tabular font-medium">{v}</dd>
    </div>
  )
}

/* ================================================================ packets */

function Packets({ live }: { live: LiveSnapshot }) {
  const pk = live.recent_packets.slice(0, 6)
  return (
    <Card id="packets" className="col-span-12 gap-3 py-4 md:col-span-6 xl:col-span-3">
      <CardHeader className="px-5">
        <CardTitle className="flex items-center gap-2">
          Live packets <span className="live-dot size-2 rounded-full bg-good" aria-hidden />
        </CardTitle>
        <CardAction><Radio className="size-4 text-muted-foreground" /></CardAction>
      </CardHeader>
      <CardContent className="px-5">
        <ul className="divide-y text-xs">
          {/* keyed by row position so a poll updates rows in place instead of re-mounting (no blank frame) */}
          {pk.map((p, i) => (
            <li key={i} className="flex items-center gap-2 py-1.5 whitespace-nowrap">
              <span className="font-mono font-medium">{p.node_id.replace(/^(sg-)?node-/, "N")}</span>
              <span className="tabular text-muted-foreground">#{p.seq}</span>
              {p.label && <span className="inline-block size-2 rounded-[2px]" style={{ background: CLASS_META[p.label].color }} />}
              <span className="truncate">{p.label ? SHORT[p.label] : "muted"}</span>
              {p.conf != null && <span className="tabular text-muted-foreground">{Math.round(p.conf * 100)}%</span>}
              <span className="tabular ml-auto text-muted-foreground">{fmtTimeSec(p.rx_ts)}</span>
            </li>
          ))}
          {!pk.length && <li className="py-6 text-center text-muted-foreground">Waiting for packets…</li>}
        </ul>
      </CardContent>
    </Card>
  )
}

function OverviewSkeleton() {
  return (
    <div className="grid grid-cols-12 gap-4">
      <Skeleton className="col-span-9 h-36" />
      <Skeleton className="col-span-3 h-36" />
      <Skeleton className="col-span-12 h-24" />
      {Array.from({ length: 3 }, (_, i) => <Skeleton key={i} className="col-span-4 h-44" />)}
      <Skeleton className="col-span-6 h-64" />
      <Skeleton className="col-span-3 h-64" />
      <Skeleton className="col-span-3 h-64" />
    </div>
  )
}

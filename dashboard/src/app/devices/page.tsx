"use client"
import { ArrowRight, CloudUpload, Cpu, Database, LayoutDashboard, Radio, Send, ShieldCheck } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { TimeSeries } from "@/components/charts"
import { StatusPill, type Tone } from "@/components/status"
import { useDevices } from "@/lib/api"
import { STATUS_META, ago, duration, fmtNum, nodeColor } from "@/lib/format"

export default function DevicesPage() {
  const { data } = useDevices()
  if (!data) return <Skeleton className="h-[70vh]" />
  const { nodes, delivery, system } = data
  const online = nodes.filter((n) => n.status === "online").length
  const backlog = nodes.reduce((s, n) => s + n.backlog, 0)

  const now = Date.parse(data.now)
  const perMin = Array.from({ length: 30 }, (_, i) => {
    const row: Record<string, number | null> = { t: Math.floor(now / 60000) * 60000 - (29 - i) * 60000 }
    for (const d of delivery) row[d.node_id] = d.packets_per_min[i]
    return row
  })

  const pipeline: { icon: typeof Cpu; title: string; sub: string; tone: Tone }[] = [
    { icon: Cpu, title: "ESP32-S3 nodes", sub: `${online}/${nodes.length} online · backlog ${backlog}`, tone: online === nodes.length ? "good" : "warning" },
    { icon: Radio, title: "MQTT QoS 1", sub: `${system.broker.clients} clients`, tone: system.broker.connected ? "good" : "critical" },
    { icon: ShieldCheck, title: "Validate + dedup", sub: "(node, boot, seq) key", tone: "good" },
    { icon: Database, title: "SQLite commit → ACK", sub: `${fmtNum(system.db.rows_today)} rows today`, tone: "good" },
    { icon: LayoutDashboard, title: "Dashboard + flag", sub: `flag ${system.flag.state}`, tone: "good" },
    { icon: CloudUpload, title: "ThingSpeak TLS", sub: `queue ${system.cloud.queue_depth}`, tone: system.cloud.connected ? (system.cloud.queue_depth ? "warning" : "good") : "critical" },
    { icon: Send, title: "Telegram", sub: system.telegram.queued ? `${system.telegram.queued} queued` : "ready", tone: system.telegram.reachable ? "good" : "critical" },
  ]

  return (
    <>
      <Card>
        <CardHeader>
          <CardTitle>Data path</CardTitle>
          <CardDescription>Each record is committed to SQLite before the application ACK. Local actuation and the dashboard keep working when the Internet is down.</CardDescription>
        </CardHeader>
        <CardContent>
          <ol className="flex flex-wrap items-stretch gap-2">
            {pipeline.map((p, i) => (
              <li key={p.title} className="flex items-center gap-2">
                <div className="flex min-w-[150px] flex-col gap-1 rounded-lg border bg-muted/40 p-3">
                  <div className="flex items-center gap-2 text-sm font-medium"><p.icon className="size-4" />{p.title}</div>
                  <StatusPill tone={p.tone} className="w-fit">{p.sub}</StatusPill>
                </div>
                {i < pipeline.length - 1 && <ArrowRight className="size-4 shrink-0 text-muted-foreground" />}
              </li>
            ))}
          </ol>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Node registry</CardTitle>
          <CardDescription>Allow-listed nodes. Status turns stale after 6 s and offline after 30 s without packets.</CardDescription>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Node</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Firmware / model</TableHead>
                <TableHead>boot_id</TableHead>
                <TableHead className="text-right">seq</TableHead>
                <TableHead className="text-right">Uptime</TableHead>
                <TableHead className="text-right">RSSI</TableHead>
                <TableHead className="text-right">Free heap</TableHead>
                <TableHead className="text-right">Backlog</TableHead>
                <TableHead className="text-right">Last seen</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {nodes.map((n, i) => (
                <TableRow key={n.node_id}>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <span className="inline-block size-2.5 rounded-full" style={{ background: nodeColor(i) }} />
                      <span className="font-mono text-sm">{n.node_id}</span>
                      <Badge variant="outline" className="text-[10px] font-normal">{n.kind}</Badge>
                    </div>
                    <div className="pl-4.5 text-xs text-muted-foreground">{n.label}</div>
                  </TableCell>
                  <TableCell>
                    <div className="flex flex-wrap gap-1">
                      <StatusPill tone={STATUS_META[n.status].tone}>{STATUS_META[n.status].label}</StatusPill>
                      {n.muted && <StatusPill tone="muted">Muted</StatusPill>}
                    </div>
                  </TableCell>
                  <TableCell className="text-xs"><div className="font-mono">{n.fw_version}</div><div className="text-muted-foreground">{n.model_version}</div></TableCell>
                  <TableCell className="font-mono text-xs">{n.boot_id}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(n.seq)}</TableCell>
                  <TableCell className="tabular text-right">{duration(n.uptime_s)}</TableCell>
                  <TableCell className="tabular text-right">{n.rssi_dbm != null ? `${n.rssi_dbm} dBm` : "—"}</TableCell>
                  <TableCell className="tabular text-right">{n.free_heap_kb != null ? `${n.free_heap_kb} KB` : "—"}</TableCell>
                  <TableCell className="tabular text-right">{n.backlog}/120</TableCell>
                  <TableCell className="tabular text-right">{ago(n.last_seen)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <div className="grid gap-3 xl:grid-cols-5">
        <Card className="xl:col-span-3">
          <CardHeader>
            <CardTitle>Packets received per minute</CardTitle>
            <CardDescription>Expected 30/min per node (one packet every 2 s). Drops show outages, spikes show store-and-forward replay.</CardDescription>
          </CardHeader>
          <CardContent>
            <TimeSeries
              data={perMin}
              series={delivery.map((d, i) => ({ key: d.node_id, label: d.node_id, color: nodeColor(i) }))}
              unit="pkt"
              height={250}
              domain={[0, "auto"]}
              refLines={[{ y: 30, label: "expected" }]}
            />
          </CardContent>
        </Card>
        <Card className="xl:col-span-2">
          <CardHeader>
            <CardTitle>Gateway</CardTitle>
            <CardDescription>Raspberry Pi 5 · Mosquitto · SQLite (WAL)</CardDescription>
          </CardHeader>
          <CardContent>
            <dl className="grid grid-cols-2 gap-x-4 gap-y-3 text-sm">
              <Item k="Data source" v={system.data_source} />
              <Item k="MQTT clients" v={`${system.broker.clients}`} />
              <Item k="DB rows today" v={fmtNum(system.db.rows_today)} />
              <Item k="DB size" v={`${system.db.size_mb} MB${system.db.wal ? " · WAL" : ""}`} />
              <Item k="ThingSpeak queue" v={`${system.cloud.queue_depth} snapshots`} />
              <Item k="Last cloud push" v={ago(system.cloud.last_push)} />
              <Item k="Cloud interval" v={`${system.cloud.interval_s} s / channel`} />
              <Item k="Telegram queued" v={`${system.telegram.queued}`} />
            </dl>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Reliable delivery (E4)</CardTitle>
          <CardDescription>Counters since each node&apos;s last boot. Duplicates are ACKed again but never inserted twice.</CardDescription>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Node</TableHead>
                <TableHead className="text-right">Received</TableHead>
                <TableHead className="text-right">ACKs sent</TableHead>
                <TableHead className="text-right">Retries</TableHead>
                <TableHead className="text-right">Duplicates dropped</TableHead>
                <TableHead className="text-right">Out of order</TableHead>
                <TableHead className="text-right">Malformed</TableHead>
                <TableHead className="text-right">Replayed (S&amp;F)</TableHead>
                <TableHead className="text-right">Seq gaps</TableHead>
                <TableHead className="text-right">ACK p50 / p95</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {delivery.map((d) => (
                <TableRow key={d.node_id}>
                  <TableCell className="font-mono text-sm">{d.node_id}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.packets_received)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.acks_sent)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.retries)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.duplicates_dropped)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.out_of_order)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.malformed_rejected)}</TableCell>
                  <TableCell className="tabular text-right">{fmtNum(d.store_forward_replayed)}</TableCell>
                  <TableCell className="tabular text-right">{d.seq_gaps}</TableCell>
                  <TableCell className="tabular text-right">{d.ack_latency_p50_ms != null ? `${d.ack_latency_p50_ms} / ${d.ack_latency_p95_ms} ms` : "—"}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </>
  )
}

function Item({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{k}</dt>
      <dd className="tabular font-medium">{v}</dd>
    </div>
  )
}

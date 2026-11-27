"use client"
import { useState } from "react"
import {
  Activity,
  Box,
  CloudUpload,
  Cpu,
  Database,
  Download,
  Droplets,
  Flag,
  Gauge,
  History,
  Info,
  MicOff,
  Send,
  SlidersHorizontal,
  Sun,
  Thermometer,
  UserCheck,
  Volume2,
  WifiOff,
  Wind,
} from "lucide-react"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Switch } from "@/components/ui/switch"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
import { ClassBand, ClassLegend, TimeSeries } from "@/components/charts"
import { AckButton, EventFeed } from "@/components/events"
import { Room3DVisualizer } from "@/components/room-3d"
import { StatusPill, type Tone } from "@/components/status"
import { useEvents, useHistory, useLive } from "@/lib/api"
import { CLASS_META, STATUS_META, ago, co2Level, fmtNum, nodeColor } from "@/lib/format"
import type { LiveSnapshot, NodeLive, Range, SgEvent } from "@/lib/types"

export default function OverviewPage() {
  const [section, setSection] = useState("room")
  const [range, setRange] = useState<Range>("15m")
  const [openOnly, setOpenOnly] = useState(false)
  const [busy, setBusy] = useState(false)

  const { data: live, mutate: mutateLive } = useLive()
  const { data: hist } = useHistory(range)
  const { data: events } = useEvents()

  if (!live) return <OverviewSkeleton />
  const { system, nodes } = live
  const online = nodes.filter((n) => n.status === "online").length
  const openAlert = events?.find((e) => e.id === system.flag.event_id)
  const visibleEvents = (events ?? []).filter(
    (e) => !openOnly || (e.type === "sound_alert" && e.servo === "raised" && !e.acked_at)
  )

  const tsLive = system.cloud_mode?.thingspeak === "live"
  const notifyLive = system.cloud_mode?.telegram === "live"

  async function sendFlag(action: "up" | "down") {
    setBusy(true)
    try {
      const res = await fetch("/api/devices/flag", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action, node_id: nodes[0]?.node_id ?? "node-01" }),
      })
      const j = await res.json()
      if (!res.ok || !j.ok) throw new Error(j.error ?? "ส่งคำสั่งธงไม่สำเร็จ")
      toast.success(action === "up" ? "สั่งยกธง SG90 (70°) แล้ว" : "สั่งลดธง SG90 (0°) แล้ว")
      mutateLive()
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "ส่งคำสั่งธงไม่สำเร็จ")
    } finally {
      setBusy(false)
    }
  }

  async function testDiscord() {
    setBusy(true)
    try {
      const res = await fetch("/api/devices/notify-test", { method: "POST" })
      const j = await res.json()
      if (!res.ok || !j.ok) throw new Error(j.error ?? "ทดสอบ Discord ไม่สำเร็จ")
      toast.success("ส่งข้อความทดสอบเข้า Discord (#sleepguardian-alerts) แล้ว")
      mutateLive()
    } catch (e) {
      toast.error(e instanceof Error ? e.message : "ทดสอบ Discord ไม่สำเร็จ")
    } finally {
      setBusy(false)
    }
  }

  const primaryNodeId = nodes[0]?.node_id ?? "node-01"
  const primarySeries = (hist?.nodes[primaryNodeId] ?? []).map((p) => ({
    t: p.t,
    rms_dbfs: p.rms_dbfs,
    p_alarm: p.p_talking_alarm != null ? Math.round(p.p_talking_alarm * 100) : null,
    p_snore: p.p_snore != null ? Math.round(p.p_snore * 100) : null,
  }))
  const envSeries = (hist?.env ?? []) as unknown as Record<string, number | null>[]

  return (
    <Tabs value={section} onValueChange={setSection} className="flex flex-1 flex-col gap-4">
      {/* ---------------- Minimal Top Tab Switcher + Inline Status ---------------- */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <TabsList className="h-10 p-1">
          <TabsTrigger value="room" className="gap-1.5 px-4 text-xs sm:text-sm">
            <Box className="size-3.5" /> มุมมองห้อง 3 มิติ
          </TabsTrigger>
          <TabsTrigger value="history" className="gap-1.5 px-4 text-xs sm:text-sm">
            <History className="size-3.5" /> กราฟ &amp; ประวัติเหตุการณ์
            {live.open_alerts > 0 && (
              <Badge variant="destructive" className="ml-1 h-4 px-1.5 text-[10px]">
                {live.open_alerts}
              </Badge>
            )}
          </TabsTrigger>
          <TabsTrigger value="actions" className="gap-1.5 px-4 text-xs sm:text-sm">
            <SlidersHorizontal className="size-3.5" /> สั่งการ (Actions)
          </TabsTrigger>
        </TabsList>

        <div className="flex flex-wrap items-center gap-2">
          <StatusPill tone={nodes.length > 0 && online === nodes.length ? "good" : "warning"}>
            ESP32-S3 {online}/{nodes.length}
          </StatusPill>
          <StatusPill tone={system.flag.state === "raised" ? "serious" : "good"}>
            ธง {system.flag.state === "raised" ? "ยกอยู่ 70°" : "ปกติ 0°"}
          </StatusPill>
        </div>
      </div>

      {/* ===================================================================== */}
      {/* TAB 1: 3D ROOM HERO VIEW + COMPACT LIVE TELEMETRY RAIL (Single Screen) */}
      {/* ===================================================================== */}
      <TabsContent value="room" className="mt-0 grid flex-1 grid-cols-12 items-stretch gap-4">
        <div className="col-span-12 flex flex-col lg:col-span-8">
          <Room3DVisualizer live={live} />
        </div>

        <div className="col-span-12 flex flex-col gap-4 lg:col-span-4">
          {nodes.map((n, i) => (
            <NodeCard key={n.node_id} node={n} color={nodeColor(i)} />
          ))}

          <CompactRoomEnvCard live={live} />

          <Card className="gap-2 py-3.5 shadow-xs">
            <CardContent className="flex items-center justify-between gap-3 px-4">
              <div className="flex items-center gap-3">
                <FlagGlyph raised={system.flag.state === "raised"} />
                <div>
                  <div className="text-xs font-semibold">ธงแจ้งเตือน SG90</div>
                  <div className="text-[11px] text-muted-foreground">
                    {system.flag.state === "raised" ? `ยกธงอยู่ (${system.flag.angle ?? 70}°)` : "สภาพห้องปกติ (0°)"}
                  </div>
                </div>
              </div>
              <Button size="sm" variant="outline" className="h-7 text-xs" onClick={() => setSection("actions")}>
                สั่งการ →
              </Button>
            </CardContent>
          </Card>
        </div>
      </TabsContent>

      {/* ===================================================================== */}
      {/* TAB 2: LIVE GRAPHS + EVENT HISTORY & CSV EXPORT                        */}
      {/* ===================================================================== */}
      <TabsContent value="history" className="mt-0 grid grid-cols-12 gap-4">
        <Card className="col-span-12 flex flex-col gap-3 py-4 shadow-xs lg:col-span-8">
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 px-5">
            <div>
              <CardTitle className="flex items-center gap-2 text-base">
                <Activity className="size-4 text-primary" /> กราฟข้อมูลสด
              </CardTitle>
              <CardDescription>ข้อมูลจริงจาก SQLite WAL · สลับดูความมั่นใจ Edge AI หรือสภาพอากาศห้อง</CardDescription>
            </div>
            <ToggleGroup
              type="single"
              variant="outline"
              size="sm"
              value={range}
              onValueChange={(v) => v && setRange(v as Range)}
            >
              <ToggleGroupItem value="15m">15 น.</ToggleGroupItem>
              <ToggleGroupItem value="1h">1 ชม.</ToggleGroupItem>
              <ToggleGroupItem value="24h">24 ชม.</ToggleGroupItem>
            </ToggleGroup>
          </CardHeader>

          <CardContent className="flex flex-1 flex-col gap-3 px-5">
            {online === 0 && (
              <div className="flex items-center justify-between gap-2 rounded-lg border border-warning/30 bg-warning/10 px-3 py-2 text-xs text-muted-foreground">
                <span className="flex items-center gap-2">
                  <Info className="size-3.5 shrink-0 text-warning" />
                  <span>โหนด ESP32-S3 ออฟไลน์ — กำลังแสดงข้อมูลล่าสุดที่บันทึกใน SQLite WAL</span>
                </span>
                {primarySeries.length === 0 && range === "15m" && (
                  <Button size="sm" variant="outline" className="h-6 px-2 text-[11px]" onClick={() => setRange("24h")}>
                    ดูย้อนหลัง 24 ชม.
                  </Button>
                )}
              </div>
            )}

            <Tabs defaultValue="audio" className="flex flex-1 flex-col gap-3">
              <TabsList className="w-fit">
                <TabsTrigger value="audio">เสียง &amp; Edge AI</TabsTrigger>
                <TabsTrigger value="env">สภาพห้อง (eCO₂ / อุณหภูมิ / แสง)</TabsTrigger>
                <TabsTrigger value="band">แถบคลาสเสียงรายโหนด</TabsTrigger>
              </TabsList>

              <TabsContent value="audio" className="flex-1">
                {primarySeries.length > 0 ? (
                  <TimeSeries
                    data={primarySeries}
                    series={[
                      { key: "p_alarm", label: "พูด/ปลุก (%)", color: "var(--talk)" },
                      { key: "p_snore", label: "เสียงกรน (%)", color: "var(--snore)" },
                    ]}
                    unit="%"
                    height={360}
                    domain={[0, 100]}
                    refLines={[{ y: 80, label: "เกณฑ์แจ้งเตือน 80%" }]}
                  />
                ) : (
                  <EmptyChartState
                    message={`ไม่พบข้อมูลเสียงในช่วง ${range === "15m" ? "15 นาที" : range === "1h" ? "1 ชั่วโมง" : "24 ชั่วโมง"} ล่าสุด`}
                    onExpand={range !== "24h" ? () => setRange("24h") : undefined}
                  />
                )}
              </TabsContent>

              <TabsContent value="env" className="flex-1">
                {envSeries.length > 0 ? (
                  <TimeSeries
                    data={envSeries}
                    series={[
                      { key: "co2_ppm", label: "eCO₂ (ppm)", color: "var(--node-1)" },
                      { key: "temp_c", label: "อุณหภูมิ (°C)", color: "var(--node-2)" },
                      { key: "lux", label: "แสง (lux)", color: "var(--node-3)" },
                    ]}
                    unit=""
                    height={360}
                    refLines={[{ y: 1000, label: "เกณฑ์ eCO₂ 1000 ppm" }]}
                  />
                ) : (
                  <EmptyChartState message="ยังไม่มีข้อมูลสภาพแวดล้อมจาก ENS160 / AHT21 / BH1750 ในช่วงเวลานี้" />
                )}
              </TabsContent>

              <TabsContent value="band" className="grid gap-3 py-2">
                {nodes.map((n) => (
                  <div key={n.node_id} className="grid grid-cols-[68px_1fr] items-center gap-2">
                    <span className="font-mono text-xs text-muted-foreground">{n.node_id}</span>
                    <ClassBand points={hist?.nodes[n.node_id] ?? []} height={24} withSeconds={range === "15m"} />
                  </div>
                ))}
                <ClassLegend className="pt-1 pl-[76px]" />
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>

        <Card id="events" className="col-span-12 flex flex-col gap-3 py-4 shadow-xs lg:col-span-4">
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 px-4">
            <div>
              <CardTitle className="text-base">ประวัติเหตุการณ์ &amp; การแจ้งเตือน</CardTitle>
              <CardDescription className="text-xs">SQLite · Discord (คูลดาวน์ 10 น.)</CardDescription>
            </div>
            <div className="flex items-center gap-2">
              <label className="flex items-center gap-1.5 text-[11px] text-muted-foreground">
                <Switch checked={openOnly} onCheckedChange={setOpenOnly} /> ค้างรับทราบ
              </label>
              <Button
                variant="outline"
                size="sm"
                className="h-7 gap-1 px-2 text-xs"
                onClick={() => downloadEventsCsv(visibleEvents)}
              >
                <Download className="size-3" /> CSV
              </Button>
            </div>
          </CardHeader>
          <CardContent className="max-h-[460px] flex-1 overflow-y-auto px-4">
            {events ? <EventFeed events={visibleEvents} limit={35} /> : <Skeleton className="h-64" />}
          </CardContent>
        </Card>
      </TabsContent>

      {/* ===================================================================== */}
      {/* TAB 3: ACTIONS & SYSTEM CONTROLS (SG90 Servo, Discord, Cloud Status)   */}
      {/* ===================================================================== */}
      <TabsContent value="actions" className="mt-0 grid grid-cols-12 gap-4">
        {/* Physical Actuator Control (M2 / M4) */}
        <Card className="col-span-12 flex flex-col justify-between gap-4 py-5 shadow-xs md:col-span-6 lg:col-span-4">
          <CardHeader className="px-5">
            <CardTitle className="flex items-center gap-2 text-base">
              <Flag className="size-4 text-primary" /> ควบคุมธงแจ้งเตือน SG90
            </CardTitle>
            <CardDescription>แอคชูเอเตอร์ยกธงแบบเงียบ (0°–70°) · ทำงานได้แม้ไร้เน็ต (M2/M4)</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4 px-5">
            <div className="flex items-center gap-4 rounded-xl border bg-muted/25 p-4">
              <FlagGlyph raised={system.flag.state === "raised"} />
              <div className="space-y-1">
                <StatusPill tone={system.flag.state === "raised" ? "serious" : "good"}>
                  {system.flag.state === "raised" ? "ยกธงอยู่ (70°)" : "ปกติ (0°)"}
                </StatusPill>
                <div className="text-xs font-medium">
                  {system.flag.reason ?? (system.flag.state === "raised" ? "ตรวจพบเสียงแจ้งเตือน (AI)" : "สภาพห้องปกติ")}
                </div>
                <div className="text-[11px] text-muted-foreground">อัปเดตเมื่อ {ago(system.flag.since)}</div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2.5">
              <Button disabled={busy} onClick={() => sendFlag("up")}>
                <Flag className="mr-1.5 size-4" /> ยกธง 70°
              </Button>
              <Button variant="outline" disabled={busy} onClick={() => sendFlag("down")}>
                ลดธง 0°
              </Button>
            </div>
            {openAlert && <AckButton ev={openAlert} size="sm" />}
          </CardContent>
        </Card>

        {/* Discord Notification Test */}
        <Card className="col-span-12 flex flex-col justify-between gap-4 py-5 shadow-xs md:col-span-6 lg:col-span-4">
          <CardHeader className="px-5">
            <CardTitle className="flex items-center gap-2 text-base">
              <Send className="size-4 text-primary" /> แจ้งเตือน Discord Bot
            </CardTitle>
            <CardDescription>ส่ง Embed แจ้งเตือนเข้าห้อง #sleepguardian-alerts (คูลดาวน์ 10 น.)</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4 px-5">
            <div className="space-y-2 rounded-xl border bg-muted/25 p-4 text-xs">
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">สถานะการเชื่อมต่อ</span>
                <StatusPill tone={!notifyLive ? "muted" : system.telegram.reachable ? "good" : "critical"}>
                  {!notifyLive ? "ยังไม่ตั้งค่า" : system.telegram.reachable ? "พร้อมใช้งาน" : "ขัดข้อง"}
                </StatusPill>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">ส่งสำเร็จทั้งหมด</span>
                <span className="tabular font-semibold">{fmtNum(system.cloud_sent?.telegram ?? 0)} ข้อความ</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">คิวรอส่ง</span>
                <span className="tabular font-semibold">{system.telegram.queued}</span>
              </div>
            </div>

            <Button variant="secondary" disabled={busy || !notifyLive} onClick={testDiscord}>
              <Send className="mr-1.5 size-4" /> ทดสอบส่งข้อความเข้า Discord
            </Button>
          </CardContent>
        </Card>

        {/* System & Cloud Health Summary */}
        <Card className="col-span-12 flex flex-col gap-3 py-5 shadow-xs lg:col-span-4">
          <CardHeader className="px-5">
            <CardTitle className="flex items-center gap-2 text-base">
              <CloudUpload className="size-4 text-primary" /> สถานะระบบ &amp; คลาวด์
            </CardTitle>
            <CardDescription>สรุปการเชื่อมต่อ ESP32-S3, SQLite WAL และ ThingSpeak TLS</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-2.5 px-5">
            <StatusRow
              icon={Cpu}
              label="ESP32-S3"
              value={`ออนไลน์ ${online}/${nodes.length}`}
              tone={nodes.length > 0 && online === nodes.length ? "good" : "warning"}
            />
            <StatusRow
              icon={Database}
              label="MQTT → SQLite WAL"
              value={`ACK ${fmtNum(system.pipeline.acks)}`}
              tone={system.broker.connected ? "good" : "critical"}
            />
            <StatusRow
              icon={CloudUpload}
              label="ThingSpeak TLS (:8883)"
              value={tsLive ? `ส่งแล้ว ${fmtNum(system.cloud_sent?.thingspeak ?? 0)}` : "ยังไม่ตั้งค่า"}
              tone={!tsLive ? "muted" : system.cloud.connected ? "good" : "critical"}
            />
            <StatusRow
              icon={Send}
              label="Discord Bot API"
              value={notifyLive ? `พร้อม (${fmtNum(system.cloud_sent?.telegram ?? 0)})` : "ยังไม่ตั้งค่า"}
              tone={!notifyLive ? "muted" : system.telegram.reachable ? "good" : "critical"}
            />
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  )
}

function StatusRow({ icon: Icon, label, value, tone }: { icon: typeof Cpu; label: string; value: string; tone: Tone }) {
  return (
    <div className="flex items-center justify-between rounded-lg border bg-muted/25 px-3 py-2.5 text-xs">
      <span className="flex items-center gap-2 font-medium">
        <Icon className="size-3.5 text-muted-foreground" />
        {label}
      </span>
      <StatusPill tone={tone} className="text-[10px]">
        {value}
      </StatusPill>
    </div>
  )
}

function CompactRoomEnvCard({ live }: { live: LiveSnapshot }) {
  const e = live.env
  const co2 = co2Level(e.co2_ppm)
  const items = [
    { icon: Wind, label: "eCO₂", value: fmtNum(e.co2_ppm), unit: "ppm", pill: co2.label, tone: co2.tone },
    { icon: Gauge, label: "TVOC", value: fmtNum(e.tvoc_ppb ?? null, 0), unit: "ppb" },
    { icon: Thermometer, label: "อุณหภูมิ", value: fmtNum(e.temp_c, 1), unit: "°C" },
    { icon: Droplets, label: "ความชื้น", value: fmtNum(e.rh_pct, 0), unit: "%" },
    { icon: Sun, label: "ความสว่าง", value: fmtNum(e.lux, e.lux !== null && e.lux < 10 ? 1 : 0), unit: "lux" },
  ]
  return (
    <Card className="gap-2 py-4 shadow-xs">
      <CardHeader className="px-4 pb-1">
        <CardTitle className="text-xs font-semibold text-muted-foreground">สภาพแวดล้อมห้อง (I²C)</CardTitle>
      </CardHeader>
      <CardContent className="grid grid-cols-2 gap-2 px-4">
        {items.map((it) => (
          <div key={it.label} className="rounded-lg border bg-muted/20 px-3 py-2">
            <div className="flex items-center justify-between text-[11px] text-muted-foreground">
              <span className="flex items-center gap-1">
                <it.icon className="size-3" /> {it.label}
              </span>
              {it.pill && (
                <StatusPill tone={it.tone!} className="px-1.5 py-0 text-[9px]">
                  {it.pill}
                </StatusPill>
              )}
            </div>
            <div className="mt-0.5 flex items-baseline gap-1">
              <span className="tabular text-base font-semibold">{it.value}</span>
              <span className="text-[10px] text-muted-foreground">{it.unit}</span>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}

function NodeCard({ node, color }: { node: NodeLive; color: string }) {
  const st = STATUS_META[node.status]
  const cls = node.sound?.label
  const conf = cls ? node.sound!.scores[cls] : null
  const rms = node.sound?.rms_dbfs ?? null
  const dbPct = rms != null ? Math.max(0, Math.min(100, Math.round(((rms + 90) / 90) * 100))) : 0
  const sAmb = node.sound ? Math.round((node.sound.scores.ambient ?? 0) * 100) : 0
  const sSno = node.sound ? Math.round((node.sound.scores.snore ?? 0) * 100) : 0
  const sAlk = node.sound ? Math.round((node.sound.scores.talking_alarm ?? 0) * 100) : 0

  return (
    <Card className="gap-3 py-4 shadow-xs">
      <CardHeader className="px-4">
        <CardTitle className="flex items-center gap-2 text-sm">
          <span className="inline-block size-2.5 rounded-full" style={{ background: color }} aria-hidden />
          <span className="font-mono">{node.node_id}</span>
          <Badge variant="outline" className="text-[10px] font-normal">
            {node.kind === "simulator" ? "จำลอง" : "ESP32-S3"}
          </Badge>
          {node.presence && (
            <Badge variant="secondary" className="gap-1 text-[10px] font-normal">
              <UserCheck className="size-3" /> พบคน
            </Badge>
          )}
        </CardTitle>
        <CardAction className="flex items-center gap-1">
          {node.muted && (
            <StatusPill tone="muted">
              <MicOff className="size-3" /> ปิดไมค์
            </StatusPill>
          )}
          <StatusPill tone={st.tone}>{st.label}</StatusPill>
        </CardAction>
      </CardHeader>

      <CardContent className="flex flex-col gap-3 px-4">
        <div className="flex items-center justify-between gap-2">
          {node.status === "offline" ? (
            <div className="flex items-center gap-2 text-base font-semibold text-muted-foreground">
              <WifiOff className="size-4" /> ไม่มีสัญญาณ
            </div>
          ) : node.muted ? (
            <div className="flex items-center gap-2 text-base font-semibold text-muted-foreground">
              <MicOff className="size-4" /> ปิดไมโครโฟน
            </div>
          ) : cls ? (
            <div className="flex items-center gap-2">
              <span className="inline-block size-3 rounded-[4px]" style={{ background: CLASS_META[cls].color }} />
              <span className="text-lg font-semibold tracking-tight">{CLASS_META[cls].label}</span>
              <span className="tabular rounded-md bg-muted px-1.5 py-0.5 text-xs font-medium">
                {Math.round((conf ?? 0) * 100)}%
              </span>
            </div>
          ) : (
            <span className="text-muted-foreground">—</span>
          )}
          <div className="text-right text-[11px] text-muted-foreground">
            <div className="tabular font-medium text-foreground">seq {fmtNum(node.seq)}</div>
            <div>{ago(node.last_seen)}</div>
          </div>
        </div>

        <div className="space-y-2 rounded-lg border bg-muted/25 p-2.5">
          <div className="space-y-1">
            <div className="flex items-center justify-between text-[11px]">
              <span className="flex items-center gap-1 text-muted-foreground">
                <Volume2 className="size-3" /> ระดับเสียง (INMP441)
              </span>
              <span className="tabular font-medium">{rms != null ? `${rms.toFixed(1)} dBFS` : "—"}</span>
            </div>
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-muted">
              <div
                className="h-full rounded-full bg-primary transition-all duration-300"
                style={{ width: `${dbPct}%`, opacity: node.status === "offline" ? 0.35 : 1 }}
              />
            </div>
          </div>

          <div className="space-y-1">
            <div className="text-[10px] text-muted-foreground">
              Edge AI (พูด/ปลุก {sAlk}% · กรน {sSno}% · ปกติ {sAmb}%)
            </div>
            <div className="flex h-1.5 w-full overflow-hidden rounded-full bg-muted">
              <div style={{ width: `${sAlk}%`, background: "var(--talk)" }} />
              <div style={{ width: `${sSno}%`, background: "var(--snore)" }} />
              <div style={{ width: `${sAmb}%`, background: "var(--ambient)" }} />
            </div>
          </div>
        </div>

        <dl className="grid grid-cols-3 gap-2 border-t pt-2.5 text-[11px]">
          <Stat k="เคลื่อนไหว" v={node.motion ? `${node.motion.motion_count_1m}/น.` : "—"} />
          <Stat k="อัตราส่งถึง" v={node.delivery_pct != null ? `${node.delivery_pct}%` : "—"} />
          <Stat k="คิวค้างส่ง" v={`${node.backlog}/600`} />
        </dl>
      </CardContent>
    </Card>
  )
}

function EmptyChartState({ message, onExpand }: { message: string; onExpand?: () => void }) {
  return (
    <div className="flex h-[360px] flex-col items-center justify-center gap-2 rounded-lg border border-dashed bg-muted/20 px-4 text-center">
      <p className="text-xs text-muted-foreground">{message}</p>
      {onExpand && (
        <Button size="sm" variant="outline" className="h-7 text-xs" onClick={onExpand}>
          ดูช่วง 24 ชั่วโมงล่าสุด
        </Button>
      )}
    </div>
  )
}

function FlagGlyph({ raised }: { raised: boolean }) {
  return (
    <svg viewBox="0 0 64 64" className="size-10 shrink-0" role="img" aria-label={raised ? "ยกธงอยู่" : "ธงปกติ"}>
      <rect x="4" y="54" width="56" height="6" rx="3" className="fill-muted" />
      <rect x="14" y="8" width="4" height="46" rx="2" className="fill-muted-foreground" />
      <path
        d="M18 10 h26 l-6 8 l6 8 h-26 z"
        fill={raised ? "var(--serious)" : "var(--muted-foreground)"}
        style={{
          transform: `translateY(${raised ? 0 : 26}px)`,
          opacity: raised ? 1 : 0.45,
          transition: "transform 600ms cubic-bezier(.2,.8,.2,1), opacity 600ms",
        }}
      />
    </svg>
  )
}

function Stat({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <dt className="text-muted-foreground">{k}</dt>
      <dd className="tabular font-medium">{v}</dd>
    </div>
  )
}

function downloadEventsCsv(rows: SgEvent[]) {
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

function OverviewSkeleton() {
  return (
    <div className="grid grid-cols-12 gap-4">
      <Skeleton className="col-span-12 h-10" />
      <Skeleton className="col-span-8 h-[500px]" />
      <Skeleton className="col-span-4 h-[500px]" />
    </div>
  )
}

"use client"
import { Activity, CloudUpload, Cpu, Database, Download, LayoutDashboard, Radio, Send, ShieldCheck } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { TimeSeries } from "@/components/charts"
import { StatusPill, type Tone } from "@/components/status"
import { useDevices } from "@/lib/api"
import { CLASS_META, STATUS_META, ago, duration, fmtNum, fmtTimeSec, nodeColor } from "@/lib/format"
import type { HardwareComponent, RawNodeLog } from "@/lib/types"

export default function DevicesPage() {
  const { data } = useDevices()
  if (!data) return <Skeleton className="h-[70vh]" />

  const { nodes, delivery, system, hardware = [], raw_node_logs = [], raw_env_logs = [] } = data

  const nodeSeries = [...raw_node_logs].reverse().map((r) => ({
    t: r.ts,
    rms_dbfs: r.rms_dbfs,
    ax: r.ax,
    ay: r.ay,
    az: r.az,
    motion_rms_g: r.motion_rms_g,
    p_talking_alarm: r.p_talking_alarm != null ? Math.round(r.p_talking_alarm * 100) : null,
    p_snore: r.p_snore != null ? Math.round(r.p_snore * 100) : null,
  }))
  const envSeries = [...raw_env_logs].reverse().map((e) => ({
    t: e.t,
    co2_ppm: e.co2_ppm,
    tvoc_ppb: e.tvoc_ppb ?? null,
    temp_c: e.temp_c,
    rh_pct: e.rh_pct,
    lux: e.lux,
  }))

  const online = nodes.filter((n) => n.status === "online").length
  const backlog = nodes.reduce((s, n) => s + n.backlog, 0)
  const tsConfigured = system.cloud_mode?.thingspeak === "live"
  const notifyConfigured = system.cloud_mode?.telegram === "live"

  const now = Date.parse(data.now)
  const perMin = Array.from({ length: 30 }, (_, i) => {
    const row: Record<string, number | null> = { t: Math.floor(now / 60000) * 60000 - (29 - i) * 60000 }
    for (const d of delivery) row[d.node_id] = d.packets_per_min[i]
    return row
  })

  const pipeline: { step: number; icon: typeof Cpu; title: string; sub: string; tone: Tone }[] = [
    {
      step: 1,
      icon: Cpu,
      title: "โหนด ESP32-S3",
      sub: `ออนไลน์ ${online}/${nodes.length} · คิว ${backlog}`,
      tone: nodes.length > 0 && online === nodes.length ? "good" : "warning",
    },
    {
      step: 2,
      icon: Radio,
      title: "MQTT QoS 1",
      sub: `${system.broker.clients} เครื่องเชื่อมต่อ`,
      tone: system.broker.connected ? "good" : "critical",
    },
    {
      step: 3,
      icon: Database,
      title: "กันซ้ำ + Gateway ESP32 ACK",
      sub: `${fmtNum(system.db.rows_today)} แพ็กเก็ตวันนี้`,
      tone: "good",
    },
    {
      step: 4,
      icon: LayoutDashboard,
      title: "แดชบอร์ด + ธง SG90",
      sub: system.flag.state === "raised" ? "ยกธงอยู่ (70°)" : "ธงปกติ (0°)",
      tone: system.flag.state === "raised" ? "warning" : "good",
    },
    {
      step: 5,
      icon: CloudUpload,
      title: "ThingSpeak TLS",
      sub: !tsConfigured ? "ยังไม่ตั้งค่า" : `รอส่ง ${system.cloud.queue_depth}`,
      tone: !tsConfigured ? "muted" : system.cloud.connected ? (system.cloud.queue_depth ? "warning" : "good") : "critical",
    },
    {
      step: 6,
      icon: Send,
      title: "Discord Bot",
      sub: !notifyConfigured ? "ยังไม่ตั้งค่า" : system.telegram.queued ? `รอส่ง ${system.telegram.queued}` : "พร้อมใช้งาน",
      tone: !notifyConfigured ? "muted" : system.telegram.reachable ? "good" : "critical",
    },
  ]

  const hwWorking = hardware.filter((h) => h.status === "working" || h.status === "ready").length
  const hwDown = hardware.filter((h) => h.status === "unavailable" || h.status === "offline").length

  return (
    <Tabs defaultValue="hardware" className="flex flex-1 flex-col gap-4">
      {/* ---------------- Clean Top Tab Bar ---------------- */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <TabsList className="h-10 p-1">
          <TabsTrigger value="hardware" className="gap-1.5 px-4 text-xs sm:text-sm">
            <Cpu className="size-3.5" /> ฮาร์ดแวร์ &amp; เส้นทางข้อมูล
          </TabsTrigger>
          <TabsTrigger value="raw" className="gap-1.5 px-4 text-xs sm:text-sm">
            <Activity className="size-3.5" /> กราฟดิบ &amp; Raw Log
          </TabsTrigger>
          <TabsTrigger value="e4" className="gap-1.5 px-4 text-xs sm:text-sm">
            <ShieldCheck className="size-3.5" /> ความน่าเชื่อถือ E4 &amp; โหนด
          </TabsTrigger>
        </TabsList>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <StatusPill tone="good">ฮาร์ดแวร์ปกติ {hwWorking}/{hardware.length}</StatusPill>
          <StatusPill tone={hwDown > 0 ? "critical" : "muted"}>ไม่พบ/ออฟไลน์ {hwDown}</StatusPill>
        </div>
      </div>

      {/* ===================================================================== */}
      {/* TAB 1: END-TO-END PIPELINE + HARDWARE DIAGNOSTICS TABLE                */}
      {/* ===================================================================== */}
      <TabsContent value="hardware" className="mt-0 flex flex-col gap-4">
        <Card className="py-4 shadow-xs">
          <CardHeader className="px-5 pb-2">
            <CardTitle className="text-base">เส้นทางข้อมูลจริง (End-to-End Pipeline)</CardTitle>
            <CardDescription>
              ทุกแพ็กเก็ตถูกตรวจคีย์ (node, boot, seq) และบันทึกลง SQLite WAL ก่อนตอบ ACK · การยกธงทำงานได้แม้ไม่มีอินเทอร์เน็ต
            </CardDescription>
          </CardHeader>
          <CardContent className="px-5">
            <ol className="grid grid-cols-2 gap-2.5 md:grid-cols-3 xl:grid-cols-6">
              {pipeline.map((p) => (
                <li key={p.title} className="flex flex-col justify-between gap-2 rounded-lg border bg-muted/30 p-3">
                  <div className="flex items-center gap-2 text-xs font-semibold">
                    <span className="flex size-5 shrink-0 items-center justify-center rounded-full bg-background font-mono text-[10px] text-muted-foreground ring-1 ring-border">
                      {p.step}
                    </span>
                    <p.icon className="size-3.5 shrink-0 text-muted-foreground" />
                    <span className="truncate">{p.title}</span>
                  </div>
                  <StatusPill tone={p.tone} className="w-fit text-[10px]">
                    {p.sub}
                  </StatusPill>
                </li>
              ))}
            </ol>
          </CardContent>
        </Card>

        {hardware.length > 0 && (
          <Card className="py-4 shadow-xs">
            <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 px-5 pb-2">
              <div>
                <CardTitle className="text-base">สถานะฮาร์ดแวร์รายชิ้น (Hardware Diagnostics · T06)</CardTitle>
                <CardDescription>
                  ตรวจสอบสถานะจริงของทั้ง {hardware.length} โมดูลบน ESP32-S3 อัปเดตอัตโนมัติทุก 5 วินาทีเมื่อต่อหรือถอดสาย I²C
                </CardDescription>
              </div>
            </CardHeader>
            <CardContent className="overflow-x-auto px-5">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>โมดูล</TableHead>
                    <TableHead>หน้าที่</TableHead>
                    <TableHead>พิน / Address</TableHead>
                    <TableHead>สถานะ</TableHead>
                    <TableHead>รายละเอียด</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {hardware.map((h) => {
                    const badge = hwBadge(h.status)
                    return (
                      <TableRow key={h.id}>
                        <TableCell className="text-sm font-semibold">{h.name}</TableCell>
                        <TableCell className="text-xs text-muted-foreground">{h.role}</TableCell>
                        <TableCell className="font-mono text-xs">{h.bus}</TableCell>
                        <TableCell>
                          <StatusPill tone={badge.tone} className="text-[10px]">
                            {badge.text}
                          </StatusPill>
                        </TableCell>
                        <TableCell className="text-xs text-muted-foreground">{h.detail}</TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        )}
      </TabsContent>

      {/* ===================================================================== */}
      {/* TAB 2: LIVE PER-SENSOR RAW GRAPHS + RAW TELEMETRY LOG TABLES           */}
      {/* ===================================================================== */}
      <TabsContent value="raw" className="mt-0 flex flex-col gap-4">
        <Card className="py-4 shadow-xs">
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 px-5 pb-2">
            <div>
              <CardTitle className="text-base">กราฟสัญญาณดิบรายเซนเซอร์ &amp; Raw Telemetry Log</CardTitle>
              <CardDescription>
                ตรวจสอบค่าดิบจากทุกเซนเซอร์และบอร์ด ESP32-S3 แบบเรียลไทม์ (60 แพ็กเก็ตล่าสุดจาก SQLite WAL)
              </CardDescription>
            </div>
            <Button variant="outline" size="sm" className="gap-1.5" onClick={() => downloadRawCsv(raw_node_logs)}>
              <Download className="size-3.5" /> ส่งออก Raw Log CSV
            </Button>
          </CardHeader>
          <CardContent className="px-5">
            <Tabs defaultValue="graphs" className="gap-4">
              <TabsList>
                <TabsTrigger value="graphs">กราฟสัญญาณรายเซนเซอร์</TabsTrigger>
                <TabsTrigger value="node-log">Raw Log บอร์ด ESP32-S3 ({raw_node_logs.length})</TabsTrigger>
                <TabsTrigger value="env-log">Raw Log สภาพแวดล้อม ({raw_env_logs.length})</TabsTrigger>
              </TabsList>

              <TabsContent value="graphs" className="grid gap-3 lg:grid-cols-2">
                <div className="rounded-lg border bg-card p-3">
                  <div className="mb-1 text-xs font-semibold">INMP441 Mic · ระดับเสียงดิบ (RMS dBFS)</div>
                  <TimeSeries
                    data={nodeSeries}
                    series={[{ key: "rms_dbfs", label: "RMS dBFS", color: "var(--node-1)" }]}
                    unit="dBFS"
                    height={190}
                    domain={[-90, 0]}
                    area
                  />
                </div>
                <div className="rounded-lg border bg-card p-3">
                  <div className="mb-1 text-xs font-semibold">Edge AI (ESP32-S3) · ความมั่นใจคลาสเสียง (%)</div>
                  <TimeSeries
                    data={nodeSeries}
                    series={[
                      { key: "p_talking_alarm", label: "พูด/ปลุก (%)", color: "var(--talk)" },
                      { key: "p_snore", label: "เสียงกรน (%)", color: "var(--snore)" },
                    ]}
                    unit="%"
                    height={190}
                    domain={[0, 100]}
                    refLines={[{ y: 80, label: "เกณฑ์ 80%" }]}
                  />
                </div>
                <div className="rounded-lg border bg-card p-3">
                  <div className="mb-1 text-xs font-semibold">MPU-6050 IMU · ความเร่ง 3 แกน (ax / ay / az ในหน่วย g)</div>
                  <TimeSeries
                    data={nodeSeries}
                    series={[
                      { key: "ax", label: "ax", color: "var(--node-1)" },
                      { key: "ay", label: "ay", color: "var(--node-2)" },
                      { key: "az", label: "az", color: "var(--node-3)" },
                    ]}
                    unit="g"
                    height={190}
                  />
                </div>
                <div className="rounded-lg border bg-card p-3">
                  <div className="mb-1 text-xs font-semibold">ENS160 / AHT21 / BH1750 · ค่าสภาพแวดล้อมดิบ</div>
                  {envSeries.length > 0 ? (
                    <TimeSeries
                      data={envSeries}
                      series={[
                        { key: "co2_ppm", label: "eCO₂ (ppm)", color: "var(--node-1)" },
                        { key: "tvoc_ppb", label: "TVOC (ppb)", color: "var(--node-2)" },
                        { key: "lux", label: "Lux", color: "var(--node-3)" },
                      ]}
                      unit=""
                      height={190}
                    />
                  ) : (
                    <div className="flex h-[190px] items-center justify-center rounded-md border border-dashed text-xs text-muted-foreground">
                      ยังไม่มีข้อมูลจาก ENS160 / AHT21 / BH1750 (ต่อสาย I²C GPIO2/1 เพื่อเริ่มบันทึกค่าจริง)
                    </div>
                  )}
                </div>
              </TabsContent>

              <TabsContent value="node-log">
                <div className="max-h-[460px] overflow-auto rounded-lg border">
                  <Table>
                    <TableHeader className="sticky top-0 z-10 bg-card">
                      <TableRow>
                        <TableHead>เวลา</TableHead>
                        <TableHead>Node</TableHead>
                        <TableHead className="text-right">#seq</TableHead>
                        <TableHead className="text-right">RMS dBFS</TableHead>
                        <TableHead>คลาสเสียง (Amb / Sno / Alm)</TableHead>
                        <TableHead className="text-right">IMU (ax, ay, az)</TableHead>
                        <TableHead className="text-right">Motion</TableHead>
                        <TableHead className="text-right">Presence</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody className="font-mono text-xs">
                      {raw_node_logs.map((r) => (
                        <TableRow key={`${r.node_id}-${r.boot_id}-${r.seq}`}>
                          <TableCell className="tabular">{fmtTimeSec(r.ts)}</TableCell>
                          <TableCell>{r.node_id}</TableCell>
                          <TableCell className="tabular text-right">{r.seq}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(r.rms_dbfs, 1)}</TableCell>
                          <TableCell>
                            <span className="font-sans">{r.label ? CLASS_META[r.label].label : "—"}</span>{" "}
                            <span className="text-muted-foreground">
                              ({r.p_ambient ?? 0}/{r.p_snore ?? 0}/{r.p_talking_alarm ?? 0})
                            </span>
                          </TableCell>
                          <TableCell className="tabular text-right">
                            {r.ax ?? 0}, {r.ay ?? 0}, {r.az ?? 0}
                          </TableCell>
                          <TableCell className="tabular text-right">{r.motion_count ?? 0}</TableCell>
                          <TableCell className="tabular text-right">{r.presence ? "พบคน (1)" : "0"}</TableCell>
                        </TableRow>
                      ))}
                      {!raw_node_logs.length && (
                        <TableRow>
                          <TableCell colSpan={8} className="py-8 text-center font-sans text-muted-foreground">
                            ยังไม่มี Raw Log จาก ESP32-S3
                          </TableCell>
                        </TableRow>
                      )}
                    </TableBody>
                  </Table>
                </div>
              </TabsContent>

              <TabsContent value="env-log">
                <div className="max-h-[460px] overflow-auto rounded-lg border">
                  <Table>
                    <TableHeader className="sticky top-0 z-10 bg-card">
                      <TableRow>
                        <TableHead>เวลา</TableHead>
                        <TableHead className="text-right">eCO₂ (ppm)</TableHead>
                        <TableHead className="text-right">TVOC (ppb)</TableHead>
                        <TableHead className="text-right">อุณหภูมิ (°C)</TableHead>
                        <TableHead className="text-right">ความชื้น (%)</TableHead>
                        <TableHead className="text-right">ความสว่าง (lux)</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody className="font-mono text-xs">
                      {raw_env_logs.map((e) => (
                        <TableRow key={e.t}>
                          <TableCell className="tabular">{fmtTimeSec(e.t)}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(e.co2_ppm)}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(e.tvoc_ppb ?? null)}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(e.temp_c, 2)}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(e.rh_pct, 1)}</TableCell>
                          <TableCell className="tabular text-right">{fmtNum(e.lux, 1)}</TableCell>
                        </TableRow>
                      ))}
                      {!raw_env_logs.length && (
                        <TableRow>
                          <TableCell colSpan={6} className="py-8 text-center font-sans text-muted-foreground">
                            ยังไม่มีข้อมูลจากเซนเซอร์สภาพแวดล้อม I²C
                          </TableCell>
                        </TableRow>
                      )}
                    </TableBody>
                  </Table>
                </div>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </TabsContent>

      {/* ===================================================================== */}
      {/* TAB 3: E4 RELIABLE DELIVERY + PACKET RATE + NODE REGISTRY              */}
      {/* ===================================================================== */}
      <TabsContent value="e4" className="mt-0 grid grid-cols-12 gap-4">
        <Card className="col-span-12 py-4 shadow-xs lg:col-span-8">
          <CardHeader className="px-5 pb-2">
            <CardTitle className="text-base">อัตราการส่งแพ็กเก็ตต่อนาที</CardTitle>
            <CardDescription>
              ค่าคาดหวัง 60 แพ็กเก็ต/นาที ต่อโหนด (1 แพ็กเก็ต/วินาที) · ช่วงตกคือหลุดเชื่อมต่อ ช่วงพุ่งคือส่งย้อนหลัง
            </CardDescription>
          </CardHeader>
          <CardContent className="px-5">
            <TimeSeries
              data={perMin}
              series={delivery.map((d, i) => ({ key: d.node_id, label: d.node_id, color: nodeColor(i) }))}
              unit="pkt"
              height={210}
              domain={[0, "auto"]}
              refLines={[{ y: 60, label: "คาดหวัง 60/น." }]}
            />
          </CardContent>
        </Card>

        <Card className="col-span-12 py-4 shadow-xs lg:col-span-4">
          <CardHeader className="px-5 pb-2">
            <CardTitle className="text-base">เซิร์ฟเวอร์เกตเวย์</CardTitle>
            <CardDescription>Docker Gateway · Mosquitto · SQLite (WAL)</CardDescription>
          </CardHeader>
          <CardContent className="px-5">
            <dl className="grid grid-cols-2 gap-x-4 gap-y-3 text-sm">
              <Item k="แหล่งข้อมูล" v={system.data_source} />
              <Item k="ไคลเอนต์ MQTT" v={`${system.broker.clients}`} />
              <Item k="แถวข้อมูลวันนี้" v={fmtNum(system.db.rows_today)} />
              <Item k="ขนาดฐานข้อมูล" v={`${system.db.size_mb} MB${system.db.wal ? " · WAL" : ""}`} />
              <Item k="ThingSpeak TLS" v={tsConfigured ? `เปิด · รอส่ง ${system.cloud.queue_depth}` : "ยังไม่ตั้งค่า"} />
              <Item k="อัปโหลดล่าสุด" v={tsConfigured ? ago(system.cloud.last_push) : "—"} />
              <Item k="รอบส่งคลาวด์" v={`${system.cloud.interval_s} วิ. / ช่อง`} />
              <Item k="Discord Bot" v={notifyConfigured ? `พร้อม · รอส่ง ${system.telegram.queued}` : "ยังไม่ตั้งค่า"} />
            </dl>
          </CardContent>
        </Card>

        <Card className="col-span-12 py-4 shadow-xs">
          <CardHeader className="px-5 pb-2">
            <CardTitle className="text-base">ความน่าเชื่อถือการส่งข้อมูล (E4) &amp; ทะเบียนโหนด</CardTitle>
            <CardDescription>
              แพ็กเก็ตซ้ำจะได้รับ ACK เดิมโดยไม่บันทึกแถวซ้ำ · โหนดที่อนุญาตจะเปลี่ยนเป็นข้อมูลค้างหลัง 6 วิ. และออฟไลน์หลัง 30 วิ.
            </CardDescription>
          </CardHeader>
          <CardContent className="px-5">
            <Tabs defaultValue="e4-table" className="gap-3">
              <TabsList>
                <TabsTrigger value="e4-table">ตัวนับ E4 Reliable Delivery ({delivery.length})</TabsTrigger>
                <TabsTrigger value="registry">ทะเบียนโหนดเซนเซอร์ ({nodes.length})</TabsTrigger>
              </TabsList>

              <TabsContent value="e4-table" className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>โหนด</TableHead>
                      <TableHead className="text-right">รับเข้า</TableHead>
                      <TableHead className="text-right">ส่ง ACK</TableHead>
                      <TableHead className="text-right">ส่งซ้ำ</TableHead>
                      <TableHead className="text-right">ตัดซ้ำ</TableHead>
                      <TableHead className="text-right">สลับลำดับ</TableHead>
                      <TableHead className="text-right">รูปแบบผิด</TableHead>
                      <TableHead className="text-right">ส่งย้อนหลัง</TableHead>
                      <TableHead className="text-right">ลำดับขาด</TableHead>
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
                        <TableCell className="tabular text-right">
                          {d.ack_latency_p50_ms != null ? `${d.ack_latency_p50_ms} / ${d.ack_latency_p95_ms} ms` : "—"}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TabsContent>

              <TabsContent value="registry" className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>โหนด</TableHead>
                      <TableHead>สถานะ</TableHead>
                      <TableHead>เฟิร์มแวร์ / โมเดล</TableHead>
                      <TableHead>boot_id</TableHead>
                      <TableHead className="text-right">seq</TableHead>
                      <TableHead className="text-right">เวลาทำงาน</TableHead>
                      <TableHead className="text-right">RSSI</TableHead>
                      <TableHead className="text-right">RAM ว่าง</TableHead>
                      <TableHead className="text-right">คิวค้างส่ง</TableHead>
                      <TableHead className="text-right">พบล่าสุด</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {nodes.map((n, i) => (
                      <TableRow key={n.node_id}>
                        <TableCell>
                          <div className="flex items-center gap-2">
                            <span className="inline-block size-2.5 rounded-full" style={{ background: nodeColor(i) }} />
                            <span className="font-mono text-sm">{n.node_id}</span>
                            <Badge variant="outline" className="text-[10px] font-normal">
                              {n.kind}
                            </Badge>
                          </div>
                          <div className="pl-4.5 text-xs text-muted-foreground">{n.label}</div>
                        </TableCell>
                        <TableCell>
                          <div className="flex flex-wrap gap-1">
                            <StatusPill tone={STATUS_META[n.status].tone}>{STATUS_META[n.status].label}</StatusPill>
                            {n.muted && <StatusPill tone="muted">Muted</StatusPill>}
                          </div>
                        </TableCell>
                        <TableCell className="text-xs">
                          <div className="font-mono">{n.fw_version}</div>
                          <div className="text-muted-foreground">{n.model_version}</div>
                        </TableCell>
                        <TableCell className="font-mono text-xs">{n.boot_id}</TableCell>
                        <TableCell className="tabular text-right">{fmtNum(n.seq)}</TableCell>
                        <TableCell className="tabular text-right">{duration(n.uptime_s)}</TableCell>
                        <TableCell className="tabular text-right">{n.rssi_dbm != null ? `${n.rssi_dbm} dBm` : "—"}</TableCell>
                        <TableCell className="tabular text-right">{n.free_heap_kb != null ? `${n.free_heap_kb} KB` : "—"}</TableCell>
                        <TableCell className="tabular text-right">{n.backlog}/600</TableCell>
                        <TableCell className="tabular text-right">{ago(n.last_seen)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  )
}

function hwBadge(status: HardwareComponent["status"]): { text: string; tone: Tone } {
  if (status === "working") return { text: "ทำงานปกติ", tone: "good" }
  if (status === "ready") return { text: "พร้อมใช้งาน", tone: "good" }
  if (status === "muted") return { text: "ปิดไมค์", tone: "muted" }
  if (status === "offline") return { text: "ออฟไลน์", tone: "critical" }
  return { text: "ไม่พบอุปกรณ์", tone: "critical" }
}

function downloadRawCsv(rows: RawNodeLog[]) {
  const head = [
    "ts",
    "node_id",
    "boot_id",
    "seq",
    "label",
    "rms_dbfs",
    "p_ambient",
    "p_snore",
    "p_talking_alarm",
    "ax",
    "ay",
    "az",
    "motion_count",
    "motion_rms_g",
    "presence",
    "muted",
    "replayed",
  ]
  const csv = [head.join(","), ...rows.map((r) => head.map((h) => String(r[h as keyof RawNodeLog] ?? "")).join(","))].join("\n")
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }))
  const a = document.createElement("a")
  a.href = url
  a.download = `sleepguardian-raw-log-${new Date().toISOString().slice(0, 16)}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

function Item({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{k}</dt>
      <dd className="tabular font-medium">{v}</dd>
    </div>
  )
}

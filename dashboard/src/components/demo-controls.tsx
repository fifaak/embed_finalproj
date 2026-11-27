"use client"
import { useState } from "react"
import { FlaskConical, Megaphone, MicOff, RotateCcw, Router, Wifi, WifiOff, Waves } from "lucide-react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Separator } from "@/components/ui/separator"
import { runScenario, useLive } from "@/lib/api"
import type { NodeLive, Scenario } from "@/lib/types"

export function DemoControls({ nodes }: { nodes: NodeLive[] }) {
  const [node, setNode] = useState(nodes[0]?.node_id ?? "node-01")
  const { data } = useLive()
  const current = data?.nodes.find((n) => n.node_id === node)
  const netUp = data?.system.cloud.connected ?? true

  const go = async (s: Scenario, msg: string) => {
    try {
      await runScenario(s)
      toast.success(msg)
    } catch (e) {
      toast.error(String(e))
    }
  }

  return (
    <Sheet>
      <SheetTrigger asChild>
        <Button variant="outline" size="sm" className="gap-1.5">
          <FlaskConical className="size-4" /> <span className="hidden sm:inline">Demo</span>
        </Button>
      </SheetTrigger>
      <SheetContent className="w-full sm:max-w-sm">
        <SheetHeader>
          <SheetTitle>Demo scenarios</SheetTitle>
          <SheetDescription>
            Mock data source only. Each action follows the gateway rules in the implementation guide, so you can rehearse the
            checkpoint video before the hardware is wired.
          </SheetDescription>
        </SheetHeader>
        <div className="flex flex-col gap-4 px-4">
          <div className="grid gap-1.5">
            <span className="text-xs font-medium text-muted-foreground">Target node</span>
            <Select value={node} onValueChange={setNode}>
              <SelectTrigger className="w-full"><SelectValue /></SelectTrigger>
              <SelectContent>
                {nodes.map((n) => (
                  <SelectItem key={n.node_id} value={n.node_id}>{n.node_id} · {n.label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="grid gap-2">
            <Button className="justify-start gap-2" onClick={() => go({ kind: "trigger_alert", node_id: node }, "Talking/alarm sound injected — alert lands after 2 windows")}>
              <Megaphone className="size-4" /> Play talking / alarm sound
            </Button>
            <Button variant="secondary" className="justify-start gap-2" onClick={() => go({ kind: "trigger_snore", node_id: node }, "Snore episode injected for 60 s")}>
              <Waves className="size-4" /> Play snore for 60 s
            </Button>
            <Button variant="secondary" className="justify-start gap-2" onClick={() => go({ kind: "set_mute", node_id: node, muted: !current?.muted }, current?.muted ? "Mute switch OFF" : "Mute switch ON")}>
              <MicOff className="size-4" /> {current?.muted ? "Turn mute switch off" : "Turn mute switch on"}
            </Button>
            <Button variant="secondary" className="justify-start gap-2" onClick={() => go({ kind: "node_wifi", node_id: node, up: current?.status === "offline" || current?.status === "stale" }, current?.status === "online" ? "Node Wi-Fi dropped — buffering to RAM" : "Node reconnected — replaying backlog")}>
              {current?.status === "online" ? <WifiOff className="size-4" /> : <Wifi className="size-4" />}
              {current?.status === "online" ? "Drop node Wi-Fi" : "Restore node Wi-Fi"}
            </Button>
          </div>
          <Separator />
          <div className="grid gap-2">
            <span className="text-xs font-medium text-muted-foreground">Gateway uplink</span>
            <Button variant="secondary" className="justify-start gap-2" onClick={() => go({ kind: "internet", up: !netUp }, netUp ? "Internet down — cloud + Telegram queued" : "Internet restored — draining queue")}>
              <Router className="size-4" /> {netUp ? "Cut Internet (ThingSpeak/Telegram)" : "Restore Internet"}
            </Button>
            <Button variant="ghost" className="justify-start gap-2 text-muted-foreground" onClick={() => go({ kind: "reset" }, "Scenarios reset")}>
              <RotateCcw className="size-4" /> Reset all scenarios
            </Button>
          </div>
        </div>
      </SheetContent>
    </Sheet>
  )
}

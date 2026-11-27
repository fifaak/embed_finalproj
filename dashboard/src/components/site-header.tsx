"use client"
import { usePathname } from "next/navigation"
import { useEffect, useState } from "react"
import { Moon, Sun, WifiOff } from "lucide-react"
import { useTheme } from "next-themes"
import { Button } from "@/components/ui/button"
import { Separator } from "@/components/ui/separator"
import { SidebarTrigger } from "@/components/ui/sidebar"
import { DemoControls } from "@/components/demo-controls"
import { useLive } from "@/lib/api"
import { fmtTimeSec } from "@/lib/format"

const TITLES: Record<string, string> = {
  "/": "Room overview",
  "/night": "Night timeline",
  "/environment": "Environment",
  "/events": "Alerts & events",
  "/devices": "Devices & delivery",
}

export function SiteHeader() {
  const path = usePathname()
  const { data, error } = useLive()
  const { resolvedTheme, setTheme } = useTheme()
  const [now, setNow] = useState<number | null>(null)
  useEffect(() => {
    const first = setTimeout(() => setNow(Date.now()), 0)
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => {
      clearTimeout(first)
      clearInterval(id)
    }
  }, [])

  return (
    <header className="sticky top-0 z-20 flex h-(--header-height) shrink-0 items-center gap-2 border-b bg-background/90 px-4 backdrop-blur md:rounded-t-xl lg:px-6">
      <SidebarTrigger className="-ml-1" />
      <Separator orientation="vertical" className="mx-1 data-[orientation=vertical]:h-4" />
      <div className="flex min-w-0 items-center gap-1.5 text-sm">
        <span className="hidden text-muted-foreground sm:inline">Room 1</span>
        <span className="hidden text-muted-foreground sm:inline">/</span>
        <h1 className="truncate font-medium">{TITLES[path] ?? "SleepGuardian"}</h1>
      </div>
      <div className="ml-auto flex items-center gap-2">
        {error ? (
          <span className="flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs">
            <WifiOff className="size-3.5 text-critical" /> Gateway unreachable
          </span>
        ) : (
          <span className="hidden items-center gap-2 rounded-full border px-2.5 py-1 text-xs sm:flex">
            <span className="live-dot size-2 rounded-full bg-good" aria-hidden />
            <span className="text-muted-foreground">Live</span>
            <span className="tabular font-medium">{now ? fmtTimeSec(now) : "--:--:--"}</span>
            <span className="text-muted-foreground">ICT</span>
          </span>
        )}
        {data?.system.data_source === "mock" && <DemoControls nodes={data.nodes} />}
        <Button
          variant="ghost"
          size="icon"
          aria-label="Toggle theme"
          onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}
        >
          <Sun className="size-4 dark:hidden" />
          <Moon className="hidden size-4 dark:block" />
        </Button>
      </div>
    </header>
  )
}

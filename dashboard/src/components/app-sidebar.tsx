"use client"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { Activity, BellRing, Cpu, LayoutDashboard, MoonStar, Thermometer, ShieldCheck } from "lucide-react"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuBadge,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"
import { useLive } from "@/lib/api"

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/night", label: "Night timeline", icon: MoonStar },
  { href: "/environment", label: "Environment", icon: Thermometer },
  { href: "/events", label: "Alerts & events", icon: BellRing, badge: true },
  { href: "/devices", label: "Devices & delivery", icon: Cpu },
]

export function AppSidebar() {
  const path = usePathname()
  const { data } = useLive()
  return (
    <Sidebar collapsible="icon" variant="inset">
      <SidebarHeader>
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton size="lg" asChild>
              <Link href="/">
                <div className="flex aspect-square size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                  <MoonStar className="size-4" />
                </div>
                <div className="grid flex-1 text-left leading-tight">
                  <span className="truncate font-semibold">SleepGuardian</span>
                  <span className="truncate text-xs text-muted-foreground">Team G31 · Pi 5 gateway</span>
                </div>
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>Monitor</SidebarGroupLabel>
          <SidebarMenu>
            {NAV.map((n) => (
              <SidebarMenuItem key={n.href}>
                <SidebarMenuButton asChild isActive={n.href === "/" ? path === "/" : path.startsWith(n.href)} tooltip={n.label}>
                  <Link href={n.href}>
                    <n.icon />
                    <span>{n.label}</span>
                  </Link>
                </SidebarMenuButton>
                {n.badge && !!data?.open_alerts && (
                  <SidebarMenuBadge className="rounded-full bg-talk/20 text-foreground">{data.open_alerts}</SidebarMenuBadge>
                )}
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter>
        <div className="flex items-start gap-2 rounded-lg border bg-card/50 p-3 text-xs text-muted-foreground group-data-[collapsible=icon]:hidden">
          <ShieldCheck className="mt-0.5 size-4 shrink-0 text-good" />
          <p>
            Raw audio never leaves the node. Only class labels, confidence and RMS level are stored. Not a medical device.
          </p>
        </div>
        <div className="flex items-center gap-2 px-2 pb-1 text-[11px] text-muted-foreground group-data-[collapsible=icon]:hidden">
          <Activity className="size-3" /> LAN only · source: {data?.system.data_source ?? "…"}
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}

"use client"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { Activity, Cpu, LayoutDashboard, MoonStar, ShieldCheck } from "lucide-react"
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
  { href: "/", label: "ภาพรวมสด", icon: LayoutDashboard, badge: true },
  { href: "/devices", label: "ตรวจเช็กฮาร์ดแวร์ & E4", icon: Cpu },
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
                  <span className="truncate text-xs text-muted-foreground">กลุ่ม G31 · ESP32-S3 + Docker</span>
                </div>
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>เมนูหลัก</SidebarGroupLabel>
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
            เสียงดิบถูกประมวลผลและลบทิ้งบน ESP32-S3 ทันที ไม่ส่งออกนอกบอร์ด ไม่ใช่อุปกรณ์ทางการแพทย์ (M7)
          </p>
        </div>
        <div className="flex items-center gap-2 px-2 pb-1 text-[11px] text-muted-foreground group-data-[collapsible=icon]:hidden">
          <Activity className="size-3" /> LAN · SQLite WAL (Real)
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}

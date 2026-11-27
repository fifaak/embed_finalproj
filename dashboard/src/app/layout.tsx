import type { Metadata } from "next"
import { Geist, Geist_Mono, IBM_Plex_Sans_Thai } from "next/font/google"
import "./globals.css"
import { ThemeProvider } from "@/components/theme-provider"
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/app-sidebar"
import { SiteHeader } from "@/components/site-header"
import { Toaster } from "@/components/ui/sonner"
import { TooltipProvider } from "@/components/ui/tooltip"

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] })
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] })
const thai = IBM_Plex_Sans_Thai({ variable: "--font-thai", subsets: ["thai"], weight: ["400", "500", "600"] })

export const metadata: Metadata = {
  title: "SleepGuardian · ระบบเฝ้าระวังสภาพห้องนอน",
  description: "แดชบอร์ดเครือข่ายภายในสำหรับ SleepGuardian (ESP32-S3 → Docker MQTT Gateway)",
}

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="th" suppressHydrationWarning className={`${geistSans.variable} ${geistMono.variable} ${thai.variable} antialiased`}>
      <body>
        <ThemeProvider>
          <TooltipProvider delayDuration={150}>
            <SidebarProvider
              style={{ "--sidebar-width": "calc(var(--spacing) * 60)", "--header-height": "calc(var(--spacing) * 14)" } as React.CSSProperties}
            >
              <AppSidebar />
              <SidebarInset>
                <SiteHeader />
                <main className="@container/main flex flex-1 flex-col gap-4 px-4 py-4 md:gap-5 lg:px-6">
                  {children}
                </main>
              </SidebarInset>
            </SidebarProvider>
            <Toaster position="bottom-right" />
          </TooltipProvider>
        </ThemeProvider>
      </body>
    </html>
  )
}

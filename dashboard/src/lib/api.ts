"use client"
import useSWR, { mutate } from "swr"
import type { DevicesReport, History, LiveSnapshot, NightReport, Range, Scenario, SgEvent } from "@/lib/types"

const fetcher = async (url: string) => {
  const r = await fetch(url, { cache: "no-store" })
  if (!r.ok) throw new Error(`${r.status} ${url}`)
  return r.json()
}

const opts = (ms: number) => ({ refreshInterval: ms, revalidateOnFocus: true, keepPreviousData: true })

export const useLive = () => useSWR<LiveSnapshot>("/api/live", fetcher, opts(2000))
export const useHistory = (range: Range) => useSWR<History>(`/api/history?range=${range}`, fetcher, opts(range === "15m" ? 2000 : range === "1h" ? 5000 : 30000))
export const useNight = (node: string, date?: string) =>
  useSWR<NightReport>(`/api/night?node=${node}${date ? `&date=${date}` : ""}`, fetcher, opts(15000))
export const useEvents = () => useSWR<SgEvent[]>("/api/events?limit=400", fetcher, opts(4000))
export const useDevices = () => useSWR<DevicesReport>("/api/devices", fetcher, opts(3000))

const refreshAll = () => mutate((k) => typeof k === "string" && k.startsWith("/api/"))

export async function ackEvent(id: string) {
  const r = await fetch(`/api/events/${encodeURIComponent(id)}/ack`, { method: "POST" })
  if (!r.ok) throw new Error("ack failed")
  await refreshAll()
  return (await r.json()) as SgEvent
}

export async function runScenario(s: Scenario) {
  const r = await fetch("/api/mock/scenario", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(s) })
  if (!r.ok) throw new Error((await r.json()).error ?? "scenario failed")
  await refreshAll()
  setTimeout(refreshAll, 4500) // alerts land after 2 inference windows
}

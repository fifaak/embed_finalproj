import type { NextRequest } from "next/server"
import { getSource } from "@/lib/data"


export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams
  const node = sp.get("node") ?? "node-01"
  const date = sp.get("date")
  return Response.json(await (await getSource()).night(node, date && /^\d{4}-\d{2}-\d{2}$/.test(date) ? date : undefined))
}

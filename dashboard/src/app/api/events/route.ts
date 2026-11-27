import type { NextRequest } from "next/server"
import { getSource } from "@/lib/data"


export async function GET(req: NextRequest) {
  const limit = Math.min(1000, Number(req.nextUrl.searchParams.get("limit") ?? 300) || 300)
  return Response.json(await (await getSource()).events({ limit }))
}

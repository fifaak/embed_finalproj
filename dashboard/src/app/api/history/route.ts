import type { NextRequest } from "next/server"
import { getSource } from "@/lib/data"
import type { Range } from "@/lib/types"

const RANGES: Range[] = ["15m", "1h", "6h", "24h"]

export async function GET(req: NextRequest) {
  const r = req.nextUrl.searchParams.get("range") as Range
  return Response.json(await (await getSource()).history(RANGES.includes(r) ? r : "1h"))
}

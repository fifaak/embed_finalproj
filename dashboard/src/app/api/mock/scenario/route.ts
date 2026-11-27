import { getSource } from "@/lib/data"
import type { Scenario } from "@/lib/types"

/** Demo controls, only available with the mock data source. */
export async function POST(req: Request) {
  const src = await getSource()
  if (!src.scenario) return Response.json({ error: "scenarios are only available with DATA_SOURCE=mock" }, { status: 400 })
  const body = (await req.json()) as Scenario
  await src.scenario(body)
  return Response.json({ ok: true })
}

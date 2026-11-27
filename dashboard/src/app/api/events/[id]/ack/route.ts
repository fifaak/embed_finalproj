import { getSource } from "@/lib/data"

export async function POST(_req: Request, ctx: RouteContext<"/api/events/[id]/ack">) {
  const { id } = await ctx.params
  const ev = await (await getSource()).ackEvent(id)
  if (!ev) return Response.json({ error: "not found" }, { status: 404 })
  return Response.json(ev)
}

import { NextResponse } from "next/server"

const GW = (process.env.GATEWAY_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "")

export async function POST(req: Request) {
  try {
    const body = await req.json()
    const res = await fetch(`${GW}/api/flag`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(4000),
    })
    const data = await res.json()
    return NextResponse.json(data, { status: res.status })
  } catch (err) {
    return NextResponse.json(
      { ok: false, error: `Gateway unreachable at ${GW}: ${err instanceof Error ? err.message : String(err)}` },
      { status: 502 }
    )
  }
}

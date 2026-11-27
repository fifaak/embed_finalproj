import "server-only"
import type { DataSource } from "@/lib/types"
import { MockSource } from "./mock"

const g = globalThis as unknown as { __sgSource?: DataSource }

/** DATA_SOURCE=mock (default) | sqlite | gateway */
export async function getSource(): Promise<DataSource> {
  if (g.__sgSource) return g.__sgSource
  if (process.env.DATA_SOURCE === "gateway") {
    const { GatewaySource } = await import("./gateway")
    g.__sgSource = new GatewaySource()
  } else if (process.env.DATA_SOURCE === "sqlite") {
    const { SqliteSource } = await import("./sqlite")
    g.__sgSource = new SqliteSource()
  } else {
    g.__sgSource = new MockSource()
  }
  return g.__sgSource
}

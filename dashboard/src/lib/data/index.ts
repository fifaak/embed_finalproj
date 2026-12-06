import "server-only"
import type { DataSource } from "@/lib/types"
import { SqliteSource } from "./sqlite"
import { GatewayHttpSource } from "./gateway"

const g = globalThis as unknown as { __sgSource?: DataSource }

/**
 * Selects real data source based on DATA_SOURCE:
 *   - DATA_SOURCE=gateway (with GATEWAY_URL=http://<esp32-gw-ip>) -> ESP32-S3 Standalone Gateway
 *   - default (DATA_SOURCE=sqlite) -> local SQLite WAL database
 */
export async function getSource(): Promise<DataSource> {
  if (!g.__sgSource) {
    const mode = (process.env.DATA_SOURCE ?? "sqlite").toLowerCase()
    g.__sgSource = mode === "gateway" ? new GatewayHttpSource() : new SqliteSource()
  }
  return g.__sgSource
}

import "server-only"
import type { DataSource } from "@/lib/types"
import { SqliteSource } from "./sqlite"

const g = globalThis as unknown as { __sgSource?: DataSource }

/** 100% Real SQLite WAL data source (zero mock). */
export async function getSource(): Promise<DataSource> {
  if (!g.__sgSource) {
    g.__sgSource = new SqliteSource()
  }
  return g.__sgSource
}

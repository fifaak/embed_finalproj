/**
 * Builds a gateway SQLite file from the mock simulation so the dashboard can be
 * tested in DATA_SOURCE=sqlite mode before the real Pi receiver exists.
 *
 *   npm run seed                 # 26 h of history into ./data/gateway.db
 *   npm run seed -- --follow     # ...then keep inserting live packets every 2 s
 *
 * The --follow loop doubles as a reference for what the Pi receiver must write.
 */
import { DatabaseSync } from "node:sqlite"
import { mkdirSync, readFileSync, rmSync } from "node:fs"
import { dirname } from "node:path"
import { MockSource, __mockInternals as M } from "../src/lib/data/mock"

const path = process.env.SQLITE_PATH ?? "./data/gateway.db"
const follow = process.argv.includes("--follow")
mkdirSync(dirname(path), { recursive: true })
for (const f of [path, `${path}-wal`, `${path}-shm`]) rmSync(f, { force: true })

const db = new DatabaseSync(path)
db.exec(readFileSync(new URL("../db/schema.sql", import.meta.url), "utf8"))
const mock = new MockSource()

const insTel = db.prepare(`INSERT OR IGNORE INTO node_telemetry
  (node_id, boot_id, seq, ts, received_ts, muted, label, p_snore, p_talking_alarm, p_ambient, rms_dbfs, ax, ay, az, motion_count, motion_rms_g)
  VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`)
const insEnv = db.prepare("INSERT OR REPLACE INTO gateway_env VALUES (?, ?, ?, ?, ?, ?)")

function telemetry(t: number, live = false) {
  for (const n of M.NODES) {
    const cls = M.classAt(n, t)
    const { scores } = M.scoresFor(n, cls, t)
    const seq = Math.floor(t / M.WINDOW_MS) % 1_000_000
    const mc = live ? (Math.random() < 0.05 ? 1 : 0) : Math.round(M.motionCount(n, Math.floor(t / 60000) * 60000) / 6)
    insTel.run(n.node_id, "seed", seq, t, t + 40, cls, scores.snore, scores.talking_alarm, scores.ambient, M.rmsFor(n, cls, t),
      0.02, -0.04, 0.99, mc, 0.01 + mc * 0.01)
  }
}
function env(t: number) {
  const e = M.envAt(t)
  insEnv.run(t, e.temp_c, e.rh_pct, e.pressure_hpa, e.lux, e.co2_ppm)
}

const now = Date.now()
const start = now - 26 * 3600_000
db.exec("BEGIN")
for (let t = Math.floor(start / 10_000) * 10_000; t < now - 600_000; t += 10_000) telemetry(t) // 10 s resolution for history
for (let t = Math.floor((now - 600_000) / 2000) * 2000; t <= now; t += 2000) telemetry(t) // full 2 s rate for last 10 min
for (let t = Math.floor(start / 30_000) * 30_000; t <= now; t += 30_000) env(t)

const insNode = db.prepare(`INSERT OR REPLACE INTO nodes (node_id, label, kind, fw_version, model_version, boot_id, boot_ts, last_seen, last_seq, muted, rssi_dbm, free_heap_kb, backlog)
  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, 0)`)
const dev = await mock.devices()
for (const n of dev.nodes) {
  insNode.run(n.node_id, n.label, n.kind, n.fw_version, n.model_version, n.boot_id, now - n.uptime_s * 1000, now, n.seq, n.rssi_dbm, n.free_heap_kb)
}
const insC = db.prepare("INSERT OR REPLACE INTO delivery_counters VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
for (const d of dev.delivery)
  insC.run(d.node_id, d.packets_received, d.duplicates_dropped, d.out_of_order, d.malformed_rejected, d.retries, d.acks_sent,
    d.ack_latency_p50_ms, d.ack_latency_p95_ms, d.store_forward_replayed, d.seq_gaps)

const insEv = db.prepare("INSERT OR REPLACE INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
for (const e of await mock.events({ limit: 5000, since: start }))
  insEv.run(e.id, Date.parse(e.ts), e.node_id, e.type, e.label, e.confidence, e.detail, e.telegram, e.servo, e.acked_at ? Date.parse(e.acked_at) : null)

const insQ = db.prepare("INSERT INTO uplink_queue (target, created, sent_ts, payload) VALUES (?, ?, ?, ?)")
insQ.run("thingspeak", now - 15000, now - 14000, "{}")
insQ.run("telegram", now - 3600_000, now - 3599_000, "{}")
const st = db.prepare("INSERT OR REPLACE INTO gateway_state VALUES (?, ?)")
for (const [k, v] of Object.entries({ broker_connected: "1", broker_clients: "3", cloud_connected: "1", telegram_reachable: "1", flag_state: "down", flag_since: String(now - 3600_000) }))
  st.run(k, v)
db.exec("COMMIT")

const count = (sql: string) => (db.prepare(sql).get() as { c: number }).c
console.log(`seeded ${path}: ${count("SELECT COUNT(*) c FROM node_telemetry")} telemetry, ${count("SELECT COUNT(*) c FROM gateway_env")} env, ${count("SELECT COUNT(*) c FROM events")} events`)

if (follow) {
  console.log("following: inserting a packet per node every 2 s (Ctrl+C to stop)")
  const upd = db.prepare("UPDATE nodes SET last_seen = ?, last_seq = last_seq + 1 WHERE node_id = ?")
  setInterval(() => {
    const t = Date.now()
    telemetry(t - (t % 2000), true)
    for (const n of M.NODES) upd.run(t, n.node_id)
    if (t % 30_000 < 2000) env(t)
  }, 2000)
} else {
  db.close()
}

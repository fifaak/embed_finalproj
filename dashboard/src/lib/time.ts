// Thailand has no DST, so a fixed offset is safe. Override with SG_TZ_OFFSET_MIN / NEXT_PUBLIC_SG_TZ_OFFSET_MIN.
export const TZ_OFFSET_MIN = Number(
  (typeof process !== "undefined" &&
    (process.env.SG_TZ_OFFSET_MIN ?? process.env.NEXT_PUBLIC_SG_TZ_OFFSET_MIN)) ||
    420
)
export const TZ_LABEL = "Asia/Bangkok"

const MIN = 60_000
const HOUR = 60 * MIN

/** Local wall-clock hour as a fractional number 0..24. */
export function localHour(t: number) {
  const ms = (t + TZ_OFFSET_MIN * MIN) % (24 * HOUR)
  return (ms < 0 ? ms + 24 * HOUR : ms) / HOUR
}

/** Epoch ms of local midnight for the local day containing t. */
export function localMidnight(t: number) {
  const shifted = t + TZ_OFFSET_MIN * MIN
  return shifted - (((shifted % (24 * HOUR)) + 24 * HOUR) % (24 * HOUR)) - TZ_OFFSET_MIN * MIN
}

export function localDateString(t: number) {
  const d = new Date(t + TZ_OFFSET_MIN * MIN)
  return d.toISOString().slice(0, 10)
}

/**
 * The "night" window is 22:00 -> 08:00 local. Returns the most recent night that
 * has started (if it's 14:00, last night; if 23:00, tonight so far).
 */
export function nightWindow(t: number, date?: string) {
  let start: number
  if (date) {
    const midnight = Date.parse(`${date}T00:00:00Z`) - TZ_OFFSET_MIN * MIN
    start = midnight + 22 * HOUR
  } else {
    const h = localHour(t)
    const today = localMidnight(t)
    start = h >= 22 ? today + 22 * HOUR : today - 2 * HOUR
  }
  return { start, end: start + 10 * HOUR, date: localDateString(start) }
}

export { MIN, HOUR }

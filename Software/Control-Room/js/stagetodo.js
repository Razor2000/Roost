// @ts-check
// The Robot Control Room: the stage's to-do in Control (proposal 0106). The robot's current stage (its summary's
// "now", the first not robot-tested) as a list above Control's work area, one row per action, in order: a row whose
// page is Control opens that part here, one elsewhere links to it. Two rows are measured here and recorded in the
// variant's notes on the stage (serve.py /api/stage-record): "stop" (Try ALL OFF: it went out, and every servo went
// limp) and "readings" (the five-minute link test). The rows after the stop wait until it's recorded as working.
// Nothing here marks a stage robot-tested: that stays the done button on the project page.
// Free of the page, so test_stagetodo.mjs runs it in Node.

/** @typedef {{i: number, do: string, say: string, page: string, here: string, record: string, done: boolean,
 *   waits: boolean, recorded: any}} Row
 *  here: the Control part it opens ("probe", "drive"), "this" for one done in the list itself, or "" (another page). */

/** What each kind says when its stage gives no words. */
const SAYS = { stop: "Try ALL OFF", readings: "Its readings live; the round trip and dropouts", probe: "Every joint and sensor answers",
  move: "Drive it", upload: "A program onto it", film: "Film it", run: "Run it", check: "A check on the PC", measure: "Measure it" };

/** The Control part an action's page opens: "control:probe" -> "probe", "control" -> "this". @param {string} page */
export function partOf(page) {
  if (page === "control") return "this";
  return page.startsWith("control:") ? page.slice("control:".length) : "";
}

/** The current stage of a summary, or null when every stage is robot-tested (or there's no summary).
 *  @param {any} summary @returns {any} */
export function currentStage(summary) {
  if (!summary || !Array.isArray(summary.steps)) return null;
  return summary.steps.find((/** @type {any} */ s) => s.key === summary.now) || null;
}

/** The stage's rows. ticked: the row numbers ticked by hand (kept in this browser). The stop's row is done when its
 *  record says every servo went limp; the link test's when it has one; any other when ticked.
 *  @param {any} st @param {Set<number>} [ticked] @returns {Row[]} */
export function rows(st, ticked = new Set()) {
  const acts = (st && st.actions) || [];
  const stopAt = acts.findIndex((/** @type {any} */ a) => a.do === "stop");
  const stopOk = !!(st && st.stop && st.stop.all_limp);
  return acts.map((/** @type {any} */ a, /** @type {number} */ i) => {
    const record = a.do === "stop" ? "stop" : a.do === "readings" ? "link" : "";
    const recorded = record ? st[record] || null : null;
    const here = record ? "this" : partOf(a.page || "");
    const done = record === "stop" ? stopOk : record === "link" ? !!recorded : ticked.has(i);
    return { i, do: a.do, say: a.say || SAYS[a.do] || a.do, page: a.page || "", here, record, done,
      waits: stopAt >= 0 && i > stopAt && !stopOk, recorded };
  });
}

/** Does the stage have anything done in Control (a row opening a Control part, or one measured here)? @param {Row[]} rs */
export const hasControlRows = rs => rs.some(r => r.here !== "");

/** A date and time as the records keep them: "2026-12-03 14:02" (local time). @param {Date} d */
export function stamp(d) {
  const p = (/** @type {number} */ n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
}

/** The link test's record from its round trips (ms; null for one that didn't come back in time).
 *  @param {(number | null)[]} trips @param {{date: string, seconds: number, link: string, stoppedEarly: boolean}} o */
export function linkRecord(trips, o) {
  const got = trips.filter(t => t !== null).map(t => Math.round(/** @type {number} */ (t))).sort((a, b) => a - b);
  const at = (/** @type {number} */ q) => got.length ? got[Math.min(got.length - 1, Math.floor(q * got.length))] : 0;
  /** @type {any} */
  const rec = { date: o.date, minutes: Math.round(o.seconds / 6) / 10, sent: trips.length, answered: got.length,
    round_trip_ms: { median: at(0.5), p95: at(0.95), max: got.length ? got[got.length - 1] : 0 },
    dropouts: trips.length - got.length, link: o.link };
  if (o.stoppedEarly) rec.stopped_early = true;
  return rec;
}

/** A record in words, for the row and the project page. @param {string} key @param {any} rec */
export function recordText(key, rec) {
  if (!rec) return "";
  if (key === "stop") return `tried ${rec.date} (${rec.how}): ${rec.all_limp ? "every servo went limp" : "NOT every servo went limp"}`;
  const rt = rec.round_trip_ms || {};
  return `${rec.date}: ${rec.answered} of ${rec.sent} answered over ${rec.minutes} min${rec.stopped_early ? " (stopped early)" : ""}; ` +
    `round trip ${rt.median} ms median, ${rt.p95} ms at 95 %, ${rt.max} ms at most; ${rec.dropouts} dropout${rec.dropouts === 1 ? "" : "s"} (${rec.link})`;
}

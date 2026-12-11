// @ts-check
// The Robot Control Room: the stage's to-do in Control (proposal 0106). The robot's current stage (its summary's
// "now", the first not robot-tested) as a list above Control's work area, one row per action, in order: a row whose
// page is Control opens that part here, one elsewhere links to it. Two rows are measured here and recorded in the
// variant's notes on the stage (serve.py /api/stage-record): "stop" (Try ALL OFF: it went out, and every servo went
// limp) and "readings" (the five-minute link test). The rows after the stop wait until it's recorded as working.
// The probe's rows (proposal 0107: "servos", "nudge", "sensors") open the Probe part, where its buttons do them; what
// the probe found is recorded the same way, and each is done when its record has nothing missing, failed or
// unconfirmed (recordGood). Nothing marks a stage robot-tested: its status is worked out from its records, its run
// record and the information it collects (Software/robots.py stage_status, js/stages.js stageStatus; Decision 0056).
// Free of the page, so test_stagetodo.mjs runs it in Node.

/** @typedef {{i: number, do: string, say: string, page: string, here: string, record: string, done: boolean,
 *   waits: boolean, recorded: any, step: string}} Row
 *  here: the Control part it opens ("probe", "drive"), "this" for one done in the list itself, or "" (another page). */

/** What each kind says when its stage gives no words. */
const SAYS = { stop: "Try ALL OFF", readings: "Its readings live; the round trip and dropouts", probe: "Every joint and sensor answers",
  servos: "Find servos", layout: "In its start layout", nudge: "Nudge each joint", sensors: "Read the sensors", ramp: "The power ramp", range: "The range check", zeropose: "The zero pose", stand: "The standing test",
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

/** The record each kind of action leaves in the stage's notes (Software/robots.py RECORDS). */
export const RECORD_OF = /** @type {Record<string, string>} */ ({ stop: "stop", readings: "link", servos: "servos", layout: "layout", nudge: "nudge", sensors: "sensors", ramp: "ramp", range: "range", zeropose: "zeropose", stand: "stand" });
/** The probe's records, and the button in the Probe part that makes each. */
export const PROBE_BUTTON = /** @type {Record<string, string>} */ ({ servos: "Find servos", layout: "Find servos", nudge: "Nudge each joint", sensors: "Read the sensors", ramp: "Power ramp", range: "Range check", zeropose: "Zero pose", stand: "Zero pose" });   // the layout is checked from Find servos' readings
/** What makes a record bad (Software/robots.py RECORD_BAD says the same; the ramp's is "stopped", in recordGood). */
const RECORD_BAD = /** @type {Record<string, string[]>} */ ({ servos: ["missing"], layout: ["off"], nudge: ["failed", "unconfirmed"], sensors: ["missing"], range: ["off"], zeropose: ["off"], stand: ["off"] });

/** Is a record one its row counts as done? The stop: every servo limp; the probe's: nothing missing, failed or
 *  unconfirmed; the link test: it has one. @param {string} key @param {any} rec */
export function recordGood(key, rec) {
  if (!rec || typeof rec !== "object") return false;
  if (key === "stop") return rec.all_limp === true;
  if (key === "ramp") return Array.isArray(rec.steps) && rec.steps.length > 0 && !rec.stopped;      // ran to its end
  if ((key === "range" || key === "zeropose" || key === "stand") && !(Array.isArray(rec.joints) && rec.joints.length)) return false;
  if (key === "stand" && rec.stood !== true) return false;
  return !(RECORD_BAD[key] || []).some(f => Array.isArray(rec[f]) && rec[f].length);
}

/** The stage's rows. ticked: the row numbers ticked by hand (kept in this browser). The stop's row is done when its
 *  record says every servo went limp; the link test's when it has one; any other when ticked.
 *  @param {any} st @param {Set<number>} [ticked] @returns {Row[]} */
export function rows(st, ticked = new Set()) {
  const acts = (st && st.actions) || [];
  const stopAt = acts.findIndex((/** @type {any} */ a) => a.do === "stop");
  const stopOk = !!(st && st.stop && st.stop.all_limp);
  return acts.map((/** @type {any} */ a, /** @type {number} */ i) => {
    const record = RECORD_OF[a.do] || "";
    const recorded = record ? st[record] || null : null;
    const here = record in PROBE_BUTTON ? "probe" : record ? "this" : partOf(a.page || "");
    const done = record ? recordGood(record, recorded) : ticked.has(i);
    return { i, do: a.do, say: a.say || SAYS[a.do] || a.do, page: a.page || "", here, record, done,
      waits: stopAt >= 0 && i > stopAt && !stopOk, recorded, step: a.step || "" };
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
  const n = (/** @type {any[]} */ a, /** @type {string} */ one) => `${a.length} ${one}${a.length === 1 ? "" : "s"}`;
  const list = (/** @type {any[]} */ a) => a.slice(0, 4).join(", ") + (a.length > 4 ? ` and ${a.length - 4} more` : "");
  if (key === "servos") return `${rec.date}: ${n(rec.found, "joint")} answered` + (rec.missing.length ? `; NO ANSWER from ${list(rec.missing)}` : ", every one in the drawing")
    + (rec.extra.length ? `; also on ch ${list(rec.extra)}, not in the drawing` : "");
  if (key === "layout") return `${rec.date}: ${rec.name}: ` + (rec.off.length ? `NOT IN IT (more than ${rec.tolerance} out): ${rec.off.slice(0, 6).join("; ")}${rec.off.length > 6 ? ` and ${rec.off.length - 6} more` : ""}`
    : `every joint within ${rec.tolerance} of it`);
  if (key === "nudge") return `${rec.date}: ${n(rec.moved, "joint")} moved ${rec.by} each way and back, and ${rec.moved.length === 1 ? "was" : "were"} the one${rec.moved.length === 1 ? "" : "s"} shown`
    + (rec.failed.length ? `; DIDN'T MOVE: ${list(rec.failed)}` : "") + (rec.unconfirmed.length ? `; not confirmed: ${list(rec.unconfirmed)}` : "");
  if (key === "sensors") return `${rec.date}: ${n(rec.read, "sensor")} returned a value` + (rec.read.length ? ` (${list(rec.read.map((/** @type {any} */ r) => `${r.name} ${r.raw}`))})` : "")
    + (rec.missing.length ? `; NOTHING from ${list(rec.missing)}` : "");
  if (key === "ramp") {
    const top = rec.steps.reduce((/** @type {any} */ a, /** @type {any} */ s) => (!a || s.amps > a.amps ? s : a), null);
    return `${rec.date}: ${n(rec.steps, "step")}` + (top ? `, the most ${top.amps} A at ${top.volts} V (${top.name}, ${top.held} held)` : "")
      + (rec.stopped ? `; STOPPED: ${rec.stopped}` : "");
  }
  if (key === "range") return `${rec.date}: ${n(rec.joints, "joint")} moved by hand end to end and read at each`
    + (rec.off.length ? `; NOT READ AT BOTH ENDS: ${list(rec.off)}` : "") + (rec.narrow.length ? `; short of the drawing: ${list(rec.narrow)}` : "");
  if (key === "zeropose") return `${rec.date}${rec.pose ? `, ${rec.pose}` : ""}: ${n(rec.joints, "joint")} held at ${rec.joints.length === 1 ? "its zero" : "their zeros"}`
    + (rec.off.length ? `; READING MORE THAN ${rec.tolerance} OUT: ${list(rec.off)}` : `, each reading within ${rec.tolerance} of it`)
    + (!(rec.checks || []).length ? "; no position check run" : rec.checks.every((/** @type {any} */ c) => c.true) ? `; ${n(rec.checks, "position check")} true`
      : `; POSITION CHECK NOT TRUE: ${list(rec.checks.filter((/** @type {any} */ c) => !c.true).map((/** @type {any} */ c) => c.name))}`);
  if (key === "stand") return `${rec.date}: ${rec.stood ? "it stood true" : "IT DIDN'T STAND TRUE"}, ${n(rec.joints, "joint")} in its standing pose`
    + (rec.off.length ? `; READING MORE THAN ${rec.tolerance} OUT: ${list(rec.off)}` : "");
  const rt = rec.round_trip_ms || {};
  return `${rec.date}: ${rec.answered} of ${rec.sent} answered over ${rec.minutes} min${rec.stopped_early ? " (stopped early)" : ""}; ` +
    `round trip ${rt.median} ms median, ${rt.p95} ms at 95 %, ${rt.max} ms at most; ${rec.dropouts} dropout${rec.dropouts === 1 ? "" : "s"} (${rec.link})`;
}

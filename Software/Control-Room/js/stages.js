// @ts-check
// A robot's life as the Home tab draws it: the stages every robot goes through, in four phases
// (Software/stages.json), with its main variant's notes on each (its variant.json, read by js/variantsfile.js), each
// stage's status worked out from them (Decision 0056: stageStatus) and where it is now (proposals 0043, 0048). The
// same rules as Software/robots.py (stages, Robot.stages, stage_status, now), written again for the browser;
// Software/test_robots.py runs this file in Node on every robot and checks the two agree. Plain ES module with no
// browser parts.
import { gate } from "./readiness.js";
import { RECORD_OF, recordGood } from "./stagetodo.js";

/** The project's status words, worst first. */
export const STATUSES = ["not started", "PC-tested", "simulated", "robot-tested"];

/** The shared stages, in order: [{n, key, name, test, applies, phase, phase_name, index}].
 * A stage's number is its place in the list. @param {any} data stages.json */
export function stageList(data) {
  const out = [];
  for (const ph of data.phases) for (const st of ph.stages)
    out.push({ ...st, n: String(out.length + 1), phase: ph.key, phase_name: ph.name, index: out.length });
  return out;
}

/** Is this stage for this kind of robot? "moving": every kind but the fixed ones (an arm).
 * @param {any} stage @param {string} kind @param {string[]} fixed stages.json "fixed_kinds" */
export function applies(stage, kind, fixed) {
  const a = stage.applies || "all";
  if (a === "all") return true;
  if (a === "moving") return !fixed.includes(kind);
  return Array.isArray(a) && a.includes(kind);
}

/** What a run record may say (Software/robots.py RUN_STATUSES). */
export const RUN_STATUSES = ["PC-tested", "simulated", "robot-tested"];

/** The records a stage's actions leave (robots.py stage_records): for a robot that talks back, or its
 *  "actions_without" for one that doesn't. @param {any} st @param {boolean} [talks] @returns {string[]} */
export function stageRecords(st, talks = true) {
  const acts = talks || !st.actions_without ? st.actions || [] : st.actions_without, out = /** @type {string[]} */ ([]);
  for (const a of acts) { const k = RECORD_OF[a.do]; if (k && !out.includes(k)) out.push(k); }
  return out;
}

/** @typedef {{body?: any, sameUnit?: boolean, talks?: boolean, example?: boolean, own?: boolean}} Ctx
 *  What a stage's status is judged on: the variant's body drawing (undefined: not read, so nothing it leaves is met),
 *  whether the drawing is this physical robot's, whether it talks back (which list's records count), whether it's a
 *  demo robot (its run records stand, Decision 0035), and whether the drawing is the variant's own file. */

/** A stage's status on a variant, worked out (proposal 0117, Decision 0056; Software/robots.py stage_status says the
 *  same): robot-tested once every item it "leaves" is met by the drawing's values (measured on this robot) and every
 *  record its actions leave is good, dated by the latest of those records and its run record (else by when the
 *  values were measured); a stage that leaves nothing and whose actions leave no record, by its run record. Else its
 *  run record's PC-tested or simulated; else not started. @param {any} st @param {any} note @param {Ctx} [ctx]
 *  @returns {{status: string, date: string}} */
export function stageStatus(st, note, ctx = {}) {
  const n = note || {}, run = n.run && typeof n.run === "object" ? n.run : {};
  const ran = RUN_STATUSES.includes(run.status) ? run.status : "not started";
  const d10 = (/** @type {any} */ x) => String(x || "").slice(0, 10);
  if (ctx.example) return { status: ran, date: ran !== "not started" ? d10(run.date) : "" };
  const leaves = st.leaves || {}, recs = stageRecords(st, ctx.talks !== false);
  if (Object.keys(leaves).length || recs.length) {
    const rows = gate(ctx.body === undefined ? null : ctx.body, leaves, ctx.sameUnit !== false);
    if (rows.every(r => r.met) && recs.every(k => recordGood(k, n[k]))) {
      let dates = recs.map(k => d10(n[k].date));
      if (ran === "robot-tested") dates.push(d10(run.date));
      if (!dates.length) dates = rows.flatMap(r => r.dates || []);
      return { status: "robot-tested", date: dates.length ? dates.sort()[dates.length - 1] : "" };
    }
  } else if (ran === "robot-tested") return { status: ran, date: d10(run.date) };
  if (ran === "PC-tested" || ran === "simulated") return { status: ran, date: d10(run.date) };
  return { status: "not started", date: "" };
}

/** Every shared stage with a robot's notes on it (robots.py Robot.stages): its "how" as the title
 * (else the stage's name), its status worked out (stageStatus) from its note and ctx, "not for this robot" where the
 * stage isn't for its kind. A stage to do again (its note's "redo") isn't judged on what the drawing it inherited
 * measured, unless the drawing is the variant's own (ctx.own).
 * @param {any} data stages.json @param {Record<string, any>} notes @param {string} kind @param {Ctx} [ctx] */
export function robotStages(data, notes, kind, ctx = {}) {
  const fixed = data.fixed_kinds || [];
  return stageList(data).map(st => {
    const note = notes[st.key] || {}, { how, ...rest } = note;
    if (!applies(st, kind, fixed)) return { ...st, ...rest, title: how || st.name, status: "not for this robot" };
    const { status, date } = stageStatus(st, note, { ...ctx, sameUnit: ctx.sameUnit !== false && !(note.redo && !ctx.own) });
    return { ...st, ...rest, title: how || st.name, status, ...(date ? { date } : {}) };
  });
}

/** Which physical robot a variant is (Software/robots.py unit, proposal 0115): its own "unit", else the unit of the
 * one it's made from, else (made from none) the robot's: "". @param {any} file @param {string} id @returns {string} */
export function unitOf(file, id) {
  const vs = file.variants || {}, seen = new Set();
  for (let at = id; at && vs[at] && !seen.has(at); at = vs[at].from) {
    seen.add(at);
    if (vs[at].unit) return vs[at].unit;
  }
  return "";
}

/** What another physical robot (another unit, proposal 0115) had on a stage this variant keeps the design of
 *  (robots.py notes' "other_unit", its status worked out there): "RoboNova-1: robot-tested 2026-11-12 (another robot:
 *  measure it on this one)".
 *  @param {{unit: string, status: string, date?: string, records?: string[]}} o */
export function otherUnit(o) {
  return `${o.unit}: ${o.status}${o.date ? " " + o.date : ""}${o.records && o.records.length ? ", with its " + o.records.join(", ") + " recorded" : ""}`
    + " (another robot: measure it on this one)";
}

/** A robot's main variant's notes, from its variants (js/variantsfile.js, proposals 0048 and 0115): the
 * variant's own notes. A variant made from another keeps that one's notes where its add-ons don't
 * make it redo a stage (Software/robots.py notes), but which stages those are needs the add-ons'
 * rules, which a static page can't read. So here a variant made from another is taken to redo
 * every stage it has no note of its own for, as robots.py does for a big change: it keeps how the
 * stage is done (and its program, move, script) from the one it was made from, never its records or run.
 * That's exact for a big change, and for a smaller one it can only say less than robots.py, never
 * more. "before" is what the one it was made from's run record said (robots.py works the status out in full).
 * Made from another physical robot (unitOf), what that robot had is "other_unit" where its run record was
 * robot-tested, as robots.py says it. test_robots.py checks the two agree on every robot's main variant.
 * @param {any} file its variants as one file (js/variantsfile.js) @param {string} [variant] @returns {Record<string, any>} */
export function mainNotes(file, variant) {
  const vs = file.variants || {}, id = variant || file.main || "stock", v = vs[id] || {};
  const own = v.notes || {};
  if (!v.from || !vs[v.from]) return own;
  const parent = mainNotes(file, v.from), out = /** @type {Record<string, any>} */ ({});
  const other = unitOf(file, id) !== unitOf(file, v.from) ? (unitOf(file, v.from) || "the robot it was made from") : "";
  for (const k of new Set([...Object.keys(parent), ...Object.keys(own)])) {
    if (own[k]) { out[k] = own[k]; continue; }
    const p = parent[k], kept = /** @type {Record<string, any>} */ ({});
    for (const f of ["how", "program", "move", "script"]) if (p[f]) kept[f] = p[f];
    const run = p.run || {}, was = RUN_STATUSES.includes(run.status) ? run.status : "not started";
    const there = other && was === "robot-tested" ? { other_unit: { unit: other, status: was, ...(run.date ? { date: String(run.date).slice(0, 10) } : {}) } } : {};
    if (was !== "not started" || Object.keys(kept).length)
      out[k] = { ...kept, ...(was !== "not started" ? { before: was, redo: true } : {}), ...there };
  }
  return out;
}

/** Where a robot is now: its first stage not yet robot-tested (null once all are), passing by one it can't do
 *  ("cant", from serve.py: proposal 0093). @param {any[]} stages */
export const now = stages => stages.find(st => st.status !== "robot-tested" && st.status !== "not for this robot" && !st.cant) || null;

/** The stages that count for a robot: for its kind, and none it can't do (proposal 0093). @param {any[]} stages */
export const counted = stages => stages.filter(st => st.status !== "not for this robot" && !st.cant);

/** The stages grouped by phase: [{key, name, stages}]. @param {any[]} stages */
export function byPhase(stages) {
  const out = /** @type {any[]} */ ([]);
  for (const st of stages) {
    if (!out.length || out[out.length - 1].key !== st.phase) out.push({ key: st.phase, name: st.phase_name, stages: [] });
    out[out.length - 1].stages.push(st);
  }
  return out;
}

/** The first open proposal in a robot's Proposals/README.md (not Done, Declined or Parked):
 * {n, title, file}, or null. Its tables' rows are "| [0004](0004-x.md) | Title | Where | Status |".
 * @param {string} md */
export function nextProposal(md) {
  for (const line of md.split(/\r?\n/)) {
    const m = line.match(/^\|\s*\[(\d{4})\]\(([^)]+)\)\s*\|\s*([^|]+?)\s*\|.*\|\s*([^|]+?)\s*\|\s*$/);
    if (m && !/^(Done|Declined|Parked)/i.test(m[4])) return { n: m[1], file: m[2], title: m[3] };
  }
  return null;
}

/** The furthest any of these stages has got, as a status word: robot-tested, then simulated, then
 * PC-tested, else "not started" (the Roost's dot). @param {{status: string}[]} stages */
export function bestStatus(stages) {
  for (const word of ["robot-tested", "simulated", "PC-tested"])
    if (stages.some(st => (st.status || "").startsWith(word))) return word;
  return "not started";
}

/** A status word's class for colour: "tested", "sim", "pc", "none", "na". @param {string} status */
export const statusClass = status => status.startsWith("robot-tested") ? "tested" : status.startsWith("simulated") ? "sim"
  : status.startsWith("PC-tested") ? "pc" : status === "not for this robot" ? "na" : "none";

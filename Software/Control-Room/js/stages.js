// @ts-check
// A robot's life as the Home tab draws it: the stages every robot goes through, in four phases
// (Software/stages.json), with its main variant's notes on each (its variants.json) and where it is
// now (proposals 0043, 0048). The same rules as Software/robots.py (stages, Robot.stages, now), written
// again for the browser; Software/test_robots.py runs this file in Node on every robot and checks
// the two agree. Plain ES module with no browser parts.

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

/** Every shared stage with a robot's notes on it (robots.py Robot.stages): its "how" as the title
 * (else the stage's name), "not started" where it has no note, "not for this robot" where the stage
 * isn't for its kind. @param {any} data stages.json @param {Record<string, any>} notes @param {string} kind */
export function robotStages(data, notes, kind) {
  const fixed = data.fixed_kinds || [];
  return stageList(data).map(st => {
    const note = notes[st.key] || {}, { how, ...rest } = note;
    return { ...st, ...rest, title: how || st.name,
      status: applies(st, kind, fixed) ? (note.status || "not started") : "not for this robot" };
  });
}

/** A robot's main variant's notes, from its variants file (variants.json, proposal 0048): the
 * variant's own notes. A variant made from another keeps that one's notes where its add-ons don't
 * make it redo a stage (Software/robots.py notes), but which stages those are needs the add-ons'
 * rules, which a static page can't read. So here a variant made from another is taken to redo
 * every stage it has no note of its own for, as robots.py does for a big change: it keeps how the
 * stage is done (and its program, move, script) from the one it was made from, never its status.
 * That's exact for a big change, and for a smaller one it can only say less than robots.py, never
 * more. test_robots.py checks the two agree on every robot's main variant.
 * @param {any} file a variants.json @param {string} [variant] @returns {Record<string, any>} */
export function mainNotes(file, variant) {
  const vs = file.variants || {}, id = variant || file.main || "stock", v = vs[id] || {};
  const own = v.notes || {};
  if (!v.from || !vs[v.from]) return own;
  const parent = mainNotes(file, v.from), out = /** @type {Record<string, any>} */ ({});
  for (const k of new Set([...Object.keys(parent), ...Object.keys(own)])) {
    if (own[k]) { out[k] = own[k]; continue; }
    const p = parent[k], kept = /** @type {Record<string, any>} */ ({});
    for (const f of ["how", "program", "move", "script"]) if (p[f]) kept[f] = p[f];
    const was = p.status || "not started";
    if (was !== "not started" || Object.keys(kept).length)
      out[k] = { ...kept, status: "not started", ...(was !== "not started" ? { before: was, redo: true } : {}) };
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

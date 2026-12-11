// @ts-check
// The Robot Control Room: the Measure dialog (proposal 0059), opened from a Sim readiness step on the
// Model tab (js/model.js) or a stage's measure action on the project page (js/project.js). One page with
// every value the stages enter, in their order (proposal 0061): the whole robot's overall size and
// weight (1 Switch on), each joint's length (2), the power ramp's four figures (3) and each joint's
// zero (4), so they can all be checked at once. Each row is coloured by
// where its value came from: a guess still to measure, measured, or from a document (the maker's
// manual); a key above the table says which is which. A left and a right part with the same name
// ("left knee", "right knee") are one row, taken as mirrors, unless told otherwise ("Sides differ"),
// or their values already differ. Picking a row rings its two ends on the body drawing (drawBody in
// Robot-Probe/outlines.js) and says what to measure. Saving shows old and new side by side and writes
// only on Accept (proposal 0042's rule), through the server (POST /api/body, serve.py), which checks
// each drawing (Software/body.py) first.
// A value comes in as "measured" (a ruler, calipers, a scale, with the date) or "documented" (the
// maker's manual or a datasheet, saying where), so Sim readiness can tell it from a guess.
// The rows, their words and the changes (measureRows, measureTable, mirrorOf, measureWords,
// sameElsewhere, measureChanges) need no page: test_measure.mjs tests them alone.
import { esc, robotDir } from "./util.js";
import { fetchJsonc } from "./jsonc.js";
import { fetchVariants, fetchOwnDrawing } from "./variantsfile.js";
import "../Robot-Probe/outlines.js";
import { state } from "./state.js";

/** One value to type. `part` is the part it belongs to (null for the whole robot's); `sub` the power
 *  ramp's figure it is (power is four, kept together). The overall size is typed as one row
 *  ("300 × 180 × 110"); a zero is the servo value that puts the joint at its zero.
 *  @typedef {{part: string | null, field: "length_mm" | "mass_g" | "size_mm" | "power" | "zero", sub?: string, unit: string, now: any, from: string | null}} Row */
/** One row of the page: one part, or a left and right pair taken as mirrors.
 *  @typedef {{key: string, step: string, label: string, rows: Row[], state: string[], source: string[], pair: boolean, differ: boolean}} Group */
/** What's typed for one row (keyOf): @typedef {{value: string, how: string, doc: string}} Typed */

const JOINTS = ["servo", "stepper"];
const SOURCED = ["measured", "documented"];
/** The steps this page is for, in its order: Switch on's (the overall size and weight), Native program
 *  control's (the lengths), Power's and Zero's (proposals 0059 and 0061). */
export const MEASURE_STEPS = ["overall", "weight", "size", "power", "zeros"];
/** The power ramp's four figures (Software/body.py), each a row, in words and units. */
export const POWER_SUBS = /** @type {const} */ ([["hold_a", "holding still", "A"], ["max_a", "the most it drew", "A"],
  ["max_step", "at the ramp's step", "step"], ["volts_at_max", "the voltage then", "V"]]);
/** Where a value came from, if anywhere: its "measured" or "documented" entry. @param {any} o @param {string} field */
const sourceOf = (o, field) => SOURCED.map(k => o && o[k] && o[k][field]).find(Boolean) || "";
/** "measured", "documented", or "guess" (a guess, or none yet). @param {any} o @param {string} field */
const stateOf = (o, field) => SOURCED.find(k => o && o[k] && o[k][field]) || "guess";
/** A joint with a parent: one with a length. @param {any} p */
const hasLength = p => JOINTS.includes(p.type) && p.parent;
/** What's typed for a row is kept under: a length's its part's name (as before), the weight "",
 *  the overall size "size_mm", a power figure "power.<sub>", a zero "zero:<part>". @param {Row} r */
export const keyOf = r => r.field === "length_mm" ? r.part || "" : r.field === "mass_g" ? "" : r.field === "size_mm" ? "size_mm"
  : r.field === "power" ? `power.${r.sub}` : `zero:${r.part}`;

/** The values of a Sim readiness step that are still a guess, one row each: "size" each joint's
 *  length (none written yet counts), "weight" the whole robot's, "overall" its overall size, "power"
 *  the ramp's four figures, "zeros" each joint's zero. Values measured or from a document aren't
 *  rows. @param {any} body a body.json @param {string} step @returns {Row[]} */
export function measureRows(body, step) {
  if (!body || !body.parts) return [];
  if (step === "weight") return sourceOf(body, "mass_g") ? [] : [weightRow(body)];
  if (step === "overall") return sourceOf(body, "size_mm") ? [] : [overallRow(body)];
  if (step === "power") return sourceOf(body, "power") ? [] : powerRows(body);
  if (step === "zeros") return Object.entries(body.parts).filter(([, p]) => JOINTS.includes(p.type) && !sourceOf(p, "zero")).map(([n]) => zeroRow(body, n));
  if (step !== "size") return [];
  return Object.entries(body.parts).filter(([, p]) => hasLength(p) && !sourceOf(p, "length_mm")).map(([n]) => lengthRow(body, n));
}
/** @param {any} body @param {string} n @returns {Row} */
const lengthRow = (body, n) => ({ part: n, field: "length_mm", unit: "mm", now: body.parts[n].length_mm, from: body.parts[n].parent });
/** @param {any} body @returns {Row} */
const weightRow = body => ({ part: null, field: "mass_g", unit: "g", now: body.mass_g, from: null });
/** @param {any} body @returns {Row} */
const overallRow = body => ({ part: null, field: "size_mm", unit: "mm", now: body.size_mm, from: null });
/** @param {any} body @returns {Row[]} */
const powerRows = body => POWER_SUBS.map(([sub, , unit]) => ({ part: null, field: /** @type {"power"} */ ("power"), sub, unit, now: (body.power || {})[sub], from: null }));
/** @param {any} body @param {string} n @returns {Row} */
const zeroRow = (body, n) => ({ part: n, field: "zero", unit: "", now: body.parts[n].zero, from: null });

/** The same part on the other side, if the drawing has one: "left knee" <-> "right knee" (both
 *  joints, their parents the same on each side too). @param {any} body @param {string} n @returns {string | null} */
export function mirrorOf(body, n) {
  const m = /^(left|right) (.+)$/.exec(n);
  if (!m || !body || !body.parts) return null;
  const other = `${m[1] === "left" ? "right" : "left"} ${m[2]}`, p = body.parts[n], q = body.parts[other];
  if (!p || !q || !hasLength(p) || !hasLength(q)) return null;
  return mirrorOf(body, p.parent) === q.parent || p.parent === q.parent ? other : null;
}

/** Every value of the page, as its rows, in the order the stages take them: the overall size and the
 *  weight (1 Switch on), each joint's length (2; a left and right pair as one row, "differ" when their
 *  values or where they came from already differ), the power ramp's figures (3), each joint's zero (4,
 *  one row each: a zero is that servo's own, never a mirror). @param {any} body @returns {Group[]} */
export function measureTable(body) {
  if (!body || !body.parts) return [];
  /** @type {Group[]} */
  const out = [], done = new Set();
  const whole = (/** @type {string} */ step, /** @type {string} */ key, /** @type {string} */ label, /** @type {Row[]} */ rows, /** @type {string} */ field) =>
    out.push({ key, step, label, rows, state: rows.map(() => stateOf(body, field)), source: rows.map(() => sourceOf(body, field)), pair: false, differ: false });
  whole("overall", "size_mm", "the whole robot: height × width × depth", [overallRow(body)], "size_mm");
  whole("weight", "", "the whole robot", [weightRow(body)], "mass_g");
  for (const [n, p] of Object.entries(body.parts)) {
    if (!hasLength(p) || done.has(n)) continue;
    const other = mirrorOf(body, n);
    const names = other ? [n, other].sort() : [n];         // left before right
    names.forEach(x => done.add(x));
    const rows = names.map(x => lengthRow(body, x));
    const state = names.map(x => stateOf(body.parts[x], "length_mm")), source = names.map(x => sourceOf(body.parts[x], "length_mm"));
    out.push({ key: names[0], step: "size", label: other ? n.replace(/^(left|right) /, "") : n, rows, state, source, pair: !!other,
      differ: !!other && (rows[0].now !== rows[1].now || state[0] !== state[1]) });
  }
  for (const r of powerRows(body)) whole("power", keyOf(r), (POWER_SUBS.find(s => s[0] === r.sub) || ["", ""])[1], [r], "power");
  for (const [n, p] of Object.entries(body.parts)) if (JOINTS.includes(p.type)) {
    const r = zeroRow(body, n);
    out.push({ key: keyOf(r), step: "zeros", label: n, rows: [r], state: [stateOf(p, "zero")], source: [sourceOf(p, "zero")], pair: false, differ: false });
  }
  return out;
}

/** A part named as you'd find it on the robot: "the left knee shaft (channel 2)". @param {any} body @param {string} n */
function named(body, n) {
  const p = body.parts[n] || {};
  if (p.type === "body") return `the middle of the ${n}, where the drawing puts it`;
  return `the ${n} ${JOINTS.includes(p.type) ? "shaft" : "centre"}${p.channel != null ? ` (channel ${p.channel})` : ""}`;
}

/** What to measure, in words, made from the drawing. @param {any} body @param {Row} row */
export function measureWords(body, row) {
  if (row.field === "mass_g")
    return "The whole robot as it is now, battery in and everything on it fitted, on a kitchen scale, in grams. " +
      "It stands for every part's weight: the physics model's parts are scaled to it when the model is made again.";
  if (row.field === "size_mm")
    return "The whole robot standing in its zero pose, in millimetres, typed as height × width × depth: its height from the floor " +
      "to its highest point, its width at its widest (arms hanging), its depth front to back at its deepest.";
  if (row.field === "power") {
    const says = { hold_a: "What it draws holding still at the ramp's first step, in amps",
      max_a: "The most it drew in the power ramp, in amps: its readings, or the watt meter read off the film",
      max_step: "The ramp's step it was at when it drew the most (the number the program beeped, or showed)",
      volts_at_max: "The voltage at that moment, in volts" };
    return `${says[/** @type {keyof typeof says} */ (row.sub || "max_a")]}. From stage 3's power ramp; whatever it was powered from is your choice.`;
  }
  if (row.field === "zero")
    return `The value that puts ${named(body, row.part || "")} at its zero, from the zero check (Zero-Check.bas on the RoboNova), ` +
      "the servo's own number (roboBASIC's 10 to 190, 100 its centre): by eye, left matching right.";
  const from = row.from ? named(body, row.from) : "its parent";
  return `From ${from} to ${named(body, row.part || "")}, centre to centre${JOINTS.includes((body.parts[row.from || ""] || {}).type)
    ? ": the screw in the middle of each horn" : ""}. Straight across, in millimetres, with the robot in its zero pose.`;
}

/** The other drawings (other variants) with the same part at the same value, which the same
 *  measurement can change too (full copies, Decision 0039). Only a length: a weight, size or power is
 *  its own variant's, and a zero is set on the robot as it is. @param {Record<string, {name: string, body: any}>} drawings
 *  @param {Row} row @param {string} vid the variant being measured @returns {string[]} their ids */
export function sameElsewhere(drawings, row, vid) {
  if (!row.part || row.field !== "length_mm") return [];
  const mine = drawings[vid] && drawings[vid].body && drawings[vid].body.parts[row.part];
  if (!mine) return [];
  return Object.entries(drawings).filter(([id, d]) => id !== vid && d.body && d.body.parts && d.body.parts[row.part]
    && d.body.parts[row.part][row.field] === mine[row.field] && !sourceOf(d.body.parts[row.part], row.field)).map(([id]) => id);
}

/** The key to the drawing: drawBody's own key (bodyKey in Robot-Probe/outlines.js), with the two
 *  ends to measure between named (a length), or the joint ringed (a zero). @param {any} body @param {Row} row @returns {{mark: string, says: string}[]} */
export const measureKey = (body, row) =>
  /** @type {any} */ (globalThis).RobotOutlines.bodyKey(body, "main", { ring: row.field === "length_mm" && row.part ? [row.from, row.part] : row.field === "zero" ? [row.part] : [] });

const HOWS = { length_mm: [["ruler", "ruler"], ["calipers", "calipers"]], mass_g: [["scale", "kitchen scale"]],
  size_mm: [["tape", "tape measure"], ["ruler", "ruler"]], power: [["readings", "its readings"], ["meter", "watt meter, on film"]],
  zero: [["eye", "by eye, the zero check"], ["probe", "the probe"]] };
const today = () => new Date().toISOString().slice(0, 10);

/** The numbers typed for an overall size: three, split on ×, x, commas or spaces. @param {string} s @returns {number[]} */
export const sizeOf = s => s.split(/\s*[×xX,]\s*|\s+/).filter(Boolean).map(Number);
/** A value as the page shows it. @param {any} v */
export const shown = v => v == null ? "" : Array.isArray(v) ? v.join(" × ")
  : typeof v === "object" ? `${v.max_a} A at most (step ${v.max_step}, ${v.volts_at_max} V), ${v.hold_a} A holding` : String(v);

/** The changes to send from what's typed: a row with a value, one change per part (a pair taken as
 *  mirrors gives both sides the value, saying so in its source); the overall size one change of three
 *  numbers; the power's figures one change of all four (the ones not typed kept from the drawing).
 *  @param {Group[]} groups @param {Record<string, Typed>} typed by keyOf @param {Record<string, boolean>} split groups told their sides differ
 *  @param {{variant: string, also: string[], drawings: Record<string, {name: string, body: any}>, date?: string}} o
 *  also: the other variants ticked, changed where they have the same value */
export function measureChanges(groups, typed, split, o) {
  const out = [];
  /** @param {Typed} t @param {string} field */
  const from = (t, field) => t.how === "document" ? { how: "documented", source: t.doc.trim() }
    : { how: "measured", source: `${((HOWS[/** @type {keyof typeof HOWS} */ (field)] || []).find(h => h[0] === t.how) || ["", t.how])[1]}, ${o.date || today()}` };
  const power = /** @type {Record<string, number>} */ ({});
  let powerFrom = null;
  for (const g of groups) {
    const apart = !g.pair || split[g.key];
    for (const r of g.rows) {
      const t = typed[apart ? keyOf(r) : keyOf(g.rows[0])];
      if (!t || t.value.trim() === "") continue;
      if (r.field === "power") { power[r.sub || ""] = Number(t.value); powerFrom = powerFrom || from(t, "power"); continue; }
      const value = r.field === "size_mm" ? sizeOf(t.value) : Number(t.value);
      const f = from(t, r.field);
      if (!apart && f.how === "measured") f.source += " (one side measured, the other taken as its mirror)";
      const elsewhere = sameElsewhere(o.drawings, r, o.variant).filter(id => o.also.includes(id));
      out.push({ variants: [o.variant, ...elsewhere], part: r.part, field: r.field, value, ...f });
    }
  }
  if (powerFrom) {
    const was = ((o.drawings[o.variant] || {}).body || {}).power || {};
    out.push({ variants: [o.variant], part: null, field: "power", value: { ...was, ...power }, ...powerFrom });
  }
  return out;
}

/** What's wrong with what's typed, for the page to say before sending ("" if nothing).
 *  @param {Group[]} groups @param {Record<string, Typed>} typed @param {any} body the drawing, for the power figures not typed */
export function typedProblem(groups, typed, body) {
  for (const g of groups) for (const r of g.rows) {
    const t = typed[keyOf(r)];
    if (!t || t.value === "") continue;
    const who = r.field === "power" ? `the power, ${(POWER_SUBS.find(s => s[0] === r.sub) || ["", ""])[1]}` : r.part || (r.field === "size_mm" ? "the overall size" : "the whole robot");
    if (r.field === "size_mm") {
      const n = sizeOf(t.value);
      if (n.length !== 3 || !n.every(x => Number.isFinite(x) && x > 0)) return `${who}: type three numbers above 0, height × width × depth`;
    } else {
      const n = Number(t.value);
      if (!Number.isFinite(n) || n <= 0) return `${who}: ${t.value} isn't a number above 0`;
      if (r.sub === "max_step" && !Number.isInteger(n)) return `${who}: the step is a whole number`;
    }
    if (t.how === "document" && !t.doc.trim()) return `${who}: say which document (the manual's page, a datasheet)`;
  }
  const typedPower = POWER_SUBS.filter(([s]) => (typed[`power.${s}`] || { value: "" }).value !== "");
  const had = (body && body.power) || {};
  if (typedPower.length && POWER_SUBS.some(([s]) => (typed[`power.${s}`] || { value: "" }).value === "" && had[s] == null))
    return "the power: type all four figures (holding, the most, its step, the voltage then)";
  return "";
}

/** Every variant's own drawing, by id (stock's is robot.json's "paths": "body", another's its folder's body.json:
 *  fetchOwnDrawing). @returns {Promise<Record<string, {name: string, body: any}>>} */
async function loadDrawings() {
  const rb = state.get().robot.rb || {}, paths = rb.paths || {}, dir = robotDir(), out = /** @type {Record<string, {name: string, body: any}>} */ ({});
  /** @type {any} */
  let vs = { variants: {} };
  if (paths.variants) { try { vs = await fetchVariants(state.get().robot.folder, dir, rb); } catch (e) { /* no variants */ } }
  const ids = Object.keys(vs.variants || {});
  for (const id of ids.length ? ids : ["stock"]) {
    const body = await fetchOwnDrawing(state.get().robot.folder, dir, rb, id);
    if (body) out[id] = { name: ((vs.variants || {})[id] || {}).name || id, body };
  }
  return out;
}

/** The colours' key: only the ones the page has. @param {Group[]} groups */
function colourKey(groups) {
  const states = new Set(groups.flatMap(g => g.state));
  const marks = [
    ["guess", "To measure: a guess, or nothing yet"],
    ["measured", "Measured (a ruler, calipers, a scale)"],
    ["documented", "From a document (the maker's manual, a datasheet)"],
  ].filter(([k]) => states.has(k)).map(([k, says]) => `<span class="mk-${k}"><i></i>${esc(says)}</span>`);
  if (groups.some(g => g.pair)) marks.push(`<span><b class="both">⇋ both sides</b> one value for the left and the right, taken as mirrors</span>`);
  marks.push(`<span><input class="typed" disabled value="new" aria-hidden="true"> typed here, not saved until Accept</span>`);
  return `<div class="mskey">${marks.join("")}</div>`;
}

/** Open the Measure page for the chosen robot's variant, at one Sim readiness step's rows.
 *  "direct" saves at once, with no review page (proposal 0107: the guessed lengths, asked for at stage 2).
 *  @param {{step: string, stepName: string, variant: string, body: any, saving: boolean, onSaved: () => void, direct?: boolean}} o */
export async function openMeasure(o) {
  let dlg = /** @type {HTMLDialogElement | null} */ (document.getElementById("measureDlg"));
  if (!dlg) { dlg = document.createElement("dialog"); dlg.id = "measureDlg"; document.body.appendChild(dlg); }
  const d = dlg;
  const groups = measureTable(o.body);
  const drawings = await loadDrawings();
  if (!drawings[o.variant]) drawings[o.variant] = { name: o.variant, body: o.body };
  const vname = drawings[o.variant].name;
  /** @type {Record<string, Typed>} */
  const typed = {};
  for (const g of groups) for (const r of g.rows) typed[keyOf(r)] = { value: "", how: HOWS[r.field][0][0], doc: "" };
  /** @type {Record<string, boolean>} */
  const split = Object.fromEntries(groups.filter(g => g.differ).map(g => [g.key, true]));
  const others = Object.keys(drawings).filter(id => id !== o.variant
    && groups.some(g => g.rows.some(r => sameElsewhere(drawings, r, o.variant).includes(id))));
  let also = [...others];                               // on by default (the proposal's sketch)
  // the row on show in the drawing: the first guess of the step it was opened from
  const first = groups.find(g => g.step === o.step && g.state.includes("guess")) || groups.find(g => g.step === o.step) || groups[0];
  let focus = first ? keyOf(first.rows[0]) : "";
  const RO = /** @type {any} */ (globalThis).RobotOutlines;
  const kind = (state.get().robot.profile && /** @type {any} */ (state.get().robot.profile).kind) || "free";
  const head = `<div class="dhead"><h2>Measure: its values (${esc(state.get().robot.name)}, ${esc(vname)})</h2><button data-x>Close</button></div>`;
  const rowOf = (/** @type {string} */ k) => groups.flatMap(g => g.rows).find(r => keyOf(r) === k);

  const counts = () => {
    const all = groups.flatMap(g => g.state), n = (/** @type {string} */ k) => all.filter(s => s === k).length;
    return `${all.length} values: ${[[n("guess"), "to measure"], [n("documented"), "from a document"], [n("measured"), "measured"]]
      .filter(([c]) => c).map(([c, w]) => `<b>${c}</b> ${w}`).join(", ")}.`;
  };
  /** One line of the table: one part, or a pair as one. @param {Group} g @param {Row[]} rows the parts it stands for @param {string} label */
  const line = (g, rows, label) => {
    const r = rows[0], k = keyOf(r), t = typed[k], states = rows.map(x => g.state[g.rows.indexOf(x)]);
    const st = states.includes("guess") ? "guess" : states[0];
    const src = rows.map(x => g.source[g.rows.indexOf(x)]).filter(Boolean)[0] || "";
    const now = r.now != null ? `${esc(shown(r.now))} ${r.unit}` : "none yet";
    const hows = [...HOWS[r.field], ["document", "from a document"]].map(([v, l]) => `<option value="${v}" ${t.how === v ? "selected" : ""}>${esc(l)}</option>`).join("");
    const toggle = !g.pair ? "" : rows.length === 2
      ? `<button class="small" data-split="${esc(g.key)}" title="The left and right aren't the same: measure each">Sides differ</button>`
      : rows[0] === g.rows[0] ? `<button class="small" data-join="${esc(g.key)}" title="Take one value for both sides">Same both sides</button>` : "";
    return `<tr class="st-${st}${focus === k ? " on" : ""}" data-row="${esc(k)}">
      <td><b>${esc(label)}</b>${g.pair && rows.length === 2 ? ` <b class="both" title="One value for the left and the right, taken as mirrors">⇋ both sides</b>` : ""} ${toggle}</td>
      <td>${now}<small title="${esc(src)}">${st === "guess" ? (r.now != null ? "a guess" : "") : esc(`${st}: ${src}`)}</small></td>
      <td class="new"><input data-v="${esc(k)}" ${r.field === "size_mm" ? 'placeholder="300 × 180 × 110"' : 'inputmode="decimal"'} value="${esc(t.value)}" class="${t.value ? "typed" : ""}" aria-label="New value for ${esc(label)}${r.unit ? ", in " + r.unit : ""}"> ${r.unit}</td>
      <td><select data-how="${esc(k)}" aria-label="How it was got">${hows}</select>
        <input data-doc="${esc(k)}" value="${esc(t.doc)}" placeholder="the manual, p.10" aria-label="Which document" ${t.how === "document" ? "" : "hidden"}></td></tr>`;
  };
  const table = () => {
    const by = (/** @type {string} */ step) => groups.filter(g => g.step === step).flatMap(g => !g.pair || !split[g.key] ? [line(g, g.rows, g.label)]
      : g.rows.map(r => line(g, [r], r.part || "")));
    const sect = (/** @type {string} */ step, /** @type {string} */ title) => `<tr class="sect"><th colspan="4">${title}</th></tr>${by(step).join("")}`;
    return `<table class="mstable"><thead><tr><th>What</th><th>Now, and where from</th><th>New</th><th>How</th></tr></thead>
      <tbody>${sect("overall", "Its overall size (1 Switch on)")}${sect("weight", "Its weight (1 Switch on)")}
      ${sect("size", "Its size: each joint's length, shaft to shaft (2 Native program control)")}
      ${sect("power", "Its power: the power ramp's figures (3 Power)")}${sect("zeros", "Its zeros: each joint's value at its zero (4 Zero)")}</tbody></table>`;
  };
  const drawing = () => {
    const r = rowOf(focus), g = groups.find(x => x.rows.includes(/** @type {Row} */ (r)));
    if (!r || !g) return "";
    const view = RO.drawBody(o.body, "main", { kind, ring: r.field === "length_mm" && r.part ? [r.from, r.part] : r.field === "zero" ? [r.part] : [] });
    const mirror = g.pair && !split[g.key] ? ` The same on the ${(r.part || "").startsWith("left") ? "right" : "left"} side unless you press <b>Sides differ</b>.` : "";
    return `<p><b>${esc(r.part || (r.field === "power" ? "Its power" : "The whole robot"))}:</b> ${esc(measureWords(o.body, r))}${mirror}</p>
      ${r.part && o.body.parts[r.part].model ? `<p class="muted">Its servo: ${esc(o.body.parts[r.part].model)}</p>` : ""}
      <div class="bodyviews">${view}</div>${RO.keyHTML(measureKey(o.body, r))}`;
  };

  const page = () => {
    d.innerHTML = `${head}<div class="dbody">
      <p class="muted">${counts()} Check them all; type a new value in any row (a guess, or one to correct). Pick a row to see where to measure.</p>
      ${colourKey(groups)}
      <div class="msgrid">
        <div class="msdraw" id="msDraw">${drawing()}</div>
        <div class="tablewrap">${table()}</div>
      </div>
      ${others.map(id => `<p><label><input type="checkbox" data-also="${esc(id)}" ${also.includes(id) ? "checked" : ""}>
        Also the ${esc(drawings[id].name)} drawing, where it has the same value as a guess</label></p>`).join("")}
      <div class="msg muted" id="msMsg"></div>
      <div class="row" style="justify-content:flex-end"><button data-x>Cancel</button>
        <button id="msReview" class="primary" ${o.saving ? "" : `disabled title="Saving needs the Control Room's own server (serve.py)"`}>${o.direct ? "Save" : "Review and Accept…"}</button></div>
    </div>`;
    wire();
    const all = (/** @type {string} */ s) => /** @type {HTMLElement[]} */ ([...d.querySelectorAll(s)]);
    all("tr[data-row]").forEach(tr => tr.addEventListener("focusin", () => show(tr.dataset.row || "")));
    all("tr[data-row]").forEach(tr => tr.addEventListener("click", () => show(tr.dataset.row || "")));
    all("input[data-v]").forEach(el => { const i = /** @type {HTMLInputElement} */ (el);
      i.oninput = () => { typed[i.dataset.v || ""].value = i.value.trim(); i.classList.toggle("typed", !!i.value.trim()); }; });
    all("select[data-how]").forEach(el => { const s = /** @type {HTMLSelectElement} */ (el), k = s.dataset.how || "";
      s.onchange = () => { typed[k].how = s.value; const doc = /** @type {HTMLInputElement} */ (d.querySelector(`input[data-doc="${CSS.escape(k)}"]`)); doc.hidden = s.value !== "document"; if (!doc.hidden) doc.focus(); }; });
    all("input[data-doc]").forEach(el => { const i = /** @type {HTMLInputElement} */ (el); i.oninput = () => { typed[i.dataset.doc || ""].doc = i.value; }; });
    all("input[data-also]").forEach(el => { const i = /** @type {HTMLInputElement} */ (el);
      i.onchange = () => { also = i.checked ? [...also, i.dataset.also || ""] : also.filter(x => x !== i.dataset.also); }; });
    all("button[data-split]").forEach(b => b.onclick = e => { e.stopPropagation(); const g = groups.find(x => x.key === b.dataset.split);
      if (g) { split[g.key] = true; const t = typed[keyOf(g.rows[0])]; typed[keyOf(g.rows[1])] = { ...t }; } page(); });
    all("button[data-join]").forEach(b => b.onclick = e => { e.stopPropagation(); const g = groups.find(x => x.key === b.dataset.join);
      if (g) { split[g.key] = false; typed[keyOf(g.rows[1])] = { ...typed[keyOf(g.rows[0])] }; } page(); });
    /** @type {HTMLButtonElement} */ (d.querySelector("#msReview")).onclick = () => review();
  };
  /** Ring a row's two ends on the drawing. @param {string} k */
  const show = k => {
    if (k === focus) return;
    focus = k;
    d.querySelectorAll("tr[data-row]").forEach(tr => tr.classList.toggle("on", /** @type {HTMLElement} */ (tr).dataset.row === k));
    /** @type {HTMLElement} */ (d.querySelector("#msDraw")).innerHTML = drawing();
  };

  const changes = () => measureChanges(groups, typed, split, { variant: o.variant, also, drawings });
  const bad = () => {
    const problem = typedProblem(groups, typed, o.body);
    if (problem) return problem;
    return changes().length ? "" : "Nothing new yet: type a value in at least one row.";
  };

  /** @param {boolean} dry */
  const send = async dry => {
    const r = await fetch(`/api/body?robot=${encodeURIComponent(state.get().robot.folder)}${dry ? "&dry=1" : ""}`, { method: "POST", body: JSON.stringify({ changes: changes() }) });
    const out = await r.json();
    if (!r.ok) throw new Error(out.error || r.statusText);
    return out;
  };
  const review = async () => {
    const msg = /** @type {HTMLElement} */ (d.querySelector("#msMsg"));
    const problem = bad();
    if (problem) { msg.className = "msg bad"; msg.textContent = problem; return; }
    let out;
    try { out = await send(true); } catch (e) { msg.className = "msg bad"; msg.textContent = "Not saved: " + /** @type {Error} */ (e).message; return; }
    if (o.direct) {                                       // checked above (nothing written), then written at once
      try { const done = await send(false); d.close(); o.onSaved(); console.log("Measure: saved", done.written.join(", ")); }
      catch (e) { msg.className = "msg bad"; msg.textContent = "Not saved: " + /** @type {Error} */ (e).message; }
      return;
    }
    const unit = (/** @type {string} */ f) => f === "mass_g" ? "g" : f === "zero" || f === "power" ? "" : "mm";
    d.innerHTML = `${head}<div class="dbody">
      <p>Check each one: nothing is written until <b>Accept</b>.</p>
      <div class="tablewrap"><table><thead><tr><th>What</th><th>Drawing</th><th>Old</th><th>New</th><th>From</th></tr></thead><tbody>
      ${out.changes.map((/** @type {any} */ c) => `<tr><td>${esc(c.part || "the whole robot")}</td><td><code>${esc(c.file)}</code></td>
        <td>${c.old != null ? `${esc(shown(c.old))} ${unit(c.field)}` : "none"}</td><td><b>${esc(shown(c.new))} ${unit(c.field)}</b></td>
        <td>${esc(c.how)}: ${esc(c.source)}</td></tr>`).join("")}
      </tbody></table></div>
      <div class="msg muted" id="msMsg"></div>
      <div class="row" style="justify-content:flex-end"><button id="msBack">Back</button><button id="msAccept" class="primary">Accept</button></div>
    </div>`;
    wire();
    /** @type {HTMLButtonElement} */ (d.querySelector("#msBack")).onclick = () => page();
    /** @type {HTMLButtonElement} */ (d.querySelector("#msAccept")).onclick = async () => {
      const m = /** @type {HTMLElement} */ (d.querySelector("#msMsg"));
      try {
        const done = await send(false);
        d.close();
        o.onSaved();
        console.log("Measure: saved", done.written.join(", "));
      } catch (e) { m.className = "msg bad"; m.textContent = "Not saved: " + /** @type {Error} */ (e).message; }
    };
  };
  const wire = () => d.querySelectorAll("[data-x]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => d.close());
  page();
  d.showModal();
  const at = /** @type {HTMLInputElement | null} */ (d.querySelector(`input[data-v="${CSS.escape(focus)}"]`));
  if (at) { at.focus(); at.closest("tr")?.scrollIntoView({ block: "nearest" }); }
}

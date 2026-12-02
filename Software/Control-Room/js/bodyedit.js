// @ts-check
// Changing a body drawing (body.json, Software/body.py) on the Add a robot page's step 2 (proposal 0049):
// the pure parts, with no page in them, so test_bodyedit.mjs can test them alone. Every change
// returns a new drawing (the one given is never changed), and which parts are still the drawing it
// started from ("theirs"), changed ("yours") or added ("new") is worked out by comparing the two.

/** The part types a person can add, and what each starts with (body.py's rules: a joint has an axis and a
 *  narrow range, a sensor a port and a direction, a spinner the axis drives). @type {Record<string, any>} */
export const NEW_PART = {
  servo: { channel: null, axis: "pitch", range_deg: [-45, 45], length_mm: 30 },
  stepper: { channel: null, axis: "pitch", range_deg: [-45, 45], length_mm: 40 },
  motor: { channel: null, axis: "drives", length_mm: 20 },
  wheel: { axis: "drives", length_mm: 20 },
  sensor: { port: null, points: "forward", length_mm: 10 },
  controller: {}, battery: {}, other: { length_mm: 20 },
};
/** The ways a joint turns (body.py AXES), and the fields a type has. */
export const JOINT_AXES = ["pitch", "roll", "yaw", "grips"];
const JOINTS = ["servo", "stepper"];

/** A deep copy of a drawing (JSON's own). @param {any} b */
const copy = b => JSON.parse(JSON.stringify(b));
/** @param {any} a @param {any} b */
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/** The root part's name (the body: the one with no parent). @param {any} b */
export const rootOf = b => Object.keys(b.parts || {}).find(n => !b.parts[n].parent) || "";
/** The parts hanging from one, directly. @param {any} b @param {string} name */
export const childrenOf = (b, name) => Object.keys(b.parts || {}).filter(n => b.parts[n].parent === name);
/** Every part hanging from one, at any depth. @param {any} b @param {string} name @returns {string[]} */
export function below(b, name) {
  const out = [];
  for (const c of childrenOf(b, name)) out.push(c, ...below(b, c));
  return out;
}

/** Whose each part is: {name: "theirs" | "yours" | "new"}, and the start's parts that are gone.
 *  @param {any} start the drawing it started from @param {any} now the drawing as it is */
export function whoseParts(start, now) {
  /** @type {Record<string, "theirs" | "yours" | "new">} */
  const out = {};
  for (const [n, p] of Object.entries(now.parts || {})) out[n] = !(n in start.parts) ? "new" : same(p, start.parts[n]) ? "theirs" : "yours";
  return { whose: out, gone: Object.keys(start.parts || {}).filter(n => !(n in (now.parts || {}))) };
}

/** A field of a part set (or taken out: undefined). @param {any} b @param {string} part @param {string} field @param {any} value */
export function setField(b, part, field, value) {
  const out = copy(b);
  if (value === undefined) delete out.parts[part][field]; else out.parts[part][field] = value;
  return out;
}

/** A part renamed, what hangs from it following. Refused (an Error saying why) for a name in use or empty.
 *  @param {any} b @param {string} from @param {string} to */
export function rename(b, from, to) {
  to = to.trim();
  if (!to) throw new Error("a part needs a name");
  if (to !== from && to in b.parts) throw new Error(`there's already a part called ${to}`);
  const out = copy(b), parts = {};
  for (const [n, p] of Object.entries(out.parts)) parts[n === from ? to : n] = { ...p, ...(p.parent === from ? { parent: to } : {}) };
  out.parts = parts;
  return out;
}

/** A part taken off. "with": what hangs from it goes too; "keep": what hangs from it moves up to its parent.
 *  The body itself can't go. @param {any} b @param {string} name @param {"with" | "keep"} how */
export function removePart(b, name, how) {
  if (!b.parts[name] || !b.parts[name].parent) throw new Error("the body itself can't be taken off");
  const out = copy(b), up = out.parts[name].parent;
  const gone = how === "with" ? [name, ...below(b, name)] : [name];
  for (const n of gone) delete out.parts[n];
  if (how === "keep") for (const c of childrenOf(b, name)) out.parts[c].parent = up;
  return out;
}

/** A new part of a type, hanging from one, drawn a little way from it on every view; named "new <type>",
 *  "new <type> 2", ... Returns [the drawing, its name]. @param {any} b @param {string} type @param {string} parent */
export function addPart(b, type, parent) {
  if (!(type in NEW_PART)) throw new Error(`a part can't be a ${type}`);
  if (!b.parts[parent]) throw new Error(`there's no part called ${parent}`);
  const out = copy(b);
  let name = `new ${type}`;
  for (let i = 2; name in out.parts; i++) name = `new ${type} ${i}`;
  /** @type {Record<string, number[]>} */
  const at = {};
  for (const [v, xy] of Object.entries(out.parts[parent].at || { main: [200, 200] }))
    at[v] = [Math.max(5, Math.min(395, /** @type {number[]} */ (xy)[0] + 20)), Math.max(5, Math.min(415, /** @type {number[]} */ (xy)[1] + 20))];
  out.parts[name] = { type, parent, ...copy(NEW_PART[type]), at };
  return [out, name];
}

/** A part moved on a view, kept inside the 400 x 420 drawing. @param {any} b @param {string} part @param {string} view @param {number[]} xy */
export function moveTo(b, part, view, xy) {
  const out = copy(b);
  out.parts[part].at = { ...(out.parts[part].at || {}), [view]: [Math.round(Math.max(0, Math.min(400, xy[0]))), Math.round(Math.max(0, Math.min(420, xy[1])))] };
  return out;
}

/** The drawing to send: every length not typed by the person scaled by s, as Software/addrobot.py's scale_body
 *  does (a whole mm; an offset_mm to a tenth, its length its own). @param {any} b @param {number} s @param {string[]} typed */
export function scaledFor(b, s, typed) {
  const out = copy(b);
  if (s === 1) return out;
  for (const [n, p] of Object.entries(out.parts)) {
    if (typed.includes(n)) continue;
    if (Array.isArray(p.offset_mm)) {
      p.offset_mm = p.offset_mm.map((/** @type {number} */ x) => Math.round(x * s * 10) / 10);
      if (typeof p.length_mm === "number") p.length_mm = Math.round(Math.hypot(...p.offset_mm));
    } else if (typeof p.length_mm === "number") p.length_mm = Math.round(p.length_mm * s);
  }
  return out;
}

/** A joint's axis split into its way and its sign: "-pitch" -> ["pitch", true] (body.py axis_of). @param {any} p */
export const axisOf = p => [String(p.axis || "").replace(/^-/, ""), String(p.axis || "").startsWith("-")];
/** Is it a joint (has an axis that can be signed and a range)? @param {any} p */
export const isJoint = p => JOINTS.includes(p.type);

/** The other side's name: "left" and "right" swapped (whole words, either case), or "" if it names no side.
 *  @param {string} n */
export function otherSide(n) {
  if (!/\b(left|right)\b/i.test(n)) return "";
  return n.replace(/\b(left|right)\b/gi, w => {
    const o = /left/i.test(w) ? "right" : "left";
    return w[0] === w[0].toUpperCase() ? o[0].toUpperCase() + o.slice(1) : o;
  });
}

/** A limb copied to the other side: the part and everything hanging from it, each named for the other side,
 *  drawn mirrored across the body (each view's x turned round the body's), an offset_mm's x turned round, a roll
 *  or yaw turning the other way (mirrored, pitch doesn't), each channel moved by offset (null: the probe finds it)
 *  and each port left for the probe. It hangs from the other side's part if there is one, else the same parent.
 *  Refused (an Error saying why) when a name says no side or the other side is already drawn.
 *  @param {any} b @param {string} name the limb's first part @param {number | null} offset what its channels move by */
export function mirror(b, name, offset) {
  const limb = [name, ...below(b, name)];
  const bad = limb.filter(n => !otherSide(n));
  if (bad.length) throw new Error(`name each part of the limb for its side (left or right): ${bad.join(", ")}`);
  const there = limb.map(otherSide).filter(n => n in b.parts);
  if (there.length) throw new Error(`the other side is already drawn: ${there.join(", ")}`);
  const out = copy(b), root = rootOf(b), mid = /** @type {Record<string, number>} */ ({});
  for (const [v, xy] of Object.entries((b.parts[root] || {}).at || {})) mid[v] = /** @type {number[]} */ (xy)[0];
  for (const n of limb) {
    const p = copy(b.parts[n]), up = n === name ? (otherSide(p.parent) in b.parts ? otherSide(p.parent) : p.parent) : otherSide(p.parent);
    p.parent = up;
    for (const [v, xy] of Object.entries(p.at || {})) if (v in mid) p.at[v] = [Math.max(0, Math.min(400, 2 * mid[v] - xy[0])), xy[1]];
    if (Array.isArray(p.offset_mm)) p.offset_mm = [-p.offset_mm[0] + 0, p.offset_mm[1], p.offset_mm[2]];
    const [ax, back] = axisOf(p);
    if (isJoint(p) && (ax === "roll" || ax === "yaw")) p.axis = (back ? "" : "-") + ax;
    if ("channel" in p) p.channel = p.channel === null || offset === null ? null : p.channel + offset;
    if ("port" in p) p.port = null;
    for (const k of ["measured", "documented", "joint_map", "zero"]) delete p[k];   // the other side's own, to find again
    out.parts[otherSide(n)] = p;
  }
  return out;
}

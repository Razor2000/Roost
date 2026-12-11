// @ts-check
// What the robot is told, as a pose (proposal 0054): the Model tab moves the robot's model as it's
// told to move and draws what it reads back. Kept free of the page (no DOM, no fetch), so
// test_told.mjs tests it alone.
//
// Two things are heard:
//   - a letter sent on the app's link (js/link.js: Drive, Send, the Move library, Map): its
//     move in the profile (by "code") and, if it's in the move library, that move's frames;
//   - a servo the probe sets or reads (Robot-Probe/probe.html posts {probe: "told" | "read" | "off"}),
//     in its driver's units: {channel, value, centre, perDeg}.
// Only what's sent or read is shown: a letter with no keyframes, or one that isn't a move, is listed
// as not shown, with why; nothing is guessed (a program running on the controller says nothing on
// the link about most of its moves).
//
// Values are in the controller's units: roboBASIC's (10-190, 100 the centre, about 1 per degree) for
// the move library and the RoboNova; a probe driver says its own (µs on an SSC-32: centre 1500,
// about 10 per degree). A joint's angle in the body drawing is (value - its centre) / units per
// degree, turned round if its joint_map's direction is -1.

/** roboBASIC's units: the move library's, the RoboNova's and the demo robot's. */
export const ROBOBASIC = { centre: 100, perDeg: 1 };

/** Units per degree from a driver's range (the probe's drivers: 10-190 → 1, 600-2400 µs → 10).
 *  @param {{min: number, max: number}} range */
export const perDegOf = range => (range.max - range.min) / 180;

/** Which part of the body drawing is on each channel: {channel: part name} (servos and steppers).
 *  @param {any} body a body.json, or null */
export function partsByChannel(body) {
  /** @type {Record<number, string>} */ const out = {};
  for (const [n, p] of Object.entries((body && body.parts) || {}))
    if ((p.type === "servo" || p.type === "stepper") && Number.isInteger(p.channel)) out[p.channel] = n;
  return out;
}

/** The channels grouped by limb, for a move's frames (the Move library): one group for each chain of joints hung
 *  from a part that isn't one (a leg from the torso), in the drawing's order, named by its first and last joint;
 *  then every other channel below n. Any robot's: nothing here knows a humanoid's channels.
 *  @param {any} body a body.json, or null (then one group of every channel) @param {number} n how many channels
 *  @returns {[string, number[]][]} */
export function jointGroups(body, n) {
  const ps = (body && body.parts) || {}, byCh = partsByChannel(body);
  const isJoint = (/** @type {string} */ name) => !!ps[name] && (ps[name].type === "servo" || ps[name].type === "stepper");
  /** The joint at the top of a joint's chain: its parent's parent... while they're joints. @param {string} name */
  const top = name => { const seen = new Set([name]); let p = name;
    while (isJoint(ps[p].parent) && !seen.has(ps[p].parent)) { p = ps[p].parent; seen.add(p); } return p; };
  /** @type {Map<string, string[]>} */ const chains = new Map();
  for (const name of Object.keys(ps)) if (Number.isInteger(ps[name].channel) && isJoint(name)) {
    const t = top(name);
    chains.set(t, [...(chains.get(t) || []), name]);
  }
  const cap = (/** @type {string} */ s) => s.charAt(0).toUpperCase() + s.slice(1);
  /** @type {[string, number[]][]} */ const out = [...chains.values()].map(names => [
    names.length === 1 ? cap(names[0]) : `${cap(names[0])} to ${names[names.length - 1]}`, names.map(x => ps[x].channel)]);
  const rest = [...Array(Math.max(0, n)).keys()].filter(c => !(c in byCh));
  if (rest.length) out.push([out.length ? "Other channels" : "Channels", rest]);
  return out;
}

/** A channel's value as the angle of its part in the body drawing, in degrees from its zero.
 *  @param {any} part @param {number} value @param {{centre: number, perDeg: number}} units */
export function toDegrees(part, value, units) {
  const centre = Number.isFinite(part && part.centre) ? part.centre : units.centre;
  const dir = part && part.joint_map && +part.joint_map.direction === -1 ? -1 : 1;
  return dir * (value - centre) / (units.perDeg || 1);
}

/** Channel values ({channel: value}) as a pose for the body drawing ({part: degrees}); channels on no
 *  part are left out. @param {any} body @param {Record<number, number>} values @param {{centre: number, perDeg: number}} units */
export function poseOf(body, values, units) {
  const byCh = partsByChannel(body), ps = (body && body.parts) || {};
  /** @type {Record<string, number>} */ const out = {};
  for (const [c, v] of Object.entries(values)) { const n = byCh[+c]; if (n && Number.isFinite(v)) out[n] = toDegrees(ps[n], v, units); }
  return out;
}

/** The poses a library move goes through, frame by frame ({channel: value} each, every channel set so
 *  far), as the URDF viewer plays it: from the standard pose unless it starts anywhere ("start": "any").
 *  @param {any} move a move from the library's moves.json @param {any[]} library all its moves */
export function framePoses(move, library) {
  /** @type {Record<number, number>} */ let now = {};
  const std = library.find(m => m.name === "standard_pose");
  const set = (/** @type {any} */ f) => (f.servos || []).forEach((/** @type {number | null} */ v, /** @type {number} */ c) => { if (v !== null && v !== undefined) now[c] = v; });
  if (std && move.start !== "any") std.frames.forEach(set);
  return (move.frames || []).map((/** @type {any} */ f) => { set(f); now = { ...now }; return now; });
}

/** What a letter sent on the app's link tells the robot: its move and the poses it goes through, or
 *  why there's no pose. @param {string} letter
 *  @param {{moves?: Record<string, any>, commands?: Record<string, string>}} profileMoves the profile's moves (python.js moves_json)
 *  @param {any[] | null} library the robot's move library (moves.json "moves"), or null if it has none
 *  @returns {{line: string, move?: string, poses?: Record<number, number>[], seconds?: number, why?: string}} */
export function heardLetter(letter, profileMoves, library) {
  const moves = (profileMoves && profileMoves.moves) || {}, commands = (profileMoves && profileMoves.commands) || {};
  const entry = Object.entries(moves).find(([, m]) => m && m.code === letter);
  if (!entry) {
    const cmd = Object.entries(commands).find(([, c]) => c === letter);
    return { line: `> ${letter}`, why: cmd ? `the ${cmd[0].replace(/_/g, " ")} command: not a move` : "not a move this robot's profile knows" };
  }
  const name = entry[0], shown = name.replace(/_/g, " ");
  const m = library && library.find(x => x.name === name || (x.aliases || []).includes(name));
  if (!m || !(m.frames || []).length)
    return { line: `> ${letter}  ${shown}`, move: name, why: library ? "not in the move library: no keyframes to show" : "this robot has no move library (keyframes) yet" };
  const poses = framePoses(m, library);
  return { line: `> ${letter}  ${shown} (frames 1-${poses.length})`, move: name, poses, seconds: m.time_s > 0 ? m.time_s : 0.3 * poses.length };
}

/** What the probe says it did ({probe: "told" | "read" | "off", channel, value, centre, perDeg}), as a
 *  line and the channel values it changes. @param {any} msg @param {Record<number, string>} byCh partsByChannel
 *  @returns {{line: string, told?: Record<number, number>, read?: Record<number, number>, off?: number[], units: {centre: number, perDeg: number}}} */
export function heardProbe(msg, byCh) {
  const units = { centre: +msg.centre || ROBOBASIC.centre, perDeg: +msg.perDeg || ROBOBASIC.perDeg };
  const ch = msg.channel, name = Number.isInteger(ch) && byCh[ch] ? ` ${byCh[ch]}` : "";
  if (msg.probe === "off") {
    const chans = Number.isInteger(ch) ? [ch] : Object.keys(byCh).map(Number);
    return { line: Number.isInteger(ch) ? `Probe: ch ${ch}${name} off` : "Probe: ALL OFF", off: chans, units };
  }
  if (msg.probe === "read") return { line: `Read  ch ${ch}${name}  ${msg.value}`, read: { [ch]: +msg.value }, units };
  return { line: `Probe: ch ${ch}${name} to ${msg.value}`, told: { [ch]: +msg.value }, units };
}

// @ts-check
// The Robot Control Room: the probe's answers against the variant (proposal 0107, Decision 0054). For a robot that
// talks back, stage 2 (Native program control) is the probe: what it finds, nudges and reads is compared here with
// the variant's body drawing (its joints and their channels) and its add-ons' sensors (their ports), and made into
// the stage's records (Software/robots.py RECORDS: "servos", "nudge", "sensors"). js/control.js saves them; the
// probe page (Robot-Probe/probe.html) does the finding, the nudging and the reading, and takes the nudge's size,
// the ways it tries and the test of its read-back from here (NUDGE_BY, nudgeWays, nudgeFollowed, holdAgrees).
// Free of the page, so test_probecheck.mjs runs it in Node.

const JOINTS = ["servo", "stepper"];

/** How far a joint is nudged each way, in the controller's units (the maintainer, 2026-12-02). */
export const NUDGE_BY = 5;

/** The drawing's joints, in its order: {name, channel} (channel null: not plugged in, in the drawing).
 *  @param {any} body @returns {{name: string, channel: number | null}[]} */
export function jointsOf(body) {
  return Object.entries((body && body.parts) || {}).filter(([, p]) => JOINTS.includes(p.type))
    .map(([name, p]) => ({ name, channel: p.channel == null ? null : +p.channel }));
}

/** The sensors that return a reading on a port: the add-ons' (proposal 0105: [{name, port, input}], an input such
 *  as the IR receiver left out), or with no such list the drawing's sensor parts.
 *  @param {any[] | null | undefined} addons @param {any} body @param {boolean} [demo] the demo robot answered
 *  @returns {{name: string, port: number}[]} */
export function sensorsOf(addons, body, demo = false) {
  // on the demo robot only what the simulator models returns a reading (proposal 0105): the others aren't asked for
  if (Array.isArray(addons)) return addons.filter(x => x && x.port != null && !x.input && (!demo || x.simulated)).map(x => ({ name: String(x.name || x.addon || x.at || `port ${x.port}`), port: +x.port }));
  return Object.entries((body && body.parts) || {}).filter(([, p]) => p.type === "sensor" && p.port != null).map(([name, p]) => ({ name, port: +p.port }));
}

/** Find servos, as a record: the joints' channels that answered, the joints that didn't (by name), and channels
 *  that answered with no joint on them. @param {any} body @param {{ch: number, pos: number}[]} answers @param {string} date */
export function servosRecord(body, answers, date) {
  const got = new Set(answers.filter(a => a.pos > 0).map(a => a.ch)), joints = jointsOf(body);
  const mine = new Set(joints.map(j => j.channel).filter(c => c != null));
  return { date, found: joints.filter(j => j.channel != null && got.has(j.channel)).map(j => /** @type {number} */ (j.channel)).sort((a, b) => a - b),
    missing: joints.filter(j => j.channel == null || !got.has(j.channel)).map(j => j.name),
    extra: [...got].filter(c => !mine.has(c)).sort((a, b) => a - b) };
}

/** Read the sensors, as a record: each sensor's port and reading, and those that returned nothing, or 0 or 255 (the
 *  probe's own rule for "read": a reading that isn't 0 or 255).
 *  @param {{name: string, port: number}[]} sensors @param {{port: number, raw: number}[]} readings @param {string} date */
export function sensorsRecord(sensors, readings, date) {
  const raw = new Map(readings.map(r => [r.port, r.raw]));
  const ok = (/** @type {number | undefined} */ v) => typeof v === "number" && v > 0 && v < 255;
  return { date, read: sensors.filter(s => ok(raw.get(s.port))).map(s => ({ name: s.name, port: s.port, raw: raw.get(s.port) })),
    missing: sensors.filter(s => !ok(raw.get(s.port))).map(s => s.name) };
}

/** Where a nudge sends a joint, in the order tried: each is gone to and come back from, and the first the read-back
 *  follows is enough (a joint pressed against something one way, a grip against the hand or a leg against the mat,
 *  still shows it works the other way). way: +1 or -1 for a joint that's free one way only in its start layout: it's
 *  sent that way alone. One the controller's range leaves no room for isn't tried.
 *  @param {number} start @param {number} by @param {number} min @param {number} max @param {number} [way] @returns {number[]} */
export function nudgeWays(start, by, min, max, way = 0) {
  const clamp = (/** @type {number} */ v) => Math.max(min, Math.min(max, Math.round(v)));
  return (way > 0 ? [start + by] : way < 0 ? [start - by] : [start + by, start - by]).map(clamp).filter(t => Math.abs(t - start) >= 2);
}

// ---------------------------------------------------------------- the start layout (stages.json "layouts")
/** The layout's number for a part: the longest key its name ends with, else "*". @param {Record<string, number> | undefined} map
 *  @param {string} name @returns {number | undefined} */
function byEnd(map, name) {
  const keys = Object.keys(map || {}).filter(k => k !== "*" && name.endsWith(k)).sort((a, b) => b.length - a.length);
  return keys.length ? /** @type {any} */ (map)[keys[0]] : map && "*" in map ? map["*"] : undefined;
}

/** Where each joint should read in its kind's start layout, and the way it's free to be nudged: for every joint on
 *  a channel whose drawing says how its servo's value and the model's angle go together (joint_map: the angle at
 *  100, and the direction): value = 100 + (angle - angle at 100) / direction (Software/Simulation/moves/basic_moves.py
 *  value()). "checked" is false for one the layout doesn't hold to it. free: +1 or -1 in the SERVO's units, or 0.
 *  @param {any} body @param {any} layout
 *  @returns {{name: string, channel: number, expected: number, checked: boolean, free: number}[]} */
export function layoutExpect(body, layout) {
  if (!layout || !body) return [];
  const out = [];
  for (const [name, p] of Object.entries(body.parts || {})) {
    const jm = p.joint_map;
    if (!JOINTS.includes(p.type) || p.channel == null || !jm || jm.model_deg_at_100 == null) continue;
    const deg = byEnd(layout.joints, name), d = +jm.direction < 0 ? -1 : 1;
    if (deg === undefined) continue;
    const way = byEnd(layout.free, name) || 0;
    out.push({ name, channel: +p.channel, expected: Math.max(10, Math.min(190, Math.round(100 + (deg - +jm.model_deg_at_100) / d))),
      checked: !(layout.unchecked || []).some((/** @type {string} */ u) => name.endsWith(u)), free: way ? Math.sign(way * d) : 0 });
  }
  return out;
}

/** Find servos' readings against the start layout, as a record: the joints read further from it than its tolerance,
 *  each in words. A joint that didn't answer isn't one of them (Find servos' own record says so).
 *  @param {any} body @param {any} layout @param {{ch: number, pos: number}[]} answers @param {string} date */
export function layoutRecord(body, layout, answers, date) {
  const pos = new Map(answers.filter(a => a.pos > 0).map(a => [a.ch, a.pos])), tol = layout.tolerance;
  return { date, name: layout.name, tolerance: tol,
    off: layoutExpect(body, layout).filter(e => e.checked && pos.has(e.channel) && Math.abs(/** @type {number} */ (pos.get(e.channel)) - e.expected) > tol)
      .map(e => `${e.name} (reads ${pos.get(e.channel)}, the layout ${e.expected})`) };
}

/** Did the read-back follow one nudge, out and back? It must read at least 2 units the way it was sent, and come
 *  back to within 3 of where it started.
 *  @param {number} start @param {number} target @param {number | null} out @param {number | null} back */
export function nudgeFollowed(start, target, out, back) {
  if (out == null || back == null) return false;
  return (out - start) * Math.sign(target - start) >= 2 && Math.abs(back - start) <= 3;
}

/** How far a servo's reading as it's switched on may be from what Find servos read before it's taken as a jump. */
export const HOLD_JUMP = 8;
/** Does the reading a servo was switched on at agree with what Find servos read (nothing read before: yes)?
 *  @param {number | null | undefined} before @param {number} now */
export const holdAgrees = (before, now) => before == null || Math.abs(now - before) <= HOLD_JUMP;

/** A nudge record back as the probe's results, so only the rest need nudging again: the joints that moved and were
 *  confirmed, and those whose read-back didn't follow; the unconfirmed aren't there.
 *  @param {any} body @param {any} record @returns {{ch: number, name: string, moved: boolean, confirmed: boolean}[]} */
export function nudgeResults(body, record) {
  if (!record) return [];
  const out = [];
  for (const j of jointsOf(body)) {
    if (j.channel == null) continue;
    if ((record.moved || []).includes(j.name)) out.push({ ch: j.channel, name: j.name, moved: true, confirmed: true });
    else if ((record.failed || []).includes(j.name)) out.push({ ch: j.channel, name: j.name, moved: false, confirmed: true });
  }
  return out;
}

/** The nudge, as a record. A joint is "moved" when its read-back followed and the person said it was the one the
 *  drawing shows; "failed" when the read-back didn't follow; "unconfirmed" when it moved and they didn't say yes
 *  (said no, or it wasn't reached).
 *  @param {any} body @param {{ch: number, moved: boolean, confirmed: boolean}[]} results @param {number} by @param {string} date */
export function nudgeRecord(body, results, by, date) {
  const of = new Map(results.map(r => [r.ch, r])), out = { date, by, moved: /** @type {string[]} */ ([]), failed: /** @type {string[]} */ ([]), unconfirmed: /** @type {string[]} */ ([]) };
  for (const j of jointsOf(body)) {
    const r = j.channel == null ? null : of.get(j.channel);
    (!r ? out.unconfirmed : !r.moved ? out.failed : !r.confirmed ? out.unconfirmed : out.moved).push(j.name);
  }
  return out;
}

// ---------------------------------------------------------------- the power ramp (stages.json "ramps")
/** The ramp's steps for this drawing: each step's name, the channels it switches on (the joints whose names start
 *  with one of its "hold", "*" every joint left; one an earlier step holds isn't taken again) and whether it's
 *  held still (nothing rocked), how far it rocks (its own "rock", else the ramp's) and how many times in a row (1
 *  unless it says). @param {any} body @param {any} ramp
 *  @returns {{name: string, channels: number[], still: boolean, rock: number, times: number}[]} */
export function rampSteps(body, ramp) {
  if (!ramp || !body) return [];
  const left = jointsOf(body).filter(j => j.channel != null);
  return (ramp.steps || []).map((/** @type {any} */ s) => {
    const take = left.filter(j => (s.hold || []).some((/** @type {string} */ h) => h === "*" || j.name.startsWith(h)));
    for (const j of take) left.splice(left.indexOf(j), 1);
    return { name: s.name, channels: take.map(j => /** @type {number} */ (j.channel)), still: !!s.still, rock: s.rock || ramp.rock, times: s.times || 1 };
  });
}

/** Have the volts sagged? The last step's, more than the fraction below the first step's (nothing held).
 *  @param {{volts: number}[]} steps @param {number} sag */
export const rampSagged = (steps, sag) => steps.length > 1 && steps[steps.length - 1].volts < steps[0].volts * (1 - sag);

/** The ramp as a record: the steps done ({name, held, still, volts, amps}; a step's own rock and times where it had
 *  them, and the AD ports read at it, "ad": [{port, raw}], where they were), how far it rocked, why it stopped early
 *  ("": it didn't; a brown-out says the step it reset at). @param {{rock: number, steps: any[], stopped: string}} result @param {string} date */
export const rampRecord = (result, date) => ({ date, rock: result.rock, steps: result.steps.map(s => ({ name: s.name, held: s.held, still: !!s.still, volts: s.volts, amps: s.amps,
  ...(s.rock && s.rock !== result.rock ? { rock: s.rock } : {}), ...(s.times > 1 ? { times: s.times } : {}), ...(Array.isArray(s.ad) && s.ad.length ? { ad: s.ad } : {}) })),
  stopped: result.stopped || "" });

/** Was a failure part-way through the ramp the controller resetting (a brown-out)? The program forgets it was armed
 *  when it restarts, so it refuses the rock; or it stopped answering, and answers its name again now.
 *  @param {string} error what the failed command threw @param {boolean} answersNow whether "?" is answered after it */
export const rampBrownout = (error, answersNow) => /not armed/.test(error) || (/no reply/.test(error) && answersNow);

/** The drawing's power figures from a ramp that ran to its end (Software/body.py "power"): what it drew held still
 *  (its last still step with servos held), the most it drew, at which step (from 1) and the volts then; with the
 *  steps. null from one that stopped early or has no held-still step. @param {any} rec */
export function rampPower(rec) {
  if (!rec || rec.stopped || !Array.isArray(rec.steps) || !rec.steps.length) return null;
  const still = [...rec.steps].reverse().find(s => s.held > 0 && s.still) || null;
  let top = 0;
  rec.steps.forEach((/** @type {any} */ s, /** @type {number} */ i) => { if (s.amps > rec.steps[top].amps) top = i; });
  if (!still || !(still.amps > 0) || !(rec.steps[top].amps > 0)) return null;
  return { hold_a: still.amps, max_a: rec.steps[top].amps, max_step: top + 1, volts_at_max: rec.steps[top].volts, steps: rec.steps };
}

// ---------------------------------------------------------------- the range check (stage 4, before the zero pose)
/** How close a joint's two ends may read before it's taken as not moved (the controller's units). */
export const RANGE_STILL = 3;
/** How far short of the drawing's range (range_deg's span; about 1 unit a degree on the RoboNova's controller) a
 *  joint's span may be before it's said to be narrow. */
export const RANGE_SHORT = 15;

/** The range check for this drawing (the maintainer, 2026-12-10): every joint on a channel, moved by hand with the
 *  servos off to one end of its travel and the other, and read at each. "deg": the drawing's range_deg
 *  ([lo, hi]), if it has one. @param {any} body
 *  @returns {{name: string, channel: number, deg: number[] | null}[]} */
export function rangePlan(body) {
  const parts = (body && body.parts) || {};
  return jointsOf(body).filter(j => j.channel != null).map(j => {
    const r = parts[j.name].range_deg;
    return { name: j.name, channel: /** @type {number} */ (j.channel), deg: Array.isArray(r) && r.length === 2 ? [+r[0], +r[1]] : null };
  });
}

/** The range check as a record: each joint's two ends ({name, channel, min, max}, in the controller's units: they
 *  become degrees once its zero is known), those that read nothing at an end or whose ends are within RANGE_STILL
 *  of each other ("off", in words: it didn't move, or wasn't moved), and those short of the drawing's range by
 *  more than RANGE_SHORT, or reading at the controller's own limit ("narrow", in words: kept, never what makes the
 *  record bad). @param {{name: string, channel: number, a: number | null, b: number | null, deg?: number[] | null}[]} joints
 *  a and b: the two ends as read (0 or null: nothing) @param {string} date @param {number} [min] @param {number} [max] the controller's limits */
export function rangeRecord(joints, date, min = 10, max = 190) {
  /** @type {string[]} */
  const off = [], narrow = [];
  const out = joints.map(j => {
    const a = j.a || null, b = j.b || null;
    const lo = a == null || b == null ? (a ?? b) : Math.min(a, b), hi = a == null || b == null ? (a ?? b) : Math.max(a, b);
    if (a == null || b == null) off.push(`${j.name} (read ${a == null && b == null ? "nothing" : "only one end"})`);
    else if (hi - lo <= RANGE_STILL) off.push(`${j.name} (both ends read ${lo} to ${hi}: it didn't move)`);
    else {
      const want = j.deg ? j.deg[1] - j.deg[0] : null;
      const limit = lo <= min || hi >= max;
      if (want != null && want - (hi - lo) > RANGE_SHORT) narrow.push(`${j.name}: ${hi - lo} units, the drawing says ${want}°` + (limit ? `, and it reached the controller's limit (${lo <= min ? min : max})` : ""));
      else if (limit) narrow.push(`${j.name}: it reached the controller's limit (reads ${lo} to ${hi}; the controller goes ${min} to ${max}), so it may go further`);
    }
    return { name: j.name, channel: j.channel, min: lo, max: hi };
  });
  return { date, joints: out, off, narrow };
}

// ---------------------------------------------------------------- the zero pose (stage 4 over the link)
/** How far a joint may read from where it was sent, held in its zero pose, before it's flagged (the controller's
 *  units): a servo pushed further than this is fighting a load, or isn't where it says. */
export const ZERO_TOLERANCE = 6;

/** A zero pose for this drawing (one of the kind's, stages.json "zero_poses": its "joints" are read as a
 *  layout's): every joint on a channel, where the drawing puts it in the pose and its other side's name (left ...
 *  and right ...), if it has one. A pose is one whose angles can be checked (the maintainer, 2026-12-03: a
 *  controller's all-centred pose gives nothing to judge by). A position check (stages.json "zero_checks") is
 *  planned the same way: its "turn" is how far each joint is from its zero in it. A joint's zero is its "zero" if it has one, else what its joint_map says (the value at the model's
 *  0 degrees), else its "centre" or the controller's; the pose turns it from there by the layout's angle ("turn",
 *  in the servo's units: 0 for a joint with no joint_map, which can't be turned by degrees), inside the range.
 *  The zero a trimmed value stands for is that value less its turn.
 *  @param {any} body @param {number} centre @param {any} [layout] @param {number} [min] @param {number} [max]
 *  "placed" is false for a joint with neither a zero nor a joint_map (a grip): nothing says where it belongs, so
 *  the probe holds it where it lies and no zero is written for it.
 *  @returns {{name: string, channel: number, value: number, turn: number, placed: boolean, pair: string}[]} */
export function zeroPlan(body, centre, layout, min = 10, max = 190) {
  if (!body) return [];
  const parts = body.parts || {}, other = (/** @type {string} */ n) => n.startsWith("left ") ? "right " + n.slice(5) : n.startsWith("right ") ? "left " + n.slice(6) : "";
  return jointsOf(body).filter(j => j.channel != null).map(j => {
    const p = parts[j.name], o = other(j.name), jm = p.joint_map, mapped = !!jm && jm.model_deg_at_100 != null, d = mapped && +jm.direction < 0 ? -1 : 1;
    const zero = Math.round(+(p.zero ?? (mapped ? 100 - +jm.model_deg_at_100 / d : p.centre ?? centre)));
    const deg = mapped && layout ? byEnd(layout.joints, j.name) || 0 : 0;
    const value = Math.max(min, Math.min(max, Math.round(zero + deg / d)));
    return { name: j.name, channel: /** @type {number} */ (j.channel), value, turn: Math.round(deg / d), placed: mapped || p.zero != null, pair: o && parts[o] && parts[o].channel != null ? o : "" };
  });
}

/** The zero pose as a record: each joint's value sent, where it read and the zero that stands for (the value
 *  less the pose's turn), and those reading further from where they were sent than the tolerance, or with no
 *  reading, in words. One only held where it lay (placed: false) has no zero. pose: the zero pose's name.
 *  checks: the position checks answered after it, each {name, true} (kept; they never make the record bad).
 *  @param {{name: string, sent: number, read: number | null, turn?: number, placed?: boolean}[]} joints @param {string} date @param {string} [pose]
 *  @param {{name: string, true: boolean}[]} [checks] */
export function zeroRecord(joints, date, pose = "", checks = []) {
  return { date, pose, tolerance: ZERO_TOLERANCE, checks: (checks || []).map(c => ({ name: String(c.name), true: c.true === true })), joints: joints.map(j => ({ name: j.name, sent: j.sent, read: j.read, zero: j.placed === false ? null : j.sent - (j.turn || 0) })),
    off: joints.filter(j => j.read == null || Math.abs(j.read - j.sent) > ZERO_TOLERANCE).map(j => `${j.name} (sent to ${j.sent}, reads ${j.read ?? "nothing"})`) };
}

/** The changes /api/body takes to write a good zero pose's values as the drawing's zeros (a joint's zero is its
 *  own, never a mirror). @param {any} rec the record @param {string} variant */
export const zeroChanges = (rec, variant) => rec.joints.filter((/** @type {any} */ j) => j.zero != null).map((/** @type {any} */ j) =>
  ({ variants: [variant], part: j.name, field: "zero", value: j.zero, how: "measured", source: `the zero pose over its link${rec.pose ? ` (${rec.pose})` : ""}, ${rec.date.slice(0, 10)}` }));

/** The standing test's pose for this drawing: every joint on a channel with a value in the robot's standing pose
 *  (robot.json "standard_pose", a value a channel), shifted by how far its zero was found from where its joint_map
 *  had it (a joint with no zero yet isn't shifted). A joint with neither a zero nor a joint_map (a grip) is held
 *  where it lies ("placed": false). "ready": every joint that can have a zero has one.
 *  @param {any} body @param {number[] | null | undefined} standing @param {number} [min] @param {number} [max]
 *  @returns {{ready: boolean, joints: {name: string, channel: number, value: number, turn: number, placed: boolean, pair: string}[]}} */
export function standPlan(body, standing, min = 10, max = 190) {
  if (!body || !Array.isArray(standing)) return { ready: false, joints: [] };
  const parts = body.parts || {};
  let ready = true;
  const joints = zeroPlan(body, 100).filter(j => typeof standing[j.channel] === "number").map(j => {
    const p = parts[j.name], jm = p.joint_map, mapped = !!jm && jm.model_deg_at_100 != null, d = mapped && +jm.direction < 0 ? -1 : 1;
    const had = mapped ? 100 - +jm.model_deg_at_100 / d : p.centre ?? 100;       // where the drawing had its zero
    if (mapped && p.zero == null) ready = false;
    return { ...j, value: Math.max(min, Math.min(max, Math.round(standing[j.channel] + (p.zero != null ? p.zero - had : 0)))), turn: 0, placed: mapped || p.zero != null };
  });
  return { ready: ready && joints.some(j => j.placed), joints };
}

/** The standing test as a record: each joint's value sent and read, those reading further from it than the
 *  tolerance, and whether the person said it stood true.
 *  @param {{stood: boolean, joints: {name: string, sent: number, read: number | null}[]}} result @param {string} date */
export function standRecord(result, date) {
  const z = zeroRecord(result.joints, date);
  return { date, stood: result.stood === true, tolerance: z.tolerance, joints: z.joints.map((/** @type {any} */ j) => ({ name: j.name, sent: j.sent, read: j.read })), off: z.off };
}

/** The sign-off the probe's records give the drawing ("measured": "channels"), with its date (YYYY-MM-DD).
 *  @param {string} date */
export const probeSignoff = date => `probe: every channel answered and moved, ${date.slice(0, 10)}`;

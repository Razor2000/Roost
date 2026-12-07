// @ts-check
// A robot's Sim readiness (proposal 0054, Decision 0041): the steps that make its simulations
// trustworthy, in order, each ready, guessed, missing, optional or not built yet, with why, the stage
// it comes from and the page that does it. Worked out from what's already there, never stored: its
// robot.json paths, its body drawing (body.json), its move library and its variant's stage statuses.
// A value counts as measured once the stage that measures it is robot-tested on this variant (the
// maintainer's choice, 2026-11-24); until then it's documented when every value of it comes from a
// document (the drawing's "documented": the maker's manual, a datasheet; the maintainer, 2026-11-26),
// else guessed (the demo robot's numbers, scaled). A demo robot's stages are robot-tested
// (Decision 0035), so its guesses show as ready too.
// The gate (proposal 0061, Decision 0042): a Get it working stage passes only once the Sim readiness
// steps it "leaves" (stages.json) are met, judged from the values themselves: every one recorded in
// the drawing's "measured" (for ready), or in its "measured" or "documented" (for documented). Not
// from the steps' states, which only count a value as measured once its stage is robot-tested.
// Kept free of the page (no DOM, no fetch): test_readiness.mjs tests it alone.

/** "1 sensor", "2 sensors". @param {number} n @param {string} word */
const count = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

/** The states, best first, with their marks. */
export const STATES = { ready: "✔", documented: "◐", guessed: "~", optional: "○", missing: "✗", later: "░" };

/** The stages Sim readiness depends on: every step's measuring stages (1 Switch on, 2 Native program control,
 *  3 Power, 4 Zero, 5 Calibrate, 6 Its moves, 7 Matches its simulation, 12 Finds its limits, 15 and 16).
 *  The project page links these to Model. */
export const READINESS_STAGES = ["bringup", "language", "power", "zero", "calibrate", "moves", "simcheck", "limits", "ros2model", "ros2"];

/** The steps that depend on a stage (it's among their measuring stages). @param {Step[]} steps @param {string} stage */
export const stepsFrom = (steps, stage) => steps.filter(s => s.by.includes(stage));

/** @typedef {{name: string, has: boolean, from: "measured" | "documented" | "", src: string}} Value
 *  One value a step needs: whether it's there, and where it came from (the source's text, from the
 *  drawing's "measured" or "documented" on the part or the whole robot). */

/** A field of a part or of the whole drawing, as a Value. @param {string} name @param {any} o @param {string} field @returns {Value} */
function value(name, o, field) {
  const v = o && o[field], m = o && o.measured && o.measured[field], d = o && o.documented && o.documented[field];
  return { name, has: v !== undefined && v !== null, from: m ? "measured" : d ? "documented" : "", src: String(m || d || "") };
}
/** @param {any} body */
const partsOf = body => Object.entries((body && body.parts) || {}).map(([name, p]) => ({ ...p, name }));
/** @param {any} body */
const jointsOf = body => partsOf(body).filter(p => p.type === "servo" || p.type === "stepper");
/** @param {any} body */
const sensorsOf = body => partsOf(body).filter(p => p.type === "sensor");
/** The whole robot weighed (the drawing's own "mass_g", proposal 0059) stands for its parts' masses. @param {any} body */
const wholeWeight = body => !!body && body.mass_g > 0;

/** The values each step needs, from the variant's body drawing (proposal 0061's table): said once,
 *  for both readiness() and gate(). A step not here has no values (it's there or it isn't).
 *  @type {Record<string, (body: any) => Value[]>} */
export const VALUES = {
  overall: b => [value("the whole robot", b, "size_mm")],
  weight: b => wholeWeight(b) ? [value("the whole robot", b, "mass_g")] : partsOf(b).map(p => value(p.name, p, "mass_g")),
  // the sign-off is only ever measured: every joint and sensor answered (the probe) or ticked on film
  body: b => [{ name: "the sign-off", has: !!(b && b.measured && b.measured.channels),
    from: b && b.measured && b.measured.channels ? "measured" : "", src: String((b && b.measured && b.measured.channels) || "") }],
  size: b => jointsOf(b).map(p => value(p.name, p, "length_mm")),
  power: b => [value("the whole robot", b, "power")],
  zeros: b => jointsOf(b).map(p => value(p.name, p, "zero")),
  ranges: b => jointsOf(b).map(p => value(p.name, p, "range_deg")),
  sensors: b => sensorsOf(b).map(p => value(p.name, p, "points")),
};

/** What a step's values give: "ready" (all there and measured), "documented" (all there, measured or
 *  from a document), "guessed" (all there, some a guess), "missing" (none, or one not there).
 *  @param {Value[]} vs @returns {"ready" | "documented" | "guessed" | "missing"} */
function judge(vs) {
  if (!vs.length || vs.some(v => !v.has)) return "missing";
  return vs.every(v => v.from === "measured") ? "ready" : vs.every(v => v.from) ? "documented" : "guessed";
}

/**
 * @typedef {{key: string, name: string, state: keyof typeof STATES, why: string, stage: string, page: string, by: string[]}} Step
 * @param {{paths?: Record<string, string>, example?: boolean, electrics?: any}} rb its robot.json
 * @param {any} body its variant's body.json, or null
 * @param {any[] | null} library its move library's moves, or null
 * @param {{key: string, n: string, name: string, status: string}[]} stages its variant's stages, with their statuses
 * @param {{not_simulated: string[]} | null} [fit] its variant's fit (fits.json, proposal 0091), or null if the
 *   simulator has none for it: the sensing add-ons it fits that the simulator doesn't model are listed, not built yet
 * @returns {Step[]} */
export function readiness(rb, body, library, stages, fit = null) {
  const paths = rb.paths || {};
  const st = (/** @type {string} */ k) => stages.find(s => s.key === k) || { key: k, n: "?", name: k, status: "not started" };
  const tested = (/** @type {string} */ k) => st(k).status === "robot-tested" || st(k).status === "not for this robot";
  const named = (/** @type {string} */ k) => `${st(k).n} ${st(k).name}`;
  /** Where some values come from: how many are there, those still a guess, and the documents named
   * (each source up to its ":"). @param {Value[]} vs */
  const sourced = vs => {
    const has = vs.filter(v => v.has);
    return { n: has.length, guess: has.filter(v => !v.from).map(v => v.name),
      docs: [...new Set(has.map(v => v.src).filter(Boolean).map(s => s.split(":")[0]))] };
  };
  /** One step that's there once `has`, measured once its stages are robot-tested; before that,
   * documented if its values (VALUES[key]) all come from a document or were measured, else guessed.
   * @param {string} key @param {string} name @param {boolean} has @param {string[]} by the stages that measure it
   * @param {string} page @param {string} missing why it's missing @param {string} [there] what's there */
  const measured = (key, name, has, by, page, missing, there = "") => {
    const not = by.filter(k => !tested(k));
    const until = `${not.map(named).join(" and ")} ${not.length > 1 ? "are" : "is"} robot-tested`;
    const src = VALUES[key] ? sourced(VALUES[key](body)) : { n: 0, guess: [], docs: [] };
    const documented = src.n > 0 && !src.guess.length;
    const some = src.n > src.guess.length
      ? `${src.n - src.guess.length} of ${src.n} from ${src.docs.join(", ")}; still a guess: ${src.guess.slice(0, 4).join(", ")}${src.guess.length > 4 ? ` and ${src.guess.length - 4} more` : ""}; ` : "";
    return { key, name, page, stage: by[by.length - 1], by,
      state: /** @type {keyof typeof STATES} */ (!has ? "missing" : !not.length ? "ready" : documented ? "documented" : "guessed"),
      why: !has ? missing : !not.length ? `${there}measured (${by.map(named).join(", ")} robot-tested)`
        : documented ? `${there}from ${src.docs.join(", ")}: to be checked when ${until}`
        : `${there}${some}a guess until ${until}` };
  };
  const joints = jointsOf(body), sensors = sensorsOf(body);
  const moves = (library || []).filter(m => (m.frames || []).length);
  const size = body && Array.isArray(body.size_mm) && body.size_mm.length === 3 ? body.size_mm : null;
  const power = body && body.power;
  const sensorStep = !body ? { key: "sensors", name: "Its sensors placed", state: "missing", why: "needs the body drawing", stage: "calibrate", page: "control:probe", by: ["calibrate"] }
    : !sensors.length ? { key: "sensors", name: "Its sensors placed", state: "ready", why: "no sensors on this variant", stage: "calibrate", page: "control:probe", by: ["calibrate"] }
    : measured("sensors", "Its sensors placed", sensors.every(p => p.points), ["calibrate"], "probe",
      "a sensor in the drawing doesn't say where it points", `${count(sensors.length, "sensor")}, `);
  /** @type {Step[]} */
  const out = [
    // 1 Switch on
    // until it's entered, the outline the drawing's lengths give stands for it (a guess)
    measured("overall", "Its overall size", !!body, ["bringup"], "robot", "needs the body drawing",
      size ? `${size.join(" × ")} mm, ` : "not entered yet (its height, width and depth, at 1 Switch on): "),
    wholeWeight(body)
      ? measured("weight", "Its weight", true, ["bringup"], "robot", "", `the whole robot ${body.mass_g} g, `)
      : measured("weight", "Its weight", !!body, ["bringup"], "robot", "needs the body drawing",
        partsOf(body).some(p => p.mass_g > 0) ? "" : "no part weighed yet: "),
    // 2 Native program control: the drawing signed off; the joints' lengths are 4 Zero's (measured once it's at its zeros)
    measured("body", "The body drawing", !!body, ["language"], "probe",
      "no body drawing (body.json): proposal 0049's Add a robot page makes one", body ? `${count(joints.length, "joint")}, ` : ""),
    measured("size", "Its size", !!body && joints.length > 0 && joints.every(p => p.length_mm > 0), ["zero", "calibrate"], "robot",
      body ? "a joint in the drawing has no length" : "needs the body drawing"),
    // 3 Power: the ramp's results, or robot.json's estimates until then
    measured("power", "Its power", !!body, ["power"], "robot", "needs the body drawing",
      power ? `the most it drew ${power.max_a} A (step ${power.max_step}), `
        : `${rb.electrics ? "robot.json's estimates" : "the servo model's figures"} until 3 Power's ramp finds them: `),
    // 4 Zero, and the ranges found at 12 Finds its limits; a joint with no zero written is at its servo's centre
    measured("zeros", "Its zeros", !!body && joints.length > 0, ["zero"], "robot",
      body ? "no joints in the drawing" : "needs the body drawing",
      joints.length && !joints.some(p => p.zero !== undefined) ? "each joint at its servo's centre: " : ""),
    measured("ranges", "Its ranges", !!body && joints.every(p => Array.isArray(p.range_deg)), ["limits"], "probe",
      body ? "a joint in the drawing has no range" : "needs the body drawing"),
    // 5 Calibrate
    /** @type {Step} */ (sensorStep),
    // what the simulator can't model yet doesn't hold its simulations back (the maintainer, 2026-11-29): not built yet
    { key: "simulated", name: "Its sensors simulated", stage: "simcheck", by: ["simcheck"], page: "experiments",
      state: fit && !fit.not_simulated.length ? "ready" : "later",
      why: !fit ? "the simulator has no fit for this robot yet (fits.json)"
        : fit.not_simulated.length ? `not simulated yet: ${fit.not_simulated.join(", ")} (no model in sensors.json)`
        : "every sensing add-on it fits is modelled (sensors.json)" },
    measured("moves", "Its moves as keyframes", moves.length > 0, ["moves"], "library",
      library ? "its move library has no keyframes" : "no move library (keyframes) yet", `${count(moves.length, "move")}, `),
    { key: "physics", name: "The physics model", stage: "simcheck", by: ["simcheck"], page: "experiments",
      state: paths.urdf && paths.physics_results ? "ready" : "missing",
      why: paths.urdf && paths.physics_results ? "made from its URDF (MuJoCo)"
        : paths.urdf ? "its URDF has no physics set up yet" : "needs a URDF (blocks from the drawing: proposal 0049)" },
    { key: "meshes", name: "Meshes (optional)", stage: "calibrate", by: ["calibrate"], page: "control:probe",
      state: paths.model ? "ready" : "optional", why: paths.model ? "from its CAD model" : "blocks until a part has a CAD model (Decision 0039)" },
    { key: "simcheck", name: "Matches its simulation", stage: "simcheck", by: ["simcheck"], page: "robot",
      state: tested("simcheck") ? "ready" : "missing",
      why: tested("simcheck") ? `${named("simcheck")} robot-tested: its simulations can be trusted`
        : `${named("simcheck")} not robot-tested yet (${st("simcheck").status}): until it is, its simulations are a guess` },
    { key: "ros2model", name: "Described in ROS 2", stage: "ros2model", by: ["ros2model"], page: "robot", state: "later", why: "not built yet (proposal 0050)" },
    { key: "ros2", name: "Runs in ROS 2", stage: "ros2", by: ["ros2"], page: "robot", state: "later", why: "not built yet (proposal 0050)" },
  ];
  return out;
}

/** Are its simulations good? Every step ready but the optional and the later ones. @param {Step[]} steps */
export const good = steps => steps.every(s => s.state === "ready" || s.state === "optional" || s.state === "later");

/** The two states a stage's "leaves" can ask for, and how good each judged state is. */
const RANK = { missing: 0, guessed: 1, documented: 2, ready: 3 };

/**
 * @typedef {{step: string, want: "ready" | "documented", now: "ready" | "documented" | "guessed" | "missing", met: boolean, why: string}} Row
 * A stage's gate (proposal 0061, Decision 0042): each Sim readiness step it "leaves", the state wanted,
 * the state its values give now, met or not, and what's in the way. The stage's done button waits for
 * every row; test_leaves.mjs checks no robot-tested stage has one unmet.
 * @param {any} body the variant's body.json, or null
 * @param {Record<string, string> | undefined} leaves the stage's "leaves" ({step: "ready" | "documented"})
 * @returns {Row[]} */
export function gate(body, leaves) {
  return Object.entries(leaves || {}).map(([step, w]) => {
    const want = /** @type {"ready" | "documented"} */ (w === "documented" ? "documented" : "ready");
    if (!VALUES[step]) return { step, want, now: /** @type {Row["now"]} */ ("missing"), met: false, why: `${step} isn't a step with values` };
    const vs = VALUES[step](body);
    // no sensors on the variant: nothing to place, so nothing in the way
    const now = step === "sensors" && body && !vs.length ? "ready" : judge(vs);
    const notThere = vs.filter(v => !v.has).map(v => v.name);
    const short = vs.filter(v => v.has && (want === "ready" ? v.from !== "measured" : !v.from)).map(v => v.name);
    const list = (/** @type {string[]} */ a) => a.slice(0, 4).join(", ") + (a.length > 4 ? ` and ${a.length - 4} more` : "");
    const why = !body ? "needs the body drawing" : !vs.length && now !== "ready" ? "nothing to record yet"
      : notThere.length ? `not entered yet: ${list(notThere)}`
      : short.length ? `${want === "ready" ? "not measured yet" : "still a guess"}: ${list(short)}`
      : now === "ready" ? "measured" : "from a document or measured";
    return { step, want, now, met: RANK[now] >= RANK[want], why };
  });
}

/** Is every row of a stage's gate met? (A stage with no "leaves" is never held back.) @param {Row[]} rows */
export const gateOpen = rows => rows.every(r => r.met);

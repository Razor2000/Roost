// @ts-check
// A robot's Sim readiness (proposal 0054, Decision 0041): the steps that make its simulations
// trustworthy, in order, each ready, documented, guessed, missing, optional or not built yet, with why, the stage
// it comes from and the page that does it. Worked out from what's already there, never stored: its
// robot.json, its body drawing (body.json), its move library, its variant's stage statuses and the information list
// (proposal 0117: stages.json "information", sent in the robot's summary by Software/robots.py information(): each
// item, whose it is, the stage that collects it, and where the variant has it from).
// A value counts as measured once the stage that collects it is robot-tested on this variant (the
// maintainer's choice, 2026-11-24); until then it's documented when every value of it comes from a
// document (the drawing's "documented": the maker's manual, a datasheet; the maintainer, 2026-11-26),
// else guessed (the demo robot's numbers, scaled). A demo robot's stages are robot-tested
// (Decision 0035), so its guesses show as ready too. An item the variant has from another physical robot (another
// unit, proposal 0115) is never more than documented when it's that robot's own ("whose": "robot", or the design's
// "checked_per_robot"): "from RoboNova-1, not yet measured on this one" (Decision 0056); the design's alone is as the
// other robot had it.
// The gate (proposal 0061): a stage's "leaves" judged from the values themselves: every one recorded in
// the drawing's "measured" (for ready), or in its "measured" or "documented" (for documented); a value measured on
// another robot counts as documented. Software/robots.py gate() says the same, and works each stage's status out
// from it (Decision 0056).
// Kept free of the page (no DOM, no fetch): test_readiness.mjs tests it alone.

/** "1 sensor", "2 sensors". @param {number} n @param {string} word */
const count = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

/** The states, best first, with their marks. */
export const STATES = { ready: "✔", documented: "◐", guessed: "~", optional: "○", missing: "✗", later: "░" };

/** The stages Sim readiness depends on: the stage that collects each information item, the stages that check one
 *  again, and those of the steps that aren't information (stages.json "sim_readiness": Matches its simulation, the
 *  meshes, ROS 2; proposal 0119 part B). The project page links these to Model.
 *  @param {Record<string, any> | null | undefined} info stages.json "information"
 *  @param {{key: string, sim_readiness?: boolean}[]} stages the stages (or a robot's steps, which carry their fields) */
export function readinessStages(info, stages) {
  const out = new Set((stages || []).filter(st => st.sim_readiness).map(st => st.key));
  for (const it of Object.values(info || {})) {
    out.add(it.stage);
    for (const k of it.checked_again || []) out.add(k);
  }
  return [...out];
}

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
/** The drawing's sign-off (stage 2: every joint and sensor answered, or ticked on film), or "". @param {any} b */
const signedOff = b => String((b && b.measured && b.measured.channels) || "");

/** The values each item needs, from the variant's body drawing (proposal 0061's table; Software/robots.py
 *  item_values says the same): said once, for both readiness() and gate(). An item not here has no values in the
 *  drawing. @type {Record<string, (body: any) => Value[]>} */
export const VALUES = {
  overall: b => [value("the whole robot", b, "size_mm")],
  weight: b => wholeWeight(b) ? [value("the whole robot", b, "mass_g")] : partsOf(b).map(p => value(p.name, p, "mass_g")),
  // the sign-off is only ever measured: every joint and sensor answered (the probe) or ticked on film
  body: b => [{ name: "the sign-off", has: !!signedOff(b), from: signedOff(b) ? "measured" : "", src: signedOff(b) }],
  // each joint's channel and the way it turns, as the sign-off checked them (each servo's type: proposal 0117's check)
  servos: b => jointsOf(b).map(p => ({ name: p.name, has: p.channel !== undefined && p.channel !== null,
    from: signedOff(b) ? "measured" : "", src: signedOff(b) })),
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
 * @typedef {{key: string, name: string, state: keyof typeof STATES, why: string, stage: string, page: string, by: string[], counts?: boolean}} Step
 * counts: false for a step that doesn't hold its simulations back (good()): nothing collects it yet, or they aren't
 * made from it (what's on its controller, its link's figures).
 * @param {{paths?: Record<string, string>, example?: boolean, electrics?: any, power?: any}} rb its robot.json
 * @param {any} body its variant's body.json, or null
 * @param {any[] | null} library its move library's moves, or null
 * @param {{key: string, n: string, name: string, status: string, index?: number, other_unit?: any, cant?: string, link?: any}[]} stages
 *   its variant's stages, with their statuses
 * @param {{not_simulated: string[]} | null} [fit] its variant's fit (fits.json, proposal 0091), or null if the
 *   simulator has none for it: the sensing add-ons it fits that the simulator doesn't model are listed, not built yet
 * @param {Record<string, any> | null} [info] the information list (stages.json "information"; from the summary, each
 *   item also says where the variant has it from: "from", "unit", "same_unit", "tested", "found")
 * @returns {Step[]} */
export function readiness(rb, body, library, stages, fit = null, info = null) {
  const paths = rb.paths || {}, items = info || {};
  const st = (/** @type {string} */ k) => stages.find(s => s.key === k) || { key: k, n: "?", name: k, status: "not started", index: 99 };
  const tested = (/** @type {string} */ k) => st(k).status === "robot-tested" || st(k).status === "not for this robot";
  const named = (/** @type {string} */ k) => `${st(k).n} ${st(k).name}`;
  /** Where some values come from: how many are there, those still a guess, and the documents named
   * (each source up to its ":"). @param {Value[]} vs */
  const sourced = vs => {
    const has = vs.filter(v => v.has);
    return { n: has.length, guess: has.filter(v => !v.from).map(v => v.name),
      docs: [...new Set(has.map(v => v.src).filter(Boolean).map(s => s.split(":")[0]))] };
  };
  /** One item that's there once `has`, measured once its stages are robot-tested (its own and those that check it
   * again: the information list's); before that, documented if its values all come from a document or were
   * measured, else guessed. From another robot (another unit) its own figures are never more than documented.
   * @param {string} key @param {boolean} has @param {string} page @param {string} missing why it's missing
   * @param {string} [there] what's there @param {Value[]} [vals] its values, where the drawing hasn't them
   * @param {string} [then] what's said after, whatever its state (what isn't collected yet) */
  const measured = (key, has, page, missing, there = "", vals, then = "") => {
    const it = items[key] || {}, by = [it.stage || key, ...(it.checked_again || [])];
    const not = by.filter(k => !tested(k));
    const until = `${not.map(named).join(" and ")} ${not.length > 1 ? "are" : "is"} robot-tested`;
    const vs = vals || (VALUES[key] ? VALUES[key](body) : []);
    const src = vs.length ? sourced(vs) : { n: 0, guess: [], docs: [] };
    const documented = src.n > 0 && !src.guess.length;
    const some = src.n > src.guess.length
      ? `${src.n - src.guess.length} of ${src.n} from ${src.docs.join(", ")}; still a guess: ${src.guess.slice(0, 4).join(", ")}${src.guess.length > 4 ? ` and ${src.guess.length - 4} more` : ""}; ` : "";
    let state = /** @type {keyof typeof STATES} */ (!has ? "missing" : !not.length ? "ready" : documented ? "documented" : "guessed");
    let why = !has ? missing : !not.length ? `${there}measured (${by.map(named).join(", ")} robot-tested)`
      : documented ? `${there}from ${src.docs.join(", ")}: to be checked when ${until}`
      : `${there}${some}a guess until ${until}`;
    // from another physical robot (proposal 0115): where its file came from, or what that robot had on the stage
    const other = it.same_unit === false ? it.unit || "another robot" : (st(by[0]).other_unit || {}).unit || "";
    if (has && other && (state === "ready" || state === "documented")) {
      const there2 = it.tested ? ` (robot-tested there ${it.tested})` : "";
      if (it.whose === "robot" || it.checked_per_robot) {
        state = "documented";
        why = `${there}from ${other}${there2}, not yet measured on this one`;
      } else if (it.tested) {
        state = "ready";
        why = `${there}the design's, as ${other} has it${there2}`;
      }
    }
    if (then) why += `; ${then}`;
    return { key, name: it.name || key, page, stage: by[by.length - 1], by, state, why };
  };
  const joints = jointsOf(body), sensors = sensorsOf(body);
  const moves = (library || []).filter(m => (m.frames || []).length);
  const size = body && Array.isArray(body.size_mm) && body.size_mm.length === 3 ? body.size_mm : null;
  const power = body && body.power;
  const at = (/** @type {string} */ key) => named((items[key] || {}).stage || key);
  const notYet = (/** @type {string} */ key, /** @type {string} */ what) =>
    `${what} collected at ${at(key)} once proposal 0117's check is built`;
  /** Each information item's step (in the list's order; sorted by stage below). @type {Record<string, () => Step>} */
  const build = {
    // until it's entered, the outline the drawing's lengths give stands for it (a guess)
    overall: () => measured("overall", !!body, "robot", "needs the body drawing",
      size ? `${size.join(" × ")} mm, ` : `not entered yet (its height, width and depth, at ${at("overall")}): `),
    weight: () => wholeWeight(body)
      ? measured("weight", true, "robot", "", `the whole robot ${body.mass_g} g, `)
      : measured("weight", !!body, "robot", "needs the body drawing", partsOf(body).some(p => p.mass_g > 0) ? "" : "no part weighed yet: "),
    battery: () => {
      const pk = (rb.power && rb.power.pack) || "", doc = rb.power && rb.power.documented && rb.power.documented.pack;
      // its simulations take the battery from robot.json's "electrics", so the pack named doesn't hold them back
      return { ...measured("battery", !!pk, "robot", "robot.json names no pack (its \"power\": \"pack\")", pk ? `${pk}, ` : "",
        [{ name: "its pack", has: !!pk, from: doc ? "documented" : "", src: String(doc || "") }], notYet("battery", "its volts at rest")), counts: false };
    },
    // the drawing signed off; the joints' lengths are 4 Zero's (measured once it's at its zeros)
    body: () => measured("body", !!body, "probe", "no body drawing (body.json): proposal 0049's Add a robot page makes one",
      body ? `${count(joints.length, "joint")}, ` : ""),
    servos: () => measured("servos", !!body && joints.length > 0 && joints.every(p => p.channel !== undefined && p.channel !== null), "probe",
      body ? "a joint in the drawing isn't on a channel" : "needs the body drawing", body ? `${count(joints.length, "joint")}' channels and ways, ` : "", undefined,
      notYet("servos", "each servo's type, compared with the drawing's,")),
    addons: () => !body ? { ...measured("addons", false, "probe", "needs the body drawing") }
      : !sensors.length ? { ...measured("addons", true, "probe", ""), state: "ready", why: "no sensing add-on on this variant" }
      : measured("addons", sensors.every(p => p.port !== undefined && p.port !== null), "probe", "a sensor in the drawing isn't on a port",
        `${count(sensors.length, "sensor")} on ${sensors.map(p => p.port).join(", ")}, `, sensors.map(p => value(p.name, p, "port"))),
    // 3 Power: the ramp's results, or robot.json's estimates until then
    power: () => measured("power", !!body, "robot", "needs the body drawing",
      power ? `the most it drew ${power.max_a} A (step ${power.max_step}), `
        : `${rb.electrics ? "robot.json's estimates" : "the servo model's figures"} until ${at("power")}'s ramp finds them: `),
    // a joint with no zero written is at its servo's centre
    zeros: () => measured("zeros", !!body && joints.length > 0, "robot", body ? "no joints in the drawing" : "needs the body drawing",
      joints.length && !joints.some(p => p.zero !== undefined) ? "each joint at its servo's centre: " : ""),
    // from the range check at 4 Zero (proposal 0117); how far each goes under load is 13 Finds its limits'
    ranges: () => measured("ranges", !!body && joints.length > 0 && joints.every(p => Array.isArray(p.range_deg)), "probe",
      body ? "a joint in the drawing has no range" : "needs the body drawing", "", undefined,
      items.ranges && items.ranges.under_load ? `how far each goes under load: ${named(items.ranges.under_load)}` : ""),
    size: () => measured("size", !!body && joints.length > 0 && joints.every(p => p.length_mm > 0), "robot",
      body ? "a joint in the drawing has no length" : "needs the body drawing"),
    calibration: () => ({ ...measured("calibration", !!(items.calibration && items.calibration.found), "robot",
      notYet("calibration", "each move's step length, turn and veer (calibration.json),")), counts: false }),
    sensors: () => !body ? measured("sensors", false, "probe", "needs the body drawing")
      : !sensors.length ? { ...measured("sensors", true, "probe", ""), state: "ready", why: "no sensors on this variant" }
      : measured("sensors", sensors.every(p => p.points), "probe", "a sensor in the drawing doesn't say where it points", `${count(sensors.length, "sensor")}, `),
    moves: () => measured("moves", moves.length > 0, "library", library ? "its move library has no keyframes" : "no move library (keyframes) yet",
      `${count(moves.length, "move")}, `, undefined, notYet("moves", "which of them this variant can run, signed off once each is run,")),
    link: () => {
      const t = st((items.link || {}).stage || "talks");
      if (t.cant || t.status === "not for this robot") return { ...measured("link", true, "control:drive", ""), state: "ready", why: "no link: it doesn't talk back", counts: false };
      const rec = t.link, d = rec ? String(rec.date || "").slice(0, 10) : "";
      return { ...measured("link", !!rec, "control:drive", `the link test at ${at("link")} records its round trip and dropouts`,
        rec ? `round trip ${(rec.round_trip_ms || {}).median} ms median, ${rec.dropouts} dropouts, ` : "",
        [{ name: "the link test", has: !!rec, from: rec ? "measured" : "", src: `the link test ${d}` }]), counts: false };
    },
    compiled: () => {
      const found = !!(items.compiled && items.compiled.found);
      return { key: "compiled", name: (items.compiled || {}).name || "compiled", page: "program", stage: (items.compiled || {}).stage || "language",
        by: [(items.compiled || {}).stage || "language"], state: found ? "ready" : "missing", counts: false,
        why: found ? "as recorded at its last download (the Program tab)" : "recorded at each download (the Program tab): none recorded yet" };
    },
  };
  /** @type {Step[]} */
  const info2 = Object.keys(items).filter(k => build[k]).map(k => build[k]());
  /** @type {Step[]} */
  const others = [
    // what the simulator can't model yet doesn't hold its simulations back (the maintainer, 2026-11-29): not built yet
    { key: "simulated", name: "Its sensors simulated", stage: "simcheck", by: ["simcheck"], page: "experiments",
      state: fit && !fit.not_simulated.length ? "ready" : "later",
      why: !fit ? "the simulator has no fit for this robot yet (fits.json)"
        : fit.not_simulated.length ? `not simulated yet: ${fit.not_simulated.join(", ")} (no model in sensors.json)`
        : "every sensing add-on it fits is modelled (sensors.json)" },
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
  // in the stages' order: each by the stage that collects it (the list's order within a stage), the others after
  const place = (/** @type {Step} */ s) => { const x = st((items[s.key] || {}).stage || s.stage); return x.index !== undefined ? x.index : +x.n - 1 || 99; };
  return [...info2, ...others].map((s, i) => ({ s, i })).sort((a, b) => place(a.s) - place(b.s) || a.i - b.i).map(x => x.s);
}

/** Are its simulations good? Every step ready but the optional and the later ones, and those that don't count
 *  (nothing collects them yet, or the simulations aren't made from them). @param {Step[]} steps */
export const good = steps => steps.every(s => s.counts === false || s.state === "ready" || s.state === "optional" || s.state === "later");

/** The two states a stage's "leaves" can ask for, and how good each judged state is. */
const RANK = { missing: 0, guessed: 1, documented: 2, ready: 3 };

/**
 * @typedef {{step: string, want: "ready" | "documented", now: "ready" | "documented" | "guessed" | "missing", met: boolean, why: string, dates: string[]}} Row
 * A stage's gate (proposal 0061; Decision 0056): each information item it "leaves", the state wanted,
 * the state its values give now, met or not, what's in the way, and the dates its measured values give. A stage is
 * robot-tested only with every row met (Software/robots.py stage_status; js/stages.js stageStatus).
 * @param {any} body the variant's body.json, or null
 * @param {Record<string, string> | undefined} leaves the stage's "leaves" ({item: "ready" | "documented"})
 * @param {boolean} [sameUnit] the drawing is this physical robot's (false: measured on another, so only documented)
 * @returns {Row[]} */
export function gate(body, leaves, sameUnit = true) {
  return Object.entries(leaves || {}).map(([step, w]) => {
    const want = /** @type {"ready" | "documented"} */ (w === "documented" ? "documented" : "ready");
    if (!VALUES[step]) return { step, want, now: /** @type {Row["now"]} */ ("missing"), met: false, why: "nothing collects it yet (proposal 0117)", dates: [] };
    const vs = VALUES[step](body).map(v => sameUnit || v.from !== "measured" ? v : { ...v, from: /** @type {Value["from"]} */ ("documented") });
    // no sensors on the variant: nothing to place, so nothing in the way
    const now = step === "sensors" && body && !vs.length ? "ready" : judge(vs);
    const notThere = vs.filter(v => !v.has).map(v => v.name);
    const short = vs.filter(v => v.has && (want === "ready" ? v.from !== "measured" : !v.from)).map(v => v.name);
    const list = (/** @type {string[]} */ a) => a.slice(0, 4).join(", ") + (a.length > 4 ? ` and ${a.length - 4} more` : "");
    const why = !body ? "needs the body drawing" : !vs.length && now !== "ready" ? "nothing to record yet"
      : notThere.length ? `not entered yet: ${list(notThere)}`
      : short.length ? `${want === "ready" ? (sameUnit ? "not measured yet" : "measured on another robot, not on this one") : "still a guess"}: ${list(short)}`
      : now === "ready" ? "measured" : "from a document or measured";
    const dates = vs.filter(v => v.has && v.from === "measured").flatMap(v => v.src.match(/\d{4}-\d{2}-\d{2}/g) || []);
    return { step, want, now, met: RANK[now] >= RANK[want], why, dates };
  });
}

/** Is every row of a stage's gate met? (A stage with no "leaves" is never held back.) @param {Row[]} rows */
export const gateOpen = rows => rows.every(r => r.met);

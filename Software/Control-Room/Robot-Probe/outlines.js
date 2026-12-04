// @ts-check
// Robot outlines and wiring: shared by the robot probe (probe.html) and the Control Room's
// robot ✎ dialog (Software/Control-Room/js/editors.js). Plain script with no imports or exports, so
// it loads both as <script src> and as a module import; it sets globalThis.RobotOutlines.
//
// An outline is a drawing of one kind of robot (a profile's "kind": humanoid, car, hexapod,
// quadcopter, arm) and its parts: each part's spot on the drawing (400 x 420). A part is a servo
// or motor (it goes on a channel), a sensor (an AD port), or neither (a wheel, a foot, the
// controller: drawn, but nothing to wire).
//
// A robot's wiring says which channel or port each part is on:
//   {"servos": {"steering": 0, ...}, "sensors": {"front distance sensor": 0, ...}}
// kept per robot profile (its robot.json "paths": "wiring"; an example's robots/index.json "wiring"; Software/Mapping/README.md). The probe's
// demo robot is wired the same way.
(function () {
  /** @type {Record<string, {lines: string[], slots: Record<string, number[]>}>} */
  const OUTLINES = {
    humanoid: {   // seen from the front, so the robot's right is on the left of the drawing
      lines: ["M170 40 h60 v45 h-60 z", "M150 95 h100 v110 h-100 z", "M150 100 L105 105 L85 175 L80 235", "M250 100 L295 105 L315 175 L320 235",
              "M175 205 L165 290 L162 370 L140 395 h40", "M225 205 L235 290 L238 370 L260 395 h-40"],
      slots: { "head pan": [200, 30], "head sensor": [200, 62], "chest sensor": [200, 150],
        "right shoulder pitch": [140, 98], "right shoulder roll": [110, 112], "right elbow": [86, 172], "right grip": [80, 238],
        "left shoulder pitch": [260, 98], "left shoulder roll": [290, 112], "left elbow": [314, 172], "left grip": [320, 238],
        "right hip roll": [160, 215], "right hip pitch": [178, 238], "right knee": [165, 292], "right ankle pitch": [162, 362], "right ankle roll": [148, 392],
        "left hip roll": [240, 215], "left hip pitch": [222, 238], "left knee": [235, 292], "left ankle pitch": [238, 362], "left ankle roll": [252, 392] } },
    "humanoid-side": {   // a humanoid from its side, the front to the right (a body drawing's second view, proposal 0049):
      // the left and right limbs one over the other, every joint straight above the next as in its zero pose
      lines: ["M178 40 h45 v45 h-45 z", "M172 95 h58 v110 h-58 z", "M200 100 L203 175 L206 240", "M200 205 L203 290 L200 370 L190 395 h44"],
      slots: { "head pan": [204, 30], "head sensor": [222, 62], "chest sensor": [232, 150],
        "right shoulder pitch": [200, 98], "right shoulder roll": [200, 112], "right elbow": [203, 172], "right grip": [206, 238],
        "left shoulder pitch": [200, 98], "left shoulder roll": [200, 112], "left elbow": [203, 172], "left grip": [206, 238],
        "right hip roll": [200, 215], "right hip pitch": [200, 238], "right knee": [203, 292], "right ankle pitch": [200, 362], "right ankle roll": [200, 392],
        "left hip roll": [200, 215], "left hip pitch": [200, 238], "left knee": [203, 292], "left ankle pitch": [200, 362], "left ankle roll": [200, 392] } },
    "humanoid-above": {  // a humanoid from above, its front toward the bottom, so its sides fall as in the front view: each
      // joint where it is in its zero pose, so a limb's joints lie close under one another
      lines: ["M150 185 h100 v50 h-100 z", "M175 210 a25 25 0 1 0 50 0 a25 25 0 1 0 -50 0", "M150 210 L80 212", "M250 210 L320 212",
              "M138 200 h44 v50 h-44 z", "M218 200 h44 v50 h-44 z"],
      slots: {} },
    "arm-above": {       // an arm from above: the base, and the arm reaching the way the side view has it
      lines: ["M160 210 a40 40 0 1 0 80 0 a40 40 0 1 0 -80 0", "M170 210 H345"],
      slots: {} },
    "car-side": {        // a car from its side, the front to the right: the left wheels behind the right ones
      lines: ["M72 240 h256 v30 h-256 z", "M150 240 l20 -25 h70 l25 25", "M80 322 h240",
              ...[130, 270].map(x => `M${x - 22} 300 a22 22 0 1 0 44 0 a22 22 0 1 0 -44 0`)],
      slots: {} },
    "hexapod-side": {    // a spider from its side, the front to the right: the left legs behind the right ones
      lines: ["M110 215 h180 v30 h-180 z", "M80 302 h240", ...[260, 200, 140].map(x => `M${x} 230 L${x + 20} 190 L${x - 20} 300`)],
      slots: {} },
    "quadcopter-side": { // a quadcopter from its side, the front to the right: the left motors behind the right ones
      lines: ["M170 200 h60 v25 h-60 z", "M90 208 H310", "M45 190 h90", "M265 190 h90", "M182 225 l-12 30", "M218 225 l12 30"],
      slots: {} },
    arm: {        // from the side
      lines: ["M120 390 h160", "M200 390 v-40", "M200 350 L170 230 L290 170 L340 190"],
      slots: { "base yaw": [200, 375], "shoulder": [200, 345], "elbow": [170, 230], "wrist pitch": [290, 170], "wrist roll": [315, 180], "gripper": [345, 192] } },
    hexapod: {    // from above, front at the top, its left on the drawing's left (as the car and quadcopter)
      lines: ["M160 120 h80 v180 h-80 z", ...[150, 210, 270].flatMap(y => [`M160 ${y} L100 ${y - 20} L50 ${y + 20}`, `M240 ${y} L300 ${y - 20} L350 ${y + 20}`])],
      slots: Object.fromEntries([["front", 150], ["middle", 210], ["back", 270]].flatMap(([n, y]) => [
        [`${n} left hip`, [160, +y]], [`${n} left knee`, [100, +y - 20]], [`${n} left ankle`, [75, +y]], [`${n} left foot`, [50, +y + 20]],
        [`${n} right hip`, [240, +y]], [`${n} right knee`, [300, +y - 20]], [`${n} right ankle`, [325, +y]], [`${n} right foot`, [350, +y + 20]]])) },
    quadcopter: { // from above, front at the top; motors are ESCs: never jog one with the propellers on
      lines: ["M150 160 h100 v100 h-100 z", "M150 160 L90 100", "M250 160 L310 100", "M150 260 L90 320", "M250 260 L310 320",
              ...[[90, 100], [310, 100], [90, 320], [310, 320]].map(([x, y]) => `M${x - 45} ${y} a45 45 0 1 0 90 0 a45 45 0 1 0 -90 0`)],
      slots: { "front left motor": [90, 100], "front right motor": [310, 100], "back left motor": [90, 320], "back right motor": [310, 320],
        "flight controller": [200, 200], "front distance sensor": [200, 150], "back distance sensor": [200, 272],
        "left distance sensor": [150, 248], "right distance sensor": [250, 172], "flow sensor (underneath)": [200, 226],
        "camera": [200, 126] } },
    car: {        // from above, front at the top: steering servo on the front axle, a motor (ESC) driving the back
      lines: ["M150 110 h100 v220 h-100 z", "M97 150 h206", "M97 290 h206",
              ...[[85, 150], [315, 150], [85, 290], [315, 290]].map(([x, y]) => `M${x - 12} ${y - 30} h24 v60 h-24 z`)],
      slots: { "steering": [200, 150], "drive motor": [200, 290], "front left wheel": [85, 150], "front right wheel": [315, 150],
        "back left wheel": [85, 290], "back right wheel": [315, 290], "controller": [200, 220],
        "front distance sensor": [200, 100], "back distance sensor": [200, 340], "sensor pan servo": [200, 125],
        "left distance sensor": [150, 200], "right distance sensor": [250, 200] } },
    free: { lines: [], slots: {} },
  };

  /** What a part is: "servo" (a servo or motor), "sensor", or "other". @param {string} name */
  function partKind(name) {
    if (/servo|motor/.test(name)) return "servo";
    if (/sensor|camera|sonar|compass|IMU|ToF|LiDAR|rangefinder/.test(name)) return "sensor";
    if (/wheel|foot|controller/.test(name)) return "other";
    return "servo";
  }

  // The parts a simulator stage fits (Software/Mapping/rnmap/sim.py: its sensor kits, heading
  // sensors and bodies), so the probe's demo robot can have the stage chosen in the Control Room.
  /** @type {Record<string, {sensors: string[], pan?: boolean}>} */
  const KIT_PARTS = {
    touch: { sensors: [] },                                    // touch only: nothing to wire
    sonar: { sensors: ["front sonar"] },
    twin_sonar: { sensors: ["left sonar", "right sonar"] },
    pan_ir: { sensors: ["IR distance sensor (on the pan servo)"], pan: true },
    pan_sonar: { sensors: ["sonar (on the pan servo)"], pan: true },
    pan_laser: { sensors: ["laser rangefinder (on the pan servo)"], pan: true },
    low_ir: { sensors: ["low left IR sensor", "low right IR sensor"] },
    tof8: { sensors: ["8-zone ToF sensor"] },
    low_tof8: { sensors: ["low 8-zone ToF sensor"] },
    lidar: { sensors: ["LiDAR"] },
  };
  /** @type {Record<string, string>} */
  const HEADING_PARTS = { compass: "compass", imu: "IMU" };
  /** The servos and sensors a stage fits to a kind of robot: its sensor kits (a pan servo, the
   *  outline's own if it has one), its heading sensor, and the hip yaw servos of a humanoid's
   *  power_yaw body. @param {{sensors?: string[], heading?: string, body?: string}} stage @param {string} kind */
  function stageParts(stage, kind) {
    const names = Object.keys((OUTLINES[kind] || OUTLINES.free).slots);
    const pan = names.find(n => /\bpan\b/.test(n) && partKind(n) === "servo") || "sensor pan servo";
    /** @type {string[]} */ const servos = [], sensors = [];
    for (const k of stage.sensors || []) {
      const p = KIT_PARTS[k] || { sensors: [k + " sensor"] };
      sensors.push(...p.sensors);
      if (p.pan && !servos.includes(pan)) servos.push(pan);
    }
    if (stage.heading && HEADING_PARTS[stage.heading]) sensors.push(HEADING_PARTS[stage.heading]);
    if (stage.body === "power_yaw" && kind === "humanoid") servos.push("right hip yaw", "left hip yaw");
    return { servos, sensors };
  }

  /** An outline's servo and sensor parts, in drawing order. With a stage, its sensors are the
   *  stage's (in place of the outline's own) and its servos gain the stage's.
   *  @param {string} kind @param {{sensors?: string[], heading?: string, body?: string} | null} [stage] */
  function parts(kind, stage) {
    const names = Object.keys((OUTLINES[kind] || OUTLINES.free).slots);
    const servos = names.filter(n => partKind(n) === "servo"), sensors = names.filter(n => partKind(n) === "sensor");
    if (!stage) return { servos, sensors };
    const s = stageParts(stage, kind);
    return { servos: [...servos, ...s.servos.filter(n => !servos.includes(n))], sensors: s.sensors };
  }
  /** Wiring with each servo on channel 0, 1, 2... and each sensor on AD0, AD1...
   *  @param {string} kind @param {{sensors?: string[], heading?: string, body?: string} | null} [stage] */
  function defaultWiring(kind, stage) {
    const p = parts(kind, stage);
    return { servos: Object.fromEntries(p.servos.map((n, i) => [n, i])), sensors: Object.fromEntries(p.sensors.map((n, i) => [n, i])) };
  }
  /** A wiring with every part it leaves out put on the first free channel or port (for a demo robot,
   *  so a stage's parts have somewhere to be). @param {any} w @param {{servos: string[], sensors: string[]}} p */
  function fillWiring(w, p, channels = 32, ports = 8) {
    const out = { servos: { ...(w.servos || {}) }, sensors: { ...(w.sensors || {}) } };
    for (const [key, max] of /** @type {[string, number][]} */ ([["servos", channels], ["sensors", ports]])) {
      const m = out[key], used = new Set(Object.values(m));
      for (const n of p[key]) {
        if (m[n] != null) continue;
        let i = 0; while (used.has(i) && i < max) i++;
        if (i < max) { m[n] = i; used.add(i); }
      }
    }
    return out;
  }
  /** Problems with a wiring (empty if none): numbers in range, no channel or port used twice.
   * @param {any} w @param {number} [channels] @param {number} [ports] @returns {string[]} */
  function checkWiring(w, channels = 32, ports = 16) {
    const errors = [];
    if (!w || typeof w !== "object") return ["wiring should be {\"servos\": {...}, \"sensors\": {...}}"];
    for (const [key, max, what] of /** @type {[string, number, string][]} */ ([["servos", channels, "channel"], ["sensors", ports, "AD port"]])) {
      const m = w[key] || {}, seen = {};
      for (const [part, v] of Object.entries(m)) {
        if (!Number.isInteger(v) || v < 0 || v >= max) errors.push(`${part}: ${what} should be 0 to ${max - 1}`);
        else if (seen[v]) errors.push(`${what} ${v} is used twice (${seen[v]} and ${part})`);
        else seen[v] = part;
      }
    }
    return errors;
  }
  // ---- a robot's body drawing (its body.json, Software/body.py), posed (proposal 0054)
  //
  // The Model tab's simple robot view, for a robot with no URDF yet. A pose is the angle each joint is
  // at, in degrees from its zero, by part name: {"left knee": 30}. A joint that turns in the view's
  // plane (roll seen from the front, pitch from the side, yaw from above) swings everything hanging
  // from it about its own dot; one that turns out of the plane can't be seen to swing, so it gets a
  // dial instead: an arc across its range and a needle at its angle. + turns anticlockwise as drawn,
  // clockwise for an axis drawn "-roll" (body.py's axis_of: it turns the other way, proposal 0049).

  /** The axis that turns in each view's plane. @type {Record<string, string>} */
  const IN_PLANE = { front: "roll", side: "pitch", above: "yaw" };
  const JOINT_TYPES = ["servo", "stepper"];
  /** @param {any} p a part */
  const axisOf = p => String(p.axis || "").replace(/^-/, "");
  /** @param {any} p a part */
  const isJoint = p => JOINT_TYPES.includes(p.type) && ["pitch", "roll", "yaw"].includes(axisOf(p));

  /** Where each part is drawn in one view with a pose, and which joints swing there.
   *  @param {any} body a body.json @param {string} view "main" or "second" @param {Record<string, number>} [pose]
   *  @returns {{at: Record<string, number[]>, swings: Record<string, boolean>, turn: Record<string, number>}} */
  function posedBody(body, view, pose) {
    const ps = (body && body.parts) || {}, from = (((body && body.views) || {})[view] || {}).from || "front";
    const plane = IN_PLANE[from] || "roll", at = /** @type {Record<string, number[]>} */ ({});
    const turn = /** @type {Record<string, number>} */ ({}), swings = /** @type {Record<string, boolean>} */ ({});
    /** @param {string} n @param {number} depth @returns {number[] | null} */
    const place = (n, depth) => {
      if (at[n]) return at[n];
      const p = ps[n], own = p && p.at && p.at[view];
      if (!own || depth > 64) return null;                           // not on this view (or a loop: body.py's check finds it)
      swings[n] = isJoint(p) && axisOf(p) === plane;
      const parent = p.parent && ps[p.parent] ? p.parent : null, pat = parent ? place(parent, depth + 1) : null;
      if (!parent || !pat) { at[n] = own.slice(); turn[n] = 0; }
      else {
        const a = (turn[parent] || 0) * Math.PI / 180, dx = own[0] - ps[parent].at[view][0], dy = own[1] - ps[parent].at[view][1];
        // anticlockwise on screen, where y points down
        at[n] = [pat[0] + dx * Math.cos(a) + dy * Math.sin(a), pat[1] - dx * Math.sin(a) + dy * Math.cos(a)];
        turn[n] = turn[parent] || 0;
      }
      if (swings[n]) turn[n] += (String(p.axis).startsWith("-") ? -1 : 1) * (pose && Number.isFinite(pose[n]) ? pose[n] : 0);
      return at[n];
    };
    Object.keys(ps).forEach(n => place(n, 0));
    return { at, swings, turn };
  }

  /** @param {any} s */
  const xesc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);
  /** A point on a dial: the angle from straight up, anticlockwise. @param {number[]} c @param {number} r @param {number} deg */
  const onDial = (c, r, deg) => [c[0] - r * Math.sin(deg * Math.PI / 180), c[1] - r * Math.cos(deg * Math.PI / 180)];
  const f1 = (/** @type {number} */ v) => Math.round(v * 10) / 10;

  /** The body drawing in one view as an SVG (400 x 420, the outlines' size), posed: the told pose,
   *  and the read pose drawn solid over a faint told one where there is one (a joint not read
   *  following its told angle). A joint told past its
   *  range is ringed red. With no body, the kind's outline alone. "ring": parts to point at (the
   *  Measure dialog's two ends, proposal 0059), each ringed, with a dashed line between the first two.
   *  @param {any} body a body.json, or null @param {string} view "main" or "second"
   *  @param {{told?: Record<string, number>, read?: Record<string, number>, kind?: string, photo?: string, ring?: string[]}} [o] */
  function drawBody(body, view, o = {}) {
    const told = o.told || {}, read = o.read || {}, hasRead = Object.keys(read).length > 0;
    const v = (body && body.views && body.views[view]) || { outline: o.kind || "free" };
    const outline = OUTLINES[v.outline] || (body ? OUTLINES.free : OUTLINES[o.kind || "free"] || OUTLINES.free);
    let svg = `<svg viewBox="0 0 400 420" xmlns="http://www.w3.org/2000/svg" class="bodyview" role="img" aria-label="${xesc(body ? "The body drawing, " + (v.from || "front") + " view" : "The kind's outline")}">`;
    if (v.photo && o.photo) svg += `<image href="${xesc(o.photo)}" x="0" y="0" width="400" height="420" opacity="0.35"/>`;
    svg += outline.lines.map(d => `<path d="${d}" fill="none" stroke="currentColor" stroke-opacity="0.18" stroke-width="2"/>`).join("");
    if (!body) return svg + "</svg>";
    const ps = body.parts || {};
    /** @param {Record<string, number>} pose @param {string} cls */
    const figure = (pose, cls) => {
      const { at } = posedBody(body, view, pose);
      let s = "";
      for (const [n, p] of Object.entries(ps)) if (p.parent && at[n] && at[p.parent])
        s += `<line class="${cls}" x1="${f1(at[p.parent][0])}" y1="${f1(at[p.parent][1])}" x2="${f1(at[n][0])}" y2="${f1(at[n][1])}"/>`;
      return { s, at };
    };
    // the read figure: what was read, and the told angle for a joint with no reading
    const t = figure(told, hasRead ? "bone told" : "bone"), r = hasRead ? figure({ ...told, ...read }, "bone read") : null, pos = (r || t).at;
    svg += t.s + (r ? r.s : "");
    const { swings } = posedBody(body, view, told);
    for (const [n, p] of Object.entries(ps)) {
      const c = pos[n]; if (!c) continue;
      const tip = `${n}${p.channel != null ? ` (channel ${p.channel})` : ""}${n in told ? `: told ${f1(told[n])}°` : ""}${n in read ? `, read ${f1(read[n])}°` : ""}`;
      const range = Array.isArray(p.range_deg) ? p.range_deg : null;
      const past = range && n in told && (told[n] < range[0] || told[n] > range[1]);
      svg += `<g class="part ${xesc(p.type)}${past ? " past" : ""}"><title>${xesc(tip)}${past ? " (past its range)" : ""}</title>`;
      if (isJoint(p) && !swings[n] && range) {                          // out of the view's plane: a dial
        const a = onDial(c, 11, range[0]), b = onDial(c, 11, range[1]), big = range[1] - range[0] > 180 ? 1 : 0;
        svg += `<path class="dial" d="M${f1(a[0])} ${f1(a[1])} A11 11 0 ${big} 0 ${f1(b[0])} ${f1(b[1])}"/>`;
        if (n in told) { const e = onDial(c, 13, told[n]); svg += `<line class="needle${hasRead ? " told" : ""}" x1="${f1(c[0])}" y1="${f1(c[1])}" x2="${f1(e[0])}" y2="${f1(e[1])}"/>`; }
        if (n in read) { const e = onDial(c, 13, read[n]); svg += `<line class="needle read" x1="${f1(c[0])}" y1="${f1(c[1])}" x2="${f1(e[0])}" y2="${f1(e[1])}"/>`; }
      }
      svg += `<circle cx="${f1(c[0])}" cy="${f1(c[1])}" r="${p.type === "body" ? 6 : isJoint(p) ? 4.5 : 3.5}"/></g>`;
    }
    const ringed = (o.ring || []).map(n => pos[n]).filter(Boolean);
    if (ringed.length >= 2)
      svg += `<line class="measure" x1="${f1(ringed[0][0])}" y1="${f1(ringed[0][1])}" x2="${f1(ringed[1][0])}" y2="${f1(ringed[1][1])}"/>`;
    for (const c of ringed) svg += `<circle class="measure" cx="${f1(c[0])}" cy="${f1(c[1])}" r="10"/>`;
    return svg + "</svg>";
  }

  // Every diagram has a key (Coding-Standards.md, principle 7): drawBody's key, made here beside it so
  // the two can't disagree. It lists only the marks this drawing, with these options, actually has.

  /** The key to drawBody's figure in one view: each mark it has, and what it means.
   *  @param {any} body a body.json, or null @param {string} view "main" or "second"
   *  @param {{told?: Record<string, number>, read?: Record<string, number>, ring?: string[]}} [o] the same options as drawBody
   *  @returns {{mark: string, says: string}[]} */
  function bodyKey(body, view, o = {}) {
    if (!body) return [{ mark: "outline", says: "its kind's outline: no body drawing yet" }];
    const ps = /** @type {any[]} */ (Object.values(body.parts || {}));
    const from = ((body.views || {})[view] || {}).from || "front", plane = IN_PLANE[from] || "roll";
    const told = o.told || {}, read = o.read || {}, out = [];
    if (ps.some(p => p.type === "body")) out.push({ mark: "body", says: "the body: everything hangs from it" });
    if (ps.some(p => isJoint(p) && axisOf(p) === plane)) out.push({ mark: "joint", says: `a servo turning across this view ${from === "above" ? "from above" : `from the ${from}`} (${plane}): what hangs from it swings` });
    if (ps.some(p => isJoint(p) && axisOf(p) !== plane)) out.push({ mark: "dial", says: "a servo turning toward or away from you: the arc is its range" });
    if (Object.keys(told).length && ps.some(p => isJoint(p) && axisOf(p) !== plane)) out.push({ mark: "needle", says: "the needle: the angle it's at" });
    if (ps.some(p => JOINT_TYPES.includes(p.type) && !isJoint(p))) out.push({ mark: "other", says: "a servo that grips or aims (no hinge in the figure)" });
    if (ps.some(p => !JOINT_TYPES.includes(p.type) && p.type !== "body" && p.type !== "sensor")) out.push({ mark: "other", says: "another part (a motor, a battery, a board)" });
    if (ps.some(p => p.type === "sensor")) out.push({ mark: "sensor", says: "a sensor" });
    const hasRead = Object.keys(read).length > 0;
    out.push(hasRead ? { mark: "told", says: "faint: the pose it was told" } : { mark: "bone", says: "what joins a part to the one it hangs from" });
    if (hasRead) out.push({ mark: "read", says: "green: the pose it read back" });
    if (Object.entries(told).some(([n, a]) => { const r = (body.parts[n] || {}).range_deg; return Array.isArray(r) && (a < r[0] || a > r[1]); }))
      out.push({ mark: "past", says: "red: told past its range" });
    const ring = (o.ring || []).filter(n => body.parts[n]);
    if (ring.length >= 2) out.push({ mark: "measure", says: `green rings: measure between these two, ${ring[0]} and ${ring[1]}` });
    return out;
  }

  /** One mark of the key, drawn as drawBody draws it (its classes), 26 x 20. @param {string} mark */
  function keyMark(mark) {
    const m = /** @type {Record<string, string>} */ ({
      outline: `<path d="M4 16 L13 3 L22 16" fill="none" stroke="currentColor" stroke-opacity="0.35" stroke-width="2"/>`,
      body: `<g class="part body"><circle cx="13" cy="10" r="6"/></g>`,
      joint: `<g class="part servo"><circle cx="13" cy="10" r="4.5"/></g>`,
      dial: `<g class="part servo"><path class="dial" d="M5.2 6 A9 9 0 0 1 20.8 6"/><circle cx="13" cy="12" r="4.5"/></g>`,
      needle: `<line class="needle" x1="13" y1="17" x2="13" y2="3"/>`,
      other: `<g class="part servo"><circle cx="13" cy="10" r="3.5"/></g>`,
      sensor: `<g class="part sensor"><circle cx="13" cy="10" r="3.5"/></g>`,
      bone: `<line class="bone" x1="3" y1="10" x2="23" y2="10"/>`,
      told: `<line class="bone told" x1="3" y1="10" x2="23" y2="10"/>`,
      read: `<line class="bone read" x1="3" y1="10" x2="23" y2="10"/>`,
      past: `<g class="part past"><circle cx="13" cy="10" r="4.5"/></g>`,
      measure: `<line class="measure" x1="6" y1="10" x2="20" y2="10"/><circle class="measure" cx="6" cy="10" r="5"/><circle class="measure" cx="20" cy="10" r="5"/>`,
    })[mark] || "";
    return `<svg viewBox="0 0 26 20" class="bodyview" aria-hidden="true">${m}</svg>`;
  }

  /** The key as a list, to go under the figure. @param {{mark: string, says: string}[]} items */
  const keyHTML = items => `<ul class="diagram-key" aria-label="Key to the drawing">${items.map(k =>
    `<li>${keyMark(k.mark)}<span>${xesc(k.says)}</span></li>`).join("")}</ul>`;

  /** @type {any} */ (globalThis).RobotOutlines = { OUTLINES, partKind, parts, stageParts, defaultWiring, fillWiring, checkWiring, IN_PLANE, posedBody, drawBody, bodyKey, keyHTML };
})();

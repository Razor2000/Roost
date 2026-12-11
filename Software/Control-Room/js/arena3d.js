// @ts-check
// arena3d.js: a 3D view of an arena (Software/Mapping/arenas/*.json) with a robot moving
// round it, for the Control Room's arena page. Plain canvas 2D, no 3D library: flat-shaded
// polygons, drawn far to near, trimmed at the camera so close views draw right.
//
//   const v = new Arena3D(canvas);
//   v.setArena(arena);                 // the arena's JSON (walls, boxes, zones, route...)
//   v.setRun(run);                     // app.simulate_run(): the robot's poses, optional
//   v.view = "overview" | "follow" | "eye";   v.play(speed);   v.stop();
//
// Heights, as the simulator uses them (rnmap/sim.py's Arena): "wall_height" or "wall_heights",
// "box_heights" (default 0.40 m: tall), a "bridge" zone from its "clear_m" to its "height", and
// "cables" a low strip ("height", 1.5 cm). The robot turns red when its height band touches
// something (clashes()), with what and where in the caption.
"use strict";
// @ts-check is on for this file (jsconfig.json): `npm run typecheck`
import { kinds } from "./kinds.js";

/** A kind's figure (Software/kinds.json "figure", proposal 0119): which figure is drawn, its colour and key line, its
 *  eye's height and whether it flies. A kind the page doesn't know is drawn as a humanoid.
 *  @param {string} kind @returns {{draw: string, colour: number[], says: string, eye_m: number, flies?: boolean}} */
export function figureOf(kind) {
  const k = kinds()[kind];
  return k ? k.figure : { draw: "humanoid", colour: [0.85, 0.65, 0.15], says: `the robot (a ${kind || "robot"} the page doesn't know)`, eye_m: 0.29 };
}

/** @typedef {[number, number, number]} Vec3 */
/** @typedef {{pts: number[][], n: number[] | null, col: number[], layer: number}} Poly */

export class Arena3D {
  constructor(canvas) {
    this.cv = canvas; this.g = canvas.getContext("2d");
    this.view = "overview";
    this.orbit = { yaw: -2.2, pitch: 0.75, dist: 3.2 };
    this.cam = null;                    // smoothed camera for follow / eye
    this.run = null; this.t = 0; this.playing = false; this.speed = 8;
    /** @type {((pose: object) => void) | null} called with the robot's pose while playing */
    this.onframe = null;
    /** @type {(() => void) | null} called when the run has played to its end */
    this.onend = null;
    let drag = null;
    canvas.addEventListener("pointerdown", e => { drag = [e.clientX, e.clientY, this.orbit.yaw, this.orbit.pitch]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", e => {
      if (!drag || this.view !== "overview") return;
      this.orbit.yaw = drag[2] - (e.clientX - drag[0]) * 0.008;
      this.orbit.pitch = Math.max(0.05, Math.min(1.5, drag[3] + (e.clientY - drag[1]) * 0.006));
      this.draw();
    });
    canvas.addEventListener("pointerup", () => { drag = null; });
    canvas.addEventListener("wheel", e => {
      if (this.view !== "overview") return;
      e.preventDefault(); this.orbit.dist = Math.max(0.6, Math.min(12, this.orbit.dist * (e.deltaY > 0 ? 1.1 : 0.9))); this.draw();
    }, { passive: false });
  }

  // ------------------------------------------------------------- the scene
  setArena(a) {
    this.arena = a;
    const TALL = 0.40, hs = a.box_heights || [];
    const wallHs = a.wall_heights || (a.walls || []).map(() => a.wall_height ?? TALL);
    /** @type {{seg: number[], lo: number, hi: number, what: string}[]} every edge with its height band */
    this.bands = [];
    const rectSegs = (x, y, w, h) => [[x, y, x + w, y], [x + w, y, x + w, y + h], [x + w, y + h, x, y + h], [x, y + h, x, y]];
    const [x0, y0, x1, y1] = a.map_bounds;
    this.centre = [(x0 + x1) / 2, (y0 + y1) / 2, 0];
    this.size = Math.max(x1 - x0, y1 - y0);
    this.orbit.dist = this.size * 1.3;
    const P = [];                                               // polygons: {pts, n, col, layer}
    const quad = (pts, n, col, layer = 1) => P.push({ pts, n, col, layer });
    // the floor, a 25 cm grid, the zones (rug, cables) just above it
    quad([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]], [0, 0, 1], [0.55, 0.47, 0.36], 0);
    this.lines = [];
    for (let x = Math.ceil(x0 * 4) / 4; x <= x1; x += 0.25) this.lines.push([[x, y0, 0.001], [x, y1, 0.001], "rgba(0,0,0,0.12)", 1]);
    for (let y = Math.ceil(y0 * 4) / 4; y <= y1; y += 0.25) this.lines.push([[x0, y, 0.001], [x1, y, 0.001], "rgba(0,0,0,0.12)", 1]);
    const ZONE = { rug: [0.55, 0.1, 0.17] };
    this.bridges = [];
    for (const z of a.zones || []) {
      const [zx, zy, zw, zh] = z.rect;
      if (z.kind === "bridge") {                               // a deck in the air, from its gap up
        const top = z.height ?? 0.30, lo = z.clear_m ?? top - 0.04;
        Arena3D.box(P, zx, zy, lo, zx + zw, zy + zh, top, [0.25, 0.4, 0.65], true);
        rectSegs(zx, zy, zw, zh).forEach(seg => this.bands.push({ seg, lo, hi: top, what: `the bridge (a ${Math.round(lo * 100)} cm gap)` }));
        this.bridges.push({ lo, top });
      } else if (z.kind === "cables") {                        // a low strip to step over
        const hc = z.height ?? 0.015;
        Arena3D.box(P, zx, zy, 0, zx + zw, zy + zh, hc, [0.08, 0.08, 0.08]);
        rectSegs(zx, zy, zw, zh).forEach(seg => this.bands.push({ seg, lo: 0, hi: hc, what: `the cables (${(hc * 100).toFixed(1)} cm)` }));
      } else quad([[zx, zy, 0.002], [zx + zw, zy, 0.002], [zx + zw, zy + zh, 0.002], [zx, zy + zh, 0.002]], [0, 0, 1], ZONE[z.kind] || [0.6, 0.55, 0.3], 0);
    }
    (a.walls || []).forEach(([ax, ay, bx, by], i) => {
      Arena3D.wall(P, ax, ay, bx, by, wallHs[i], 0.018, [0.88, 0.86, 0.8]);
      this.bands.push({ seg: [ax, ay, bx, by], lo: 0, hi: wallHs[i], what: `a wall (${Math.round(wallHs[i] * 100)} cm)` });
    });
    const names = a.box_names || [];
    (a.boxes || []).forEach(([x, y, w, h], i) => {
      const top = hs[i] ?? TALL;
      Arena3D.box(P, x, y, 0, x + w, y + h, top, [0.56, 0.42, 0.27]);
      rectSegs(x, y, w, h).forEach(seg => this.bands.push({ seg, lo: 0, hi: top, what: `${names[i] || "a block"} (${Math.round(top * 100)} cm)` }));
    });
    // start (green disc), finish (yellow ring), route (dashed yellow)
    const disc = (cx, cy, r, col, z = 0.004) => quad([...Array(16).keys()].map(k => [cx + r * Math.cos(k / 16 * 2 * Math.PI), cy + r * Math.sin(k / 16 * 2 * Math.PI), z]), [0, 0, 1], col, 0);
    disc(a.start[0], a.start[1], 0.06, [0.37, 0.83, 0.55]);
    if (a.finish) { disc(a.finish[0], a.finish[1], 0.08, [1, 0.84, 0.31]); disc(a.finish[0], a.finish[1], 0.05, [0.55, 0.47, 0.36], 0.005); }
    const r = a.route || [];
    for (let i = 1; i < r.length; i++) this.lines.push([[r[i - 1][0], r[i - 1][1], 0.006], [r[i][0], r[i][1], 0.006], "#ffd54f", 2, true]);
    this.scene = P;
    this.draw();
  }

  static box(P, x0, y0, z0, x1, y1, z1, col, bottom = false) {
    const f = (pts, n) => P.push({ pts, n, col, layer: 1 });
    f([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, 1]);
    f([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], [0, -1, 0]);
    f([[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]], [0, 1, 0]);
    f([[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]], [-1, 0, 0]);
    f([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], [1, 0, 0]);
    if (bottom) f([[x0, y1, z0], [x1, y1, z0], [x1, y0, z0], [x0, y0, z0]], [0, 0, -1]);
  }

  static wall(P, ax, ay, bx, by, h, t, col) {
    const L = Math.hypot(bx - ax, by - ay) || 1e-6, ux = (bx - ax) / L, uy = (by - ay) / L, nx = -uy * t / 2, ny = ux * t / 2;
    Arena3D.obox(P, [(ax + bx) / 2, (ay + by) / 2, h / 2], [L / 2 + t / 2, t / 2, h / 2], Math.atan2(uy, ux), col);
  }

  // a box turned by `yaw` round its centre c (half sizes s)
  static obox(P, c, s, yaw, col, pitch = 0) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    const T = ([x, y, z]) => {                                   // pitch round local y, then yaw
      const x1 = x * cp + z * sp, z1 = -x * sp + z * cp;
      return [c[0] + x1 * cy - y * sy, c[1] + x1 * sy + y * cy, c[2] + z1];
    };
    const R = ([x, y, z]) => { const x1 = x * cp + z * sp, z1 = -x * sp + z * cp; return [x1 * cy - y * sy, x1 * sy + y * cy, z1]; };
    const [a, b, d] = s, f = (pts, n) => P.push({ pts: pts.map(T), n: R(n), col, layer: 1 });
    f([[-a, -b, d], [a, -b, d], [a, b, d], [-a, b, d]], [0, 0, 1]);
    f([[-a, b, -d], [a, b, -d], [a, -b, -d], [-a, -b, -d]], [0, 0, -1]);
    f([[-a, -b, -d], [a, -b, -d], [a, -b, d], [-a, -b, d]], [0, -1, 0]);
    f([[a, b, -d], [-a, b, -d], [-a, b, d], [a, b, d]], [0, 1, 0]);
    f([[-a, b, -d], [-a, -b, -d], [-a, -b, d], [-a, b, d]], [-1, 0, 0]);
    f([[a, -b, -d], [a, b, -d], [a, b, d], [a, -b, d]], [1, 0, 0]);
  }

  // ------------------------------------------------------------- the robot
  setRun(run) { this.run = run; this.t = 0; this.cam = null; this.draw(); }

  /** The key to this view (every diagram has a key: Coding-Standards.md), only what this arena
   *  and run have, in the colours drawn above. @param {any} a the arena @param {string} [kind] the robot's
   *  kind, once a run is loaded @returns {{says: string, square?: string, dot?: string, line?: string, dash?: boolean, width?: number}[]} */
  static key(a, kind) {
    const css = (/** @type {number[]} */ c) => `rgb(${c.map(v => Math.round(v * 255)).join(",")})`;
    const kinds = new Set((a.zones || []).map((/** @type {any} */ z) => z.kind));
    /** @type {{says: string, square?: string, dot?: string, line?: string, dash?: boolean, width?: number}[]} */
    const out = [{ square: css([0.55, 0.47, 0.36]), says: "the floor, a 25 cm grid" },
      { square: css([0.88, 0.86, 0.8]), says: "a wall" }];
    if ((a.boxes || []).length) out.push({ square: css([0.56, 0.42, 0.27]), says: "a box" });
    if (kinds.has("rug")) out.push({ square: css([0.55, 0.1, 0.17]), says: "a rug" });
    if (kinds.has("cables")) out.push({ square: css([0.08, 0.08, 0.08]), says: "cables across the floor (low)" });
    if (kinds.has("bridge")) out.push({ square: css([0.25, 0.4, 0.65]), says: "a bridge: it can go under" });
    if ([...kinds].some(k => !["rug", "cables", "bridge"].includes(k))) out.push({ square: css([0.6, 0.55, 0.3]), says: "another zone" });
    out.push({ dot: css([0.37, 0.83, 0.55]), says: "the start" });
    if (a.finish) out.push({ dot: css([1, 0.84, 0.31]), says: "the finish" });
    if ((a.route || []).length > 1) out.push({ line: "#ffd54f", dash: true, width: 2, says: "the route" });
    if (kind) {
      const fig = figureOf(kind);
      out.push({ square: css(fig.colour), says: fig.says }, { square: css([0.95, 0.15, 0.15]), says: "red: the robot touching something" });
    }
    return out;
  }

  /** What the robot touches at pose p: its height band (base to base + height) against every
   *  edge's band; low things it steps over (or a jump clears) don't count. */
  clashes(p) {
    if (!this.run || !this.bands) return [];
    const R = this.run, h = R.height ?? 0.31, base = p.z || 0, top = base + h;
    const step = p.role === "jump" ? Math.max(R.step || 0, 0.03) : (R.step || 0);
    const near = (/** @type {number[]} */ seg) => {
      const [x1, y1, x2, y2] = seg;
      const dx = x2 - x1, dy = y2 - y1, L = dx * dx + dy * dy;
      const t = L ? Math.max(0, Math.min(1, ((p.x - x1) * dx + (p.y - y1) * dy) / L)) : 0;
      return Math.hypot(p.x - (x1 + t * dx), p.y - (y1 + t * dy)) < R.radius;
    };
    const hit = this.bands.filter(b => b.lo < top && b.hi > base && !(b.lo === 0 && b.hi <= step) && near(b.seg)).map(b => b.what);
    return [...new Set(hit)];
  }

  /** Does the robot fit under each bridge? For the info line. */
  clearances() {
    if (!this.run || !this.bridges) return [];
    const h = this.run.height ?? 0.31, fly = figureOf(this.run.kind).flies ? (this.run.flight ?? 0.3) : 0;
    return this.bridges.map(b => ({ gap: b.lo, robot: fly + h, fits: fly + h < b.lo || fly >= b.top }));
  }

  pose(t) {                                                   // the robot at time t of the run
    const S = this.run.steps;
    let i = 1, acc = 0;
    while (i < S.length && acc + S[i].t <= t) { acc += S[i].t; i++; }
    const fly = this.run.flight ?? 0.3;
    if (i >= S.length) { const s = S[S.length - 1]; return { ...s, i: S.length - 1, f: 1, z: s.air ? fly : 0 }; }
    const a = S[i - 1], b = S[i], f = Math.min(1, (t - acc) / (b.t || 1));
    let d = b.th - a.th; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    const za = a.air ? fly : 0, zb = b.air ? fly : 0;
    return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, th: a.th + d * f, move: b.move, role: b.role,
             i, f, z: za + (zb - za) * f };
  }

  robot(P, p) {                                               // a figure for the profile's kind
    const k = figureOf(this.run.kind).draw, c = Math.cos(p.th), s = Math.sin(p.th);
    const at = (fx, fy, z) => [p.x + fx * c - fy * s, p.y + fx * s + fy * c, z];
    const walking = ["forward", "backward", "strafe", "turn"].includes(p.role);
    const swing = walking ? Math.sin(p.f * 2 * Math.PI) : 0;
    const gold = [0.85, 0.65, 0.15], black = [0.13, 0.13, 0.15], grey = [0.45, 0.47, 0.5];
    if (k === "quadcopter") {
      const z = 0.03 + p.z;
      Arena3D.obox(P, at(0, 0, z), [0.035, 0.035, 0.012], p.th, black);
      for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) {
        Arena3D.obox(P, at(sx * 0.035, sy * 0.035, z), [0.05, 0.006, 0.005], p.th + Math.atan2(sy, sx), grey);
        const cxy = at(sx * 0.07, sy * 0.07, z + 0.012);
        P.push({ pts: [...Array(12).keys()].map(q => [cxy[0] + 0.045 * Math.cos(q / 12 * 2 * Math.PI), cxy[1] + 0.045 * Math.sin(q / 12 * 2 * Math.PI), cxy[2]]),
                 n: [0, 0, 1], col: [0.6, 0.75, 0.9], layer: 1 });
      }
      Arena3D.obox(P, at(0.04, 0, z), [0.008, 0.012, 0.008], p.th, [0.9, 0.2, 0.2]);   // its front
    } else if (k === "car") {
      Arena3D.obox(P, at(0, 0, 0.05), [0.11, 0.06, 0.03], p.th, [0.2, 0.45, 0.8]);
      for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) Arena3D.obox(P, at(sx * 0.07, sy * 0.065, 0.025), [0.025, 0.012, 0.025], p.th, black);
    } else if (k === "hexapod") {
      Arena3D.obox(P, at(0, 0, 0.07), [0.07, 0.05, 0.02], p.th, gold);
      for (const fx of [-0.05, 0, 0.05]) for (const sy of [1, -1]) {
        const lift = walking && ((fx === 0) === (sy > 0)) ? 0.02 * Math.abs(swing) : 0;
        Arena3D.obox(P, at(fx + 0.01 * swing * sy, sy * 0.09, 0.04 + lift), [0.008, 0.04, 0.008], p.th, black);
      }
    } else {                                                  // a humanoid (the RoboNova)
      for (const sy of [1, -1]) {                             // legs and feet, stepping
        const step = 0.025 * swing * sy * (p.role === "backward" ? -1 : 1);
        Arena3D.obox(P, at(step, sy * 0.028, 0.08), [0.018, 0.02, 0.075], p.th, gold);
        Arena3D.obox(P, at(step + 0.01, sy * 0.028, 0.008), [0.045, 0.024, 0.008], p.th, black);
      }
      Arena3D.obox(P, at(0, 0, 0.21), [0.03, 0.05, 0.06], p.th, black);                 // body
      Arena3D.obox(P, at(0, 0, 0.29), [0.022, 0.02, 0.02], p.th, black);                // head
      Arena3D.obox(P, at(0.022, 0, 0.29), [0.003, 0.012, 0.008], p.th, [0.35, 0.65, 1]); // visor
      for (const sy of [1, -1])                                // arms, swinging
        Arena3D.obox(P, at(-0.02 * swing * sy, sy * 0.068, 0.2), [0.014, 0.014, 0.06], p.th, gold);
    }
  }

  // ------------------------------------------------------------- playing
  play(speed) {
    if (!this.run) return;
    this.speed = speed || this.speed;
    if (this.t >= this.total()) this.t = 0;
    this.playing = true; let last = performance.now();
    const tick = now => {
      if (!this.playing) return;
      this.t = Math.min(this.total(), this.t + (now - last) / 1000 * this.speed); last = now;
      this.draw();
      if (this.t >= this.total()) { this.playing = false; if (this.onend) this.onend(); return; }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  stop() { this.playing = false; }
  total() { return this.run ? this.run.steps.reduce((a, s, i) => a + (i ? s.t : 0), 0) : 0; }

  // ------------------------------------------------------------- the camera and drawing
  camera(p) {
    if (this.view === "overview" || !p) {
      const o = this.orbit, c = this.centre;
      return { eye: [c[0] + o.dist * Math.cos(o.pitch) * Math.cos(o.yaw), c[1] + o.dist * Math.cos(o.pitch) * Math.sin(o.yaw), o.dist * Math.sin(o.pitch)],
               look: c };
    }
    const fig = figureOf(this.run.kind), c = Math.cos(p.th), s = Math.sin(p.th), h = fig.flies ? p.z : 0;
    const want = this.view === "eye"
      ? { eye: [p.x + 0.05 * c, p.y + 0.05 * s, fig.eye_m + h], look: [p.x + 1.2 * c, p.y + 1.2 * s, 0.12 + h * 0.6] }
      : { eye: [p.x - 0.75 * c, p.y - 0.75 * s, 0.55 + h], look: [p.x + 0.3 * c, p.y + 0.3 * s, 0.08 + h] };
    if (!this.cam || this.view === "eye") this.cam = want;           // follow: eased, so turns don't jerk
    else for (const k of ["eye", "look"]) this.cam[k] = this.cam[k].map((v, i) => v + (want[k][i] - v) * 0.12);
    return this.cam;
  }

  draw() {
    if (!this.scene) return;
    const g = this.g, W = this.cv.width, H = this.cv.height, NEAR = 0.02, F = W * 0.9;
    const p = this.run ? this.pose(this.t) : null;
    const P = this.scene.slice();
    const clash = p ? this.clashes(p) : [];
    if (p) {
      const n0 = P.length;
      this.robot(P, p);
      if (clash.length) for (let i = n0; i < P.length; i++) P[i] = { ...P[i], col: [0.95, 0.15, 0.15] };   // touching: red
    }
    const { eye, look } = this.camera(p);
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
    const fw = norm(sub(look, eye)), rt = norm([fw[1], -fw[0], 0].some(v => v) ? [fw[1], -fw[0], 0] : [1, 0, 0]);
    const up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
    const toCam = q => { const d = sub(q, eye); return [dot(d, rt), dot(d, up), dot(d, fw)]; };
    const scr = c => [W / 2 + c[0] / c[2] * F, H / 2 - c[1] / c[2] * F];
    const clip = pts => {                                    // keep the part in front of the camera
      const out = [];
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i], b = pts[(i + 1) % pts.length], ia = a[2] >= NEAR, ib = b[2] >= NEAR;
        if (ia) out.push(a);
        if (ia !== ib) { const f = (NEAR - a[2]) / (b[2] - a[2]); out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, NEAR]); }
      }
      return out;
    };
    const L = norm([0.35, -0.45, 1]);
    const floor = [], objs = [];
    for (const q of P) {
      const c3 = q.pts.reduce((a, v) => [a[0] + v[0], a[1] + v[1], a[2] + v[2]], [0, 0, 0]).map(v => v / q.pts.length);
      if (q.n && dot(q.n, sub(c3, eye)) >= 0) continue;          // facing away
      const cpts = clip(q.pts.map(toCam));
      if (cpts.length < 3) continue;
      const shade = q.n ? 0.55 + 0.45 * Math.max(0, dot(q.n, L)) : 1;
      const item = { s: cpts.map(scr), d: cpts.reduce((a, v) => a + v[2], 0) / cpts.length,
                     fill: `rgb(${q.col[0] * 255 * shade | 0},${q.col[1] * 255 * shade | 0},${q.col[2] * 255 * shade | 0})` };
      (q.layer === 0 ? floor : objs).push(item);
    }
    g.fillStyle = "#1b222b"; g.fillRect(0, 0, W, H);
    const poly = it => { g.fillStyle = it.fill; g.beginPath(); it.s.forEach((v, i) => i ? g.lineTo(...v) : g.moveTo(...v)); g.closePath(); g.fill(); g.strokeStyle = it.fill; g.lineWidth = 0.7; g.stroke(); };
    floor.forEach(poly);
    for (const [a, b, col, w, dash] of this.lines.concat(this.trail(p))) {   // lines on the floor
      const c = clip([toCam(a), toCam(b), toCam(b)]);
      if (c.length < 2) continue;
      const [sa, sb] = [scr(c[0]), scr(c[1])];
      g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash ? [8, 6] : []);
      g.beginPath(); g.moveTo(...sa); g.lineTo(...sb); g.stroke();
    }
    g.setLineDash([]);
    objs.sort((a, b) => b.d - a.d).forEach(poly);
    if (p) {
      g.fillStyle = "rgba(0,0,0,0.55)"; g.fillRect(0, H - 34, W, 34);
      g.fillStyle = "#e6e9ec"; g.font = "16px system-ui";
      const tt = this.t;
      g.fillText(`move ${p.i} / ${this.run.steps.length - 1}: ${String(p.move).replace(/_/g, " ")}   ·   ${Math.floor(tt / 60)}:${String(Math.floor(tt % 60)).padStart(2, "0")} of the run   ·   ×${this.speed}`, 12, H - 12);
      if (clash.length) {
        g.fillStyle = "rgba(160,20,20,0.85)"; g.fillRect(0, 0, W, 34);
        g.fillStyle = "#fff"; g.font = "600 16px system-ui";
        g.fillText(`Touching ${clash.join(", ")}: its height doesn't clear it`, 12, 23);
      }
      if (this.onframe) this.onframe(p);
    }
  }

  trail(p) {                                                 // where it has been (red)
    if (!p) return [];
    const S = this.run.steps, out = [];
    for (let i = 1; i < Math.min(p.i, S.length); i++) out.push([[S[i - 1].x, S[i - 1].y, 0.007], [S[i].x, S[i].y, 0.007], "rgba(255,90,90,0.8)", 2]);
    return out;
  }
}

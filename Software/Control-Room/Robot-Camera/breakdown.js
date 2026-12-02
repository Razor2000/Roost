// breakdown.js: split a filmed session into its steps, from the movement in the picture.
//
// A filming session (one of a robot's pre-map stages: battery check, zero-point check,
// calibration) runs a program whose timeline is known in advance (sessions-built.json, made by
// Software/Filming/make_sessions.py from the program itself): when each step is announced and
// when the robot moves, in seconds since the last key press. The camera page measures how much
// the picture changes, ten times a second ("motion"). This file finds the moving stretches,
// matches them in order to the movements the session should show (the still time between two
// movements must roughly agree; across a key press any pause that's long enough will do; the
// robot's speed is whichever of a few fits best), and says for every step
// whether it looked right.
//
// It needs a camera that stays still while the robot moves (a tripod or a webcam): a hand-held
// phone moves the whole picture. Movement during the pauses (you laying the robot down, moving
// the camera) is expected and ignored.
//
// Plain JavaScript, no libraries: a classic script (globalThis.Breakdown) for the camera page,
// and a CommonJS module for the tests (test_breakdown.js, run by Development/check_all.py).
"use strict";
(function (root) {
  const DEFAULTS = {
    dt: 0.1,             // s between motion samples
    mergeGap: 0.5,       // moving stretches closer than this are one
    minBurst: 0.2,       // shorter flickers are ignored
    unexpected: 1.5,     // s of movement where none was expected: "moved unexpectedly"
    margin: 0.6,         // s of slack round each expected movement
    beeps: 0.8,          // s the robot spends beeping each step's number (not in the timeline)
    keyPause: 4,         // s between one part's end and the next key press, usually (a guess)
    longer: 1.6,         // a movement seen up to this much longer than expected is still that move
    speeds: [1.15, 1.0, 1.3],  // speeds tried, as times slower than the model (1.3 also fits 1.6)
  };

  /** The session's timeline split at its key presses: [{moves:[{s,e}], steps:[{n,t}], length}]. */
  function parts(timeline) {
    const out = [{ moves: [], steps: [], length: 0, afterKey: false }];
    for (const ev of timeline) {
      if (ev.key) { out.push({ moves: [], steps: [], length: 0, afterKey: true }); continue; }
      const p = out[out.length - 1];
      if (ev.step != null) { p.steps.push({ n: ev.step, t: ev.t }); p.length = Math.max(p.length, ev.t); }
      if (ev.move != null) { p.moves.push({ s: ev.t, e: ev.t + ev.move }); p.length = Math.max(p.length, ev.t + ev.move); }
    }
    for (const p of out) {
      p.moves = mergeRuns(p.moves, DEFAULTS.mergeGap);
      p.length += 1.0;                                    // the hold after the last move
    }
    return out;
  }

  function mergeRuns(runs, gap) {
    const out = [];
    for (const r of runs.slice().sort((a, b) => a.s - b.s)) {
      const last = out[out.length - 1];
      if (last && r.s - last.e < gap) last.e = Math.max(last.e, r.e);
      else out.push({ s: r.s, e: r.e });
    }
    return out;
  }

  function quantile(sorted, q) {
    if (!sorted.length) return 0;
    const i = Math.min(sorted.length - 1, Math.max(0, Math.round(q * (sorted.length - 1))));
    return sorted[i];
  }

  /** Moving stretches in the motion samples [{t, m}]: the threshold sits above the quiet
   *  frames' noise. Returns {threshold, bursts: [{s,e}]}. */
  function bursts(samples, opt) {
    const o = Object.assign({}, DEFAULTS, opt || {});
    const vals = samples.map(x => x.m).sort((a, b) => a - b);
    const quiet = vals.slice(0, Math.max(1, Math.floor(vals.length / 2)));
    const floor = quantile(quiet, 0.5);
    const mad = quantile(quiet.map(v => Math.abs(v - floor)).sort((a, b) => a - b), 0.5);
    // above the quiet frames' own noise (a small robot in a big picture changes it only a little)
    const threshold = floor + Math.max(8 * mad, 0.3 * floor, o.minThreshold ?? 0.02);
    let runs = [], start = null;
    samples.forEach(x => {
      const on = x.m > threshold;
      if (on && start === null) start = x.t;
      if (!on && start !== null) { runs.push({ s: start, e: x.t }); start = null; }
    });
    if (start !== null) runs.push({ s: start, e: samples[samples.length - 1].t + o.dt });
    runs = mergeRuns(runs, o.mergeGap).filter(r => r.e - r.s >= o.minBurst);
    return { threshold, bursts: runs };
  }

  /** Seconds of movement in [a, b], from prefix sums over a regular grid. */
  function makeCounter(runs, t0, t1, dt) {
    const n = Math.max(1, Math.ceil((t1 - t0) / dt) + 1);
    const pre = new Float64Array(n + 1);
    const on = new Uint8Array(n);
    for (const r of runs) {
      const a = Math.max(0, Math.floor((r.s - t0) / dt)), b = Math.min(n, Math.ceil((r.e - t0) / dt));
      for (let i = a; i < b; i++) on[i] = 1;
    }
    for (let i = 0; i < n; i++) pre[i + 1] = pre[i] + on[i] * dt;
    return (a, b) => {
      const i = Math.min(n, Math.max(0, Math.floor((a - t0) / dt)));
      const j = Math.min(n, Math.max(0, Math.floor((b - t0) / dt)));
      return j > i ? pre[j] - pre[i] : 0;
    };
  }

  /** The session's movements in order, each with its part, the still time before it, and the
   *  least time from its part's key press to it (`lead`) and from it to the part's end (`tail`):
   *  the timeline's own times plus each step's beeps, which the robot can't shorten. */
  function expectedBursts(ps, beeps) {
    const out = [];
    ps.forEach((p, pi) => p.moves.forEach((m, mi) => {
      const before = p.steps.filter(st => st.t <= m.s + 0.01).length;
      out.push({ part: pi, s: m.s, e: m.e, d: m.e - m.s, gap: mi ? m.s - p.moves[mi - 1].e : null,
                 lead: m.s + before * beeps, tail: p.length - m.e + (p.steps.length - before) * beeps });
    }));
    return out;
  }

  /**
   * Match the expected movements E to the movements seen O, in order (dynamic programming).
   * Within a part the still time between two movements must roughly agree (the robot's pauses
   * are exact; its movements and beeps can run longer); across a key press any pause will do
   * as long as it isn't shorter than the parts' own times allow, and movement there (a hand,
   * the camera moved) is ignored. Each movement should last `speed` times the model's. A
   * movement seen inside a part that matches nothing counts against the fit (it may be a fall);
   * an expected movement that's never seen costs more. Returns {out, cost}: for each expected
   * movement the index of the one seen, or -1, and how badly the whole match fits.
   */
  function match(E, O, speed, ps, beeps) {
    const SKIP_E = 3.0, EXTRA = 1.2, MAXBACK = 4, EARLY = 4.0, SLACK = 0.5;
    // the least time a whole part takes (its pauses, moves at the model's speed and beeps)
    const full = (ps || []).map(p => p.length + p.steps.length * (beeps || 0));
    const n = E.length, m = O.length;
    const out = E.map(() => -1);
    if (!n || !m) return { out, cost: n * SKIP_E };
    const k = speed || 1.15;
    // a movement of the wrong length: a walk isn't a hand pressing the remote (but a fall can
    // make one run long, so longer costs less than shorter)
    const durCost = (e, ob) => {
      const r = Math.log((ob.e - ob.s + 0.2) / (e.d * k + 0.2));
      return Math.min(6, (r < 0 ? 3.5 : 1.5) * Math.abs(r));
    };
    const gapCost = (eg, og) => {
      const tol = 0.35 * eg + 1.5;                       // beeps and slow servos stretch the gaps
      const x = (og - eg) / tol;
      return x < 0 ? 2 * x * x : 0.7 * x * x;            // shorter than expected is less likely
    };
    const f = Array.from({ length: n }, () => new Float64Array(m).fill(Infinity));
    const bi = Array.from({ length: n }, () => new Int32Array(m).fill(-1));
    const bj = Array.from({ length: n }, () => new Int32Array(m).fill(-1));
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < m; j++) {
        const c0 = durCost(E[i], O[j]);
        let best = i * SKIP_E + c0, pi = -1, pj = -1;   // nothing matched before this one
        for (let i2 = i - 1; i2 >= Math.max(0, i - MAXBACK); i2--) {
          const skipped = (i - i2 - 1) * SKIP_E, same = E[i2].part === E[i].part;
          for (let j2 = j - 1; j2 >= 0; j2--) {
            if (f[i2][j2] === Infinity) continue;
            const og = O[j].s - O[j2].e;
            if (og < -0.05) continue;
            let c;
            if (same) {
              c = (i - i2 === 1) ? gapCost(E[i].gap, og) : 0;
              c += (j - j2 - 1) * EXTRA;                 // unexplained movement inside the part
            } else {                                     // a key press between: any pause that's long enough
              // no sooner than the rest of the earlier part, any parts between, and this part's
              // start (its beeps come first): a hand pressing the remote often comes too soon
              let least = (E[i2].tail ?? 0) + (E[i].lead ?? 0);
              for (let q = E[i2].part + 1; q < E[i].part; q++) least += full[q] || 0;
              c = Math.max(0, least - SLACK - og) * EARLY;
            }
            const tot = f[i2][j2] + skipped + c + c0;
            if (tot < best) { best = tot; pi = i2; pj = j2; }
            if (same && og > 3 * (E[i].gap || 0) + 30) break;
          }
        }
        f[i][j] = best; bi[i][j] = pi; bj[i][j] = pj;
      }
    }
    let bestEnd = Infinity, ei = -1, ej = -1;
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
      const tot = f[i][j] + (n - 1 - i) * SKIP_E;
      if (tot <= bestEnd) { bestEnd = tot; ei = i; ej = j; }   // a tie: the later one (pauses come first)
    }
    if (bestEnd >= (n - 0.5) * SKIP_E) return { out, cost: n * SKIP_E };   // no better than matching nothing
    while (ei >= 0) {
      out[ei] = ej;
      const a = bi[ei][ej], b = bj[ei][ej];
      ei = a; ej = b;
    }
    return { out, cost: bestEnd };
  }

  /**
   * Break a recording down into the session's steps.
   *   samples: [{t, m}] motion samples (t in seconds from the start of the video)
   *   session: one entry of sessions-built.json ({steps:[{n, what}], timeline:[...]})
   * Returns {threshold, bursts, steps:[{n, what, start, end, verdict, coverage, unexpected}], summary}
   *   verdict: "ok", "moved unexpectedly" (a fall?), "didn't move", "still (nothing to see
   *            moving)" (a held pose, placed between its neighbours) or "not seen".
   */
  function analyse(samples, session, opt) {
    const o = Object.assign({}, DEFAULTS, opt || {});
    if (!samples.length) return { threshold: 0, bursts: [], steps: [], summary: "no video analysed" };
    const t0 = samples[0].t, t1 = samples[samples.length - 1].t + o.dt;
    const b = bursts(samples, o);
    const O = b.bursts, seen = makeCounter(O, t0, t1, o.dt);
    const ps = parts(session.timeline);
    const E = expectedBursts(ps, o.beeps);
    // the robot's speed isn't known (its load and battery change it): the best-fitting one wins
    let mt = null, bestCost = Infinity;
    for (const sp of o.speeds) {
      const r = match(E, O, sp, ps, o.beeps);
      if (r.cost < bestCost - 1e-9) { bestCost = r.cost; mt = r.out; }
    }
    // A part where fewer than half its movements matched wasn't really seen: a stray movement
    // (a hand, the camera) matched by chance.
    ps.forEach((p, pi) => {
      const idx = E.map((e, i) => i).filter(i => E[i].part === pi);
      const got = idx.filter(i => mt[i] >= 0).length;
      if (idx.length >= 2 && got * 2 < idx.length) idx.forEach(i => { mt[i] = -1; });
    });
    // A part with a single movement is easily matched by chance: it counts only if the nearest
    // part with movements before or after it was seen too.
    const seenPart = pi => E.some((e, i) => e.part === pi && mt[i] >= 0);
    ps.forEach((p, pi) => {
      if (p.moves.length !== 1 || !seenPart(pi)) return;
      const near = d => { for (let q = pi + d; q >= 0 && q < ps.length; q += d) if (ps[q].moves.length) return q; return -1; };
      const a = near(-1), z = near(1);
      if (!((a >= 0 && seenPart(a)) || (z >= 0 && seenPart(z)))) E.forEach((e, i) => { if (e.part === pi) mt[i] = -1; });
    });
    // Each part's expected times mapped to the video through its matched movements.
    const anchors = ps.map(() => []);
    E.forEach((e, i) => { if (mt[i] >= 0) anchors[e.part].push({ es: e.s, ee: e.e, os: O[mt[i]].s, oe: O[mt[i]].e }); });
    function realTime(pi, t) {
      const A = anchors[pi];
      if (!A.length) return null;
      let before = null, after = null;
      for (const a of A) { if (a.es <= t + 1e-6) before = a; else if (!after) after = a; }
      if (before && t <= before.ee)
        return before.os + (t - before.es) * (before.oe - before.os) / Math.max(0.05, before.ee - before.es);
      if (before && after) {                             // between two: stretch the still time to fit
        const espan = after.es - before.ee;
        return before.oe + (t - before.ee) * (espan > 0 ? (after.os - before.oe) / espan : 1);
      }
      if (before) return before.oe + (t - before.ee);
      // before the part's first movement: each step announced on the way beeps for a while too
      const beeps = ps[pi].steps.filter(st => st.t >= t - 1e-6 && st.t <= after.es).length * o.beeps;
      return after.os - (after.es - t) - beeps;
    }
    // movement in [a, z] explained by a matched movement: as long as expected (and a little
    // more), with some slack either side; the rest of a much longer one is unexpected (a fall)
    const matched = [];
    E.forEach((e, i) => { if (mt[i] >= 0) matched.push({ s: O[mt[i]].s, e: Math.min(O[mt[i]].e, O[mt[i]].s + e.d * o.longer + 0.5) }); });
    const explained = (a, z) => {
      let acc = 0;
      for (const r of matched) {
        const x = Math.max(a, r.s - o.margin), y = Math.min(z, r.e + o.margin);
        if (y > x) acc += seen(x, y);                    // only the time it was actually moving
      }
      return Math.min(acc, seen(a, z));
    };
    const what = Object.fromEntries((session.steps || []).map(s => [s.n, s.what]));
    const steps = [];
    ps.forEach((p, pi) => {
      const partEnd = anchors[pi].length ? realTime(pi, p.length) : null;
      p.steps.forEach((st, k) => {
        const next = p.steps[k + 1];
        const rec = { n: st.n, what: what[st.n] || "", start: null, end: null, verdict: "not seen", coverage: null, unexpected: null };
        const s = realTime(pi, st.t);
        if (s != null) {
          const e = next ? realTime(pi, next.t) : partEnd;
          const mine = E.map((x, i) => ({ x, i })).filter(({ x }) => x.part === pi && x.s >= st.t - 0.01 && (!next || x.s < next.t - 0.01));
          const expLen = mine.reduce((a, { x }) => a + x.d, 0);
          const got = mine.filter(({ i }) => mt[i] >= 0).reduce((a, { x }) => a + x.d, 0);
          const unexpected = Math.max(0, seen(s, e) - explained(s, e));
          const coverage = expLen ? got / expLen : null;
          let verdict;
          if (unexpected >= o.unexpected) verdict = "moved unexpectedly";
          else if (coverage !== null && coverage < 0.3) verdict = "didn't move";
          else verdict = coverage === null ? "still (nothing to see moving)" : "ok";
          Object.assign(rec, { start: s, end: e, coverage, unexpected, verdict });
        }
        steps.push(rec);
      });
    });
    // Parts with nothing moving (a held pose): between the neighbouring parts, if there's room.
    ps.forEach((p, pi) => {
      if (anchors[pi].length || !p.steps.length || p.moves.length) return;
      let prevEnd = null, nextStart = null;
      for (let q = pi - 1; q >= 0; q--) if (anchors[q].length) { prevEnd = realTime(q, ps[q].length); break; }
      for (let q = pi + 1; q < ps.length; q++) if (anchors[q].length) { nextStart = realTime(q, 0); break; }
      if (prevEnd == null) return;                       // nothing seen before it: can't place it
      const room = (nextStart ?? t1) - prevEnd;
      if (room < p.length * 0.7) return;
      // between two parts: in the middle of the gap; the last part: the usual pause after the one before
      const start = nextStart != null ? prevEnd + (room - p.length) / 2 : prevEnd + Math.min(o.keyPause, Math.max(0, room - p.length));
      p.steps.forEach((st, k) => {
        const rec = steps.find(r => r.n === st.n), next = p.steps[k + 1];
        Object.assign(rec, { start: start + st.t, end: start + (next ? next.t : p.length), verdict: "still (nothing to see moving)" });
      });
    });
    steps.sort((a, z) => a.n - z.n);
    const bad = steps.filter(s => s.verdict === "moved unexpectedly" || s.verdict === "didn't move");
    const missing = steps.filter(s => s.verdict === "not seen");
    let summary;
    if (!steps.length) summary = "this session has no steps";
    else if (missing.length === steps.length) summary = "none of the session's steps were found in this video";
    else if (!bad.length && !missing.length) summary = `all ${steps.length} steps seen, none looked wrong`;
    else summary = [bad.length ? `step ${bad[0].n} ${bad[0].verdict}` + (bad.length > 1 ? ` (and ${bad.length - 1} more)` : "") : "",
                    missing.length ? `${missing.length} step${missing.length > 1 ? "s" : ""} not seen (from step ${missing[0].n})` : ""]
                   .filter(Boolean).join("; ");
    return { threshold: b.threshold, bursts: O, summary, steps };
  }

  const fmt = sec => `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, "0")}`;

  /** Chapter marks (the format YouTube reads: "0:00 title" per line, the first at 0:00). */
  function chapters(result, title) {
    const lines = [`0:00 ${title || "Start"}`];
    for (const s of result.steps) if (s.start != null && s.start >= 1)
      lines.push(`${fmt(s.start)} Step ${s.n}: ${s.what}${s.verdict === "ok" || s.verdict.startsWith("still") ? "" : ` (${s.verdict})`}`);
    return lines.join("\n") + "\n";
  }

  function csv(result) {
    const q = v => `"${String(v).replace(/"/g, '""')}"`;
    const rows = ["step,what,start_s,end_s,verdict,movement_seen,unexpected_s"];
    for (const s of result.steps)
      rows.push([s.n, q(s.what), s.start?.toFixed(1) ?? "", s.end?.toFixed(1) ?? "", q(s.verdict),
                 s.coverage == null ? "" : s.coverage.toFixed(2), s.unexpected == null ? "" : s.unexpected.toFixed(1)].join(","));
    return rows.join("\n") + "\n";
  }

  /** A pretend recording of a session, for the demo robot and the tests: motion samples, and
   *  when each step really started. Like the real robot: its pauses (DELAY) are exact, its
   *  movements run `scale` times slower than the model, and each step's beeps add `beeps` s.
   *  opts: {scale, beeps, pause (s between parts), noise, fallAt: step, stopAt: step}. */
  function simulate(session, opts) {
    const o = Object.assign({ scale: 1.15, beeps: DEFAULTS.beeps, pause: DEFAULTS.keyPause, noise: 0.25, level: 6, seed: 1, lead: 3 }, opts || {});
    let seed = o.seed;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const ps = parts(session.timeline), moving = [], truth = {};
    let t = o.lead, stopped = false;
    for (const p of ps) {
      if (stopped) break;
      if (p.afterKey) {
        const pause = o.pause * (0.6 + 0.8 * rnd());
        if (pause > 2) moving.push({ s: t + 0.5, e: t + 1.5 });          // a hand pressing the remote
        t += pause;
      }
      // expected time -> real time: movements stretched, beeps added at each step
      const marks = [...p.steps.map(x => ({ t: x.t, step: x.n, move: null })), ...p.moves.map(m => ({ t: m.s, step: null, move: m }))]
        .sort((a, b) => a.t - b.t || (a.step != null ? -1 : 1));
      let et = 0, rt = t;
      for (const mk of marks) {
        rt += Math.max(0, mk.t - et); et = Math.max(et, mk.t);
        if (mk.step != null) {
          if (o.stopAt != null && mk.step >= o.stopAt) { stopped = true; break; }
          truth[mk.step] = rt; rt += o.beeps;
          if (o.fallAt === mk.step) { moving.push({ s: rt + 1.5, e: rt + 5.5 }); rt += 4; }
        } else {
          const d = (mk.move.e - mk.move.s) * o.scale;
          moving.push({ s: rt, e: rt + d }); rt += d; et = mk.move.e;
        }
      }
      if (!stopped) rt += Math.max(0, p.length - et);
      t = rt;
    }
    const end = t + 3, samples = [];
    for (let x = 0; x < end; x += DEFAULTS.dt) {
      const on = moving.some(m => x >= m.s && x < m.e);
      samples.push({ t: +x.toFixed(2), m: 1 + o.noise * (rnd() - 0.5) * 2 + (on ? o.level * (0.6 + 0.8 * rnd()) : 0) });
    }
    return { samples, truth, moving };
  }

  const api = { DEFAULTS, parts, bursts, match, analyse, chapters, csv, simulate };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.Breakdown = api;
})(typeof globalThis !== "undefined" ? globalThis : this);

// Tests for breakdown.js: pretend recordings of the RoboNova's filming sessions (made from
// their real timelines, sessions-built.json, as frozen into the test RoboNova: Software/Testbots/test_nova/, proposal 0099)
// are broken down again, and the steps must be found where they really were. Run: node Software/Control-Room/Robot-Camera/test_breakdown.js (check_all.py does).
"use strict";
const fs = require("fs");
const path = require("path");
const B = require("./breakdown.js");

const built = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "..", "Testbots", "test_nova", "Mission", "sessions-built.json"), "utf8"));
const byId = Object.fromEntries(built.sessions.map(s => [s.id, s]));
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
function worstError(res, truth) {
  let worst = 0, missing = [];
  for (const s of res.steps) {
    if (truth[s.n] == null) continue;
    if (s.start == null) { missing.push(s.n); continue; }
    worst = Math.max(worst, Math.abs(s.start - truth[s.n]));
  }
  return { worst, missing };
}

// 1. Every session, a clean run at several speeds: every step found, within 2 s (the beeps vary), none flagged.
for (const s of built.sessions) {
  for (const scale of [1.0, 1.2, 1.35]) {
    const sim = B.simulate(s, { scale, seed: 7 });
    const res = B.analyse(sim.samples, s);
    const { worst, missing } = worstError(res, sim.truth);
    const bad = res.steps.filter(x => !(x.verdict === "ok" || x.verdict.startsWith("still")));
    check(`${s.id}, ${scale}x slower than the model: every step found within 2 s and none flagged`,
          !missing.length && worst < 2 && !bad.length,
          `missing ${missing}, worst ${worst.toFixed(2)} s, flagged ${bad.map(x => x.n + " " + x.verdict)}`);
  }
}

// 2. A fall in the battery check's step 9 (arms up), as on 2026-11-19: flagged at step 9.
{
  const s = byId["battery-check"];
  const sim = B.simulate(s, { fallAt: 9, seed: 3 });
  const res = B.analyse(sim.samples, s);
  const flagged = res.steps.filter(x => x.verdict === "moved unexpectedly").map(x => x.n);
  check("battery check, a fall in step 9: step 9 flagged as moving unexpectedly, no other",
        flagged.length === 1 && flagged[0] === 9, `flagged ${flagged}; ${res.summary}`);
}

// 3. A session that stops early (the robot switched off at step 7): steps 7 on not seen.
{
  const s = byId["simple-calibration"];
  const sim = B.simulate(s, { stopAt: 7, seed: 5 });
  const res = B.analyse(sim.samples, s);
  const notSeen = res.steps.filter(x => x.verdict === "not seen").map(x => x.n);
  check("simple calibration stopped at step 7: steps 7-13 not seen, 1-6 found",
        notSeen.join() === "7,8,9,10,11,12,13" && res.steps.filter(x => x.n < 7).every(x => x.start != null),
        `not seen ${notSeen}; ${res.summary}`);
}

// 4. A video with nothing moving: nothing found, said plainly.
{
  const s = byId["zero-point-check"];
  const samples = Array.from({ length: 600 }, (_, i) => ({ t: i / 10, m: 1 + 0.2 * Math.sin(i) }));
  const res = B.analyse(samples, s);
  check("a still video: no moving step is claimed as seen",
        res.steps.filter(x => x.verdict === "ok").length === 0, res.summary);
}

// 5. The files it writes.
{
  const s = byId["zero-point-check"];
  const res = B.analyse(B.simulate(s, { seed: 2 }).samples, s);
  const ch = B.chapters(res, s.title).trim().split("\n");
  check("chapters start at 0:00 and list each step in order",
        ch[0].startsWith("0:00 ") && ch.slice(1).every((l, i) => l.includes(`Step ${i + 1}:`)), ch.join(" | "));
  const rows = B.csv(res).trim().split("\n");
  check("the CSV has a header and one row per step", rows.length === s.steps.length + 1, rows[0]);
}

console.log(`\n${passed} / ${passed + failed} passed`);
process.exit(failed ? 1 : 0);

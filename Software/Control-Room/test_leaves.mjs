// A stage's status, worked out (proposal 0117, Decision 0056; it replaced Decision 0042's done button): js/stages.js
// stageStatus, which Software/robots.py stage_status says the same as (test_robots.py checks the two agree on every
// robot). Robot-tested once every information item the stage "leaves" (Software/stages.json) is met by values its
// body drawing records as measured on this robot (js/readiness.js gate()) and every record its actions leave is good,
// dated by the latest; a stage that leaves nothing by its run record; never from another robot's. Checked on made-up
// stages, and on the test robots' files: no stage of theirs is robot-tested with what it leaves unmet. The demo
// robots' run records stand (Decision 0035).
// Run: node Software/Control-Room/test_leaves.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { gate } from "./js/readiness.js";
import { robotStages, mainNotes, stageStatus, stageList, unitOf } from "./js/stages.js";
import { fromParts, folderOf } from "./js/variantsfile.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const jsonc = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
/** A robot's variants as one file, from its folder (an absolute path): robot.json's "variants" and each
 *  Variants/<Folder>/variant.json (js/variantsfile.js fromParts, as Software/robots.py file()). */
const variantsOf = (dir, rb) => {
  const top = path.join(dir, rb.paths.variants), byId = {};
  for (const f of fs.existsSync(top) ? fs.readdirSync(top) : []) {
    if (fs.existsSync(path.join(top, f, "variant.json"))) byId[f.toLowerCase()] = JSON.parse(fs.readFileSync(path.join(top, f, "variant.json"), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
  }
  return fromParts(rb, byId);
};
const shared = jsonc("Software/stages.json");
const stage = key => stageList(shared).find(s => s.key === key);
const leaves = Object.fromEntries(shared.phases.flatMap(p => p.stages).filter(s => s.leaves).map(s => [s.key, s.leaves]));

// ---------------------------------------------------------------- the rule, on made-up stages
const guessed = { parts: { torso: { type: "body" } } };
const measured = { ...guessed, size_mm: [300, 180, 110], mass_g: 1480, measured: { size_mm: "tape, 2026-11-27", mass_g: "kitchen scale, 2026-11-28" } };
const bringup = stage("bringup"), power = stage("power"), dance = stage("dance");
let s = stageStatus(bringup, {}, { body: measured });
check("Switch on: its overall size and weight measured, no record to leave: robot-tested, dated by the latest measurement",
  s.status === "robot-tested" && s.date === "2026-11-28", JSON.stringify(s));
s = stageStatus(bringup, { run: { date: "2026-11-27", status: "robot-tested", how: "typed" } }, { body: guessed });
check("...nothing measured: not robot-tested, even with a robot-tested run record", s.status === "not started", JSON.stringify(s));
s = stageStatus(bringup, { run: { status: "PC-tested" } }, { body: guessed });
check("...a PC-tested run record gives PC-tested", s.status === "PC-tested", JSON.stringify(s));
s = stageStatus(bringup, {}, { body: measured, sameUnit: false });
check("...measured on another robot (another unit): never robot-tested here", s.status === "not started", JSON.stringify(s));
check("...and the gate says so", /another robot/.test(gate(measured, bringup.leaves, false)[0].why), JSON.stringify(gate(measured, bringup.leaves, false)));
const pbody = { ...guessed, power: { max_a: 1 }, measured: { power: "the ramp, 2026-12-03" } };
const stop = { date: "2026-12-03 00:39", how: "ALL OFF", sent: "x", all_limp: true };
const ramp = { date: "2026-12-03 01:00", rock: 3, steps: [{ name: "a", held: 0, still: true, volts: 6, amps: 0.3 }], stopped: "" };
s = stageStatus(power, { stop, ramp }, { body: pbody });
check("Power: its power measured and its stop and ramp records good: robot-tested, the latest record's date",
  s.status === "robot-tested" && s.date === "2026-12-03", JSON.stringify(s));
s = stageStatus(power, { stop }, { body: pbody });
check("...the ramp's record missing: not robot-tested", s.status === "not started", JSON.stringify(s));
s = stageStatus(power, { stop: { ...stop, all_limp: false }, ramp }, { body: pbody });
check("...a bad record (not every servo went limp): not robot-tested", s.status === "not started", JSON.stringify(s));
s = stageStatus(power, { stop, ramp }, { body: guessed });
check("...an unmet row (its power not measured): not robot-tested", s.status === "not started", JSON.stringify(s));
s = stageStatus(power, {}, { body: pbody, talks: false });
check("...one list a stage (proposal 0109): a robot that doesn't talk back needs the same records, so its power measured isn't enough", s.status === "not started", JSON.stringify(s));
s = stageStatus(dance, { run: { date: "2026-12-05", status: "robot-tested", how: "the Control Room" } });
check("Dance (leaves nothing): its run record says robot-tested, so it is, with its date", s.status === "robot-tested" && s.date === "2026-12-05", JSON.stringify(s));
check("...no run record: not started", stageStatus(dance, {}).status === "not started" && stageStatus(dance, { run: { status: "simulated" } }).status === "simulated");
check("a demo robot: its run record stands (Decision 0035)", stageStatus(power, { run: { date: "2026-11-21", status: "robot-tested" } }, { example: true }).status === "robot-tested");
const rs = robotStages(shared, { bringup: { how: "x", redo: true, before: "robot-tested" } }, "humanoid", { body: measured });
check("a stage to do again on a variant: what the drawing it inherited measured doesn't count",
  rs.find(x => x.key === "bringup").status === "not started"
  && robotStages(shared, { bringup: { redo: true } }, "humanoid", { body: measured, own: true }).find(x => x.key === "bringup").status === "robot-tested");
check("a note's own \"status\" is never read", robotStages(shared, { dance: { status: "robot-tested", date: "2026-01-01" } }, "humanoid").find(x => x.key === "dance").status === "not started");
check("Get it working's first five, and Its moves, each leave something", ["bringup", "language", "power", "zero", "calibrate", "moves"].every(k => leaves[k]),
  Object.keys(leaves).join());
check("what each leaves is in the information list, collected there", Object.entries(leaves).every(([st, l]) => Object.keys(l).every(k => shared.information[k]
  && (shared.information[k].stage === st || (shared.information[k].checked_again || []).includes(st)))));

// ---------------------------------------------------------------- the test robots: none robot-tested with what it leaves unmet
let robots = 0;
for (const name of fs.readdirSync(path.join(REPO, "Software", "Testbots"))) {
  const f = "Software/Testbots/" + name;
  if (!fs.existsSync(path.join(REPO, f, "robot.json"))) continue;
  const rb = jsonc(f + "/robot.json");
  if (rb.example || !rb.paths || !rb.paths.variants) continue;
  const vf = variantsOf(path.join(REPO, f), rb);
  robots++;
  for (const id of Object.keys(vf.variants || {})) {
    // its drawing: its own, else the nearest up its "from" line (proposal 0115), else the robot's
    let at = id, bf = null, from = "";
    for (const seen = new Set(); at && !seen.has(at); at = (vf.variants[at] || {}).from) {
      seen.add(at);
      const own = path.join(rb.paths.variants, folderOf(rb, at), "body.json").split(path.sep).join("/");
      if (fs.existsSync(path.join(REPO, f, own))) { bf = own; from = at; break; }
    }
    if (!bf && rb.paths.body && fs.existsSync(path.join(REPO, f, rb.paths.body))) bf = rb.paths.body;
    const body = bf ? jsonc(f + "/" + bf) : null;
    const stages = robotStages(shared, mainNotes(vf, id), rb.kind || "", { body, sameUnit: !from || unitOf(vf, from) === unitOf(vf, id), own: from === id });
    const bad = stages.filter(st => leaves[st.key] && st.status === "robot-tested" && gate(body, leaves[st.key]).some(r => !r.met));
    check(`${f} ${id}: no stage robot-tested with what it leaves unmet`, !bad.length, bad.map(st => st.name).join(", "));
  }
}
check("the test robots that aren't demo robots' copies were found", robots > 0, `${robots}`);

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

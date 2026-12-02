// The gate, on the test robots' files (proposal 0061, Decision 0042; the test robots only since proposal 0099): no Get it working stage is
// robot-tested on a variant while a Sim readiness row it "leaves" (Software/stages.json) is unmet by
// the values that variant's body drawing records as measured or documented (js/readiness.js gate()).
// This is what stops the ✎ status editor quietly skipping the done button's gate. The demo robots
// are left out: their stages are robot-tested as they are (Decision 0035).
// Run: node Software/Control-Room/test_leaves.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { gate, gateOpen } from "./js/readiness.js";
import { robotStages, mainNotes } from "./js/stages.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const jsonc = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
const shared = jsonc("Software/stages.json");
const leaves = Object.fromEntries(shared.phases.flatMap(p => p.stages).filter(s => s.leaves).map(s => [s.key, s.leaves]));

/** Every robot-tested stage of one variant whose gate isn't open: [stage name, the rows in the way]. */
function unmet(stages, body) {
  return stages.filter(st => leaves[st.key] && st.status === "robot-tested")
    .map(st => [st.name, gate(body, leaves[st.key]).filter(r => !r.met)]).filter(([, rows]) => rows.length);
}

// the check itself, on made-up variants: it catches a stage robot-tested on guesses
const fake = status => robotStages(shared, { bringup: { status, date: "2026-11-27" } }, "humanoid");
const guessed = { parts: { torso: { type: "body" } } };
const measured = { ...guessed, size_mm: [300, 180, 110], mass_g: 1480, measured: { size_mm: "tape, 2026-11-27", mass_g: "kitchen scale, 2026-11-27" } };
check("a made-up Switch on robot-tested with nothing measured is caught", unmet(fake("robot-tested"), guessed).length === 1);
check("...and passes once its overall size and weight are measured", unmet(fake("robot-tested"), measured).length === 0);
check("...and a stage only PC-tested isn't held to it", unmet(fake("PC-tested"), guessed).length === 0);
check("Get it working's first five each leave something", ["bringup", "language", "power", "zero", "calibrate"].every(k => leaves[k]),
  Object.keys(leaves).join());

// every test robot that isn't a demo robot's frozen copy (Software/Testbots/, proposal 0099: never a robot the app can
// change; a real robot's stages are held by its project page's done button, the same gate)
let robots = 0;
{
  for (const name of fs.readdirSync(path.join(REPO, "Software", "Testbots"))) {
    const f = "Software/Testbots/" + name;
    if (!fs.existsSync(path.join(REPO, f, "robot.json"))) continue;
    const rb = jsonc(f + "/robot.json");
    if (rb.example || !rb.paths || !rb.paths.variants) continue;
    const vf = jsonc(f + "/" + rb.paths.variants);
    robots++;
    for (const [id, v] of Object.entries(vf.variants || {})) {
      const bf = /** @type {any} */ (v).body || rb.paths.body;
      const body = bf && fs.existsSync(path.join(REPO, f, bf)) ? jsonc(f + "/" + bf) : null;
      const bad = unmet(robotStages(shared, mainNotes(vf, id), rb.kind || ""), body);
      check(`${f} ${id}: no stage robot-tested with its Sim readiness unmet`, !bad.length,
        bad.map(([st, rows]) => `${st}: ${rows.map(r => `${r.step} wants ${r.want}, ${r.why}`).join("; ")}`).join(" | "));
    }
  }
}
check("the test robots that aren't demo robots' copies were found", robots > 0, `${robots}`);

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

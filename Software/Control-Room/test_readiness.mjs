// Tests for js/readiness.js (proposal 0054): a robot's Sim readiness. Each step is missing until its
// files are there, a guess until the stage that measures it is robot-tested (documented, if its values
// all come from a document), ready after; the ROS 2
// steps wait for proposal 0050. Checked on made-up robots and on the test robots' files (Software/Testbots/, proposal
// 0099: a drawing and nothing else; the test RoboNova: a URDF and a move library; each kind's). Then the
// gate (proposal 0061): a stage's "leaves" met only by values recorded as measured or documented.
// Run: node Software/Control-Room/test_readiness.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { readiness, good, stepsFrom, gate, gateOpen, VALUES, READINESS_STAGES, STATES } from "./js/readiness.js";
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
const state = (steps, key) => (steps.find(s => s.key === key) || {}).state;

// made-up robots: every stage at one status
const all = status => robotStages(shared, Object.fromEntries(shared.phases.flatMap(p => p.stages).map(s => [s.key, { status }])), "humanoid");
const body = { parts: { torso: { type: "body" },
  knee: { type: "servo", channel: 0, parent: "torso", axis: "pitch", range_deg: [-45, 45], length_mm: 50, mass_g: 60 },
  eye: { type: "sensor", port: 0, parent: "torso", points: "forward" } } };
const lib = [{ name: "walk", frames: [{ servos: [100] }] }];
const rich = { paths: { urdf: "a.urdf", physics_results: "p", model: "m.scad" } };

let s = readiness({}, null, null, all("not started"));
check("a robot with nothing: the drawing missing, and everything that needs it",
  ["overall", "weight", "body", "size", "power", "zeros", "ranges", "sensors", "moves", "physics", "simcheck"].every(k => state(s, k) === "missing"), JSON.stringify(s.map(x => [x.key, x.state])));
check("meshes are optional, the ROS 2 steps not built yet", state(s, "meshes") === "optional" && state(s, "ros2model") === "later" && state(s, "ros2") === "later");
check("no fit for the robot: its sensors' simulation not built yet", state(s, "simulated") === "later" && /no fit/.test(s.find(x => x.key === "simulated").why));
check("every step has a mark, a why, a stage and a page", s.every(x => STATES[x.state] && x.why && x.stage && x.page));
check("in order, ending with the two ROS 2 stages", s.map(x => x.key).join() === "overall,weight,body,size,power,zeros,ranges,sensors,simulated,moves,physics,meshes,simcheck,ros2model,ros2");

s = readiness(rich, body, lib, all("simulated"));
check("everything there, no stage robot-tested: the measured ones are guesses",
  ["overall", "weight", "body", "size", "power", "zeros", "ranges", "sensors", "moves"].every(k => state(s, k) === "guessed"));
check("a guess says which stage measures it", /until 2 .+ and 5 Calibrate are robot-tested/.test(s.find(x => x.key === "size").why), s.find(x => x.key === "size").why);
check("not good until Matches its simulation is robot-tested", state(s, "simcheck") === "missing" && !good(s));
s = readiness(rich, body, lib, all("robot-tested"));
check("every stage robot-tested: ready, and good", ["overall", "weight", "body", "size", "power", "zeros", "ranges", "sensors", "moves", "physics", "meshes", "simcheck"].every(k => state(s, k) === "ready") && good(s));
s = readiness(rich, body, lib, all("robot-tested"), { not_simulated: [] });
check("every sensing add-on modelled: its sensors simulated ready, and good", state(s, "simulated") === "ready" && good(s));
s = readiness(rich, body, lib, all("robot-tested"), { not_simulated: ["wrist-ir", "gps"] });
check("add-ons the simulator can't model: named, not built yet, and still good (the maintainer, 2026-11-29)",
  state(s, "simulated") === "later" && /wrist-ir, gps/.test(s.find(x => x.key === "simulated").why) && good(s));
s = readiness(rich, { parts: { torso: { type: "body" }, knee: { ...body.parts.knee, length_mm: undefined } } }, lib, all("robot-tested"));
check("a joint with no length: its size is missing", state(s, "size") === "missing");
s = readiness(rich, { parts: { torso: { type: "body" } } }, lib, all("not started"));
check("no sensors on the variant: nothing to place", state(s, "sensors") === "ready" && /no sensors/.test(s.find(x => x.key === "sensors").why));
s = readiness({ paths: { urdf: "a.urdf" } }, body, [{ name: "x", frames: [] }], all("not started"));
check("a library with no keyframes is missing; a URDF with no physics too", state(s, "moves") === "missing" && state(s, "physics") === "missing");

// values from a document: documented until their stage is robot-tested, then ready
const docBody = (lens) => ({ parts: { torso: { type: "body" },
  hip: { ...body.parts.knee, channel: 1, ...(lens.hip ? { documented: { length_mm: lens.hip } } : {}) },
  knee: { ...body.parts.knee, parent: "hip", ...(lens.knee ? { measured: { length_mm: lens.knee } } : {}) } } });
s = readiness(rich, docBody({ hip: "the manual p.10: 40 mm", knee: "tape, 2026-11-26" }), lib, all("simulated"));
check("every length from a document or measured: Its size documented, naming the document",
  state(s, "size") === "documented" && /from the manual p\.10, tape/.test(s.find(x => x.key === "size").why) && /5 Calibrate/.test(s.find(x => x.key === "size").why),
  s.find(x => x.key === "size").why);
check("documented isn't good enough: Matches its simulation still decides", !good(s));
check("lengths documented but no masses: Its weight still a guess", state(s, "weight") === "guessed");
s = readiness(rich, docBody({ hip: "the manual p.10: 40 mm" }), lib, all("simulated"));
check("one length a guess: Its size guessed, saying which", state(s, "size") === "guessed" && /1 of 2 from the manual p\.10; still a guess: knee/.test(s.find(x => x.key === "size").why),
  s.find(x => x.key === "size").why);
s = readiness(rich, docBody({ hip: "the manual p.10: 40 mm", knee: "the manual p.10: 50 mm" }), lib, all("robot-tested"));
check("documented, then its stage robot-tested: ready", state(s, "size") === "ready");

s = readiness(rich, { ...body, mass_g: 1480, measured: { mass_g: "kitchen scale, 2026-11-26" } }, lib, all("simulated"));
check("the whole robot weighed (the drawing's mass_g): Its weight documented, saying how much",
  state(s, "weight") === "documented" && /the whole robot 1480 g, from kitchen scale/.test(s.find(x => x.key === "weight").why), s.find(x => x.key === "weight").why);

// the stages Sim readiness depends on, which the project page links to Model
check("READINESS_STAGES is exactly the ten stages", [...READINESS_STAGES].sort().join() === "bringup,calibrate,language,limits,moves,power,ros2,ros2model,simcheck,zero",
  READINESS_STAGES.join());
check("every step's stage, and every stage that measures it, is in READINESS_STAGES",
  s.every(x => READINESS_STAGES.includes(x.stage) && x.by.length && x.by.every(k => READINESS_STAGES.includes(k))));
check("every READINESS_STAGES stage has a step, found by stepsFrom", READINESS_STAGES.every(k => stepsFrom(s, k).length));
const from = (/** @type {string} */ k) => stepsFrom(s, k).map(x => x.key).join();
check("each Get it working stage's steps (proposal 0061): 1 overall size and weight, 2 the drawing and size, 3 power, 4 zeros, 5 size and sensors",
  from("bringup") === "overall,weight" && from("language") === "body,size" && from("power") === "power" && from("zero") === "zeros"
  && from("calibrate") === "size,sensors,meshes" && from("limits") === "ranges",
  ["bringup", "language", "power", "zero", "calibrate", "limits"].map(k => k + ": " + from(k)).join("; "));

// the gate (proposal 0061, Decision 0042): judged from the values, never from the stages' statuses
const leaves = Object.fromEntries(shared.phases.flatMap(p => p.stages).filter(x => x.leaves).map(x => [x.key, x.leaves]));
const row = (rows, step) => rows.find(r => r.step === step) || {};
let g = gate(body, { overall: "ready", weight: "ready" });
check("nothing entered: Switch on's rows unmet, saying what's not entered", !gateOpen(g) && row(g, "overall").now === "missing"
  && /not entered yet: the whole robot/.test(row(g, "overall").why) && row(g, "weight").now === "missing" && /not entered yet: torso, eye/.test(row(g, "weight").why), JSON.stringify(g));
const switched = { ...body, size_mm: [300, 180, 110], mass_g: 1480, measured: { size_mm: "tape, 2026-11-27", mass_g: "kitchen scale, 2026-11-27" } };
g = gate(switched, { overall: "ready", weight: "ready" });
check("overall size and weight measured: Switch on's gate open", gateOpen(g) && g.every(r => r.now === "ready" && r.met), JSON.stringify(g));
g = gate({ ...switched, measured: { size_mm: "tape, 2026-11-27" }, documented: { mass_g: "the manual p.4" } }, { overall: "ready", weight: "ready" });
check("a weight from a document isn't enough where ready is wanted", !gateOpen(g) && row(g, "weight").now === "documented"
  && /not measured yet: the whole robot/.test(row(g, "weight").why), JSON.stringify(g));
g = gate(docBody({ hip: "the manual p.10: 40 mm", knee: "tape, 2026-11-26" }), { size: "documented" });
check("lengths documented or measured: documented is met", gateOpen(g) && row(g, "size").now === "documented", JSON.stringify(g));
g = gate(docBody({ hip: "the manual p.10: 40 mm" }), { size: "documented" });
check("one length a guess: unmet, naming it", !gateOpen(g) && /still a guess: knee/.test(row(g, "size").why), JSON.stringify(g));
g = gate(body, { body: "ready" });
check("the drawing not signed off: unmet", !gateOpen(g) && row(g, "body").now === "missing", JSON.stringify(g));
g = gate({ ...body, measured: { channels: "probe, 2026-11-27" } }, { body: "ready" });
check("signed off by the probe: met", gateOpen(g), JSON.stringify(g));
g = gate({ ...body, power: { hold_a: 0.9, max_a: 6.2, max_step: 7, volts_at_max: 5.6 }, documented: { power: "a guess on paper" } }, { power: "ready" });
check("power written but not measured: unmet", !gateOpen(g) && row(g, "power").now === "documented", JSON.stringify(g));
g = gate({ parts: { torso: { type: "body" }, knee: { ...body.parts.knee, zero: 98, measured: { zero: "Zero-Check.bas, by eye, 2026-11-28" } } } }, { zeros: "ready" });
check("every joint's zero measured: met", gateOpen(g), JSON.stringify(g));
g = gate({ parts: { torso: { type: "body" } } }, { sensors: "ready" });
check("no sensors on the variant: nothing in the way", gateOpen(g), JSON.stringify(g));
check("no drawing: every row unmet, and a step with no values isn't met", !gateOpen(gate(null, { weight: "documented" }))
  && /needs the body drawing/.test(gate(null, { weight: "documented" })[0].why) && !gateOpen(gate(body, { moves: "ready" })));
check("a stage with no leaves isn't held back", gateOpen(gate(body, undefined)));
check("every step a stage's \"leaves\" names (stages.json) has values, and asks for ready or documented",
  Object.values(leaves).every(l => Object.entries(l).every(([k, w]) => VALUES[k] && (w === "ready" || w === "documented"))),
  JSON.stringify(leaves));

// the test robots (Software/Testbots/, proposal 0099: never a robot the app can change), each given its variant's fit
// (fits.json's shape: what matters here is not_simulated) rather than reading the real robots' fits.json
const TB = "Software/Testbots/";
function real(folder, fit = { not_simulated: [] }, notes = null, only = null) {
  const rb0 = jsonc(folder + "/robot.json"), vf = jsonc(folder + "/" + rb0.paths.variants);
  const rb = only ? { ...rb0, paths: Object.fromEntries(Object.entries(rb0.paths).filter(([k]) => only.includes(k))) } : rb0;
  const stages = robotStages(shared, notes || mainNotes(vf), rb.kind || "");
  const b = rb.paths.body ? jsonc(folder + "/" + rb.paths.body) : null;
  const l = rb.paths.library && fs.existsSync(path.join(REPO, folder, rb.paths.library)) ? jsonc(folder + "/" + rb.paths.library).moves : null;
  return { rb, steps: readiness(rb, b, l, stages, fit) };
}
// a robot just started: the test hexapod's drawing and nothing else, every stage not started
let r = real(TB + "hexapod", null, {}, ["body", "variants"]);
check("a robot with a drawing only, every stage not started: its drawing a guess, no moves, no physics",
  state(r.steps, "body") === "guessed" && state(r.steps, "moves") === "missing" && state(r.steps, "physics") === "missing" && !good(r.steps),
  JSON.stringify(r.steps.map(x => [x.key, x.state])));
r = real(TB + "test_nova");
check("the test RoboNova: a drawing, moves as keyframes and a physics model",
  state(r.steps, "body") !== "missing" && state(r.steps, "moves") !== "missing" && state(r.steps, "physics") === "ready",
  JSON.stringify(r.steps.map(x => [x.key, x.state])));
const sim = r.steps.find(x => x.key === "simulated");
check("its sensors simulated: ready when its fit models every sensing add-on", sim.state === "ready", sim.why);
const unsim = real(TB + "test_nova", { not_simulated: ["lidar"] }).steps.find(x => x.key === "simulated");
check("...not yet (░), naming what has no model, when one isn't; and saying so with no fit at all",
  unsim.state === "later" && /lidar/.test(unsim.why) && /no fit/.test(real(TB + "test_nova", null).steps.find(x => x.key === "simulated").why), unsim.why);
const size = r.steps.find(x => x.key === "size");
check("the test RoboNova's size: its lengths from the manual's drawing, the shoulder rolls measured (2026-11-26)",
  size.state === "documented" && /^from manual p\.10 drawing, .*2026-11-26/.test(size.why) && !/guess/.test(size.why), size.why);
for (const name of fs.readdirSync(path.join(REPO, TB))) {
  const f = TB + name;
  if (!fs.existsSync(path.join(REPO, f, "robot.json"))) continue;
  const rb = jsonc(f + "/robot.json");
  if (!rb.example || !rb.paths || !rb.paths.variants) continue;
  r = real(f);
  check(`${f} (a demo robot's frozen copy, its stages robot-tested): nothing it has is a guess`, r.steps.every(x => x.state !== "guessed"),
    JSON.stringify(r.steps.filter(x => x.state === "guessed").map(x => x.key)));
}

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

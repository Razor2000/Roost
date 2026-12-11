// Tests for js/signoff.js (proposal 0061): stage 2's checklist, every joint and sensor of the drawing,
// each ticked against the probe or the show-me film, and the sign-off it writes. Checked on a made-up
// drawing and on the test RoboNova's two (Software/Testbots/test_nova/, proposal 0099).
// Run: node Software/Control-Room/test_signoff.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { signoffItems, allTicked, left, tickKey, signoffSource, signoffChange, CHECKS } from "./js/signoff.js";
import { gate } from "./js/readiness.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const read = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8"));

const body = { parts: { torso: { type: "body" },
  hip: { type: "servo", channel: 1, parent: "torso", axis: "pitch" },
  knee: { type: "servo", channel: 2, parent: "hip", axis: "pitch" },
  eye: { type: "sensor", port: 3, parent: "torso", points: "forward" } } };
const items = signoffItems(body);
check("every joint and sensor, in the drawing's order; not the body", items.map(i => i.name).join() === "hip,knee,eye", items.map(i => i.name).join());
check("a joint: where it's plugged in, its way, three ticks; a sensor: its port, two",
  items[0].where === "channel 1" && items[0].way === "turns in pitch" && items[0].checks.length === 3
  && items[2].where === "port 3" && items[2].way === "points forward" && items[2].checks.length === CHECKS.sensor.length);
const ticks = new Set();
check("nothing ticked: 8 left, not all ticked", left(items, ticks) === 8 && !allTicked(items, ticks));
for (const it of items) it.checks.forEach((_, i) => ticks.add(tickKey(it.name, i)));
ticks.delete(tickKey("knee", 2));
check("one left (the knee's way): not all ticked", left(items, ticks) === 1 && !allTicked(items, ticks));
ticks.add(tickKey("knee", 2));
check("every tick in", allTicked(items, ticks) && left(items, ticks) === 0);
check("a drawing with nothing to tick can't be signed off", !allTicked(signoffItems({ parts: { torso: { type: "body" } } }), new Set()));

check("the source: the probe and the date", signoffSource("probe", "", "2026-11-28") === "probe, 2026-11-28");
check("the show-me probe names its film, and is nothing without it",
  signoffSource("show-me", " stock-stage2.mp4 ", "2026-11-28") === "show-me, stock-stage2.mp4, 2026-11-28" && signoffSource("show-me", " ", "2026-11-28") === "");
const c = signoffChange("current", "probe, 2026-11-28");
check("the change: measured, no part, true, this variant only", c.field === "channels" && c.part === null && c.value === true && c.how === "measured" && c.variants.join() === "current");
check("once written, The body drawing's gate row is met",
  gate({ ...body, measured: { channels: c.source } }, { body: "ready" })[0].met && !gate(body, { body: "ready" })[0].met);

const cur = read("Software/Testbots/test_nova/Variants/Current/body.json"), stock = read("Software/Testbots/test_nova/body.json");
check("the RoboNova's Stock: its 16 servos to tick, no sensors", signoffItems(stock).filter(i => i.kind === "joint").length === 16
  && !signoffItems(stock).some(i => i.kind === "sensor"), String(signoffItems(stock).length));
check("...Current: more joints (the grip, the dart launcher) and its sensor", signoffItems(cur).filter(i => i.kind === "joint").length > 16
  && signoffItems(cur).some(i => i.kind === "sensor"));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

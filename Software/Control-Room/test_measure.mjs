// Tests for js/measure.js (proposal 0059): the Measure dialog's rows and words, without the page.
// Each value of a Sim readiness step that's still a guess is a row (measured or documented ones
// aren't), with words saying from where to where; a part with the same value on another variant's
// drawing can be changed with it. The page shows every value at once (measureTable), a left and right
// pair as one row taken as mirrors unless they already differ, and one value typed there changes both. Checked on made-up drawings and on the test robots' (Software/Testbots/,
// proposal 0099: the test RoboNova's two drawings, the test humanoid's).
// Run: node Software/Control-Room/test_measure.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { measureRows, measureWords, sameElsewhere, measureKey, measureTable, mirrorOf, measureChanges, typedProblem, keyOf, MEASURE_STEPS } from "./js/measure.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const read = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8"));

const body = { parts: { torso: { type: "body" },
  hip: { type: "servo", channel: 1, parent: "torso", length_mm: 40, documented: { length_mm: "the manual p.3" } },
  knee: { type: "servo", channel: 2, parent: "hip", length_mm: 50 },
  ankle: { type: "servo", channel: 3, parent: "knee" },
  eye: { type: "sensor", port: 0, parent: "torso", points: "forward" } } };

let rows = measureRows(body, "size");
check("size: each joint's length still a guess, or not written yet, is a row; a documented one isn't; a sensor isn't",
  rows.map(r => r.part).join() === "knee,ankle" && rows[0].now === 50 && rows[1].now === undefined && rows.every(r => r.unit === "mm"), JSON.stringify(rows));
check("its words: from its parent's shaft to its own, with their channels",
  /From the hip shaft \(channel 1\) to the knee shaft \(channel 2\), centre to centre: the screw in the middle of each horn/.test(measureWords(body, rows[0])),
  measureWords(body, rows[0]));
check("a joint hanging from the body is measured from the body's middle",
  /From the middle of the torso/.test(measureWords(body, measureRows({ parts: { torso: { type: "body" }, hip: { type: "servo", channel: 1, parent: "torso" } } }, "size")[0])));
rows = measureRows(body, "weight");
check("weight: one row, the whole robot, in grams", rows.length === 1 && rows[0].part === null && rows[0].unit === "g" && /kitchen scale/.test(measureWords(body, rows[0])));
check("weight already weighed: no row", measureRows({ ...body, mass_g: 1480, measured: { mass_g: "scale" } }, "weight").length === 0);
check("other steps, and no drawing: no rows", measureRows(body, "ranges").length === 0 && measureRows(null, "size").length === 0);

const other = JSON.parse(JSON.stringify(body));
const changed = JSON.parse(JSON.stringify(body)); changed.parts.knee.length_mm = 55;
const drawings = { stock: { name: "Stock", body }, current: { name: "Current", body: other }, big: { name: "Big", body: changed } };
const knee = measureRows(body, "size")[0];
check("the same part at the same value on another drawing can be changed with it; a different value can't",
  sameElsewhere(drawings, knee, "stock").join() === "current", sameElsewhere(drawings, knee, "stock").join());
check("a weight is its own variant's", sameElsewhere(drawings, measureRows(body, "weight")[0], "stock").length === 0);

// the real drawings
const stock = read("Software/Testbots/test_nova/body.json"), cur = read("Software/Testbots/test_nova/Variants/Current/body.json");
check("the RoboNova's current drawing: every length measured or from the manual now (2026-11-26), the weight too",
  measureRows(cur, "size").length === 0 && measureRows(cur, "weight").length === 0, measureRows(cur, "size").map(r => r.part).join());
const roll = { part: "left shoulder roll", field: "length_mm", unit: "mm", now: 20, from: "left shoulder pitch" };
check("its left shoulder roll: from the shoulder-pitch shaft (channel 6) to the roll's (channel 7)",
  /From the left shoulder pitch shaft \(channel 6\) to the left shoulder roll shaft \(channel 7\)/.test(measureWords(cur, roll)), measureWords(cur, roll));
check("...and the stock drawing has it measured too, so it isn't offered again",
  sameElsewhere({ stock: { name: "Stock", body: stock }, current: { name: "Current", body: cur } }, roll, "current").length === 0);
const key = measureKey(cur, roll).map(k => k.mark);
check("the key: only the marks the RoboNova's current drawing has, and the two ends to measure between, named",
  key.join() === "body,joint,dial,other,sensor,bone,measure"
  && /left shoulder pitch and left shoulder roll/.test(measureKey(cur, roll).find(k => k.mark === "measure").says), key.join());
check("the key for a weight has no ends to measure between", !measureKey(cur, measureTable(cur).find(g => g.step === "weight").rows[0]).some(k => k.mark === "measure"));
const demo = read("Software/Testbots/humanoid/body.json");
check("the demo humanoid: a row for each of its joints, each with words", measureRows(demo, "size").length > 0
  && measureRows(demo, "size").every(r => /^From .+ to .+, centre to centre/.test(measureWords(demo, r))));

// mirrors: a left and right part as one row
const two = { parts: { torso: { type: "body" },
  "left hip": { type: "servo", channel: 1, parent: "torso", length_mm: 40 },
  "right hip": { type: "servo", channel: 2, parent: "torso", length_mm: 40 },
  "left knee": { type: "servo", channel: 3, parent: "left hip", length_mm: 50, measured: { length_mm: "ruler" } },
  "right knee": { type: "servo", channel: 4, parent: "right hip", length_mm: 50 },
  "left grip": { type: "servo", channel: 5, parent: "left knee", length_mm: 42 },
  "right aim": { type: "servo", channel: 6, parent: "right knee", length_mm: 62 } } };
check("the other side's part: left <-> right, its parent the mirror too; none for a part with no twin",
  mirrorOf(two, "left hip") === "right hip" && mirrorOf(two, "right knee") === "left knee" && mirrorOf(two, "left grip") === null && mirrorOf(two, "torso") === null);
const t = measureTable(two);
const lens = t.filter(g => g.step === "size");
check("the page, in the stages' order: the overall size and the weight, the lengths, the power's four figures, then each joint's zero",
  t.map(g => g.step).join() === ["overall", "weight", "size", "size", "size", "size", "power", "power", "power", "power", ...Array(6).fill("zeros")].join(), t.map(g => g.step).join());
check("the lengths: a pair is one row (left first), a part with no twin its own",
  lens.map(g => g.label).join() === "hip,knee,left grip,right aim" && lens[0].rows.map(r => r.part).join() === "left hip,right hip"
  && lens[0].pair && !lens[0].differ, JSON.stringify(lens.map(g => g.label)));
check("a pair whose sides already differ (one measured, one a guess) is shown apart", lens[1].differ && lens[1].state.join() === "measured,guess");
check("the zeros: one row per joint, never a mirror", t.filter(g => g.step === "zeros").every(g => !g.pair && g.rows.length === 1 && g.rows[0].field === "zero"));
const dr = { stock: { name: "Stock", body: two }, other: { name: "Other", body: JSON.parse(JSON.stringify(two)) } };
let ch = measureChanges(t, { "left hip": { value: "41", how: "calipers", doc: "" } }, {}, { variant: "stock", also: ["other"], drawings: dr, date: "2026-11-26" });
check("one value typed on a pair changes both sides, saying the other is taken as its mirror, on the other drawing too",
  ch.map(c => c.part).join() === "left hip,right hip" && ch.every(c => c.value === 41 && c.how === "measured" && c.variants.join() === "stock,other"
  && c.source === "calipers, 2026-11-26 (one side measured, the other taken as its mirror)"), JSON.stringify(ch));
ch = measureChanges(t, { "left hip": { value: "41", how: "ruler", doc: "" }, "right hip": { value: "44", how: "document", doc: "p.3" } },
  { "left hip": true }, { variant: "stock", also: [], drawings: dr, date: "2026-11-26" });
check("told the sides differ: each its own value and source",
  ch.length === 2 && ch[0].value === 41 && ch[0].source === "ruler, 2026-11-26" && ch[1].value === 44 && ch[1].how === "documented" && ch[1].source === "p.3", JSON.stringify(ch));
ch = measureChanges(t, { "": { value: "1500", how: "scale", doc: "" } }, {}, { variant: "stock", also: ["other"], drawings: dr, date: "2026-11-26" });
check("the weight: the whole robot's, its own variant's only", ch.length === 1 && ch[0].part === null && ch[0].source === "kitchen scale, 2026-11-26" && ch[0].variants.join() === "stock");
const tc = measureTable(cur).filter(g => g.step === "size" || g.step === "weight");
check("the RoboNova's page: its 9 pairs as one row each (the shoulder rolls too, 20 mm both sides; the grips, a pair since 2026-11-29, apart till the right one's measured), the weight",
  tc.length === 10 && tc.filter(g => g.pair).length === 9 && tc.filter(g => g.differ).map(g => g.label).join() === "grip"
  && !tc.some(g => g.label === "dart launcher aim"), tc.map(g => g.label).join());

// proposal 0061: the overall size, the power ramp's figures and the zeros
check("the steps it takes, in the stages' order", MEASURE_STEPS.join() === "overall,weight,size,power,zeros");
check("rows for the new steps while they're guesses: the overall size one, the power four, a zero per joint",
  measureRows(body, "overall").length === 1 && measureRows(body, "power").map(r => r.sub).join() === "hold_a,max_a,max_step,volts_at_max"
  && measureRows(body, "zeros").map(r => r.part).join() === "hip,knee,ankle");
check("...and none once measured", measureRows({ ...body, size_mm: [1, 2, 3], measured: { size_mm: "tape" } }, "overall").length === 0);
check("their words: height × width × depth; the ramp; a zero in the servo's own numbers",
  /height × width × depth/.test(measureWords(body, measureRows(body, "overall")[0])) && /power ramp/.test(measureWords(body, measureRows(body, "power")[1]))
  && /the knee shaft \(channel 2\) at its zero/.test(measureWords(body, measureRows(body, "zeros")[1])));
const tb = measureTable(body), dd = { stock: { name: "Stock", body } };
const ty = vals => Object.fromEntries(Object.entries(vals).map(([k, v]) => [k, { value: v, how: k === "size_mm" ? "tape" : k.startsWith("zero") ? "eye" : "readings", doc: "" }]));
ch = measureChanges(tb, ty({ size_mm: "300 × 180 × 110", "zero:knee": "98" }), {}, { variant: "stock", also: [], drawings: dd, date: "2026-11-27" });
check("the overall size typed as one row is three numbers; a zero is its joint's, never another variant's",
  ch.length === 2 && JSON.stringify(ch[0].value) === "[300,180,110]" && ch[0].field === "size_mm" && ch[0].source === "tape measure, 2026-11-27"
  && ch[1].part === "knee" && ch[1].field === "zero" && ch[1].value === 98 && ch[1].variants.join() === "stock", JSON.stringify(ch));
ch = measureChanges(tb, ty({ "power.hold_a": "0.9", "power.max_a": "6.2", "power.max_step": "7", "power.volts_at_max": "5.6" }), {}, { variant: "stock", also: [], drawings: dd, date: "2026-11-28" });
check("the power's four figures go as one change", ch.length === 1 && ch[0].field === "power" && ch[0].part === null
  && JSON.stringify(ch[0].value) === JSON.stringify({ hold_a: 0.9, max_a: 6.2, max_step: 7, volts_at_max: 5.6 }) && ch[0].source === "its readings, 2026-11-28", JSON.stringify(ch));
check("typing problems: an overall size of two numbers, a step that isn't whole, the power half typed",
  /three numbers/.test(typedProblem(tb, ty({ size_mm: "300 × 180" }), body))
  && /whole number/.test(typedProblem(tb, ty({ "power.hold_a": "1", "power.max_a": "2", "power.max_step": "2.5", "power.volts_at_max": "6" }), body))
  && /all four/.test(typedProblem(tb, ty({ "power.max_a": "6" }), body))
  && typedProblem(tb, ty({ "zero:knee": "98" }), body) === "");
check("each row kept under its own key", keyOf({ part: "knee", field: "zero", unit: "", now: 1, from: null }) === "zero:knee" && keyOf(measureRows(body, "size")[0]) === "knee");

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

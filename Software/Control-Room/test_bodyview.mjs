// Tests for the Model tab's simple robot view (proposal 0054): a robot's body drawing (its body.json)
// posed and drawn by posedBody and drawBody in Robot-Probe/outlines.js. A joint turning in the view's
// plane swings what hangs from it about its own dot; one turning out of it gets a dial; a joint told
// past its range is marked; every robot's drawing draws with every part placed.
// Run: node Software/Control-Room/test_bodyview.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import "./Robot-Probe/outlines.js";
import { fromParts } from "./js/variantsfile.js";

const RO = /** @type {any} */ (globalThis).RobotOutlines;
const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const near = (a, b) => Math.abs(a[0] - b[0]) < 1e-6 && Math.abs(a[1] - b[1]) < 1e-6;
const load = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8"));

// a small arm seen from the front: a roll joint (swings in this view) and a pitch joint (a dial)
const arm = { views: { main: { outline: "humanoid", from: "front" } }, parts: {
  torso: { type: "body", at: { main: [200, 100] } },
  roll: { type: "servo", channel: 0, parent: "torso", axis: "roll", range_deg: [-45, 45], at: { main: [250, 100] } },
  pitch: { type: "servo", channel: 1, parent: "roll", axis: "pitch", range_deg: [-45, 45], at: { main: [300, 100] } },
  hand: { type: "other", parent: "pitch", at: { main: [350, 100] } } } };

let p = RO.posedBody(arm, "main", {});
check("with no pose, every part is where the drawing puts it", Object.entries(arm.parts).every(([n, q]) => near(p.at[n], q.at.main)));
check("from the front, roll swings and pitch doesn't", p.swings.roll === true && p.swings.pitch === false);

p = RO.posedBody(arm, "main", { roll: 90 });
check("the roll joint itself stays on its dot", near(p.at.roll, [250, 100]));
check("+90° of roll swings what hangs from it anticlockwise about its dot (right becomes up)",
  near(p.at.pitch, [250, 50]) && near(p.at.hand, [250, 0]), JSON.stringify(p.at));
p = RO.posedBody(arm, "main", { pitch: 90 });
check("a pitch joint seen from the front moves nothing", near(p.at.hand, [350, 100]));
p = RO.posedBody({ ...arm, views: { main: { from: "side" } } }, "main", { pitch: -90 });
check("seen from the side, pitch swings (−90°: right becomes down)", near(p.at.hand, [300, 150]), JSON.stringify(p.at));

let svg = RO.drawBody(arm, "main", { told: { pitch: 20 } });
check("an out-of-plane joint gets a dial and a needle", svg.includes('class="dial"') && svg.includes('class="needle"'));
check("a part's name and channel are in its title", svg.includes("<title>pitch (channel 1): told 20°</title>"));
check("nothing is marked past its range when it isn't", !svg.includes(" past"));
svg = RO.drawBody(arm, "main", { told: { roll: 60 } });
check("a joint told past its range is marked", svg.includes('class="part servo past"') && svg.includes("(past its range)"));
svg = RO.drawBody(arm, "main", { told: { roll: 10, pitch: 10 }, read: { roll: 12, pitch: 8 } });
check("with a read pose: the told figure faint, the read one solid, two needles",
  svg.includes('class="bone told"') && svg.includes('class="bone read"') && svg.includes('class="needle told"') && svg.includes('class="needle read"'));
svg = RO.drawBody(null, "main", { kind: "hexapod" });
check("with no drawing, the kind's outline alone", svg.includes("<path") && !svg.includes("<circle"));
check("names are escaped", RO.drawBody({ views: { main: { from: "front" } }, parts: { "a<b": { type: "body", at: { main: [1, 1] } } } }, "main").includes("a&lt;b"));

// every test robot's drawing (robot.json "paths": "body", and each variant's own), in every view: the test robots
// only (Software/Testbots/, proposal 0099), never a robot the app can change
const TESTBOTS = path.join("Software", "Testbots"), robots = [];
for (const name of fs.readdirSync(path.join(REPO, TESTBOTS))) {
  if (fs.existsSync(path.join(REPO, TESTBOTS, name, "robot.json"))) robots.push(path.join(TESTBOTS, name));
}
const jsonc = f => JSON.parse(fs.readFileSync(f, "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
/** A robot's variants as one file, from its folder (an absolute path): robot.json's "variants" and each
 *  Variants/<Folder>/variant.json (js/variantsfile.js fromParts, as Software/robots.py file()). */
const variantsOf = (dir, rb) => {
  const top = path.join(dir, rb.paths.variants), byId = {};
  for (const f of fs.existsSync(top) ? fs.readdirSync(top) : []) {
    if (fs.existsSync(path.join(top, f, "variant.json"))) byId[f.toLowerCase()] = JSON.parse(fs.readFileSync(path.join(top, f, "variant.json"), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
  }
  return fromParts(rb, byId);
};
let drawn = 0;
for (const r of robots) {
  const rb = jsonc(path.join(REPO, r, "robot.json")), files = [];
  if (rb.paths && rb.paths.body) files.push(rb.paths.body);
  if (rb.paths && rb.paths.variants && fs.existsSync(path.join(REPO, r, rb.paths.variants))) {
    for (const f of fs.readdirSync(path.join(REPO, r, rb.paths.variants)))   // each variant's own drawing, in its folder (proposal 0115)
      if (fs.existsSync(path.join(REPO, r, rb.paths.variants, f, "body.json"))) files.push(rb.paths.variants + "/" + f + "/body.json");
  }
  for (const f of new Set(files)) {
    const b = load(path.join(r, f));
    for (const v of Object.keys(b.views || {})) {
      const placed = RO.posedBody(b, v, {}).at, want = Object.entries(b.parts).filter(([, q]) => q.at && q.at[v]).map(([n]) => n);
      const missing = want.filter(n => !placed[n]);
      const s = RO.drawBody(b, v, {});
      check(`${r}/${f} (${v} view) draws, every part placed`, !missing.length && s.startsWith("<svg") && s.endsWith("</svg>"), missing.join(", "));
      drawn++;
    }
  }
}
check("at least the test RoboNova's and each kind's test robot's drawings were drawn", drawn >= 6, `${drawn} drawn`);

// its key (every diagram has one: Coding-Standards.md, principle 7): only the marks it has
const rn = load("Software/Testbots/test_nova/Variants/Current/body.json");
let key = RO.bodyKey(rn, "main").map(k => k.mark);
check("the key: the body, both kinds of servo, a grip, the sensor, the bones; nothing it hasn't got",
  key.join() === "body,joint,dial,other,sensor,bone", key.join());
key = RO.bodyKey(rn, "main", { told: { "left knee": 200 }, read: { "left knee": 10 } }).map(k => k.mark);
check("told and read: the needle, faint told and green read in place of the bones, and red past its range",
  ["needle", "told", "read", "past"].every(m => key.includes(m)) && !key.includes("bone"), key.join());
check("ringed parts: the two to measure between, named",
  /left shoulder pitch and left shoulder roll/.test(RO.bodyKey(rn, "main", { ring: ["left shoulder pitch", "left shoulder roll"] }).pop().says));
check("no drawing: the key says it's the kind's outline", RO.bodyKey(null, "main").map(k => k.mark).join() === "outline");
const html = RO.keyHTML(RO.bodyKey(rn, "main"));
check("keyHTML: a list, a mark drawn with drawBody's classes beside each line", /^<ul class="diagram-key"/.test(html) && (html.match(/<li>/g) || []).length === 6 && /class="part sensor"/.test(html));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

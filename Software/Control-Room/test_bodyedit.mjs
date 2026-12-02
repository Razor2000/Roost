// Tests for js/bodyedit.js (proposal 0049): changing a body drawing on the Add a robot page's step 2.
// Whose each part is; renaming (what hangs from it following); taking a part off with what hangs from it
// or keeping those (moved up); adding one (named, drawn near its parent on every view); moving one inside
// the drawing; and the drawing sent, scaled as Software/addrobot.py's scale_body does, but a typed length.
// Run: node Software/Control-Room/test_bodyedit.mjs (check_all.py does).
import { whoseParts, setField, rename, removePart, addPart, moveTo, scaledFor, below, rootOf, mirror, otherSide } from "./js/bodyedit.js";

let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const throws = f => { try { f(); return false; } catch (e) { return true; } };

const START = { views: { main: { outline: "humanoid", from: "front" }, second: { outline: "humanoid", from: "side" } }, parts: {
  torso: { type: "body", at: { main: [200, 120], second: [200, 120] } },
  "left hip": { type: "servo", channel: 0, parent: "torso", axis: "roll", range_deg: [-45, 45], length_mm: 48, offset_mm: [-27.2, 0, 39.7], at: { main: [230, 210], second: [200, 210] } },
  "left knee": { type: "servo", channel: 1, parent: "left hip", axis: "-pitch", range_deg: [-45, 45], length_mm: 56, at: { main: [230, 290], second: [200, 290] } },
  "left foot": { type: "other", parent: "left knee", at: { main: [230, 380], second: [210, 380] } } } };

let b = setField(START, "left knee", "channel", 7);
check("a change leaves the drawing it was given alone", START.parts["left knee"].channel === 1 && b.parts["left knee"].channel === 7);
let w = whoseParts(START, b);
check("whose: the changed part yours, the rest theirs", w.whose["left knee"] === "yours" && w.whose["left hip"] === "theirs" && !w.gone.length, JSON.stringify(w));

b = rename(START, "left knee", "left shin");
check("renamed: what hung from it follows", b.parts["left foot"].parent === "left shin" && !b.parts["left knee"]);
check("renaming to a name in use, or to nothing, is refused", throws(() => rename(START, "left knee", "left hip")) && throws(() => rename(START, "left knee", " ")));

b = removePart(START, "left hip", "with");
check("taken off with what hangs from it: only the body left", Object.keys(b.parts).join() === "torso");
b = removePart(START, "left knee", "keep");
check("taken off, keeping what hangs from it: the foot moves up to the hip", b.parts["left foot"].parent === "left hip" && !b.parts["left knee"]);
w = whoseParts(START, b);
check("... and whose says it's gone, the foot yours", w.gone.join() === "left knee" && w.whose["left foot"] === "yours");
check("the body itself can't be taken off", throws(() => removePart(START, "torso", "with")));
check("below: everything hanging from a part", below(START, "left hip").join() === "left knee,left foot" && rootOf(START) === "torso");

let [b2, name] = addPart(START, "servo", "left knee");
let [b3, name2] = addPart(b2, "servo", "left knee");
check("added: named by its type, a number when that's taken", name === "new servo" && name2 === "new servo 2");
check("... hanging from the part, a joint with a channel to find, an axis and a narrow range, drawn on every view near it",
  b2.parts[name].parent === "left knee" && b2.parts[name].channel === null && b2.parts[name].axis === "pitch"
  && b2.parts[name].range_deg.join() === "-45,45" && b2.parts[name].at.main.join() === "250,310" && b2.parts[name].at.second.join() === "220,310");
check("... a sensor with a port to find and a direction", (([d, n]) => d.parts[n].port === null && d.parts[n].points === "forward")(addPart(START, "sensor", "torso")));
check("... whose says new", whoseParts(START, b3).whose[name2] === "new");
check("a type that isn't one, or a parent that isn't there, is refused", throws(() => addPart(START, "tail", "torso")) && throws(() => addPart(START, "servo", "nose")));

b = moveTo(START, "left foot", "main", [450.4, -3]);
check("moved: kept inside the drawing, in whole units", b.parts["left foot"].at.main.join() === "400,0" && b.parts["left foot"].at.second.join() === "210,380");

b = scaledFor(START, 2, ["left knee"]);
check("sent at twice the size: a length doubled, an offset doubled to a tenth and its length its own, a typed length kept",
  b.parts["left hip"].offset_mm.join() === "-54.4,0,79.4" && b.parts["left hip"].length_mm === 96 && b.parts["left knee"].length_mm === 56,
  JSON.stringify(b.parts["left hip"]));
check("at its own size, sent as it is", JSON.stringify(scaledFor(START, 1, [])) === JSON.stringify(START));

// Mirror: a limb copied to the other side
const ONE = JSON.parse(JSON.stringify(START));
ONE.parts["left hip"].documented = { length_mm: "the manual" };
b = mirror(ONE, "left hip", 18);
const rh = b.parts["right hip"], rk = b.parts["right knee"], rf = b.parts["right foot"];
check("mirrored: each part named for the other side, hanging from the other side's (or the body)",
  rh && rk && rf && rh.parent === "torso" && rk.parent === "right hip" && rf.parent === "right knee", JSON.stringify(Object.keys(b.parts)));
check("... drawn across the body on each view, its offset's x turned round",
  rh.at.main.join() === "170,210" && rh.at.second.join() === "200,210" && rh.offset_mm.join() === "27.2,0,39.7", JSON.stringify(rh));
check("... a roll turned the other way, a pitch not; channels moved by the offset; where a value came from not copied",
  rh.axis === "-roll" && rk.axis === "-pitch" && rh.channel === 18 && rk.channel === 19 && !rh.documented, JSON.stringify([rh.axis, rk.axis, rh.channel]));
check("... with no offset, the channels left for the probe", mirror(ONE, "left hip", null).parts["right knee"].channel === null);
check("mirroring a side already drawn, or a part named for no side, is refused",
  throws(() => mirror(b, "left hip", 18)) && throws(() => mirror(rename(ONE, "left knee", "knee"), "left hip", 18)));
check("the other side's name: whole words, either case", otherSide("Left knee") === "Right knee" && otherSide("left") === "right" && otherSide("cleft") === "");

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

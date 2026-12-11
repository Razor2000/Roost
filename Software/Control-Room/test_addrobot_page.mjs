// Tests for the Add a robot page's pure parts (js/addrobot.js, proposal 0049): which step a problem from
// the script belongs to, and the answers sent (only what's been chosen). The page itself was checked in
// the browser; its route, and creating a robot, in test_serve.py (a temporary copy).
// Run: node Software/Control-Room/test_addrobot_page.mjs (check_all.py does).
import fs from "node:fs";
import { stepOf, answersOf, kindFolders, STEPS } from "./js/addrobot.js";
import { setKinds } from "./js/kinds.js";
import { parseJsonc } from "./js/jsonc.js";

// the kinds as the page reads them (Software/kinds.json, proposal 0119)
setKinds(parseJsonc(fs.readFileSync(new URL("../kinds.json", import.meta.url), "utf8")).kinds);

let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}

const cases = {
  "a robot needs a name": 0,
  "kind 'boat' isn't one of humanoid, arm, car, hexapod, quadcopter": 0,
  "Humanoid/My-Biped/ is already a robot (it has a robot.json)": 0,
  "the profile name my-biped.json is taken by Humanoid/Other": 0,
  "channels: no part called 'tail' on the drawing": 1,
  "controller.channels should be a count: a whole number, 1 or more": 2,
  'controller.link should be "<pc> <baud>" (e.g. "serial 9600")': 2,
  "size_m 50 is 161 times the demo's 0.31 m: outside 0.2 to 5": 3,
  "mass_g should be a number above 0": 3,
};
for (const [p, want] of Object.entries(cases)) check(`"${p.slice(0, 50)}" is step ${want + 1}'s`, stepOf(p) === want, String(stepOf(p)));
check("the answers sent leave out what wasn't chosen", JSON.stringify(answersOf({ kind: "car", name: "Rover", folder: "", summary: null, size_m: 0.4 }))
  === JSON.stringify({ kind: "car", name: "Rover", size_m: 0.4 }));
const folders = kindFolders();
check("the kinds' folders from kinds.json (addrobot.py reads the same), and five steps",
  Object.keys(folders).length === 5 && folders.quadcopter === "Flying" && folders.humanoid === "Humanoid" && STEPS.length === 5, JSON.stringify(folders));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

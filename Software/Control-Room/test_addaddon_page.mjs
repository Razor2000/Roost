// Tests for the Add an add-on page's pure parts (js/addaddon.js, proposal 0112 step A1): its types and gives are
// Software/Addons/types.json's, a folder and an id from a name, "kind: count" read and shown, and a form field set into the
// file with its other keys kept. The route and Create are tested in test_serve.py; the page was checked in the browser.
// Run: node Software/Control-Room/test_addaddon_page.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { folderOf, idOf, countsOf, countsText, withField } from "./js/addaddon.js";
import { types, gives, signs, setWords } from "./js/addonwords.js";
import { parseJsonc } from "./js/jsonc.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}

// the types and gives words are Software/Addons/types.json's, the file addons.py reads (proposal 0119 part C)
const words = parseJsonc(fs.readFileSync(path.join(HERE, "..", "Addons", "types.json"), "utf8"));
check("before the file is read, no words", types().length === 0 && gives().length === 0);
setWords(words);
check("the types are types.json's, in its order", types().join() === Object.keys(words.types).join() && types().includes("controller"), types().join());
check("what it gives is types.json's, in its order", gives().join() === Object.keys(words.gives).join() && gives().includes("grip"), gives().join());
check("the signs too, each with the PC port that sees it", signs().beeps.pc === "microphone" && signs().lcd.pc === "camera");
check("a folder from a name (as addaddon.py default_folder)", folderOf("Sharp GP2Y0A21 IR sensor!") === "Sharp-GP2Y0A21-IR-Sensor" && folderOf("") === "New-Addon");
check("an id from a name", idOf("My Sharp GP2Y0A21 (IR)") === "my-sharp-gp2y0a21-ir");
check("kind: count read", JSON.stringify(countsOf("analog_in: 1, servo:2")) === JSON.stringify({ analog_in: 1, servo: 2 }) && countsOf("") !== null);
check("... and refused when it can't be", countsOf("analog_in") === null && countsOf("a: x") === null);
check("... and shown", countsText({ chest: 1, back: 2 }) === "chest: 1, back: 2" && countsText(undefined) === "");
const a = { id: "x", name: "X", type: "distance", part: "P", settings: { s: { default: 1 } }, impact: { mass_g: 4, per: "s" }, simulate: null };
const b = withField(a, "mass_g", 9);
check("a field set: into impact, the rest kept, the original untouched", b.impact.mass_g === 9 && b.impact.per === "s" && b.settings.s.default === 1
  && "simulate" in b && a.impact.mass_g === 4);
check("an empty field takes its key out", !("mass_g" in withField(a, "mass_g", "").impact));
const n = withField(withField(a, "needs", { analog_in: 1 }), "needs", "");
check("the robot's needs go in fits, and fits goes when empty", withField(a, "needs", { analog_in: 1 }).fits.needs.analog_in === 1 && !("fits" in n));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

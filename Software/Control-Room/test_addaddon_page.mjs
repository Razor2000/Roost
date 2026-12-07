// Tests for the Add an add-on page's pure parts (js/addaddon.js, proposal 0112 step A1): its types and gives are
// Software/addons.py's, a folder and an id from a name, "kind: count" read and shown, and a form field set into the
// file with its other keys kept. The route and Create are tested in test_serve.py; the page was checked in the browser.
// Run: node Software/Control-Room/test_addaddon_page.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { TYPES, GIVES, folderOf, idOf, countsOf, countsText, withField } from "./js/addaddon.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}

const py = fs.readFileSync(path.join(HERE, "..", "addons.py"), "utf8");
const tuple = name => [...py.match(new RegExp("^" + name + " = [(]([^)]*)[)]", "m"))[1].matchAll(/"([a-z_]+)"/g)].map(m => m[1]);
check("the types are addons.py's TYPES", JSON.stringify(TYPES) === JSON.stringify(tuple("TYPES")), tuple("TYPES").join(","));
check("what it gives is addons.py's GIVES", JSON.stringify(GIVES) === JSON.stringify(tuple("GIVES")), tuple("GIVES").join(","));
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

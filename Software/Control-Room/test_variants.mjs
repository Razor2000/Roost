// Tests for the Variants page's budget column (js/variants.js budgetHTML, proposal 0087 step D4): what a variant's add-ons use
// of each kind of port, used/have, from serve.py's /api/variant/fit. js/variants.js needs a page to load, so budgetHTML is cut
// out of its source and run here; the fit it's given is the real one, asked of Software/robots.py (serve.variant_fit).
// Run: node Software/Control-Room/test_variants.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
/** @param {string} name @param {any} ok @param {string} [detail] */
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "  (" + detail + ")"}`);
}

const src = fs.readFileSync(path.join(HERE, "js", "variants.js"), "utf8");
const m = src.match(/export function budgetHTML\(fit\) \{[^]*?\n\}\n/);
if (!m) throw new Error("budgetHTML not found in variants.js");
const esc = (/** @type {any} */ s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
const budgetHTML = new Function("esc", m[0].replace("export ", "").replace(/\/\*\*[^]*?\*\//g, "") + "return budgetHTML;")(esc);

const have = { uart: 1, analog_in: 8, servo: 8 };
check("a variant with the Bluetooth module: uart 1/1",
  budgetHTML({ used: { ports: { uart: 1 } }, have: { ports: have }, problems: [] }) === "uart 1/1");
check("each kind it uses, in order, used/have",
  budgetHTML({ used: { ports: { analog_in: 5, servo: 2, uart: 1 } }, have: { ports: have }, problems: [] }) === "analog_in 5/8, servo 2/8, uart 1/1");
const over = budgetHTML({ used: { ports: { uart: 2 } }, have: { ports: have }, problems: ["its add-ons need 2 uart ports; it has 1"] });
check("a kind over what it has: bold, the problems on mouse-over", over.includes('<b class="bad">uart 2/1</b>') && over.includes("title=") && over.includes("need 2 uart"), over);
check("a kind the controller hasn't got: x/0", budgetHTML({ used: { ports: { lidar: 1 } }, have: { ports: have }, problems: [] }).includes("lidar 1/0"));
check("a robot that lists no ports: just what is used", budgetHTML({ used: { ports: { uart: 1 } }, have: { ports: null }, problems: [] }) === "uart 1");
check("nothing used, or no fit (hosted copy): words or a dash",
  budgetHTML({ used: { ports: {} }, have: { ports: have }, problems: [] }).includes("no ports") && budgetHTML(undefined).includes("—"));

// the real thing: the (test) RoboNova's Current, as the server answers it (a test robot: proposal 0099)
const py = [".venv/Scripts/python.exe", ".venv/bin/python"].map(p => path.join(REPO, p)).find(p => fs.existsSync(p));
if (!py) console.log("SKIPPED  the real fit: no .venv");
else {
  const code = "import sys, json; sys.path.insert(0, 'Software/Control-Room'); sys.path.insert(0, 'Software/Mapping'); import testbots; testbots.register(); import serve; print(json.dumps(serve.variant_fit(testbots.FOLDER, 'current')))";
  const fit = JSON.parse(execFileSync(py, ["-c", code], { cwd: REPO, encoding: "utf8" }));
  check("the test RoboNova's Current, from the server: uart 1/1 in its budget", budgetHTML(fit).split(", ").includes("uart 1/1"), budgetHTML(fit));
}

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

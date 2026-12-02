// Tests the old page names (proposal 0055, step 5): Connect, Probe and Direct control became Control's parts, so
// "#robot/<Kind>/<Name>/connection|probe|remote", the stage actions' pages ("control", "control:probe") and the old names
// all open Control on the right part. js/tabs.js needs a page to load, so its small pure pieces (OLD_PARTS, tabAlias, partOf)
// are cut out of its source and run here.
//     node Software/Control-Room/test_tabs.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const src = fs.readFileSync(path.join(HERE, "js", "tabs.js"), "utf8");
const main = fs.readFileSync(path.join(HERE, "js", "main.js"), "utf8");
const index = fs.readFileSync(path.join(HERE, "index.html"), "utf8");
let passed = 0, failed = 0;
/** @param {string} name @param {any} ok @param {string} [detail] */
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  (" + detail + ")" : ""}`);
}

/** The text of `export const <name> = ...;` (one statement) from tabs.js. @param {string} name */
const cut = name => { const m = src.match(new RegExp(`export const ${name} =[^;]*;`)); if (!m) throw new Error(name + " not found in tabs.js"); return m[0].replace("export ", "").replace(/\/\*\*[^]*?\*\//g, ""); };
const { OLD_PARTS, tabAlias, partOf } = new Function(`${cut("OLD_PARTS").replace(/\/\*\*.*?\*\//g, "")} ${cut("tabAlias")} ${cut("partOf")} return { OLD_PARTS, tabAlias, partOf };`)();

const want = { connection: "terminal", probe: "probe", remote: "drive" };
check("the three old pages are the only old names", JSON.stringify(OLD_PARTS) === JSON.stringify(want), JSON.stringify(OLD_PARTS));
for (const [old, part] of Object.entries(want)) {
  check(`"${old}" opens Control`, tabAlias(old) === "control");
  check(`"${old}" shows its part: ${part}`, partOf(old) === part);
}
check('"control" alone opens on what fits (no part)', tabAlias("control") === "control" && partOf("control") === "");
check('a stage action\'s "control:probe" and "control:drive"', tabAlias("control:probe") === "control" && partOf("control:probe") === "probe"
  && tabAlias("control:drive") === "control" && partOf("control:drive") === "drive");
check('"simulate" still opens Model, other tabs are as they were', tabAlias("simulate") === "model" && tabAlias("library") === "library" && partOf("library") === "");

// the address "#robot/<Kind>/<Name>/probe": main.js's pattern takes the page name, openRobot hands the original name to openTab
const m = "#robot/Humanoid/RoboNova1/probe".match(/^#robot\/([^/]+\/[^/]+)(?:\/([a-z]+))?$/);
check("main.js reads the address with the old page name", main.includes(String.raw`(?:\/([a-z]+))?$/`) && !!m && m[2] === "probe");
check("openRobot checks the alias but passes the original name on", main.includes("openTab(ROBOT_TABS.has(tabAlias(tab)) ? tab : \"robot\")"));
for (const old of Object.keys(want)) check(`"#robot/.../${old}" is routed to a page that's in the app`, !!m && tabAlias(old) === "control" && index.includes('<section id="control"'));
for (const p of ["probe", "drive", "terminal"]) check(`Control has the ${p} part to show`, index.includes(`data-part="${p}"`));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

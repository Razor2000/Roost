// Tests for the Roost (home.html, proposals 0037 and 0047) and the robot pages' shared parts: every
// doc its "where everything is" (home.json) links is there, the app has the Roost and a project page
// with the robot's pages under it, the project's links sit beside the logo, every stage's actions
// open a page that exists, and js/stages.js reads a robot's proposals list. (That stages.js agrees
// with Software/robots.py on every robot is Software/test_robots.py's.)
// Run: node Software/Control-Room/test_home.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { nextProposal, statusClass, bestStatus, applies, byPhase, stageList } from "./js/stages.js";
import { stageMenu, phaseTitle, choosable, robotOrder } from "./js/choices.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const jsonc = f => JSON.parse(fs.readFileSync(f, "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
const home = jsonc(path.join(HERE, "home.json"));
const index = fs.readFileSync(path.join(HERE, "index.html"), "utf8");
const tabs = new Set([...index.matchAll(/<button data-tab="([a-z]+)"/g)].map(m => m[1]));
const sections = new Set([...index.matchAll(/<section id="([a-z]+)"/g)].map(m => m[1]));

// the app's layout (proposal 0047)
const header = index.slice(index.indexOf("<header>"), index.indexOf("</header>"));
const robotNav = index.slice(index.indexOf('<nav id="tabs"'), index.indexOf("</nav>", index.indexOf('<nav id="tabs"')));
check("the Roost (home) and the project's pages are in the top bar, beside the logo",
  ["home", "experiments", "timeline", "machine", "api", "gamepad", "sitemap", "glossary"].every(t => header.includes(`data-tab="${t}"`)));
check("a robot's project page and its pages are under it, in the robot bar",
  ["robot", "control", "program", "map", "library"].every(t => robotNav.includes(`data-tab="${t}"`)));
check("no robot, stage or arena picker in the top bar; Sim | Real there instead",
  !/<select id="(stageSel|arenaSel)"/.test(header) && header.includes('id="simBtn"') && header.includes('id="realBtn"')
  && !/id="robotSel"/.test(index));               // the robot is in js/state.js, with no picker at all (proposal 0075)
const mapSection = index.slice(index.indexOf('<section id="map">'), index.indexOf("</section>", index.indexOf('<section id="map">')));
check("the arena is chosen only on the Map page", mapSection.includes('id="arenaSel"') && (index.match(/id="arenaSel"/g) || []).length === 1);
check("Film is no tab of its own: it opens from a step", /data-tab="film" class="onlyopen"/.test(index));
check("every tab button has its page", [...tabs].every(t => sections.has(t)), [...tabs].filter(t => !sections.has(t)).join(", "));

// where everything is
const docs = home.steps.flatMap(s => s.docs.map(d => d[0]));
const gone = docs.filter(f => !fs.existsSync(path.join(REPO, f)));
check(`every doc home.json links is there (${docs.length})`, !gone.length, gone.join(", "));
const shared = jsonc(path.join(REPO, "Software", "stages.json"));
const phases = shared.phases.map(p => p.key);
check("each step's phase is one of the four (or none)", home.steps.every(s => !s.phase || phases.includes(s.phase)));
check("the stages grouped by phase: four, 18 stages", byPhase(stageList(shared)).length === 4 && stageList(shared).length === 18);

// each stage's actions open a page the app has (Software/robots.py ACTIONS)
const PAGES = { connect: "control", probe: "control:probe", upload: "program", move: "library", run: "map", readings: "control:drive", check: "library", film: "film",
  measure: "model", none: "", stop: "control",     // measure: proposal 0061 (no done button since Decision 0056); stop: proposal 0106
  servos: "control:probe", layout: "control:probe", nudge: "control:probe", sensors: "control:probe", ramp: "control:probe", range: "control:probe", zeropose: "control:probe", stand: "control:probe" };   // the probe's rows: proposal 0107
const acts = stageList(shared).flatMap(st => [...(st.actions || []), ...(st.actions_without || [])].map(a => [st.name, a]));
check(`every stage has actions, each opening a page the app has (${acts.length})`,
  stageList(shared).every(st => (st.actions || []).length) && acts.every(([, a]) => a.do in PAGES && (!PAGES[a.do] || sections.has((a.page || PAGES[a.do]).split(":")[0]))),
  acts.filter(([, a]) => !(a.do in PAGES)).map(([n, a]) => n + ": " + a.do).join(", "));
// every list is filmed, and ends on its film or on what's read off it (a measure or a check on the PC after the film); no done button
// (Decision 0056: a stage's status is worked out)
const ends = (/** @type {any[]} */ l) => l.some(a => a.do === "film") && l.slice(l.findIndex(a => a.do === "film")).every(a => ["film", "measure", "check"].includes(a.do))
  && !l.some(a => a.do === "confirm");
check("Film this step: every stage is filmed, ending on its film or what's read off it, with no done button",
  stageList(shared).every(st => ends(st.actions) && (!st.actions_without || ends(st.actions_without))),
  stageList(shared).filter(st => !ends(st.actions) || (st.actions_without && !ends(st.actions_without))).map(st => st.name).join(", "));

// the Roost's dot: the furthest any stage has got, whatever order the stages are in
check("the dot shows simulated over PC-tested, whichever stage comes first",
  bestStatus([{ status: "PC-tested" }, { status: "simulated" }]) === "simulated" && statusClass(bestStatus([{ status: "PC-tested" }])) === "pc");
check("...robot-tested over both, and not started when nothing is",
  bestStatus([{ status: "simulated" }, { status: "robot-tested 2026-11-20" }]) === "robot-tested" && bestStatus([{ status: "not started" }]) === "not started");
check("PC-tested has its own colour, not a blue", /\.dot\.pc \{ background:var\(--pc\)/.test(fs.readFileSync(path.join(HERE, "home.html"), "utf8")));

// a robot's proposals list, made up (the tests read no robot the app can change: proposal 0099)
const md = ["| # | Proposal | Robots | Opened | Status |", "|---|---|---|---|---|",
  "| [0076](0076-show-me.md) | Show me | here | 2026-11-20 | Done |",
  "| [0081](0081-the-bluetooth-module.md) | Bluetooth | here | 2026-11-22 | Accepted |",
  "| [0092](0092-channels.md) | Channels | here | 2026-11-29 | Discussing |"].join("\n");
const next = nextProposal(md);
check("a robot's next proposal is read from its list", !!next && next.n === "0081" && next.file === "0081-the-bluetooth-module.md", JSON.stringify(next));
check("a Done proposal is skipped", nextProposal("| [0001](a.md) | First | here | Done |\n| [0002](b.md) | Second | here | Accepted |").n === "0002");
check("the status colours", statusClass("robot-tested 2026-12-01") === "tested" && statusClass("simulated; 1 of 2 stages robot-tested") === "sim"
  && statusClass("not for this robot") === "na");
check("a stage not for its kind", !applies({ key: "heading", applies: "moving" }, "arm", ["arm"]) && applies({ applies: "all" }, "arm", ["arm"]));

// the Map page's simulated sensors (js/choices.js): a robot's variants the demo robot can speak, by name
// a robot's variants as fits.json gives them, made up (not the real robots' fits: proposal 0099)
const variants = Object.entries({
  stock: { name: "Stock", fit: { sensors: [] } },
  current: { name: "Current", fit: { sensors: [{ part: "maxsonar-ez1" }] } },
  "gyros-head": { name: "Gyros, compass, turning head", fit: { sensors: [{ part: "maxsonar-ez1" }, { part: "gp2y0a02" }] } } });
const demoList = variants.filter(([k]) => k !== "stock").map(([k, v]) => [k, v.name, v.fit.sensors.map(x => x.part).join(", ")]);   // as if it can't do touch
const menu = stageMenu(shared, demoList, variants.length), all = menu.flatMap(ph => ph.stages);
const map = all.find(st => st.key === "map");
check("the stage menu: all 18 stages, in the four phases, the variants the demo robot can speak as Map's, each once by name",
  menu.length === 4 && all.length === 18 && all.every((st, i) => st.n === String(i + 1))
  && all.flatMap(st => st.options).length === demoList.length && map.options.length === demoList.length
  && map.options.every(o => !/^\d/.test(o.shown)), all.map(st => st.n + ":" + st.options.length).join(" "));
check("a stage without a simulation says why",
  all[0].why.includes("0046") && all.find(st => st.key === "route").why.includes("Map") && !map.why
  && stageMenu(shared, [], variants.length).find(st => st.stages.some(x => x.key === "map")).stages.find(x => x.key === "map").why.includes("can't speak")
  && phaseTitle(menu[1]) === `${menu[1].name} (stages 9-12)` && phaseTitle(menu[3]) === `${menu[3].name} (stages 17-18)`);
check("every name shown is a variant's, not a stage number", demoList.every(s => !/^\d/.test(s[1])));
const ex = { file: "x.json", rb: { example: true } }, real = { file: "r.json", rb: { series: 1 } };
check("a demo robot only with the demo robot; the real robots first",
  choosable(ex, "demo") && !choosable(ex, "serial") && choosable(real, "serial") && robotOrder([ex, real])[0] === real);

console.log(`\n${passed} / ${passed + failed} passed`);
process.exit(failed ? 1 : 0);

// Tests for the Control Room's shared choices (js/state.js, proposal 0075): set and get; listeners called once
// and after the whole change; none when nothing changed; get() frozen; what's remembered written and read back
// (a fake localStorage), and with localStorage missing or throwing.
// Run: node Software/Control-Room/test_state.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const G = /** @type {any} */ (globalThis);
/** A fake localStorage over a plain object. */
function fakeStorage(start = {}) {
  const data = { ...start };
  return { data, getItem: k => (k in data ? data[k] : null), setItem: (k, v) => { data[k] = String(v); }, removeItem: k => { delete data[k]; } };
}
const { createState, state } = await import("./js/state.js");   // no localStorage yet: importing must work

check("importing needs no browser (Node did)", typeof createState === "function" && typeof state.get === "function");

// ---- set and get
G.localStorage = fakeStorage();
let s = createState();
check("the defaults: Sim, not connected, no robot until the list is read (roost.json's default, never typed)", s.get().link === "demo" && s.get().connected === false && s.get().robot.folder === "");
s.set({ arena: "arena_b.json", look: "30" });
check("set changes several choices, get shows them", s.get().arena === "arena_b.json" && s.get().look === "30");
let threw = false;
try { s.set({ colour: "red" }); } catch (e) { threw = true; }
check("a choice that doesn't exist throws", threw);

// ---- listeners
s = createState();
let calls = [];
s.on("robot", r => calls.push(["robot", r.folder, s.get().variant.id]));
s.on("variant", v => calls.push(["variant", s.get().robot.folder, v.id]));
s.set({ robot: { ...s.get().robot, folder: "Arm/Moveo" }, variant: { ...s.get().variant, id: "stock" } });
check("each listener called once, and after the whole change (the robot's sees the new variant too)",
  calls.length === 2 && calls.every(c => c[1] === "Arm/Moveo" && (c[0] === "robot" ? c[2] === "stock" : c[2] === "stock")), JSON.stringify(calls));
calls = [];
s.set({ link: "demo" });
s.set({ robot: { ...s.get().robot } });
s.set({ variant: { id: "stock", name: "", partNotChosen: false, links: null, linksWhy: "" } });
check("nothing heard when nothing changed (deep-equal values are the same)", calls.length === 0, JSON.stringify(calls));
s.set({ robot: { ...s.get().robot, profile: { kind: "arm", moves: [1, 2] } } });
calls = [];
s.set({ robot: { ...s.get().robot, profile: { kind: "arm", moves: [1, 2] } } });
check("deep-equal nested values too", calls.length === 0);
s.set({ robot: { ...s.get().robot, profile: { kind: "arm", moves: [1, 3] } } });
check("a change deep inside is heard", calls.length === 1);
let heard = 0;
const stop = s.on("tab", () => heard++);
s.set({ tab: "map" }); stop(); s.set({ tab: "home" });
check("on() returns a way to stop listening", heard === 1);
let other = 0;
s.on("arena", () => { throw new Error("a broken listener"); });
s.on("arena", () => other++);
const log = console.error; console.error = () => {};
s.set({ arena: "arena_c.json" });
console.error = log;
check("a listener that throws doesn't stop the others", other === 1);

// ---- get() is frozen
s = createState();
let editThrew = 0;
for (const edit of [() => { s.get().link = "serial"; }, () => { s.get().robot.name = "x"; }, () => { s.get().robot.rb = 1; }]) {
  try { (function () { "use strict"; edit(); })(); } catch (e) { editThrew++; }
}
check("get() is frozen: assigning to it, or to what's in it, throws", editThrew === 3 && s.get().link === "demo");
s.set({ robot: { ...s.get().robot, profile: { moves: [1] } } });
let deepThrew = false;
try { (function () { "use strict"; s.get().robot.profile.moves.push(2); })(); } catch (e) { deepThrew = true; }
check("frozen all the way down", deepThrew);
const given = { file: "a.json", folder: "x/y", name: "A", profile: null, rb: null, probe: {}, wiring: null };
s.set({ robot: given });
given.name = "changed after";
check("set keeps its own copy: editing what was passed in changes nothing", s.get().robot.name === "A");

// ---- what's remembered
const store = fakeStorage();
G.localStorage = store;
s = createState();
s.set({ robot: { ...s.get().robot, file: "moveo.json" }, link: "serial", arena: "arena_b.json", stage: "stock", run: "route", look: "30", tab: "map",
        variant: { ...s.get().variant, id: "v2" }, summary: { a: 1 }, connected: true });
const keys = Object.keys(store.data).sort();
check("written under rcr.<key>: the six pickers' names and the tab, nothing else",
  keys.join() === ["rcr.arenaSel", "rcr.linkSel", "rcr.lookSel", "rcr.modeSel", "rcr.robotSel", "rcr.stageSel", "rcr.tab"].join(), keys.join());
check("the robot is kept as its profile file", JSON.parse(store.data["rcr.robotSel"]) === "moveo.json");
const back = createState().get();
check("read back by a new state at start-up", back.robot.file === "moveo.json" && back.link === "serial" && back.arena === "arena_b.json"
  && back.stage === "stock" && back.run === "route" && back.look === "30" && back.tab === "map");
check("summary, connected and the variant are not remembered", back.summary === null && back.connected === false && back.variant.id === "");
G.localStorage = fakeStorage({ "rcr.linkSel": '"bogus"', "rcr.tab": "model", "rcr.arenaSel": "not json" });
const odd = createState().get();
check("an unusable remembered value is ignored (link), the bare tab id tabs.js writes is read, bad JSON is ignored",
  odd.link === "demo" && odd.tab === "model" && odd.arena === "");

// ---- localStorage missing, or throwing
delete G.localStorage;
let missing;
try { missing = createState(); missing.set({ link: "serial", tab: "map" }); } catch (e) { missing = null; }
check("with localStorage missing: works, just not remembered", missing && missing.get().link === "serial" && missing.get().tab === "map");
Object.defineProperty(G, "localStorage", { configurable: true, get() { throw new Error("blocked"); } });
let blocked;
try { blocked = createState(); blocked.set({ look: "30" }); } catch (e) { blocked = null; }
check("with localStorage throwing (blocked): works too", blocked && blocked.get().look === "30");
delete G.localStorage;

// ---- the scan of js/ for old patterns (proposal 0075): each later step adds the pattern it removed
// Each entry: [name, regex]. Step 2 added the robot's and variant's; step 3 adds linkchange and linkSel; step 4 a fake
// dispatchEvent(new Event("change")). state.js itself is skipped: it keeps the old localStorage keys ("robotSel").
const OLD_PATTERNS_FORBIDDEN_IN_JS = /** @type {[string, RegExp][]} */ ([
  // step 2: the robot and its variant
  ["a \"robotchange\" event", /["']robotchange["']/],
  ["a \"variantchange\" event", /["']variantchange["']/],
  ["the old chosen object", /chosen\.(file|folder|name|profile|rb|probe|wiring|variant|variantName|partNotChosen|links|linksWhy)/],
  ["setRobot", /setRobot/],
  ["the hidden robot picker", /["']robotSel["']/],
  // step 3: Sim or Real, and the connection
  ["a \"linkchange\" event", /["']linkchange["']/],
  ["the hidden link picker", /["']linkSel["']/],
  // step 4: the Map page's pickers and the open tab
  ["a fake \"change\" event", /dispatchEvent\(new Event\(["']change["']\)\)|\.onchange\(\)/],
  ["a \"tabopen\" event", /["']tabopen["']/],
  ["the tab kept by hand", /["']rcr\.tab["']/],
]);
const JS = path.join(HERE, "js");
for (const f of fs.readdirSync(JS).filter(f => f.endsWith(".js") && f !== "state.js")) {
  const text = fs.readFileSync(path.join(JS, f), "utf8");
  for (const [name, re] of OLD_PATTERNS_FORBIDDEN_IN_JS)
    check(`js/${f} has no ${name}`, !re.test(text));
}
check("the list of old patterns is there", Array.isArray(OLD_PATTERNS_FORBIDDEN_IN_JS) && OLD_PATTERNS_FORBIDDEN_IN_JS.length > 0);

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

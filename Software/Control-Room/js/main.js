// @ts-check
// The Robot Control Room: start-up. Loads every module (each wires up its own part of the page).
import { $, log, recall, remember, pickIfThere, pickerOf, REPO_URL, isExample } from "./util.js";
import { openTab, ROBOT_TABS, tabAlias } from "./tabs.js";
import { canSave } from "./store.js";
import "./project.js";
import "./variants.js";
import "./model.js";
import { parseJsonc } from "./jsonc.js";   // an arena may carry // comments
import { loadPython, newSession, session } from "./python.js";
import { serial, link } from "./link.js";
import { updateButtons, showStatus } from "./remote.js";
import "./library.js";
import { configText, loadIndexes, limitRobots, robotEntry, chooseRobot } from "./editors.js";
import "./fresh.js";
import { state } from "./state.js";
import { watchChecks } from "./checks.js";
import { loadKinds } from "./kinds.js";
loadKinds().catch(e => log(`Couldn't read the kinds of robot (Software/kinds.json): ${e.message || e}`));

watchChecks();   // the open robot's checks, run again when a file in its folder changes (proposal 0099)

// The top bar stays in view (index.html), so ALL OFF is always one click away: its height is --hdr, for what sticks
// below it. A frame marked fitframe (the probe) is as tall as its page, so the page has one scrollbar, not one inside
// another; its own sticky header then scrolls with it, and the top bar's ALL OFF (and Esc) stays.
const topBar = document.querySelector("header");
if (topBar) new ResizeObserver(() => document.documentElement.style.setProperty("--hdr", topBar.offsetHeight + "px")).observe(topBar);
for (const fr of /** @type {NodeListOf<HTMLIFrameElement>} */ (document.querySelectorAll("iframe.fitframe"))) {
  /** @type {ResizeObserver | null} */
  let watch = null;
  fr.addEventListener("load", () => {
    if (watch) watch.disconnect();
    const body = fr.contentDocument && fr.contentDocument.body;
    if (!body) return;
    const fit = () => { fr.style.height = Math.max(520, Math.ceil(body.getBoundingClientRect().height) + 2) + "px"; };
    watch = new ResizeObserver(fit);
    watch.observe(body);
    fit();
  });
}

// The top bar's and the Map tab's choices come back as they were (the robot and arena in
// loadIndexes, the stage once Python lists them). Nothing connects or moves by itself.
const KEPT = ["maxMoves"];                         // the rest are js/state.js's choices, shown in their pickers
pickerOf($("arenaSel"), "arena"); pickerOf($("stageSel"), "stage"); pickerOf($("modeSel"), "run"); pickerOf($("lookSel"), "look");
KEPT.forEach(id => $(id).addEventListener("change", () => remember(id, $(id).value)));
if (+recall("maxMoves") > 0) $("maxMoves").value = recall("maxMoves");
if (REPO_URL) {                                    // the header logo: the project on GitHub, once it's there
  const logo = /** @type {HTMLAnchorElement} */ ($("logo"));
  logo.href = REPO_URL;
  logo.title = "Roost on GitHub";
}
const indexesReady = loadIndexes();

/** Open a robot's page (proposal 0047): its project page, or one of its pages under it. The robot
 * picker (hidden: the Roost chooses) takes its profile, and the page opens once it's chosen.
 * @param {string} folder "Humanoid/RoboNova1" @param {string} [tab] "robot" (its project page), "probe", ... */
export async function openRobot(folder, tab = "robot") {
  await indexesReady;
  let entry = robotEntry(folder);
  if (!entry) { await loadIndexes(); entry = robotEntry(folder); }   // added since the page opened (Software/addrobot.py): read the list again
  if (!entry) { openTab("home"); return; }
  if (state.get().robot.folder !== folder || state.get().robot.file !== entry.file) {
    if (isExampleEntry(entry)) state.set({ link: "demo" });        // an example is the demo robot's only
    await chooseRobot(entry.file);
  }
  openTab(ROBOT_TABS.has(tabAlias(tab)) ? tab : "robot");     // an old page's name keeps its part (openTab)
}
/** @param {any} e */
const isExampleEntry = e => !!(e && e.rb && e.rb.example);
// the Roost (home.html) opens a robot: {openRobot: {robot, tab}}
window.addEventListener("message", e => {
  const o = e.origin === location.origin && e.data && e.data.openRobot;
  if (o && typeof o.robot === "string") openRobot(o.robot, o.tab || "robot");
});

// The address: "#robot/<Kind>/<Name>[/<page>]" a robot's page; "#<tab>" the others (a start page
// may open on one); with none, the tab used last, or the Roost the first time.
function fromAddress() {
  const m = location.hash.match(/^#robot\/([^/]+\/[^/]+)(?:\/([a-z]+))?$/);
  if (m) { openRobot(decodeURIComponent(m[1]), m[2] || "robot"); return; }
  let first = "home";
  first = state.get().tab || first;                                    // the tab used last (js/state.js remembers it)
  if (location.hash.length > 1) first = location.hash.slice(1);
  first = tabAlias(first);                                              // an old "#simulate" opens Model
  if (first === "film") first = "robot";                                // the camera only opens from a link
  if (ROBOT_TABS.has(first)) indexesReady.then(() => openTab(first));   // an old "#map": the robot chosen last
  else openTab(document.getElementById(first) ? first : "home");
}
fromAddress();
window.addEventListener("hashchange", () => { if (!location.hash.startsWith("#robot/") || location.hash.split("/").length > 2) fromAddress(); });

// Sim | Real (proposal 0047): the demo robot, or the robot's link. A demo robot is never Real, nor a
// variant whose part isn't chosen yet (a generic add-on), nor without Web Serial, nor on the hosted
// copy (no serve.py: nothing on this PC to reach the robot with), nor a variant whose live ports
// give no link the page has (proposal 0080, step A2e: Software/robots.py links(); none listed yet: as
// before). While connected it's locked.
const PAGE_TRANSPORTS = ["serial"];                  // Software/Links/transports/: the page's real ones (the demo is Sim)
let served = false;
canSave().then(s => { served = s; simReal(); });
function simReal() {
  const why = isExample() ? "a demo robot has no robot to plug in"
    : state.get().variant.partNotChosen ? "this variant has an add-on whose part isn't chosen yet: Sim only"
    : state.get().variant.links && !state.get().variant.links.length ? `this variant has no live link (${state.get().variant.linksWhy || "no transport"}): Sim only`
    : state.get().variant.links && !state.get().variant.links.some(t => PAGE_TRANSPORTS.includes(t)) ? `its link (${state.get().variant.links.join(", ")}) isn't in the Control Room yet: Sim only`
    : !serial ? "this browser has no Web Serial (use Chrome or Edge)"
    : !served ? "the hosted copy can't reach a robot: download Roost and run it on your PC" : "";
  const real = state.get().link !== "demo" && !why, on = document.body.classList.contains("connected");
  if (!real) state.set({ link: "demo" });          // Real isn't possible: Sim (nothing heard if it was already)
  $("simBtn").classList.toggle("on", !real); $("realBtn").classList.toggle("on", real);
  /** @type {HTMLButtonElement} */ ($("realBtn")).disabled = !!why || on;
  /** @type {HTMLButtonElement} */ ($("simBtn")).disabled = on;
  $("realBtn").title = why ? "Real is off: " + why : "The robot itself, on its link (hold it, or let it lie down; ALL OFF or Esc stops it)";
}
$("simBtn").onclick = () => state.set({ link: "demo" });
$("realBtn").onclick = () => state.set({ link: "serial" });
state.on("robot", () => simReal());
state.on("variant", () => simReal());
new MutationObserver(simReal).observe(document.body, { attributes: true, attributeFilter: ["class"] });
// Home's "Edit its stages" opens the robot's ✎ dialog at its Stages (js/stagesedit.js)
window.addEventListener("message", e => {
  if (e.origin !== location.origin || !e.data || e.data.editRobot !== "stages") return;
  setTimeout(() => {                                  // after the robot picker's change has been handled
    $("robotEdit").click();
    setTimeout(() => $("stagesCard").scrollIntoView({ block: "start" }), 400);
  }, 100);
});
// a robot's stages saved, or a robot or variant changed, taken out of the Roost or put back (proposal
// 0052): Home draws its robots again, if it's open
const redrawHome = () => {
  const fr = /** @type {HTMLIFrameElement | null} */ (document.querySelector("#home iframe"));
  if (fr && fr.src && fr.contentWindow) fr.contentWindow.location.reload();
};
document.addEventListener("stageschange", redrawHome);
document.addEventListener("roostchange", redrawHome);
// the link decides the stage picker (the demo robot's) and which robots there are (no example on a real link)
const followLink = () => { $("stagePick").style.display = state.get().link === "demo" ? "" : "none"; limitRobots(); updateButtons(); simReal(); };
state.on("link", () => { followLink(); refresh(); });
followLink();
async function modeOption() {   // route and find mode need the arena's route or finish
  try { const a = parseJsonc(await configText("arenas", state.get().arena)), sel = $("modeSel");
        sel.options[1].disabled = !(a.route || []).length; sel.options[2].disabled = !a.finish;
        if (sel.selectedOptions[0].disabled) state.set({ run: "" }); } catch (e) {}
}
// The map and the Drive buttons (Control) follow the choices above before anything is connected: a
// new (empty) map of the chosen arena for the chosen robot, its walls as described drawn in blue.
// Connecting starts a new map anyway; while connected the robot, arena and stage are locked.
let pending = Promise.resolve();
function refresh() {
  pending = pending.then(async () => {
    await modeOption();
    if (!link) await newSession(true);
  }).catch(e => log("Couldn't make the map: " + e.message, "err"));
  return pending;
}
state.on("arena", () => refresh());
state.on("stage", () => refresh());
state.on("robot", () => refresh());
// The mode and the look-around can change at any time: from the next move on, the map so far kept
state.on("run", c => {
  if (!session) return;
  session.set_mode(c || null);
  log(!c ? "Mode map: explore and map, from here." : c === "route" ? "Mode route: follow the arena's route, from here; then explore, then home."
                                                     : "Mode find: find its own way to the arena's finish, from here; then explore, then home.");
  showStatus();
});
state.on("look", v => { if (session) session.set_look(+v); });
indexesReady.then(refresh);
$("stageSel").innerHTML = '<option value="">Simulated sensors: Python is loading…</option>';   // the robot's variants, once it is (js/python.js)
if (!serial) { state.set({ link: "demo" }); log("No Web Serial in this browser: the demo robot works; for the real robot use Chrome or Edge."); }
updateButtons();
$("staleLink").addEventListener("click", () => openTab("experiments"));   // "⚠ N out of date" (fresh.js)
if ("serviceWorker" in navigator && location.protocol !== "file:") navigator.serviceWorker.register("sw.js").catch(() => {});
loadPython().catch(e => { $("pyStatus").textContent = "Python: " + e.message; });

// @ts-check
// The Robot Control Room: the tabs. The Roost and the project's pages beside the logo, Machine and
// API on the right; a robot's project page (its name) and its pages under it (proposal 0047), their
// address carrying the robot. Its variants have no tab: they open from its project page.
import { $, $$, esc, loadFrame, isExample } from "./util.js";
import { loadLibrary } from "./library.js";
import { refreshPorts } from "./link.js";
import { loadPrograms } from "./program.js";
import { drawFirmware } from "./firmware.js";
import { variantCfg } from "./python.js";
import { howButton } from "./howto.js";
import { state } from "./state.js";
import { showControl } from "./control.js";
import { drawChecks } from "./checks.js";

/** The tabs under a robot (proposal 0047): its project page and its function pages. Shown with the
 *  robot bar (where you are, and its pages) and its controls (Sim | Real, Connect); the Roost and the
 *  project's own pages (beside the logo) hide them. */
export const ROBOT_TABS = new Set(["robot", "variants", "control", "program", "map", "library", "checks", "model", "film"]);
/** The pages Control took the place of (proposal 0055): each opens Control on its part. */
export const OLD_PARTS = /** @type {Record<string, string>} */ ({ connection: "terminal", probe: "probe", remote: "drive" });
/** The part a page name asks for: an old page's ("probe") or "control:<part>" (a stage action's page; "control" alone
 *  is "whatever fits"). @param {string} tab */
export const partOf = tab => OLD_PARTS[tab] || (tab.startsWith("control:") ? tab.slice(8) : "");
/** Old names that still open a tab: the Simulation tab became Model (proposal 0054), so an old
 *  "#…/simulate" address and links to it open Model. @param {string} tab */
export const tabAlias = tab => tab === "simulate" ? "model" : tab in OLD_PARTS || tab.startsWith("control:") ? "control" : tab;

let current = "";
const FRAME_NAMES = /** @type {Record<string, string>} */ ({ home: "the Roost", mission: "the mission", experiments: "the experiments", timeline: "the timeline", model: "the simulation", machine: "this PC", api: "the API reference", gamepad: "the gamepad test", sitemap: "the site map", glossary: "the glossary" });
/** The address of a tab: a robot's pages carry the robot ("#robot/Humanoid/RoboNova1/probe"), the
 *  others their name ("#timeline"). @param {string} tab */
export function tabHash(tab) {
  if (!ROBOT_TABS.has(tab) || !state.get().robot.folder) return "#" + tab;
  return "#robot/" + state.get().robot.folder + (tab === "robot" ? "" : "/" + tab);
}
/** @param {string} tab */
export function openTab(tab) {
  const part = partOf(tab);                         // an old page's name: Control on that part
  tab = tabAlias(tab);
  if (!document.getElementById(tab)) return;
  if (tab === "model" && current !== "model") showLive();   // opening the tab by its name always opens Live
  current = tab;
  const lit = tab === "variants" ? "robot" : tab;            // the variants (no tab of their own): under its project page
  $$("button[data-tab]").forEach(x => x.classList.toggle("on", x.dataset.tab === lit));
  $$("main section").forEach(s => s.classList.toggle("on", s.id === tab));
  document.body.classList.toggle("robotpage", ROBOT_TABS.has(tab));
  crumb();
  if (location.hash !== tabHash(tab)) history.replaceState(null, "", tabHash(tab));
  const fr = /** @type {HTMLIFrameElement | null} */ (document.querySelector(`#${tab} iframe`));
  if (tab === "control") { showControl(part); refreshPorts(); }
  else if (fr && !fr.src && tab !== "model") loadFrame(fr, fr.dataset.src || "", FRAME_NAMES[tab]);    // load embedded pages only when opened
  if (tab === "library") loadLibrary();
  if (tab === "checks") drawChecks();                // its fast checks run first if a file in its folder changed (proposal 0099)
  if (tab === "program") { loadPrograms(); drawFirmware(); }
  // the open tab is a choice (js/state.js, remembered there); opening the one already open draws it again,
  // so it goes through "" for its pages to hear it
  if (state.get().tab === tab) state.set({ tab: "" });
  state.set({ tab });
}
/** The robot's project page's tab: its name (and the variant open). */
export function crumb() {
  $("robotTab").textContent = state.get().robot.name + (state.get().variant.id ? ` (${state.get().variant.name || state.get().variant.id})` : "");
}
state.on("robot", () => crumb());
$$("button[data-tab]").forEach(b => b.onclick = () => openTab(b.dataset.tab || ""));
// "How does this work?" in the top bar: explains the tab that's open (js/howto.js). Placed before
// the waiting pill, so the pill appearing never moves it.
$("waitPill").before(howButton(() => current === "model" ? "modeltab" : current || "app"));   // "model" is the URDF viewer's own page key (howto.js)
// another robot chosen above: the tabs showing its folder show the new one's
state.on("robot", () => { if (["control", "program", "library"].includes(current)) openTab(current); });
$("baudSel").addEventListener("change", () => { if (current === "control") showProbe(); });
state.on("stage", () => { if (current === "control") showProbe(); });
state.on("link", () => { if (current === "control") showProbe(); });
// the stages come with Python: Probe shows the demo robot's stage once they're here
document.addEventListener("stagesready", () => { if (current === "control") showProbe(); });

/** The probe's names for a variant's sensors (its parts' kinds: Robot-Probe/outlines.js KIT_PARTS), from what app.variants_json says
 * about each: its part, readings and height. @param {{part: string, name: string, readings: number, height: number | null}[]} sensors */
function probeKits(sensors) {
  return sensors.map(x => x.part === "maxsonar-ez1" ? (x.readings > 2 ? "pan_sonar" : x.readings === 2 ? "twin_sonar" : "sonar")
    : x.part === "sharp-gp2y0a02" ? (x.readings > 1 ? "pan_ir" : "sonar")
    : x.part === "sharp-gp2y0a41" ? "low_ir"
    : x.part === "vl53l5cx" ? (x.height !== null && x.height < 0.1 ? "low_tof8" : "tof8")
    : x.part === "ld06" ? "lidar" : x.part === "tfmini" ? "pan_laser" : x.name);
}
/** Probe, set up by the choices above: the probe draws the chosen robot's outline (its
 *  profile's kind), keeps its findings under its name, and talks to the demo robot or the robot's
 *  own controller (its robot.json "probe"; an example profile picks its board in the probe). The
 *  3D view is the Model tab's (a link, proposal 0055). */
export function showProbe() {
  const probe = $("probeFrame"), pr = state.get().robot.probe || {}, demo = state.get().link === "demo";
  $("probeNone").innerHTML = !isExample() ? "" : `<p class="muted"><b>${esc(state.get().robot.name)}</b> is an example profile: the probe
    draws its outline and keeps its findings; with the real robot, pick its controller board in the probe.</p>`;
  const q = new URLSearchParams({ robot: state.get().robot.name, outline: (state.get().robot.profile && state.get().robot.profile.kind) || "free" });
  // its folder and variant: the probe asks serve.py for each command's bytes, for that variant (proposal 0078)
  if (state.get().robot.folder) q.set("folder", state.get().robot.folder);
  if (state.get().variant.id) q.set("variant", state.get().variant.id);
  const driver = demo ? "demo" : pr.driver || "";
  if (driver) q.set("driver", driver);
  // the demo robot's variant (its fit, from Python once it's loaded): the probe lists that variant's sensors
  const st = demo && variantCfg ? variantCfg.variants.find((/** @type {any} */ v) => v.id === state.get().stage) : null;
  // the simulator's sensors stand in only when the variant's own aren't known (its add-ons: proposal 0105, sent by js/wiring.js)
  const own = ((state.get().summary || {}).sensors || []).length > 0;
  if (st) for (const [k, v] of [["stage", st.id], ["stageLabel", st.name], ...(own ? [] : [["kit", probeKits(st.sensors).join(",")], ["heading", st.heading || "none"]])]) q.set(k, v);
  if (!demo && $("baudSel").value) q.set("baud", $("baudSel").value);
  if (!demo) q.set("link", "app");                  // on Real it sends through the app's one link (js/probelink.js, proposal 0055)
  const want = probe.dataset.src + "?" + q;
  if (!probe.src.endsWith(want.replace("..", ""))) loadFrame(probe, want, "the probe");
}
// "See it in 3D ›" in the Probe part: the Model tab, on its Live view (openTab opens Live)
// "Test a gamepad ›" in the Drive part's Moves card: the Gamepad tab
$("gamepadTest").onclick = ev => { ev.preventDefault(); openTab("gamepad"); };
$("probeSee3d").onclick = ev => { ev.preventDefault(); openTab("model"); };

/** The Model tab's two modes: Live (the default) and Playing (a move, a set or a run, in the player). */
function showLive() {
  $("modelLive").style.display = "";
  $("modelPlaying").style.display = "none";
  const fr = /** @type {HTMLIFrameElement} */ ($$("#modelPlaying iframe")[0]);
  if (fr.getAttribute("src")) fr.src = "about:blank";          // stop what was playing, not just hide it
}
$("modelBack").onclick = showLive;

/** The simulation viewer, in the Model tab's Playing mode: a move, a set of moves, one run or many, or a
 *  move on a variant in the physics simulation (on the robot model). Also what the old "simulate" name
 *  asked for (the {viewer} message, Experiments, the Move library).
 *  @param {string} query e.g. "move=bow_pose", "which=dances", "run=arena_e/robonova1/6/map/3/600",
 *  "physics=jump&variant=stock&robot=Humanoid/RoboNova1" */
export function openViewer(query) {
  const fr = /** @type {HTMLIFrameElement} */ ($$("#modelPlaying iframe")[0]);
  openTab("model");                                            // Live first, then the player over it
  loadFrame(fr, query.startsWith("physics=")                   // a physics run: on the robot model (the URDF viewer)
    ? "../Simulation/urdf/urdf-viewer.html?" + query + "&autoplay=1"
    : fr.dataset.src + "&" + query + "&autoplay=1", "the simulation");
  const params = new URLSearchParams(query);
  const what = params.get("physics") || params.get("move") || params.get("which") || params.get("run") || params.get("runs") || query;
  $("modelPlayingWhat").textContent = "Playing: " + what;
  $("modelLive").style.display = "none";
  $("modelPlaying").style.display = "";
}
// The pages inside the app (Experiments) ask for the viewer this way: {viewer: "<query>"}
window.addEventListener("message", e => {
  if (e.origin === location.origin && e.data && typeof e.data.viewer === "string") openViewer(e.data.viewer);
});
// ...and the Site map asks for a tab: {openTab: "<tab>"}
window.addEventListener("message", e => {
  if (e.origin === location.origin && e.data && typeof e.data.openTab === "string") openTab(e.data.openTab);
});

/** Keep the Film tab in the bar (Film this step opened it), with what it's filming in its title,
 *  until its × closes it: going to Connect or Probe and back finds the camera as it was.
 *  @param {string} what "RoboNova, stage 1, Switch on" */
export function showFilmTab(what) {
  const b = /** @type {HTMLElement} */ (document.querySelector('#tabs button[data-tab="film"]'));
  b.classList.add("kept");
  b.title = what ? "Filming " + what : "Film";
  $("filmClose").hidden = false;
}
// The ×: the camera stops (its page unloaded) and the tab goes until a step's Film this step
$("filmClose").onclick = () => {
  const b = /** @type {HTMLElement} */ (document.querySelector('#tabs button[data-tab="film"]'));
  b.classList.remove("kept"); b.title = "Opened from a step: Film this step";
  $("filmClose").hidden = true;
  ["cameraFrame", "simVideoFrame"].forEach(id => { /** @type {HTMLIFrameElement} */ ($(id)).src = "about:blank"; });
  if (current === "film") openTab("robot");
};

// Film: the camera, or recording the series' simulation videos (the player's full list, Record all)
$$("#filmTabs button").forEach(b => b.onclick = () => {
  const sim = /** @type {HTMLElement} */ (b).dataset.film === "sim";
  $$("#filmTabs button").forEach(x => x.classList.toggle("primary", x === b));
  const cam = /** @type {HTMLIFrameElement} */ ($("cameraFrame")), vid = /** @type {HTMLIFrameElement} */ ($("simVideoFrame"));
  cam.style.display = sim ? "none" : ""; vid.style.display = sim ? "" : "none";
  const fr = sim ? vid : cam;
  if (!fr.src || fr.src === "about:blank") loadFrame(fr, fr.dataset.src || "", sim ? "the simulation player" : "the camera page");
});

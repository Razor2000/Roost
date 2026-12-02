// @ts-check
// The Robot Control Room: the mapping code (rnmap, app.py) running in the page with Pyodide.
import { $, esc, log, MAPPING, RNMAP_FILES, MAPPING_FILES, SHARED, SHARED_FILES, LINKS, LINKS_FILES, PYODIDE_URL, waitFor, mapsRobot, noMapping, recall, pickIfThere } from "./util.js";
import { configText } from "./editors.js";
import { parseJsonc } from "./jsonc.js";   // a profile may carry // comments
import { buildPad, drawMap, showStatus, updateButtons } from "./remote.js";
import { state } from "./state.js";

// ---------------------------------------------------------------- Python (Pyodide + rnmap)
/** Pyodide, once loaded. @type {any} */
export let py = null;
/** The mapping session (app.Session), once made. @type {any} */
export let session = null;
/** Why the chosen robot can't be connected or mapped ("" when it can: its profile maps). */
export let noMapReason = "";
/** The profile's body variant the session runs: the fit's own moves ("" for a real robot, which has no fit). */
export let sessionVariant = "";
/** Whether app.py is imported (a robot change can come while Python is still loading). */
let appReady = false;
/** What the demo robot can be fitted with: the chosen robot's variants, their sensors, heading and fix, and which the
 * demo can speak (app.variants_json, from fits.json); null until Python is loaded. @type {any} */
export let variantCfg = null;
/** @type {Promise<any> | null} */
let loading = null;
/** Load Pyodide and the mapping code, once (every caller waits for the same load). */
export function loadPython() {
  if (!loading) loading = waitFor("Loading Python (the first time about 10 MB)", load).catch(e => { loading = null; throw e; });
  return loading;
}
async function load() {
  $("pyStatus").innerHTML = '<span class="spinner"></span> Python: loading (first time: about 10 MB, then cached)…';
  await new Promise((ok, fail) => {
    const s = document.createElement("script"); s.src = PYODIDE_URL + "pyodide.js";
    s.onload = () => ok(null); s.onerror = () => fail(new Error("couldn't load Pyodide (offline, and not cached yet?)"));
    document.head.appendChild(s);
  });
  py = await /** @type {any} */ (window).loadPyodide({ indexURL: PYODIDE_URL });
  py.FS.mkdirTree("/app/rnmap");
  for (const f of RNMAP_FILES) py.FS.writeFile("/app/rnmap/" + f, await (await fetch(MAPPING + "rnmap/" + f)).text());
  for (const f of MAPPING_FILES) py.FS.writeFile("/app/" + f, await (await fetch(MAPPING + f)).text());
  // Pyodide has its own small file system in memory: each Python file is fetched and written into it
  for (const f of SHARED_FILES) py.FS.writeFile("/app/" + f, await (await fetch(SHARED + f)).text());
  // the demo robot's transport and the letters dialect (Software/Links/, proposal 0041), each in its folder
  for (const f of LINKS_FILES) {
    py.FS.mkdirTree("/Links/" + f.split("/").slice(0, -1).join("/"));
    py.FS.writeFile("/Links/" + f, await (await fetch(LINKS + f)).text());
  }
  py.FS.writeFile("/app/app.py", await (await fetch("app.py")).text());
  py.runPython("import sys; sys.path.insert(0, '/app'); import app");
  appReady = true;
  $("pyStatus").textContent = "Python: ready (the same mapping code as the PC)";
  await fillStageMenu();
  document.dispatchEvent(new Event("stagesready"));      // Probe passes the demo robot's variant to the probe
  return py;
}

/** File lists already in the page's Python ("robots:<robot>" for the maker's, "sensors:<robot>"). */
const makerLoaded = new Set();
/** Fetch one of maker-files.json's lists into Pyodide's file system under /repo, once (the hosted copy).
 *  @param {"robots" | "sensors"} which @param {string} robot @param {string} what */
async function loadFiles(which, robot, what) {
  if (makerLoaded.has(which + ":" + robot)) return;
  const list = ((await (await fetch("maker-files.json", { cache: "no-store" })).json())[which] || {})[robot];
  if (!list) throw new Error(`${robot} has no ${what} on the hosted copy (maker-files.json)`);
  await waitFor(`Loading ${robot}'s ${what} (${list.length} files)`, async () => {
    for (const f of /** @type {string[]} */ (list)) {
      py.FS.mkdirTree("/repo/" + f.split("/").slice(0, -1).join("/"));
      py.FS.writeFile("/repo/" + f, new Uint8Array(await (await fetch("../../" + f)).arrayBuffer()));
    }
  });
  makerLoaded.add(which + ":" + robot);
}

/** A variant's sensors on the hosted copy (proposal 0105 step 7): Software/robots.py Robot.sensors, run in the page's
 *  Python on the files it reads (maker-files.json "sensors"), as serve.py gives them in the robot's summary.
 *  @param {string} robot @param {string} variant @returns {Promise<any[]>} */
export async function sensorsInPage(robot, variant) {
  await loadPython();
  await loadFiles("sensors", robot, "sensor list");
  py.globals.set("SROBOT", robot); py.globals.set("SVAR", variant || "");
  return JSON.parse(py.runPython(`
import sys, json
if "/repo/Software" not in sys.path:
    sys.path.insert(0, "/repo/Software")
import robots
json.dumps(robots.robot(SROBOT).sensors(SVAR or None))
`));
}

/** The program maker in the page, on the hosted copy (proposal 0096, Decision 0052): the same Python as serve.py runs,
 *  its files (maker-files.json, made by Software/Programming/maker_files.py) fetched into Pyodide's file system under
 *  /repo once per robot. what: "list" -> {wanted, made_for}; a program's name -> the made program
 *  ({name, variant, text, made_from, check, ok, file, same}). Nothing is written: the page can't write the project's files.
 *  @param {string} robot @param {string} variant @param {string} what @returns {Promise<any>} */
export async function makeInPage(robot, variant, what) {
  await loadPython();
  await loadFiles("robots", robot, "program maker");
  py.globals.set("MROBOT", robot); py.globals.set("MVAR", variant || ""); py.globals.set("MWHAT", what);
  return JSON.parse(py.runPython(`
import sys, json
for _p in ("/repo/Software/Programming", "/repo/Software"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import programs
_pr = programs.Programs(MROBOT, MVAR or None)
json.dumps({"wanted": _pr.wanted(), "made_for": _pr._plan(), "variant": _pr.variant} if MWHAT == "list" else _pr.make(MWHAT))
`));
}

/** What the demo robot can be fitted with, for the robot chosen on the top bar (app.variants_json: its variants, or a
 * profile with no robot folder's kind's demo robot's). @returns {any} */
export function loadVariantCfg() {
  const kind = (state.get().robot.profile && state.get().robot.profile.kind) || "";
  py.globals.set("RFILE", state.get().robot.file); py.globals.set("RKIND", kind);
  variantCfg = JSON.parse(py.runPython("app.variants_json(RFILE, RKIND)"));
  return variantCfg;
}
/** The fit (JSON text) the demo robot is fitted with now: the variant picked in the menu, "" if none. */
export function chosenFit() {
  const v = state.get().stage;
  if (!py || !appReady || !v) return "";
  py.globals.set("RFILE", state.get().robot.file); py.globals.set("RKIND", (state.get().robot.profile && state.get().robot.profile.kind) || ""); py.globals.set("RVAR", v);
  return py.runPython("app.fit_json(RFILE, RKIND, RVAR)");
}

/** The "Simulated sensors" menu: the variants of the chosen robot (proposal 0079), or, for a profile with no robot
 * folder, of its kind's demo robot, each fitted as its add-ons say (fits.json, proposal 0091); the option's value is
 * the variant's id. One the demo robot can't speak (it reads sonar or IR) is shown but off, saying why. It follows
 * the variant chosen on the robot's project page.
 * @returns {Promise<boolean>} whether the menu's value changed */
export async function fillStageMenu() {
  if (!py || !appReady) return false;                   // loadPython fills it once app.py is in
  const cfg = loadVariantCfg();
  const was = $("stageSel").value;
  const sensors = (/** @type {any} */ v) => v.sensors.length ? v.sensors.map((/** @type {any} */ x) => x.name).join(", ") : "touch only";
  $("stageSel").innerHTML = cfg.variants.length ? cfg.variants.map((/** @type {any} */ v) => v.demo
    ? `<option value="${esc(v.id)}">${esc(`${v.name}: ${sensors(v)}`)}</option>`
    : `<option value="" disabled>${esc(`${v.name}: the demo robot can't simulate it (${v.why})`)}</option>`).join("")
    : `<option value="" disabled>${esc("no simulated variants for this robot")}</option>`;
  const mine = cfg.variants.find((/** @type {any} */ v) => v.id === state.get().variant.id && v.demo);
  if (mine) pickIfThere($("stageSel"), mine.id);
  else { pickIfThere($("stageSel"), state.get().stage); pickIfThere($("stageSel"), was); }   // as it was, else as last time
  if (!$("stageSel").value) {                           // else its main one, or the first the demo robot can speak
    const first = cfg.variants.find((/** @type {any} */ v) => v.main && v.demo) || cfg.variants.find((/** @type {any} */ v) => v.demo);
    if (first) pickIfThere($("stageSel"), first.id);
  }
  state.set({ stage: $("stageSel").value });           // the menu's pick is the choice (the map follows if it changed)
  return $("stageSel").value !== was;
}
// another robot, or another of its variants: the menu offers its variants (and the map follows, as from the menu)
const followVariant = async () => { await fillStageMenu(); };
state.on("robot", followVariant);
state.on("variant", followVariant);

/** A new mapping session (an empty map) from the choices above. @param {boolean} [quiet] no log line (a preview) */
export async function newSession(quiet) {
  await loadPython();
  await waitFor("Making the map", makeSession(quiet));
  updateButtons();                                     // the new pad's buttons, and Connect for a robot that doesn't map
}
/** @param {boolean} [quiet] */
async function makeSession(quiet) {
  const prof = await configText("robots", state.get().robot.file);
  if (!mapsRobot(prof)) {                             // an arm (or a car not set up yet): no map, no moves
    session = null;
    const name = parseJsonc(prof).name;
    noMapReason = noMapping(name);
    $("pad").innerHTML = ""; $("extraMoves").innerHTML = `<p class="muted">${esc(noMapping(name))}</p>`;
    $("mapimg").removeAttribute("src"); $("mapWait").hidden = false;
    $("mapWait").className = "muted"; $("mapWait").textContent = noMapping(name);
    return;
  }
  noMapReason = "";
  $("mapWait").className = "loading";
  const arena = await configText("arenas", state.get().arena);
  const fit = state.get().link === "demo" ? chosenFit() : "";
  sessionVariant = fit ? JSON.parse(fit).moves || "" : "";
  py.globals.set("PROF", prof); py.globals.set("ARENA", arena); py.globals.set("FIT", fit);
  const mode = state.get().run;
  session = py.runPython(`app.Session(PROF, ARENA, FIT, ${+state.get().look}, ${mode ? `"${mode}"` : "None"})`);
  if (mode && !quiet) log(mode === "route" ? "Route mode: following the arena's route, then exploring, then home."
                                     : "Find mode: finding its own way to the arena's finish, then exploring, then home.");
  buildPad(parseJsonc(session.moves_json()));
  drawMap(); showStatus();
}

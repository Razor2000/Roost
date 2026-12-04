// @ts-check
// The Robot Control Room: the Model tab's Live view (proposal 0054). The robot as well as the project
// can draw it today: its URDF in the 3D view (urdf-viewer.html) once it has one, else its body drawing
// (its body.json, Software/body.py) as a stick figure with dials (drawBody in Robot-Probe/outlines.js,
// shared with the probe), else its kind's outline. Each is labelled with what it is.
//
// It moves as the robot is told (js/told.js): every letter the app's link sends ("linksent", from
// js/link.js) and every servo the probe sets, reads or switches off (its {probe: ...} messages). What
// the robot reads back is drawn solid beside the told pose. It listens only: it sends nothing.
// Beside it, Sim readiness (js/readiness.js); its Measure… buttons open the Measure dialog (js/measure.js, proposal 0059).
import { $, esc, robotDir, loadFrame, MAPPING, variantDrawing } from "./util.js";
import { fetchJsonc } from "./jsonc.js";
import { session } from "./python.js";
import { ROBOBASIC, partsByChannel, poseOf, heardLetter, heardProbe } from "./told.js";
import { readiness, good, stepsFrom, STATES } from "./readiness.js";
import { measureRows, openMeasure, MEASURE_STEPS } from "./measure.js";
import { canSave } from "./store.js";
import { robotSummary, openOnStep } from "./project.js";
import { openTab } from "./tabs.js";
import "../Robot-Probe/outlines.js";
import { state } from "./state.js";

const RO = /** @type {any} */ (globalThis).RobotOutlines;
const KEEP = 50;                                 // told and read lines kept

/** The told and read poses for the body drawing, by part name, in degrees from each joint's zero. */
export const pose = { told: /** @type {Record<string, number>} */ ({}), read: /** @type {Record<string, number>} */ ({}) };
/** The same by channel, as roboBASIC values (the URDF viewer's units). @type {{told: Record<number, number>, read: Record<number, number>}} */
const raw = { told: {}, read: {} };
/** The lines under the model, newest first. @type {{text: string, cls: string}[]} */
const lines = [];

/** What's shown: the body drawing and move library loaded for this robot and variant, and its key. */
let shown = { key: "", body: /** @type {any} */ (null), library: /** @type {any[] | null} */ (null),
  fit: /** @type {{not_simulated: string[]} | null} */ (null) };
let open = false, playing = 0;

/** The body drawing of the chosen robot's variant: its variant's own (variants.json "body"), else its
 *  robot.json "paths": "body", else null (as Software/body.py's load()). */
async function loadBody() {
  const rb = state.get().robot.rb || {}, paths = rb.paths || {}, dir = robotDir();
  if (!dir) return null;
  const served = await variantDrawing(state.get().robot.folder, state.get().variant.id);   // its own, or composed (serve.py)
  if (served !== undefined) return served;
  let rel = "";
  if (paths.variants) {
    try {
      const vs = await fetchJsonc(dir + paths.variants);
      const id = state.get().variant.id || vs.main || "stock";
      if (id !== "stock") { rel = ((vs.variants || {})[id] || {}).body || ""; if (!rel) return null; }
    } catch (e) { /* no variants file: the robot's own drawing */ }
  }
  rel = rel || paths.body || "";
  if (!rel) return null;
  try { return await fetchJsonc(dir + rel); } catch (e) { return null; }
}
/** The robot's move library (its moves.json "moves"), or null if it has none. */
async function loadLibrary() {
  const rb = state.get().robot.rb || {}, dir = robotDir();
  if (!dir || !(rb.paths && rb.paths.library)) return null;
  try { return (await (await fetch(dir + rb.paths.library)).json()).moves || null; } catch (e) { return null; }
}
/** The variant's fit (Software/Mapping/fits.json, proposal 0091), or null if the simulator has none for the robot.
 *  Its variant: the chosen one, else the robot's main one. */
async function loadFit() {
  try {
    const d = await fetchJsonc(MAPPING + "fits.json");
    const r = Object.values(d.robots || {}).find((/** @type {any} */ x) => x.robot === state.get().robot.folder);
    const v = r && r.variants[state.get().variant.id || r.main];
    return v ? v.fit : null;
  } catch (e) { return null; }
}
/** Load what this robot and variant need, once. */
async function ready() {
  const key = state.get().robot.rb ? `${state.get().robot.folder}|${state.get().variant.id}` : "";   // not cached until the robot's robot.json is in
  if (!key || shown.key !== key) shown = { key, body: await loadBody(), library: await loadLibrary(), fit: await loadFit() };
}
const hasUrdf = () => !!(state.get().robot.rb && state.get().robot.rb.paths && state.get().robot.rb.paths.urdf);

/** Draw the body (or the outline) in each of its views, with the poses. */
function drawPose() {
  const b = shown.body, kind = (state.get().robot.profile && state.get().robot.profile.kind) || "free";
  const views = b ? Object.keys(b.views || { main: 1 }) : ["main"];
  $("modelBody").innerHTML = views.map(v => RO.drawBody(b, v, { told: pose.told, read: pose.read, kind,
    photo: b && b.views && b.views[v] && b.views[v].photo ? robotDir() + b.views[v].photo : "" })).join("");
  // its key (every diagram has one: Coding-Standards.md), for the main view's marks, under the views
  $("modelKey").innerHTML = RO.keyHTML(RO.bodyKey(b, "main", { told: pose.told, read: pose.read }));
}
/** The told pose to the 3D view, as roboBASIC values by channel (its setFrame's). */
function sendPose() {
  const fr = /** @type {HTMLIFrameElement} */ ($("modelUrdf"));
  if (fr.contentWindow && Object.keys(raw.told).length) fr.contentWindow.postMessage({ pose: raw.told }, location.origin);
}
function drawLines() {
  const real = state.get().link !== "demo";
  $("modelLines").innerHTML = (lines.length ? lines.map(l => `<div class="${l.cls}">${esc(l.text)}</div>`).join("")
    : `<div class="muted">Nothing sent yet. Send a move (Drive on Control, Move library) or jog a servo in Probe, and it's drawn here.</div>`);
  $("modelTold").textContent = real ? "On Real: told, not measured; what it reads back is drawn solid." :
    "On Sim: what the demo robot is told; what it reads back is drawn solid.";
}
/** Redraw whatever is shown with the poses as they are now. */
function redraw() {
  if (!open) return;
  if (hasUrdf()) sendPose(); else drawPose();
  drawLines();
}
/** @param {string} text @param {string} [cls] */
function addLine(text, cls = "") { lines.unshift({ text, cls }); lines.length = Math.min(lines.length, KEEP); }

/** Set channels' values (in their units), told or read, and the poses from them.
 *  @param {"told" | "read"} which @param {Record<number, number>} values @param {{centre: number, perDeg: number}} units */
function setValues(which, values, units) {
  for (const [c, v] of Object.entries(values)) raw[which][+c] = ROBOBASIC.centre + (v - units.centre) / units.perDeg;
  Object.assign(pose[which], poseOf(shown.body, values, units));
}

// a letter on the app's link: its move's frames, played over its time
document.addEventListener("linksent", async e => {
  await ready();
  const h = heardLetter(/** @type {CustomEvent} */ (e).detail, session ? JSON.parse(session.moves_json()) : {}, shown.library);
  addLine(h.line + (h.why ? `  (not shown: ${h.why})` : ""), h.why ? "muted" : "");
  const run = ++playing;
  if (!h.poses) { redraw(); return; }
  const step = 1000 * (h.seconds || 0) / h.poses.length;
  for (const values of h.poses) {
    if (run !== playing) return;                  // another move started
    setValues("told", values, ROBOBASIC);
    redraw();
    await new Promise(r => setTimeout(r, Math.max(60, step)));
  }
});
// the probe: a servo set, read or switched off
window.addEventListener("message", async e => {
  const m = e.origin === location.origin && e.data && ["told", "read", "off"].includes(e.data.probe) ? e.data : null;   // not its "ready"
  if (!m || (m.robot && m.robot !== state.get().robot.name)) return;
  await ready();
  const h = heardProbe(m, partsByChannel(shown.body));
  addLine(h.line, h.read ? "read" : "");
  if (h.told) setValues("told", h.told, h.units);
  if (h.read) setValues("read", h.read, h.units);
  if (h.off) {                                     // switched off: limp, so nothing told or read any more
    const byCh = partsByChannel(shown.body);
    for (const c of h.off) { delete raw.told[c]; delete raw.read[c]; if (byCh[c]) { delete pose.told[byCh[c]]; delete pose.read[byCh[c]]; } }
  }
  redraw();
});

/** The stage whose steps are ringed (openOnReadiness), until the tab is next opened by its name. */
let ring = "", ringNext = false;
/** Open Model with the Sim readiness steps that depend on a stage ringed (the project page's link).
 *  The ring stays for this opening only. @param {string} stage */
export function openOnReadiness(stage) { ring = stage; ringNext = true; openTab("model"); }

/** The Sim readiness steps of the chosen robot's variant, for the project page's link (it can't import
 *  this module at load: model.js imports project.js). @param {any} robot readRobot's result */
export async function readinessSteps(robot) {
  await ready();
  return state.get().robot.rb ? readiness(state.get().robot.rb, shown.body, shown.library, robot.steps, shown.fit) : [];
}

/** The chosen robot's variant's body drawing (null if it has none), for the project page's gate and
 *  its Measure actions (proposal 0061). */
export async function variantBody() {
  await ready();
  return shown.body;
}
/** Read the body drawing again next time (after the Measure dialog saved it). */
export function forgetBody() { shown.key = ""; }

/** Sim readiness: each step a button opening the page that does it, the one at the robot's stage now ringed. */
async function drawReadiness() {
  const box = $("modelReady");
  if (!state.get().robot.folder || !state.get().robot.rb) { box.innerHTML = `<p class="muted">A profile with no robot folder has no Sim readiness.</p>`; return; }
  let robot;
  try { robot = await robotSummary(); }
  catch (e) { box.innerHTML = `<p class="msg bad">Couldn't read its stages: ${esc(String(/** @type {Error} */ (e).message || e))}</p>`; return; }
  const steps = readiness(state.get().robot.rb, shown.body, shown.library, robot.steps, shown.fit);
  const ringed = ring ? stepsFrom(steps, ring) : [];
  const nowAt = steps.find(s => s.stage === robot.now && s.state !== "ready" && s.state !== "later");
  box.innerHTML = `<p class="muted">${good(steps) ? "<b>Good:</b> its simulations can be trusted for Use it and beyond."
      : "What makes its simulations trustworthy, in order: ✔ ready, ◐ measured by hand or from a document (its stage still to check it), ~ a guess until its stage is robot-tested, ✗ missing, ○ optional, ░ not built yet. <b>Measure…</b> says what to measure and takes the numbers."}
      For the ${esc(((robot.variants || {})[robot.variant] || {}).name || robot.variant)} variant.</p>
    <div class="readysteps">${steps.map(s => {
      const stage = robot.steps.find((/** @type {any} */ x) => x.key === s.stage);
      return `<button class="${s.state}${s === nowAt || ringed.includes(s) ? " now" : ""}" data-page="${esc(s.page)}" data-stage="${esc(s.stage)}"
        title="${esc(s.name)}: ${esc(s.why)}${stage ? ` (stage ${esc(stage.n)}, ${esc(stage.name)})` : ""}. Opens ${s.page === "robot" ? "its stage on the project page" : "its page"}.">
        <span class="mk">${STATES[s.state]}</span><span>${esc(s.name)}<small>${esc(s.why)}</small></span></button>${
        shown.body && MEASURE_STEPS.includes(s.key) ? `<button class="measure" data-measure="${esc(s.key)}" data-name="${esc(s.name)}"
          title="Every value the stages enter on one page (its overall size, weight, lengths, power and zeros), coloured by where each came from: says exactly what to measure, and takes the numbers (proposals 0059 and 0061)">${
          measureRows(shown.body, s.key).length ? "Measure…" : "Check measurements…"}</button>` : ""}`;
    }).join("")}</div>`;
  const variant = robot.variant || state.get().variant.id || "stock";
  box.querySelectorAll("button[data-measure]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = async () => {
    const d = /** @type {HTMLElement} */ (b).dataset;
    openMeasure({ step: d.measure || "", stepName: d.name || "", variant, body: shown.body, saving: await canSave(),
      onSaved: () => { shown.key = ""; showModel(); } });            // read the drawing again: Sim readiness redraws
  });
  box.querySelectorAll("button[data-page]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    const d = /** @type {HTMLElement} */ (b).dataset;
    if (d.page === "robot") openOnStep(d.stage || ""); else openTab(d.page || "robot");
  });
}

/** Show the chosen robot in the Live view: its URDF, its body drawing, or its kind's outline. */
export async function showModel() {
  await ready();
  drawReadiness();
  const fr = /** @type {HTMLIFrameElement} */ ($("modelUrdf")), b = shown.body;
  if (hasUrdf()) {                              // the 3D view: its URDF (meshes where there are, blocks for the rest)
    $("modelWhich").textContent = "· The model (its URDF)";
    $("modelBody").innerHTML = "";
    $("modelKey").innerHTML = "";                // the 3D view's colours are its own (its Colours box)
    fr.style.display = "";
    const want = (fr.dataset.src || "") + "?robot=" + encodeURIComponent(state.get().robot.folder) + (state.get().variant.id ? "&variant=" + encodeURIComponent(state.get().variant.id) : "") + "&live=1";
    if (!fr.src.endsWith(want.replace("..", ""))) { loadFrame(fr, want, "the robot model"); fr.addEventListener("load", sendPose, { once: true }); }
    $("modelNote").innerHTML = "Its 3D model, from its URDF, posed as it's told.";
  } else {
    fr.style.display = "none";
    if (fr.getAttribute("src")) fr.src = "about:blank";
    $("modelWhich").textContent = b ? "· The body drawing" : "· Its kind's outline: not this robot yet";
    $("modelNote").innerHTML = b
      ? `${esc(state.get().robot.name)}'s body drawing (its <code>body.json</code>), until it has a URDF. A joint turning in the view's
         plane swings what hangs from it; one turning out of it has a dial; one told past its range is ringed red.
         Its lengths are as Sim readiness says: measured, from a document, or guessed (<b>Measure…</b> there takes them). Hover a part for its name and channel.`
      : `${esc(state.get().robot.name)} has no body drawing yet, so this is its kind's outline, and nothing told can be drawn on it.
         Its drawing is made when it's added (proposal 0049's Add a robot page), or by hand (<code>Software/body.py</code> says how).`;
  }
  redraw();
}

state.on("tab", t => {
  open = t === "model";
  if (open) { if (!ringNext) ring = ""; ringNext = false; showModel(); }   // the ring is for the opening openOnReadiness made
});
state.on("robot", () => {           // another robot: nothing told or read yet
  for (const o of [pose.told, pose.read, raw.told, raw.read]) for (const k of Object.keys(o)) delete o[/** @type {any} */ (k)];
  lines.length = 0; playing++;
  if (open) showModel();
});
state.on("variant", () => { if (open) showModel(); });

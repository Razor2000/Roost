// @ts-check
// The Robot Control Room: the edit dialogs: stages, robot profiles, arenas (plan and 3D).
import { $, $$, esc, log, MAPPING, waitFor, loadingHTML, breathe, loadFrame, mapsRobot, noMapping, recall, keyboardClick, onPress } from "./util.js";
import { state } from "./state.js";
import { py, loadPython, loadVariantCfg, chosenFit, variantCfg } from "./python.js";
import { link } from "./link.js";
import { parseJsonc, fetchJsonc, hasComments } from "./jsonc.js";   // profiles and arenas may carry // comments
import { Arena3D } from "./arena3d.js";
import "../key.js";                       // DiagramKey: the plan's and the 3D view's keys
import { openStore, keep, forget, kept, canSave, lasting } from "./store.js";
import { openTab, openViewer } from "./tabs.js";
import { freshness, find, isOut, badge, rerun } from "./fresh.js";
import { loadWiring, showWiring, forgetShown } from "./wiring.js";
import { robotEntries } from "./robotlist.js";
import { choosable, robotOrder } from "./choices.js";   // the same robots Home's guided start offers
import { showStages } from "./stagesedit.js";        // the robot's own stages, in its ✎ dialog        // each robot folder's paths, from its robot.json

// ---------------------------------------------------------------- edit dialogs: stages, robots, arenas
/** The stages' simulated results: the chosen robot's map rows in arenas E and E+ (Software/Mapping/results/arenas/,
 * proposal 0079): its variants', once run. @type {any} */
let stageResults = null;
const STAGE_ARENAS = ["arena_e", "arena_e_plus"];
/** The chosen robot's profile, as the results name it (robonova1). */
const stageRobot = () => state.get().robot.file.replace(/\.json$/, "");
/** @type {{robots: Record<string, string>, arenas: Record<string, string>}} */
const edits = { robots: {}, arenas: {} };            // file -> your JSON text (kept in this browser), used by new sessions
let saving = false;                                  // can this copy write to the project (serve.py on this PC)?
export async function configText(kind, file) {
  if (edits[kind][file] != null) return edits[kind][file];
  const entry = (kind === "robots" ? robotIndex : arenaIndex).find(i => i.file === file);
  const r = await fetch(MAPPING + kind + "/" + (entry && entry.path || file));   // a robot's own profile: in its folder
  if (!r.ok) throw new Error(`Couldn't read ${kind}/${file} (${r.status}): has it been moved or deleted?`);
  return await r.text();
}
$$("dialog [data-close]").forEach(b => b.onclick = () => b.closest("dialog").close());
$$("dialog").forEach(d => d.addEventListener("click", e => { if (e.target === d) d.close(); }));
/** The stages' rows, per arena: {arena_e: {"6": row, ...}, ...}, from the arenas' tables. */
async function loadStageResults() {
  /** @param {string} f */
  const read = f => fetch(MAPPING + "results/" + f, { cache: "no-cache" }).then(r => r.ok ? r.json() : null).catch(() => null);
  const out = { written: "", runs: 0, arenas: {}, from: [] };
  for (const a of STAGE_ARENAS) {
    const t = await read("arenas/" + a + ".json");
    for (const x of t ? t.rows : []) if (x.robot === stageRobot() && x.mode === "map" && (x.max_moves || 800) === 800) {
      if (x.variant && !x.whatif) (out.arenas[a] ??= {})[x.variant] = x;
      out.runs ||= x.runs; out.written = t.written > out.written ? t.written : out.written;
      if (!out.from.includes("the arenas' tables")) out.from.push("the arenas' tables");
    }
  }
  return out;
}
/** Where the stages' results are kept, for Up to date?: the two arenas' tables. */
const stageFreshItems = (/** @type {any} */ f) => STAGE_ARENAS.map(a => find(f, "arena", a)).filter(Boolean);

// ---- stages
$("stageEdit").onclick = async () => {
  $("stageDlg").showModal();
  if (!py) { $("stageNow").innerHTML = loadingHTML("Waiting for Python…"); await loadPython(); }
  if (!stageResults || stageResults.robot !== stageRobot()) { $("stageNow").innerHTML = loadingHTML("Reading the stages' results…");
    stageResults = await waitFor("Reading the stages' results", loadStageResults()); stageResults.robot = stageRobot(); }
  renderStages();
  const items = stageFreshItems(await freshness()), out = items.filter(i => isOut(i) && !i.queued);
  const it = out[0] || items[0];
  $("stageFresh").innerHTML = it ? `${badge(it)} ${out.length ? `<span class="muted">${esc(out.flatMap(i => i.reasons).join("; "))}</span>
    <button id="stageRerun">↻ Rerun now</button>` : ""}` : "";
  onPress($("stageRerun"), async () => {
    try {
      const said = [];
      for (const i of out) said.push(await rerun(i.kind, i.name));
      $("stageFresh").textContent = said.join("; ") + ": the table updates when it's done (Experiments tab)."; stageResults = null;
    } catch (e) { $("stageFresh").textContent = e.message; }
  });
};
function renderStages() {
  const cfg = loadVariantCfg();
  const rE = stageResults.arenas.arena_e || {}, rP = stageResults.arenas.arena_e_plus || {};
  const res = (r, k) => r[k] && r[k].runs ? `${Math.round(r[k].coverage * 100)} % / ${Math.round(r[k].home_cm)} cm` : "–";
  const cur = cfg.variants.find((/** @type {any} */ v) => v.id === state.get().stage);
  const what = (/** @type {any} */ v) => v.sensors.length ? v.sensors.map((/** @type {any} */ x) => esc(x.name) + (x.readings > 1 ? ` (${x.readings} readings)` : "")).join(", ") : "touch only";
  // the demo robot is fitted with a variant of the chosen robot, worked out from its add-ons (fits.json: proposal 0091); a profile with
  // no robot folder runs its kind's demo robot's
  $("stageNow").innerHTML = cur ? `<h2>Chosen: ${esc(cur.name)}</h2><p><b>${what(cur)}</b></p>
    <p><span class="tag">heading ${esc(cur.heading || "none")}</span> <span class="tag">position fix ${esc(cur.fix || "none")}</span>
    <span class="tag">moves ${esc(cur.moves || "")}</span>${cur.not_simulated.length ? ` <span class="tag">not simulated: ${esc(cur.not_simulated.join(", "))}</span>` : ""}</p>
    <p class="muted">Simulated, ${stageResults.runs || "?"} runs (${esc(stageResults.from.join(" and ") || "not run yet")}${stageResults.written ? ", " + esc(stageResults.written) : ""}): arena E ${res(rE, cur.id)};
      arena E+ ${res(rP, cur.id)} (coverage / distance from the start at the end). <span id="stageFresh"></span></p>`
    : "<p class='muted'>No variant chosen.</p>";
  $("stageTable").querySelector("tbody").innerHTML = cfg.variants.map((/** @type {any} */ v) => `<tr data-stage="${esc(v.id)}" class="${v.id === state.get().stage ? "sel" : ""}" ${v.demo ? 'style="cursor:pointer"' : ""}>
    <td><b>${esc(v.name)}</b>${v.main ? ' <span class="muted">(main)</span>' : ""}</td><td>${what(v)}</td><td>${esc(v.heading || "none")}</td><td>${esc(v.fix || "none")}</td><td>${esc(v.moves || "")}</td>
    <td>${res(rE, v.id)}</td><td>${res(rP, v.id)}</td><td>${v.demo ? '<span class="tag ok">demo</span>' : `<span class="muted">${esc(v.why)}</span>`}</td></tr>`).join("");
  $("stageTable").querySelectorAll("tr[data-stage]").forEach((/** @type {HTMLElement} */ tr) => tr.onclick = () => {
    const v = cfg.variants.find((/** @type {any} */ x) => x.id === tr.dataset.stage);
    if (!v.demo || $("stageSel").disabled) return;
    state.set({ stage: v.id }); renderStages();          // the menu and the map follow (js/state.js)
  });
  keyboardClick($("stageTable").querySelectorAll("tr[data-stage][style]"));   // the demo variants: the ones that can be picked
  $("sensorList").innerHTML = cur && cur.sensors.length ? "<table><tr><th>Sensor</th><th>Beam</th><th>Range</th><th>Readings per stop</th><th>Height</th><th>Time</th></tr>" +
    cur.sensors.map((/** @type {any} */ s) => `<tr><td>${esc(s.name)}</td><td>${s.type === "cone" ? `cone ±${s.half}°` : "narrow ray"}</td><td>${(s.min * 100).toFixed(0)}-${(s.max * 100).toFixed(0)} cm</td>
       <td>${s.readings}${s.readings > 1 ? ` (${s.pan_from}° to ${s.pan_to}°)` : ""}</td><td>${s.height === null ? "all" : (s.height * 100).toFixed(0) + " cm"}</td><td>${s.scan_s} s</td></tr>`).join("") + "</table>"
    : "<p class='muted'>Touch only: no distance sensor.</p>";
  $("headingList").innerHTML = "<table><tr><th>Heading</th><th>Noise</th><th>Bias</th><th>Drift per move</th></tr>" +
    Object.entries(cfg.heading).map(([k, h]) => h ? `<tr><td>${k}</td><td>±${h.sigma}°</td><td>up to ${h.bias}°</td><td>${h.drift}°</td></tr>` : `<tr><td>${k}</td><td colspan=3>none: heading from adding up turns</td></tr>`).join("") +
    "</table><table style='margin-top:10px'><tr><th>Position fix</th><th>Accuracy</th><th>Heading too</th></tr>" +
    Object.entries(cfg.fixes).map(([k, f]) => f ? `<tr><td>${k}</td><td>±${(f.sigma * 100).toFixed(0)} cm, every ${f.every} move</td><td>${f.heading ? "±" + f.heading + "°" : "no"}</td></tr>` : `<tr><td>${k}</td><td colspan=2>none</td></tr>`).join("") + "</table>";
}

// ---- robots and arenas: view, edit, check, use, save
const KIND = {
  robots: { sel: "", dlg: "robotDlg", pick: "cfgRobotSel", text: "robotText", file: "robotFile", msg: "robotMsg",
            check: "validate_profile", draw: t => { const p = parseJsonc(t), entry = indexOf("robots").find(i => i.file === $("cfgRobotSel").value);
              drawRobot(p); showWiring($("wiringCard"), $("cfgRobotSel").value, entry, p); showStages($("stagesCard"), entry); } },
  arenas: { sel: "arenaSel", dlg: "arenaDlg", pick: "cfgArenaSel", text: "arenaText", file: "arenaFile", msg: "arenaMsg",
            check: "validate_arena", draw: t => drawArena(parseJsonc(t)) },
};
/** The project's files, then yours that aren't in the project. @param {string} kind */
const indexOf = kind => {
  const project = kind === "robots" ? robotIndex : arenaIndex;
  const mine = Object.keys(edits[kind]).filter(f => !project.some(i => i.file === f)).map(f => {
    let name = f; try { name = parseJsonc(edits[kind][f]).name || f; } catch (e) {}
    return { file: f, name, mine: true };
  });
  return [...project, ...mine];
};
function say(kind, text, ok) { const el = $(KIND[kind].msg); el.textContent = text; el.className = "msg " + (ok ? "ok" : ok === false ? "bad" : "muted"); }
function fillSelects(kind) {
  const k = KIND[kind], label = i => esc(i.name) + (i.mine ? " (yours)" : edits[kind][i.file] != null ? " (edited)" : "");
  const opt = i => `<option value="${esc(i.file)}">${label(i)}</option>`;
  for (const id of [k.sel, k.pick].filter(Boolean)) {   // the robot has no picker: the state holds it (proposal 0075)
    const v = $(id).value;
    $(id).innerHTML = indexOf(kind).map(opt).join("");
    if (v) $(id).value = v;
  }
}
/** The file chosen for a kind: the robot's profile (the state), or the arena picker's. @param {string} kind */
const pickedFile = kind => kind === "robots" ? state.get().robot.file : state.get().arena;
/** Choose a kind's file: the robot through chooseRobot, the arena in the state. @param {string} kind @param {string} file */
function usePicked(kind, file) {
  if (kind === "robots") chooseRobot(file);
  else state.set({ arena: file });
}
/** The robots the link can have (js/choices.js, as Home's guided start offers them): on a real link
 * the examples are off, and one chosen before gives way to the first real robot.
 * @param {boolean} [tell] say so, and let the rest of the page follow (not while loading the lists) */
export function limitRobots(tell = true) {
  const linkTo = state.get().link, entries = robotOrder(indexOf("robots"));
  const now = entries.find(i => i.file === state.get().robot.file);
  if (!now || choosable(now, linkTo)) return;
  const first = entries.find(i => choosable(i, linkTo));
  if (!first) return;
  if (tell) log(`${now.name} is an example, for the demo robot only: ${first.name} chosen for the real link.`);
  chooseRobot(first.file);
}
async function openEditor(kind) {
  const k = KIND[kind];
  fillSelects(kind);
  $(k.pick).value = pickedFile(kind);
  $(k.dlg).showModal();
  await loadInto(kind);
}
async function loadInto(kind) {
  const k = KIND[kind], file = $(k.pick).value;
  if (kind === "robots") forgetShown();
  if (kind === "arenas") showArenaResults(file);
  $(k.text).value = "";
  $(k.text).placeholder = "Loading…";
  $(k.text).value = await waitFor("Reading " + file, configText(kind, file));
  $(k.file).value = file;
  say(kind, edits[kind][file] != null ? `Yours, kept in this browser${saving ? " (not saved to the project)" : ""}.` : "", null);
  redraw(kind);
}
function redraw(kind) {
  try { KIND[kind].draw($(KIND[kind].text).value); return true; }
  catch (e) { say(kind, "Not valid JSON yet: " + e.message, false); return false; }
}
async function checkText(kind) {
  const k = KIND[kind];
  if (!redraw(kind)) return false;
  $(k.msg).className = "msg"; $(k.msg).innerHTML = loadingHTML("Checking…");
  await loadPython();
  await breathe();
  py.globals.set("TEXT", $(k.text).value);
  const r = JSON.parse(await waitFor("Checking it", async () => py.runPython(`app.${k.check}(TEXT)`)));
  say(kind, r.ok ? "OK. " + r.summary : "Problems:\n• " + r.errors.join("\n• "), r.ok);
  return r.ok;
}
async function applyText(kind) {
  const k = KIND[kind];
  if (!(await checkText(kind))) return;
  const file = fileName(kind);
  if (!file) return;
  edits[kind][file] = $(k.text).value;
  await keep(kind, file, $(k.text).value);
  fillSelects(kind);
  $(k.pick).value = file; usePicked(kind, file);
  say(kind, `Kept as ${file}${lasting ? " in this browser (it stays after you close the page)" : " for this visit only: this browser won't store it, so Download it"}` +
    `. The next connection (or New map) uses it.${saving ? " Not saved to the project yet." : ""}`, true);
}
/** The file name in the dialog, checked. @param {string} kind */
function fileName(kind) {
  const file = $(KIND[kind].file).value.trim().toLowerCase();
  if (/^[a-z0-9][a-z0-9_-]{0,60}\.json$/.test(file) && file !== "index.json") return file;
  say(kind, "File name: lower-case letters, digits, - and _, ending .json.", false);
  return "";
}
/** Read a robot or arena from your device into the dialog. @param {string} kind @param {File} f */
async function openFile(kind, f) {
  const k = KIND[kind];
  if (f.size > 1_000_000) { say(kind, `${f.name} is too big for a robot or arena file.`, false); return; }
  $(k.text).value = await f.text();
  $(k.file).value = f.name.toLowerCase().replace(/[^a-z0-9_.-]/g, "_");
  if (await checkText(kind)) say(kind, `Opened ${f.name} from your device. Press Keep to use it (it stays in this browser).`, true);
}
async function saveText(kind) {
  const k = KIND[kind], file = fileName(kind);
  if (!file || !(await checkText(kind))) return;
  const typed = $(k.text).value;                     // with // comments: saved as typed, so they're kept
  const text = hasComments(typed) ? typed : JSON.stringify(parseJsonc(typed), null, 2);
  if (indexOf(kind).some(i => i.file === file) && !confirm(`Replace ${kind}/${file} in the project?`)) return;
  let r;
  try { r = await fetch(`/api/save?kind=${kind}&file=${encodeURIComponent(file)}`, { method: "POST", body: text }); }
  catch (e) { r = null; }
  if (!r || r.status === 404 || r.status === 405 || r.status === 501) {
    download(file, text);
    say(kind, `This copy of the app can't write to the project (only serve.py on the PC can), so it's downloaded instead: put it in Software/Mapping/${kind}/ and list it in index.json.`, null);
    return;
  }
  const where = await r.text();
  if (!r.ok) { say(kind, "Not saved: " + where, false); return; }
  delete edits[kind][file];
  await forget(kind, file);                          // it's in the project now
  await loadIndexes();
  fillSelects(kind);
  $(k.pick).value = file; if (k.sel) $(k.sel).value = file;
  say(kind, `Saved to ${where}. Run Development/check_all.py before committing it.`, true);
  await offerRerun(kind, file.replace(/\.json$/, ""));
}
/** After saving a robot or arena: the saved results it changes, and the offer to run them again.
 * @param {string} kind "robots" or "arenas" @param {string} key the file's name without .json */
async function offerRerun(kind, key) {
  const f = await freshness(true);
  const hit = (f ? f.items : []).filter(i => (i.kind === "experiment" || i.kind === "arena") && isOut(i) && !i.queued &&
    (kind === "arenas" ? i.arenas : i.robots)?.includes(key));
  if (!hit.length) return;
  const runs = hit.reduce((t, i) => t + i.to_compute, 0);
  if (!confirm(`This changes the saved results of ${hit.map(i => i.label || i.name).join(", ")} (${runs} runs to work out again).\n\nRerun ${hit.length === 1 ? "it" : "them"} now?`)) {
    say(kind, `Saved. ${hit.length} saved result${hit.length === 1 ? " is" : "s are"} now out of date: the Experiments tab can rerun ${hit.length === 1 ? "it" : "them"}.`, null);
    return;
  }
  try { for (const i of hit) await rerun(i.kind, i.name); say(kind, `Saved; rerunning ${hit.map(i => i.label || i.name).join(", ")} (Experiments tab).`, true); }
  catch (e) { say(kind, "Saved, but couldn't queue the rerun: " + e.message, false); }
}
function download(file, text) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text + "\n"], { type: "application/json" }));
  a.download = file; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
for (const kind of ["robots", "arenas"]) {
  const k = KIND[kind], pre = kind === "robots" ? "robot" : "arena";
  $(pre + "Edit").onclick = () => openEditor(kind);
  $(k.pick).onchange = () => loadInto(kind);
  $(pre + "Check").onclick = () => checkText(kind);
  $(pre + "Apply").onclick = () => applyText(kind);
  onPress($(pre + "Save"), () => saveText(kind));
  $(pre + "Down").onclick = () => { try { const typed = $(k.text).value; download($(k.file).value || "edited.json", hasComments(typed) ? typed : JSON.stringify(parseJsonc(typed), null, 2)); } catch (e) { say(kind, e.message, false); } };
  onPress($(pre + "Revert"), async () => {
    const file = $(k.pick).value, mine = indexOf(kind).find(i => i.file === file)?.mine;
    if (edits[kind][file] == null) { say(kind, "Nothing of yours to forget: this is the project's own.", null); return; }
    if (mine && !confirm(`Forget ${file}? It's only in this browser: Download it first if you want to keep it.`)) return;
    delete edits[kind][file]; await forget(kind, file);
    fillSelects(kind);
    if (mine) { $(k.pick).value = indexOf(kind)[0].file; usePicked(kind, $(k.pick).value); }
    await loadInto(kind);
    say(kind, mine ? `Forgotten: ${file}.` : "Back to the project's own.", null);
  });
  $(pre + "Open").onchange = e => { const f = /** @type {HTMLInputElement} */ (e.target).files?.[0]; if (f) openFile(kind, f); /** @type {HTMLInputElement} */ (e.target).value = ""; };
  const dlg = $(k.dlg);                              // or drop a file onto the dialog
  dlg.addEventListener("dragover", e => { e.preventDefault(); dlg.classList.add("drop"); });
  dlg.addEventListener("dragleave", () => dlg.classList.remove("drop"));
  dlg.addEventListener("drop", e => { e.preventDefault(); dlg.classList.remove("drop"); const f = e.dataTransfer?.files?.[0]; if (f) openFile(kind, f); });
  let timer = null;
  $(k.text).oninput = () => { clearTimeout(timer); timer = setTimeout(() => { if (redraw(kind)) say(kind, "Edited (not checked yet).", null); }, 300); };
}

function drawRobot(p) {
  const moves = Object.entries(p.moves || {}).map(([n, m]) => `<tr><td><b>${esc(n)}</b></td><td>${esc(m.role)}</td><td>${m.code ? `<code>${esc(m.code)}</code>` : '<span class="tag warn">no letter yet</span>'}</td>
    <td>${m.dx ?? 0} / ${m.dy ?? 0} m</td><td>${m.dth ?? 0}°</td><td>±${m.sx ?? "–"} m, ±${m.sth ?? "–"}°</td><td>${m.time_s ?? "–"} s</td>
    <td>${m.explore === false ? "no" : "yes"}</td><td class="muted">${esc(m.source)}</td></tr>`).join("");
  // the same defaults as rnmap/profile.py: no variants = one with every move
  const pct = x => x == null ? "–" : Math.round(x * 100) + " %";
  const variants = Object.entries(p.variants || { default: {} }).map(([n, v]) => `<tr><td><b>${esc(n)}</b>${n === (p.default_variant || "default") ? ' <span class="tag">default</span>' : ""}</td>
    <td>${esc(v.description || "")}</td><td>walk ±${pct(v.walk_spread)}, turn ±${pct(v.turn_spread)}, sag ${pct(v.sag)}, veer ${v.curve_deg ?? "–"}°</td>
    <td>${esc((v.moves || Object.keys(p.moves || {})).join(", "))}</td></tr>`).join("");
  $("robotView").innerHTML = `<div class="card"><h2>${esc(p.name)}</h2>
    <p>${p.kind ? `<span class="tag">${esc(p.kind)}</span>` : ""} <span class="tag">radius ${p.radius_m} m</span>
    ${Object.entries(p.commands || {}).map(([k, v]) => `<span class="tag">${esc(k)}: <code>${esc(v)}</code></span>`).join(" ")}</p>
    <p class="muted">${esc(p.about)}</p></div>
    <div class="card" style="margin-top:12px"><h2>Moves</h2><div class="tablewrap"><table><tr><th>Move</th><th>Role</th><th>Letter</th><th>Forward / sideways</th><th>Turn</th><th>Spread</th><th>Time</th><th>Explores</th><th>Source</th></tr>${moves}</table></div></div>
    <div class="card" style="margin-top:12px"><h2>Variants (the same robot, different hardware)</h2><table><tr><th>Variant</th><th>What</th><th>Noise</th><th>Moves</th></tr>${variants}</table></div>`;
}
// ---- the arena in 3D, with a simulated run to fly along (arena3d.js)
/** @type {any} */
let a3 = null;
/** @type {any} */
let a3Run = null;
function arena3dShow(on) {
  $$("#arenaViews button").forEach(b => b.classList.toggle("primary", (b.dataset.av === "3d") === on));
  $("arenaCanvas").style.display = on ? "none" : ""; $("arena3dBox").style.display = on ? "" : "none";
  $("routeBox").style.display = on ? "none" : "";
  if (on) {
    if (!a3) { a3 = new Arena3D($("arena3d")); a3.onend = () => { $("a3Play").disabled = false; $("a3Stop").disabled = true; }; }
    try { a3.setArena(parseJsonc($("arenaText").value)); } catch (e) {}
  } else if (a3) a3.stop();
  try { arenaKey(parseJsonc($("arenaText").value)); } catch (e) { /* the text doesn't parse yet: the old key stays */ }
}
$$("#arenaViews button").forEach(b => b.onclick = () => arena3dShow(b.dataset.av === "3d"));
$("a3View").onchange = () => { a3.view = $("a3View").value; a3.cam = null; a3.draw(); };
$("a3Speed").onchange = () => { a3.speed = +$("a3Speed").value; a3.draw(); };
$("a3Stop").onclick = () => { a3.stop(); $("a3Play").disabled = false; $("a3Stop").disabled = true; };
$("a3Play").onclick = async () => {
  const arenaText = $("arenaText").value;
  $("a3Play").disabled = true;
  try {
    const key = state.get().robot.file + "|" + state.get().stage + "|" + arenaText;
    if (!a3Run || a3Run.key !== key) {
      $("a3Info").innerHTML = loadingHTML("Simulating the run (a few seconds)…");
      await loadPython();
      await breathe();                                            // let the message show
      const prof = await configText("robots", state.get().robot.file);
      if (!mapsRobot(prof)) { $("a3Info").textContent = noMapping(parseJsonc(prof).name); $("a3Play").disabled = false; return; }
      py.globals.set("PROF3", prof); py.globals.set("ARENA3", arenaText);
      const demoFit = chosenFit();
      if (!demoFit) { $("a3Info").textContent = "Choose a variant the demo robot can simulate (Simulated sensors, on the Map tab)."; $("a3Play").disabled = false; return; }
      py.globals.set("FIT3", demoFit);
      a3Run = { key, run: JSON.parse(await waitFor("Simulating the run", async () => py.runPython("app.simulate_run(PROF3, ARENA3, FIT3, 1)"))) };
      const st = a3Run.run.status, n = a3Run.run.steps.length - 1;
      $("a3Info").textContent = `${parseJsonc(prof).name}, ${a3Run.run.mode === "route" ? "in route mode" : "in map mode"}: ` +
        `${n} moves, ${st.score ? Math.round(st.score.coverage * 100) + " % mapped, " + Math.round(st.score.return_cm) + " cm from the start at the end" : ""}` +
        ` (simulated as ${$("stageSel").selectedOptions[0]?.textContent || "the chosen variant"}). Red line: where it has been; the robot turns red if it touches anything.`;
      a3.setRun(a3Run.run);
      try { arenaKey(parseJsonc($("arenaText").value)); } catch (e) { /* as above */ }
      const fit = a3.clearances().map(c => `bridge: a ${Math.round(c.gap * 100)} cm gap, the robot ${Math.round(c.robot * 100)} cm` +
        (a3Run.run.kind === "quadcopter" ? " up (flying)" : " tall") + (c.fits ? ": it fits" : ": IT DOESN'T FIT"));
      if (fit.length) $("a3Info").textContent += " " + fit.join("; ") + ".";
    }
    if ($("a3View").value === "overview") { $("a3View").value = "follow"; a3.view = "follow"; a3.cam = null; }
    $("a3Stop").disabled = false;
    a3.play(+$("a3Speed").value);
  } catch (e) { $("a3Info").textContent = "Couldn't run it: " + e.message; $("a3Play").disabled = false; }
};

// ---- the results for the arena shown: its table (Software/Mapping/results/arenas/index.json, from batch.py, proposal 0079)
/** @type {any[] | null} */
let arenasIndex = null;
/** @param {string} file the arena's file, e.g. arena_a.json */
async function showArenaResults(file) {
  const key = file.replace(/\.json$/, ""), box = $("arenaResults");
  if (!arenasIndex) {
    box.innerHTML = loadingHTML("Reading the simulated results…");
    arenasIndex = await waitFor("Reading the simulated results", fetch(MAPPING + "results/arenas/index.json", { cache: "no-cache" })
      .then(r => r.ok ? r.json() : []).catch(() => []));
  }
  if ($("cfgArenaSel").value !== file) return;       // another arena was picked meanwhile
  const table = (arenasIndex || []).find(r => r.arena === key);
  const fr = await freshness(), at = find(fr, "arena", key);
  box.innerHTML = `<h2 style="margin-top:14px">Simulated results for this arena</h2>` + (table
    ? `<table>${table ? `<tr><td><b>This arena's table</b> ${badge(at)}<div class="muted">${esc(table.robots.join(", "))}; stages
        ${esc(table.stages.join(", "))}; ${esc(table.modes.join(", "))}; ${table.rows} rows, ${table.runs} runs, ${esc(table.written)}</div>
        ${isOut(at) ? `<div class="muted">${esc(at.reasons.join("; "))}</div>` : ""}</td>
        <td><button data-result="">Show the table</button>${isOut(at) && !at.queued ? ` <button data-arerun="">↻ Rerun now</button>` : ""}</td></tr>` : ""}</table>
       <p class="muted">Each count has the range it really supports: two rows differ only if their ranges don't overlap.</p>`
    : `<p class="muted">None yet. A run in <code>${esc(key)}</code> (the Experiments tab's + New, 30 runs or more) puts its results
       here, in this arena's table (<code>Software/Mapping/results/arenas/</code>).</p>`) + watchHere(key);
  box.querySelectorAll("[data-awatch]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    const v = (/** @type {string} */ id) => /** @type {HTMLInputElement} */ ($(id)).value;
    const robot = state.get().robot.file.replace(/\.json$/, ""), seed = Math.max(1, Math.min(200, Math.round(+v("awSeed") || 1)));
    const run = [key, robot, v("awStage"), v("awMode")].map(encodeURIComponent).join("/");
    $("arenaDlg").close();
    openViewer(/** @type {HTMLElement} */ (b).dataset.awatch === "all" ? `runs=${run}/1-30/800` : `run=${run}/${seed}/800`);
  });
  box.querySelectorAll("[data-arerun]").forEach(b => onPress(/** @type {HTMLElement} */ (b), async () => {
    try { b.replaceWith(Object.assign(document.createElement("span"), { className: "muted", textContent: await rerun("arena", key) })); }
    catch (e) { b.textContent = e.message; }
  }));
  box.querySelectorAll("[data-result]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    $("arenaDlg").close();
    openTab("experiments");
    const fr = $$("#experiments iframe")[0];
    loadFrame(fr, fr.dataset.src + `?arena=${encodeURIComponent(key)}`, "the experiments");
  });
}

/** "Watch a run here": the robot chosen above, a stage and mode, one seed or 30 at once (serve.py simulates them).
 * @param {string} key the arena's file name without .json */
function watchHere(key) {
  let a = /** @type {any} */ ({});
  try { a = parseJsonc(/** @type {HTMLTextAreaElement} */ ($("arenaText")).value); } catch (e) {}
  const stages = (variantCfg ? variantCfg.variants : []).map((/** @type {any} */ v) =>   // every variant: the PC simulator runs them all, not only the demo robot's
    `<option value="${esc(v.id)}"${v.id === state.get().stage ? " selected" : ""}>${esc(v.name)}</option>`).join("");
  return `<h2 style="margin-top:14px">Watch a run here</h2>
    <div class="row"><select id="awStage" title="The variant (the sensors fitted)">${stages}</select>
      <select id="awMode"><option value="map">map</option><option value="route"${(a.route || []).length ? "" : " disabled"}>route</option>
        <option value="find"${a.finish ? "" : " disabled"}>find</option></select>
      <label class="muted">seed <input id="awSeed" type="number" min="1" max="200" value="1" style="width:70px"></label>
      <button data-awatch="one" class="primary">▶ Watch</button><button data-awatch="all">▶ All 30 at once</button></div>
    <p class="muted">The robot chosen above, in this arena as saved (an edit not saved yet isn't simulated), up to 800 moves.
      Needs the local server (<code>serve.py</code>).</p>`;
}

/** The key under the arena (every diagram has one: Coding-Standards.md): the plan's, drawn just
 *  below, or the 3D view's (Arena3D.key), only what this arena has. @param {any} a */
function arenaKey(a) {
  const D = /** @type {any} */ (globalThis).DiagramKey;
  if ($("arena3dBox").style.display !== "none") { $("arenaKey").innerHTML = D.html(Arena3D.key(a, a3Run && a3Run.run && a3Run.run.kind), "the 3D view"); return; }
  const kinds = new Set((a.zones || []).map(z => z.kind)), route = a.route || [];
  /** @type {any[]} */
  const items = [{ line: "rgba(79,179,255,0.5)", width: 1, says: "a 25 cm grid" }];
  if (a.explore_bounds) items.push({ square: "rgba(95,211,141,0.25)", says: "the area to explore" });
  if (kinds.has("rug")) items.push({ square: "rgba(170,40,60,0.6)", says: "a rug" });
  if (kinds.has("cables")) items.push({ square: "rgba(40,40,40,0.9)", says: "cables across the floor" });
  if (kinds.has("bridge")) items.push({ square: "rgba(79,179,255,0.5)", says: "a bridge: it can go under" });
  if ([...kinds].some(k => !["rug", "cables", "bridge"].includes(k))) items.push({ square: "rgba(255,213,79,0.4)", says: "another zone" });
  if ((a.boxes || []).length) items.push({ square: "#8a6a43", says: "a box" });
  items.push({ line: "#e9e4d8", width: 5, says: "a wall" },
    { svg: `<circle cx="9" cy="10" r="5" fill="#5fd38d"/><line x1="9" y1="10" x2="24" y2="10" stroke="#5fd38d" stroke-width="2.5"/>`, says: "the start, facing the way the line points" });
  if (a.finish) items.push({ ring: "#ffd54f", says: "the finish" });
  if (route.length) items.push({ svg: `<line x1="2" y1="10" x2="24" y2="10" stroke="#ffd54f" stroke-width="2" stroke-dasharray="5 4"/><circle cx="13" cy="10" r="4" fill="#ffd54f"/>`,
    says: "the route: its waypoints in order, numbered" });
  if (route.length && routeOn) items.push({ svg: `<circle cx="13" cy="10" r="8" fill="rgba(255,213,79,0.25)"/><circle cx="13" cy="10" r="4" fill="#ffd54f"/>`,
    says: `close enough to count as reached (${ROUTE_REACHED_M * 100} cm)` },
    { svg: `<circle cx="13" cy="10" r="4" fill="#ffd54f"/><circle cx="13" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-width="2"/>`, says: "the waypoint selected" });
  $("arenaKey").innerHTML = D.html(items, "the arena's plan");
}

function drawArena(a) {
  arenaKey(a);
  if (a3 && $("arena3dBox").style.display !== "none") { a3.setArena(a); }
  const cv = $("arenaCanvas"), g = cv.getContext("2d"), W = cv.width;
  const [x0, y0, x1, y1] = a.map_bounds, sc = Math.min(W / (x1 - x0), W / (y1 - y0)) * 0.95;
  const P = (x, y) => [W * 0.025 + (x - x0) * sc, W * 0.975 - (y - y0) * sc];
  g.fillStyle = "#14181d"; g.fillRect(0, 0, W, W);
  g.strokeStyle = "rgba(79,179,255,0.15)"; g.lineWidth = 1;
  for (let x = Math.ceil(x0 * 4) / 4; x <= x1; x += 0.25) { g.beginPath(); g.moveTo(...P(x, y0)); g.lineTo(...P(x, y1)); g.stroke(); }
  for (let y = Math.ceil(y0 * 4) / 4; y <= y1; y += 0.25) { g.beginPath(); g.moveTo(...P(x0, y)); g.lineTo(...P(x1, y)); g.stroke(); }
  if (a.explore_bounds) { const [ex0, ey0, ex1, ey1] = a.explore_bounds, [px, py] = P(ex0, ey1);
    g.fillStyle = "rgba(95,211,141,0.07)"; g.fillRect(px, py, (ex1 - ex0) * sc, (ey1 - ey0) * sc); }
  const ZONE = { rug: "rgba(170,40,60,0.35)", cables: "rgba(40,40,40,0.8)", bridge: "rgba(79,179,255,0.35)" };
  for (const z of a.zones || []) { const [x, y, w, h] = z.rect, [px, py] = P(x, y + h);
    g.fillStyle = ZONE[z.kind] || "rgba(255,213,79,0.25)"; g.fillRect(px, py, w * sc, h * sc); }
  g.fillStyle = "#8a6a43";
  for (const [x, y, w, h] of a.boxes || []) { const [px, py] = P(x, y + h); g.fillRect(px, py, w * sc, h * sc); }
  if (a.finish) { const [fx, fy] = P(a.finish[0], a.finish[1]);
    g.strokeStyle = "#ffd54f"; g.lineWidth = 3; g.beginPath(); g.arc(fx, fy, 9, 0, 7); g.stroke();
    g.fillStyle = "#ffd54f"; g.font = "14px system-ui"; g.fillText("finish", fx + 12, fy + 5); }
  const route = Array.isArray(a.route) ? a.route : [];
  if (route.length) {
    g.strokeStyle = "rgba(255,213,79,0.35)"; g.lineWidth = 2; g.setLineDash([3, 5]); g.beginPath();   // from the start
    g.moveTo(...P(a.start[0], a.start[1])); g.lineTo(...P(route[0][0], route[0][1])); g.stroke();
    g.strokeStyle = "#ffd54f"; g.setLineDash([6, 5]); g.beginPath();
    route.forEach(([x, y], i) => i ? g.lineTo(...P(x, y)) : g.moveTo(...P(x, y))); g.stroke(); g.setLineDash([]);
  }
  g.strokeStyle = "#e9e4d8"; g.lineWidth = 5; g.lineCap = "round";
  for (const [ax, ay, bx, by] of a.walls || []) { g.beginPath(); g.moveTo(...P(ax, ay)); g.lineTo(...P(bx, by)); g.stroke(); }
  g.strokeStyle = "#e57373"; g.lineWidth = 4; g.setLineDash([8, 6]);   // drops: an edge to fall off (proposal 0084)
  for (const [ax, ay, bx, by] of a.drops || []) { g.beginPath(); g.moveTo(...P(ax, ay)); g.lineTo(...P(bx, by)); g.stroke(); }
  g.setLineDash([]);
  const [sx, sy, sh] = a.start, [px, py] = P(sx, sy), th = sh * Math.PI / 180;
  g.fillStyle = "#5fd38d"; g.beginPath(); g.arc(px, py, 8, 0, 7); g.fill();
  g.strokeStyle = "#5fd38d"; g.lineWidth = 3; g.beginPath(); g.moveTo(px, py); g.lineTo(px + Math.cos(th) * 26, py - Math.sin(th) * 26); g.stroke();
  g.fillStyle = "#9aa4ae"; g.font = "14px system-ui"; g.fillText("start", px + 12, py + 18);
  g.fillText("25 cm grid", 10, 18);
  route.forEach(([x, y], i) => {                     // the waypoints, numbered, on top of everything
    const [qx, qy] = P(x, y), r = routeOn ? 7 : 4;
    if (routeOn) { g.fillStyle = "rgba(255,213,79,0.12)"; g.beginPath(); g.arc(qx, qy, ROUTE_REACHED_M * sc, 0, 7); g.fill(); }
    g.fillStyle = "#ffd54f"; g.beginPath(); g.arc(qx, qy, r, 0, 7); g.fill();
    if (routeOn && i === routeSel) { g.strokeStyle = "#ffffff"; g.lineWidth = 2; g.beginPath(); g.arc(qx, qy, r + 4, 0, 7); g.stroke(); }
    g.fillStyle = "#ffd54f"; g.font = `${routeOn ? "bold 13" : "12"}px system-ui`; g.fillText(String(i + 1), qx + r + 3, qy - r - 1);
  });
  plan = { a, x0, y0, sc, W };
  $("routeSum").textContent = route.length ? `${route.length} waypoint${route.length === 1 ? "" : "s"} (yellow, numbered)` : "No route yet";
  if (routeOn) routeTable(route);
  $("arenaInfo").innerHTML = `<h2 style="margin-top:10px">${esc(a.name)}</h2><p class="muted">${esc(a.about)}</p>
    <table><tr><td>Walls</td><td>${(a.walls || []).length}</td></tr>${(a.drops || []).length ? `<tr><td>Drops</td><td>${a.drops.length} (dashed red: an edge it falls off; no sensor sees one, and the explorer keeps a car its stopping distance away)</td></tr>` : ""}<tr><td>Boxes</td><td>${(a.boxes || []).length}</td></tr>
    <tr><td>Start</td><td>${sx} m, ${sy} m, facing ${sh}°</td></tr>
    <tr><td>Area to explore</td><td>${a.explore_bounds ? `${(a.explore_bounds[2] - a.explore_bounds[0]).toFixed(2)} × ${(a.explore_bounds[3] - a.explore_bounds[1]).toFixed(2)} m` : "–"}</td></tr>
    <tr><td>Map size</td><td>${(x1 - x0).toFixed(2)} × ${(y1 - y0).toFixed(2)} m</td></tr>
    ${(a.zones || []).length ? `<tr><td>Zones</td><td>${a.zones.map(z => esc(z.kind)).join(", ")} (don't block the sensors)</td></tr>` : ""}
    ${route.length ? `<tr><td>Route</td><td>${route.length} points (yellow, numbered): route mode follows it (the Map tab's <i>Mode</i>, and experiments)</td></tr>` : ""}
    ${a.finish ? `<tr><td>Finish</td><td>${a.finish[0]} m, ${a.finish[1]} m: find mode heads for it</td></tr>` : ""}</table>
    <p class="muted">Green: the area the explorer must cover. Brown: blocks; red: rugs; dark: cables; blue: a bridge or door.
    A real course gets its own file, measured from the start corner.</p>`;
}

// ---- the route's waypoints, edited on the plan (they go into the text's "route")
const ROUTE_REACHED_M = 0.15;                        // rnmap/explorer.py ROUTE_REACHED: close enough to a waypoint
let routeOn = false, routeSel = -1, dragging = -1;
/** The plan as last drawn: the arena and how metres map to the canvas. @type {any} */
let plan = null;
/** The plan's canvas point for an event. @param {MouseEvent} e */
function canvasXY(e) {
  const cv = $("arenaCanvas"), r = cv.getBoundingClientRect();
  return [(e.clientX - r.left) * cv.width / r.width, (e.clientY - r.top) * cv.height / r.height];
}
/** Metres for a canvas point (5 cm steps unless free), kept inside the map. */
function toMetres(px, py, free) {
  const { a, x0, y0, sc, W } = plan, [bx0, by0, bx1, by1] = a.map_bounds;
  const snap = (/** @type {number} */ v) => free ? Math.round(v * 1000) / 1000 : Math.round(v / 0.05) * 0.05;
  const x = snap(x0 + (px - W * 0.025) / sc), y = snap(y0 + (W * 0.975 - py) / sc);
  return [+Math.min(bx1, Math.max(bx0, x)).toFixed(3), +Math.min(by1, Math.max(by0, y)).toFixed(3)];
}
/** The waypoint under a canvas point, or -1. */
function hitPoint(px, py) {
  const { a, x0, y0, sc, W } = plan, route = a.route || [];
  for (let i = route.length - 1; i >= 0; i--) {
    const qx = W * 0.025 + (route[i][0] - x0) * sc, qy = W * 0.975 - (route[i][1] - y0) * sc;
    if (Math.hypot(qx - px, qy - py) <= 11) return i;
  }
  return -1;
}
/** The route as one line of JSON. @param {number[][]} route */
const routeJson = route => {
  const n = (/** @type {number} */ v) => { const r = +(+v).toFixed(3); return Number.isInteger(r) ? r.toFixed(1) : String(r); };   // 1.0, as the files write it
  return "[" + route.map(([x, y]) => `[${n(x)}, ${n(y)}]`).join(", ") + "]";
};
/** Put a new route into the arena's text, changing only its "route" (the rest keeps its layout).
 * @param {number[][]} route */
function setRoute(route) {
  const ta = $("arenaText"), text = ta.value, json = routeJson(route);
  const re = /("route"\s*:\s*)\[(?:\s*\[[^\[\]]*\]\s*,?)*\s*\]/;
  let out;
  if (re.test(text)) out = text.replace(re, (_, k) => k + json);
  else {
    const at = /\n([ \t]*)"(finish|start)"\s*:/.exec(text);
    if (at) out = text.slice(0, at.index) + `\n${at[1]}"route": ${json},` + text.slice(at.index);
    else { const d = parseJsonc(text); d.route = route; out = JSON.stringify(d, null, 2); }
  }
  ta.value = out;
  if (redraw("arenas")) say("arenas", "Route edited (not checked yet): Check, then Keep or Save to the project.", null);
}
const route = () => (plan && Array.isArray(plan.a.route) ? plan.a.route : []).map((/** @type {number[]} */ p) => [p[0], p[1]]);
/** The waypoints as a table: each one's place, to type exactly, and moving it up or down the order.
 * @param {number[][]} pts */
function routeTable(pts) {
  const t = $("routeTable");
  if (t.contains(document.activeElement)) return;     // typing in it: don't redraw under the cursor
  t.innerHTML = pts.length ? "<tr><th>#</th><th>x (m)</th><th>y (m)</th><th></th></tr>" + pts.map(([x, y], i) =>
    `<tr class="${i === routeSel ? "sel" : ""}" data-ri="${i}"><td><b>${i + 1}</b></td>
      <td><input type="number" step="0.05" value="${x}" data-rx="${i}" style="width:80px"></td>
      <td><input type="number" step="0.05" value="${y}" data-ry="${i}" style="width:80px"></td>
      <td style="white-space:nowrap"><button data-rup="${i}" ${i ? "" : "disabled"} title="Earlier">↑</button><button data-rdown="${i}" ${i < pts.length - 1 ? "" : "disabled"} title="Later">↓</button>
        <button data-rdel="${i}" title="Remove it">✕</button></td></tr>`).join("")
    : "<tr><td class='muted'>No waypoints: click the plan to add the first.</td></tr>";
  const each = (/** @type {string} */ sel, /** @type {(i: number, el: any) => void} */ fn) =>
    t.querySelectorAll(sel).forEach((/** @type {any} */ el) => { const k = Object.keys(el.dataset)[0]; el.onclick = el.onchange = null;
      (el.tagName === "INPUT" ? (el.onchange = () => fn(+el.dataset[k], el)) : (el.onclick = () => fn(+el.dataset[k], el))); });
  each("[data-rx]", (i, el) => { const r = route(); r[i][0] = +el.value; routeSel = i; setRoute(r); });
  each("[data-ry]", (i, el) => { const r = route(); r[i][1] = +el.value; routeSel = i; setRoute(r); });
  each("[data-rup]", i => { const r = route(); [r[i - 1], r[i]] = [r[i], r[i - 1]]; routeSel = i - 1; setRoute(r); });
  each("[data-rdown]", i => { const r = route(); [r[i + 1], r[i]] = [r[i], r[i + 1]]; routeSel = i + 1; setRoute(r); });
  each("[data-rdel]", i => removePoint(i));
  t.querySelectorAll("tr[data-ri]").forEach((/** @type {any} */ tr) => tr.addEventListener("click", (/** @type {any} */ e) => {
    if (e.target === tr || e.target.tagName === "TD" || e.target.tagName === "B") { routeSel = +tr.dataset.ri; redraw("arenas"); } }));
  keyboardClick(t.querySelectorAll("tr[data-ri]"));
}
/** @param {number} i */
function removePoint(i) {
  const r = route();
  r.splice(i, 1);
  routeSel = Math.min(i, r.length - 1);
  setRoute(r);
}
function routeMode(on) {
  routeOn = on; routeSel = -1; dragging = -1;
  $("routeEditor").style.display = on ? "" : "none";
  $("routeEdit").style.display = on ? "none" : "";
  $("arenaCanvas").style.cursor = on ? "crosshair" : "";
  redraw("arenas");
}
$("routeEdit").onclick = () => { if (redraw("arenas")) routeMode(true); };
$("routeDone").onclick = () => routeMode(false);
$("routeReverse").onclick = () => { routeSel = -1; setRoute(route().reverse()); };
$("routeClear").onclick = () => { if (route().length && confirm("Remove every waypoint from the route?")) { routeSel = -1; setRoute([]); } };
$("arenaCanvas").addEventListener("pointerdown", (/** @type {PointerEvent} */ e) => {
  if (!routeOn || !plan || e.button !== 0) return;
  const [px, py] = canvasXY(e), hit = hitPoint(px, py);
  if (hit >= 0) { routeSel = dragging = hit; $("arenaCanvas").setPointerCapture(e.pointerId); redraw("arenas"); return; }
  const r = route(), at = routeSel >= 0 ? routeSel + 1 : r.length;
  r.splice(at, 0, toMetres(px, py, e.altKey));
  routeSel = dragging = at;
  $("arenaCanvas").setPointerCapture(e.pointerId);
  setRoute(r);
});
$("arenaCanvas").addEventListener("pointermove", (/** @type {PointerEvent} */ e) => {
  if (!routeOn || dragging < 0) return;
  const r = route(), [px, py] = canvasXY(e), p = toMetres(px, py, e.altKey);
  if (r[dragging] && (r[dragging][0] !== p[0] || r[dragging][1] !== p[1])) { r[dragging] = p; setRoute(r); }
});
$("arenaCanvas").addEventListener("pointerup", () => { dragging = -1; });
$("arenaCanvas").addEventListener("contextmenu", (/** @type {MouseEvent} */ e) => {
  if (!routeOn || !plan) return;
  const [px, py] = canvasXY(e), hit = hitPoint(px, py);
  if (hit >= 0) { e.preventDefault(); removePoint(hit); }
});
$("arenaDlg").addEventListener("keydown", (/** @type {KeyboardEvent} */ e) => {
  const tag = /** @type {any} */ (e.target).tagName;
  if (routeOn && routeSel >= 0 && (e.key === "Delete" || e.key === "Backspace") && tag !== "TEXTAREA" && tag !== "INPUT") {
    e.preventDefault(); removePoint(routeSel);
  }
});
$("arenaDlg").addEventListener("close", () => { if (routeOn) routeMode(false); });

/** @type {any[]} */
let robotIndex = [];
/** @type {any[]} */
let arenaIndex = [];
let started = false;
export async function loadIndexes() {
  const firstTime = !started;                        // then the robot and arena chosen last time come back
  if (!started) {                                    // once: yours from this browser, and whether we can save
    started = true;
    for (const r of await openStore()) if (r.kind in edits) edits[r.kind][r.file] = r.text;
    saving = await canSave();
    $$(".projectSave").forEach(el => el.style.display = saving ? "" : "none");
    $$(".hostedNote").forEach(el => el.style.display = saving ? "none" : "");
  }
  try {
    robotIndex = await robotEntries(MAPPING);
    arenaIndex = (await (await fetch(MAPPING + "arenas/index.json")).json()).files;
    const r = state.get().robot.file;                  // remembered by the state (proposal 0075); else roost.json's default
    const a = state.get().arena;                       // remembered by the state (proposal 0075)
    fillSelects("robots"); fillSelects("arenas");
    state.set({ arena: arenaIndex.some(i => i.file === a) ? a : $("arenaSel").value });   // the first, if it's gone
    $("arenaSel").value = state.get().arena;                                             // the menu was just filled
    await chooseRobot(robotIndex.some(i => i.file === r) ? r : await defaultRobotFile(robotIndex));
    limitRobots(false);                                // an example kept from last time, on a real link
  } catch (e) { log("Couldn't read the robot and arena lists: " + e.message, "err"); }
}
/** The robot to open when none was chosen before: roost.json's "default" (the project's choice, never typed here:
 *  Software/robots.py default_name()), else the first in the list. @param {any[]} list the robot list */
async function defaultRobotFile(list) {
  let want = "";
  try { want = (await fetchJsonc("../../roost.json")).default || ""; } catch (e) {}
  const hit = list.find(i => i.robot === want);
  return (hit || list[0]).file;
}
/** The robot being chosen (chooseRobot reads its files first), so an older choice that finishes later is dropped. */
let choosing = "";
/** Choose a robot by its profile's file: its folder (robots/index.json's "robot", whose robot.json robotlist.js read; none for
 *  your own profiles), profile, robot.json, probe and wiring, read and then set in the state at once (proposal 0075).
 *  @param {string} file */
export async function chooseRobot(file) {
  choosing = file;
  const entry = indexOf("robots").find(i => i.file === file);
  const folder = entry && entry.robot || "";
  /** @type {any} */
  let profile = null, rb = null;
  try { profile = parseJsonc(await configText("robots", file)); } catch (e) {}
  if (entry && entry.rb) rb = entry.rb;                // read with the list (robotlist.js)
  else if (folder) try { rb = await fetchJsonc("../../" + folder + "/robot.json"); } catch (e) {}
  const { wiring } = await loadWiring(file, entry, (profile && profile.kind) || "free");
  if (choosing !== file) return;                       // another was chosen meanwhile
  state.set({ robot: { file, folder, name: entry ? entry.name : file, profile, rb, probe: entry && entry.probe || {}, wiring } });
}
/** A robot folder's entry in the robot list (its profile's file is the robot picker's value), once the lists are read.
 * @param {string} folder "Humanoid/RoboNova1" */
export const robotEntry = folder => indexOf("robots").find((/** @type {any} */ i) => i.robot === folder);

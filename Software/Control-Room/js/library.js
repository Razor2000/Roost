// @ts-check
// The Robot Control Room: the Move library tab, and its links to the simulation and the robot model.
//
// One library per robot, its moves in two sets:
//  - basic: the robot profile's moves (role, letter, how far it goes). The Drive buttons (Control)
//    and the explorer use them; each has a letter the robot's program obeys over the link, so it
//    can be sent from here. Every robot has these.
//  - extended: the rest of a robot's move library (the RoboNova's roboBASIC moves), keyframes
//    only: simulated and balance-checked, but no letter, so programs call them, not the link.
// A basic move that is also in the library (same name) shows both: its letter and its keyframes.
import { $, $$, esc, robotDir, isExample, waitFor, loadingHTML, loadFrame, recall, remember, pickIfThere, keyboardClick, onPress, variantDrawing } from "./util.js";
import { command } from "./link.js";
import { state } from "./state.js";
import { robotVariants } from "./robotvariants.js";   // the variants offered, each on the weights its add-ons give
import { jointGroups } from "./told.js";
import { cantTalk } from "./remote.js";
import { openViewer } from "./tabs.js";
import { freshness, find, isOut, recheckMove } from "./fresh.js";

// ---------------------------------------------------------------- the move library
/** @type {any} */
let lib = null;
let libFor = "";      // the robot folder lib was loaded from
let loads = 0;        // counts loads, so an older one that finishes late is dropped
/** @type {string | null} */
let libSel = null;
/** @type {Record<number, string>} */
const joints = {};
/** The chosen variant's body drawing, for grouping a move's channels by limb (null: it has none). @type {any} */
let libBody = null;
let libSort = { key: "name", dir: 1 };
/** @type {any} */
let physics = null;
/** The physics results' state (fresh.js): which cells are out of date. @type {any} */
let physFresh = null;
let physAt = "";
/** What only a robot with a move library (keyframes) has: hidden for the others. */
const LIB_ONLY = ["sequences", "libLibFilters", "libBuildRow"];
/** Does the chosen robot have a move library (keyframes), besides its profile's basic moves? */
const hasLibrary = () => !!(state.get().robot.folder && state.get().robot.rb && state.get().robot.rb.paths && state.get().robot.rb.paths.library);
/** The physics results and whether they're up to date, read again when the library is opened. */
async function loadPhysics() {
  try { physics = await (await fetch(physAt, { cache: "no-cache" })).json(); } catch (e) { physics = null; }
  physFresh = find(await freshness(true), "moves", state.get().robot.folder) || null;
}
/** Back to an empty tab (another robot chosen): its filters' options, the table and the move shown. */
function clearLibrary() {
  loads++;
  lib = null; libSel = null; physics = null; physFresh = null; libBody = null;
  for (const k of Object.keys(joints)) delete joints[+k];
  for (const id of ["libOrigin", "libStatus", "libCheck", "libBuild"]) {
    const first = $(id).options[0]; $(id).innerHTML = ""; $(id).appendChild(first); $(id).value = "";
  }
  $("libTable").querySelector("tbody").innerHTML = "";
  $("libSummary").innerHTML = "";
  $("libAbout").innerHTML = "";
  showMove(null);
}

// ---------------------------------------------------------------- one list: basic and extended
/** A move of the chosen robot: its library entry (keyframes, check), its profile entry (letter), or both.
 * @typedef {{ name: string, lib: any, basic: any }} Entry */
/** @returns {Entry[]} */
function entries() {
  const prof = (state.get().robot.profile && state.get().robot.profile.moves) || {};
  /** @type {Entry[]} */
  const out = lib ? lib.moves.map((/** @type {any} */ m) => ({ name: m.name, lib: m, basic: prof[m.name] || null })) : [];
  for (const [n, m] of Object.entries(prof)) if (!out.some(e => e.name === n)) out.push({ name: n, lib: null, basic: m });
  return out;
}
const cm = (/** @type {number} */ v) => `${v >= 0 ? "" : "−"}${Math.abs(v * 100).toFixed(1).replace(/\.0$/, "")} cm`;
/** Where a move takes the robot, in words. @param {any} m */
function goes(m) {
  const p = [];
  if (m.dx) p.push(`${cm(m.dx)} ${m.dx > 0 ? "ahead" : "back"}`.replace("−", ""));
  if (m.dy) p.push(`${cm(m.dy)} ${m.dy > 0 ? "left" : "right"}`.replace("−", ""));
  if (m.dth) p.push(`turns ${Math.abs(m.dth)}° ${m.dth > 0 ? "left" : "right"}`);
  return p.join(", ") || "stays where it is";
}
const explores = (/** @type {any} */ m) => m.explore !== false && ["forward", "turn", "strafe"].includes(m.role);
const setTag = (/** @type {Entry} */ e) => e.basic
  ? `<span class="tag ok" title="In the robot profile: Drive (Control) and the explorer use it">basic${e.basic.code ? " · " + esc(e.basic.code) : ""}</span>`
  : '<span class="tag" title="Move library only: programs call it; no letter over the link">extended</span>';
/** The robot profile, its commands and what the two sets mean, above the list. */
function renderAbout() {
  const p = state.get().robot.profile;
  if (!p || !p.moves) { $("libAbout").innerHTML = `<p class="muted">Couldn't read ${esc(state.get().robot.name)}'s profile.</p>`; return; }
  $("libAbout").innerHTML = `<p class="muted"><b>${esc(p.name)}</b>: <b>basic</b> moves come from its robot profile
      (<code>${esc(state.get().robot.file)}</code>; ✎ beside the robot above edits them): the Drive buttons (Control) and the explorer use
      them, and each has a letter the robot obeys, so it can be sent from here.
      ${hasLibrary() ? "<b>Extended</b> moves are the rest of its move library: keyframes, balance-checked and simulated, called by its programs (no letter)." :
        !isExample() ? "It has no move library (keyframes) yet, so these are all its moves." : "It's an example profile: these are all its moves."}
      Commands: ${Object.entries(Object.assign({ scan: "R", stop: "X", header: "?" }, p.commands || {})).map(([k, c]) => `${esc(k)} <code>${esc(c)}</code>`).join(", ")}.</p>
    ${p.about ? `<p class="muted">${esc(p.about)}</p>` : ""}`;
}

/** Show the chosen robot's moves: its profile's always, and its move library if it has one
 *  (read again when another robot is chosen). */
export async function loadLibrary() {
  const has = hasLibrary();
  if (libFor === state.get().robot.folder && (lib || !has)) {
    if (lib) await loadPhysics();
    showAll();
    return;
  }
  clearLibrary();
  const want = libFor = state.get().robot.folder, ROBOT = robotDir();
  for (const id of LIB_ONLY) $(id).style.display = has ? "" : "none";
  if (!has) { showAll(); return; }
  const rb = state.get().robot.rb;                                // where the robot keeps them
  const at = (/** @type {string} */ k) => ROBOT + rb.paths[k];
  const token = ++loads, stale = () => token !== loads;   // another robot (or a reload) started meanwhile
  renderAbout();
  $("libSummary").innerHTML = loadingHTML(`Loading ${state.get().robot.name}'s move library…`);
  await waitFor("Loading the move library", (async () => {
    const got = await (await fetch(at("library"))).json();
    /** @type {Record<number, string>} */
    const names = {};
    try {     // joint names: channel,joint,... (Humanoid/RoboNova1/Simulation/moves/joint_map.csv)
      const csv = await (await fetch(at("joint_map"))).text();
      for (const line of csv.split("\n").slice(1)) { const [ch, j] = line.split(","); if (j) names[+ch] = j; }
    } catch (e) {}
    const vs = await robotVariants(want);
    const drawn = await variantDrawing(want, state.get().variant.id);   // its limbs, for the frames' groups
    if (!stale() && want === state.get().robot.folder) { libBody = drawn || null; loaded(got, names, vs); }
  })());
  if (stale() || !lib) return;
  physAt = at("physics_results") + "/results.json";
  await waitFor("Reading the physics results", loadPhysics());
  if (stale() || !lib) return;
  showAll();
}
function showAll() {
  renderAbout(); renderLibrary();
  if (libSel && !entries().some(e => e.name === libSel)) libSel = null;   // another example profile
  showMove(libSel);
}
/** The robot's variants the library says what each can do with each move (its moves' "variants", from
 * Software/Simulation/physics/weights.py): what the library offers. @type {{id: string, name: string}[]} */
let libVariants = [];
/** @param {any} got @param {Record<number, string>} names @param {import("./robotvariants.js").SimVariant[]} vs */
function loaded(got, names, vs) {
  lib = got;
  libVariants = vs.filter(v => got.moves.some((/** @type {any} */ m) => m.variants && m.variants[v.id]));
  Object.assign(joints, names);
  const opts = (/** @type {(m: any) => string} */ f) => [...new Set(lib.moves.map(f))].sort().map(o => `<option>${esc(o)}</option>`).join("");
  $("libOrigin").innerHTML += opts(m => m.origin);
  $("libStatus").innerHTML += opts(m => m.status);
  $("libCheck").innerHTML += opts(m => m.check.result);
  $("libBuild").innerHTML += libVariants.map(v => `<option value="${esc(v.id)}">${esc(v.name)}</option>`).join("")
    + vs.filter(v => !libVariants.includes(v) && !libVariants.some(x => x.id === v.id)).map(v => `<option disabled>${esc(v.name)}: not in the move library yet</option>`).join("");
  restoreFilters();
}
// The filters and the sort come back as they were (a value this robot's list doesn't have is left out)
const FILTERS = ["libSearch", "libSet", "libOrigin", "libStatus", "libCheck", "libFloor", "libBuild", "libValid"];
function restoreFilters() {
  const f = recall("libFilters") || {};
  for (const id of FILTERS) {
    if (!(id in f)) continue;
    if (id === "libValid") $(id).checked = !!f[id];
    else if (id === "libSearch") $(id).value = f[id];
    else pickIfThere($(id), f[id]);
  }
  if (f.sort && f.sort.key) libSort = f.sort;
}
function keepFilters() {
  remember("libFilters", { ...Object.fromEntries(FILTERS.map(id => [id, id === "libValid" ? $(id).checked : $(id).value])), sort: libSort });
}
restoreFilters();
FILTERS.forEach(id => $(id).oninput = () => { keepFilters(); renderLibrary(); showMove(libSel); });
$$("#libTable th[data-sort]").forEach(th => th.onclick = () => {
  libSort = { key: th.dataset.sort, dir: libSort.key === th.dataset.sort ? -libSort.dir : 1 }; keepFilters(); renderLibrary();
});
keyboardClick($$("#libTable th[data-sort]"));
function checkTag(c) {
  const cls = { OK: "ok", marginal: "warn", check: "bad", TIPS: "bad", floor: "" }[c.result] ?? "";
  return `<span class="tag ${cls}">${c.result} ${c.result === "floor" ? "" : (c.worst_margin_mm >= 0 ? "+" : "") + c.worst_margin_mm.toFixed(0) + " mm"}</span>`;
}
const buildOf = m => { const b = $("libBuild").value; return b && m.variants ? m.variants[b] : null; };
const physicsTag = (name, b) => {          // MuJoCo, every move on every variant (Simulation/physics/matrix.py)
  const v = physics && physics.moves[name] && physics.moves[name][b];
  if (!v || v === "-") return "";
  const bad = /FALLS|fails/.test(v), good = /^up|^stands/.test(v);
  const old = physStale(name, b);
  return `<span class="tag ${bad ? "bad" : good ? "ok" : ""}" title="physics simulation (MuJoCo)">physics: ${esc(v)}</span>` +
    (old ? ` <span class="tag warn" title="${esc(physFresh.reasons.join("; "))}: the move, the model or the physics changed since">out of date</span>` : "");
};
/** What the physics measured this library move doing as one of the mapper's moves on this variant (proposal 0089,
 * measure.py: 10 runs, the estimates varied), or "". */
const measuredTag = (name, b) => {
  const hit = Object.entries((physics && physics.measured) || {}).find(([, row]) => row[b] && (row[b].checks || []).includes(name));
  if (!hit) return "";
  const [as, x] = hit, cm = (/** @type {number} */ n) => (n * 100).toFixed(1);
  const what = `${cm(x.dx)} cm on, ${cm(x.dy)} cm left, ${x.dth.toFixed(1)}°, ${x.time_s} s (spread ${cm(x.sx)} cm, ${x.sth.toFixed(1)}°)`;
  return ` <span class="tag ${x.passes ? "ok" : "bad"}" title="measured as the mapper's ${esc(as)}: ${x.passed} of ${x.runs} runs passed; the arena uses these numbers">measured${as === name ? "" : ` as ${esc(as)}`}: ${esc(what)}</span>`;
};
/** Is this move's physics result on this variant out of date? */
const physStale = (name, b) => !!physFresh && (physFresh.state === "untracked" || (physFresh.stale && (physFresh.stale[name] || []).includes(b)));
const checkFor = m => { const b = buildOf(m); return b ? { result: b.check, worst_margin_mm: b.worst_margin_mm } : m.check; };
function renderLibrary() {
  const all = entries();
  const q = $("libSearch").value.toLowerCase(), set = $("libSet").value, o = $("libOrigin").value, st = $("libStatus").value;
  const ck = $("libCheck").value, fl = $("libFloor").value, onlyValid = $("libValid").checked && $("libBuild").value;
  const libFilter = !!(o || st || ck || fl || onlyValid);        // only library moves have these
  const rows = all.filter(({ lib: m, basic: b, name }) => (!set || (set === "basic") === !!b) &&
    (!libFilter || (m && (!o || m.origin === o) && (!st || m.status === st) && (!ck || checkFor(m).result === ck) &&
      (!onlyValid || buildOf(m).valid) && (!fl || (fl === "floor") === !!m.floor))) &&
    (!q || [name, ...(m ? [m.mood, m.notes, m.auto_notes, m.origin, m.source, ...(m.aliases || []), ...(m.used_by || [])] : []),
      ...(b ? [b.role, b.code, b.source] : [])].join(" ").toLowerCase().includes(q)));
  const time = (/** @type {Entry} */ e) => e.lib ? e.lib.time_s : e.basic.time_s ?? 1;
  /** @type {Record<string, (e: Entry) => any>} */
  const keys = { name: e => e.name, set: e => (e.basic ? "0" + (e.basic.code || "") : "1"), origin: e => e.lib ? e.lib.origin : "",
                 status: e => e.lib ? e.lib.status : "", frames: e => e.lib ? e.lib.frames.length : -1, time,
                 margin: e => !e.lib ? 2e9 : checkFor(e.lib).result === "floor" ? 1e9 : checkFor(e.lib).worst_margin_mm };
  const key = keys[libSort.key] || keys.name;
  rows.sort((a, b) => (key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0) * libSort.dir);
  $$("#libTable th[data-sort]").forEach(th =>
    th.textContent = th.textContent.replace(/ [▲▼]$/, "") + (th.dataset.sort === libSort.key ? (libSort.dir > 0 ? " ▲" : " ▼") : ""));
  const count = (/** @type {(m: any) => boolean} */ f) => rows.filter(e => e.lib && f(e.lib)).length;
  const nBasic = rows.filter(e => e.basic).length;
  $("libSummary").innerHTML = `${rows.length} of ${all.length} moves: ${nBasic} basic, ${rows.length - nBasic} extended` +
    (lib ? "; balance check " + ["OK", "marginal", "check", "TIPS", "floor"].map(r => `${count(m => checkFor(m).result === r)} ${r}`).join(", ") +
      ($("libBuild").value ? `; ${count(m => buildOf(m).valid)} valid for this variant` : "") +
      `; ${count(m => m.status === "needs review")} need review, ${count(m => m.robot_tested)} robot-tested.` : ".") +
    ` Total ${rows.reduce((t, e) => t + time(e), 0).toFixed(0)} s of movement.`;
  const dash = '<span class="muted">–</span>';
  $("libTable").querySelector("tbody").innerHTML = rows.map(e => { const m = e.lib, b = buildOf(m || {}); return `
    <tr data-name="${esc(e.name)}" class="${e.name === libSel ? "sel" : ""}"><td><b>${esc(e.name.replace(/_/g, " "))}</b>${m && m.mood ? `<br><span class="muted">${esc(m.mood)}</span>` : ""}</td>
     <td>${setTag(e)}</td><td>${m ? esc(m.origin) : '<span class="muted">robot profile</span>'}</td>
     <td>${m ? checkTag(checkFor(m)) + ($("libBuild").value ? "<br>" + physicsTag(m.name, $("libBuild").value) : "") +
       (b && !b.valid ? '<br><span class="tag bad" title="' + esc(b.why.join("; ")) + '">not for this variant</span>' : "") : dash}</td>
     <td>${m ? esc(m.status) + (m.robot_tested ? `<br><span class="muted">${esc(m.robot_tested)}</span>` : "") : dash}</td>
     <td>${m ? m.frames.length : dash}</td><td>${time(e)} s</td></tr>`; }).join("");
  $("libTable").querySelectorAll("tr[data-name]").forEach((/** @type {HTMLElement} */ tr) => tr.onclick = () => { libSel = tr.dataset.name || null; renderLibrary(); showMove(libSel); });
  keyboardClick($("libTable").querySelectorAll("tr[data-name]"));
}

// ---------------------------------------------------------------- one move: its details and actions
/** Why the Send button can't be used now, or "" when it can (it's only shown for a move with a letter). @param {any} basic */
function cantSend(basic) {
  if (!basic || !basic.code) return "No letter to send.";
  return cantTalk();                                 // connected, and not exploring (remote.js)
}
/** Enable or disable the Send button as the link connects and disconnects (remote.js updateButtons calls it). */
export function updateSend() {
  const b = /** @type {HTMLButtonElement | null} */ (document.getElementById("libSend"));
  if (!b) return;
  const why = cantSend(libSel ? entries().find(e => e.name === libSel)?.basic : null);
  b.disabled = !!why;
  b.title = why;
  $("libSendWhy").textContent = why || "(the map updates too)";
}
/** @param {string | null} name */
function showMove(name) {
  const e = name ? entries().find(x => x.name === name) : null;
  if (!e) {
    $("libDetail").innerHTML = '<h2>Pick a move</h2><p class="muted">Every move the robot may make: basic ones it can be sent from here, extended ones its programs call.</p>';
    return;
  }
  const m = e.lib, s = e.basic;
  const fact = (k, v) => v === "" || v == null ? "" : `<tr><td>${k}</td><td>${v}</td></tr>`;
  const list = a => (a || []).length ? a.map(esc).join("<br>") : "";
  const variants = (state.get().robot.profile && state.get().robot.profile.variants) || {};
  const inVariants = Object.entries(variants).filter(([, v]) => !v.moves || v.moves.includes(e.name)).map(([k]) => k);
  const basicFacts = s ? `<h2 style="margin-top:12px">Basic move: in the robot profile</h2>
    <table class="facts">
      ${fact("Role", esc(s.role))}
      ${fact("Letter", s.code ? `<code>${esc(s.code)}</code>: what the Drive button (Control) and the explorer send` : "none (not sent over the link)")}
      ${fact("Goes", esc(goes(s)))}
      ${fact("Spread", `${cm(s.sx ?? 0.01)} and ${s.sth ?? 2}° per move (how much it varies; the mapping simulator draws from it)`)}
      ${fact("Takes", `${s.time_s ?? 1} s`)}
      ${fact("Explorer", explores(s) ? "chooses it when exploring" : "never chooses it: sent by hand")}
      ${fact("Clears", s.clears_m ? `obstacles up to ${cm(s.clears_m)} high` : "")}
      ${fact("In variants", inVariants.map(esc).join(", "))}
      ${fact("Source", esc(s.source || ""))}
    </table>` : "";
  const simWhy = !m ? (lib ? "Not in the move library: no keyframes to simulate or balance-check."
    : "This robot has no move library (keyframes) yet, so its moves can't be simulated.") : "";
  // Sending live: only a letter the robot's program obeys over the link (the basic moves). The rest
  // run from a program downloaded onto the robot; a robot that can take any move live would add it here.
  const actions = (s && s.code ? `<p><button id="libSend" class="primary">Send ${esc(s.code)} to the robot</button>
      <span class="muted" id="libSendWhy"></span></p>` : `<p class="muted">Can't be sent live: ${s ? "it has no letter" :
      "only basic moves have a letter the robot obeys over the link"}. ${m ? `It runs from a program downloaded onto the robot (<code>GOSUB mv_${esc(m.name)}</code>; Program tab).` : ""}</p>`) + `
    <p><button id="simMove" ${m ? "" : "disabled"} title="${esc(simWhy)}">▶ Simulate this move</button>
      <span class="muted">${m ? `on the 3D robot model${simBuild(m) ? ` (${esc(variantName(simBuild(m)))}; pick another there)` : ""}: the physics
      (MuJoCo) with its HUD, and the balance check beside it` : esc(simWhy)}</span></p>`;
  if (!m) {
    $("libDetail").innerHTML = `<h2>${esc(e.name.replace(/_/g, " "))}</h2><p>${setTag(e)} <span class="tag">${s.time_s ?? 1} s</span></p>
      ${actions}${basicFacts}`;
    wire(e);
    return;
  }
  const c = m.check, F = m.frames;
  // the check names a program line; only meaningful when the frames have their own lines (walk styles don't)
  const worstFrame = c.at_line && F.filter(f => f.line === c.at_line).length === 1 ? F.findIndex(f => f.line === c.at_line) : -1;
  const hasLines = F.some(f => f.line);
  const checkText = c.result === "floor" ? "goes to the floor (not a standing balance check)"
    : `${c.result}: worst margin ${c.worst_margin_mm >= 0 ? "+" : ""}${c.worst_margin_mm.toFixed(1)} mm` +
      (c.at_line ? ` at line ${c.at_line}${worstFrame >= 0 ? ` (frame ${worstFrame + 1})` : ""}` : "") +
      ` <span class="muted">(how far the centre of mass stays inside the feet; below 0 it tips)</span>`;
  // the frames: one column per frame, one row per joint; yellow = changed from the frame before
  const shown = jointGroups(libBody, Math.max(0, ...F.map(f => f.servos.length))).map(([g, chs]) => [g, chs.filter(ch => F.some(f => f.servos[ch] != null))]).filter(([, chs]) => chs.length);
  const head = (label, f) => `<tr><th class="j">${label}</th>${F.map((x, i) => `<th class="${i === worstFrame ? "worst" : ""}">${f(x, i)}</th>`).join("")}</tr>`;
  let body = head("Frame", (x, i) => i + 1) + (hasLines ? head("Line", x => x.line) : "") +
    head("Speed", x => x.speed + (x.highspeed ? " HS" : "")) + head("Hold", x => x.hold_ms ? x.hold_ms + " ms" : "");
  for (const [g, chs] of shown) {
    body += `<tr class="grp"><td colspan="${F.length + 1}">${g}</td></tr>`;
    for (const ch of chs) {
      body += `<tr><td class="j">${esc((joints[ch] || "ch").replace(/^[LR]_/, "").replace(/_/g, " "))} <span class="muted">${ch}</span></td>` +
        F.map((f, i) => {
          const v = f.servos[ch], prev = i ? F.slice(0, i).reverse().find(p => p.servos[ch] != null)?.servos[ch] : null;
          const cls = [v == null ? "unset" : i && prev != null && v !== prev ? "chg" : "", i === worstFrame ? "worst" : ""].join(" ");
          return `<td class="${cls}">${v == null ? "·" : v}</td>`;
        }).join("") + "</tr>";
    }
  }
  $("libDetail").innerHTML = `<h2>${esc(m.name.replace(/_/g, " "))}</h2>
    <p>${setTag(e)} ${checkTag(c)} <span class="tag">${esc(m.status)}</span> ${m.floor ? '<span class="tag warn">goes to the floor</span>' : ""}
    ${m.sets_trigger ? '<span class="tag">sets the trigger</span>' : ""}
    <span class="tag">${F.length} frames</span> <span class="tag">${m.time_s} s</span></p>
    ${m.mood ? `<p><b>Mood:</b> ${esc(m.mood)}</p>` : ""}
    ${m.auto_notes ? `<p class="muted">${esc(m.auto_notes)}</p>` : ""}${m.notes ? `<p><b>Notes:</b> ${esc(m.notes)}</p>` : ""}
    ${actions}
    <table class="facts">
      ${fact("Balance check", checkText)}
      ${fact("Robot test", m.robot_tested ? esc(m.robot_tested) : "not yet: simulated only")}
      ${fact("Starts / ends", `${esc(m.start)} → ${esc(m.end)}`)}
      ${fact("Origin", esc(m.origin))}
      ${fact("Source", esc(m.source))}
      ${fact("Also called", list(m.aliases))}
      ${fact("Used by", list(m.used_by) || "nothing yet")}
      ${fact("Stride", m.stride != null ? `${m.stride} × the standard walk's step` : "")}
      ${fact("Speed", m.speed_from_caller ? "set by the calling program" : "")}
      ${fact("Needs", (m.needs || []).map((/** @type {any} */ n) => esc(typeof n === "string" ? n : n.mount ? `${n.gives} at ${n.mount}` : n.gives)).join(", "))}
      ${fact("Touches the floor with", (m.contacts || []).join(", "))}
      ${fact("In a program", `<code>GOSUB mv_${esc(m.name)}</code>`)}
    </table>
    ${basicFacts}
    ${m.variants && libVariants.some(v => m.variants[v.id]) ? `<h2 style="margin-top:12px">Variants: the balance check again with each one's weight, and the physics simulation</h2>
    <table>${libVariants.filter(v => m.variants[v.id]).map(v => [v.id, m.variants[v.id], v.name]).map(([k, b, vn]) => `<tr class="${k === $("libBuild").value ? "sel" : ""}"><td title="variant ${esc(k)}">${esc(vn)}</td>
      <td>${b.valid ? '<span class="tag ok">valid</span>' : '<span class="tag bad">not valid</span>'}</td>
      <td>${checkTag({ result: b.check, worst_margin_mm: b.worst_margin_mm })} ${physicsTag(m.name, k)}${measuredTag(m.name, k)}</td>
      <td class="muted">${esc([...b.why, ...b.warn].join("; "))}</td></tr>`).join("")}</table>` : ""}
    ${physFresh && libVariants.some(v => (m.variants || {})[v.id] && physStale(m.name, v.id)) ? `<p class="msg muted">⚠ Some of this move's physics results are
      out of date. <button id="recheck">↻ Recheck this move</button> <span id="recheckMsg"></span></p>` : ""}
    <h2 style="margin-top:12px">Frames (servo positions, 100 = centre; yellow = moved since the frame before;
      · = not set, keeps its position${worstFrame >= 0 ? "; red = the frame nearest tipping" : ""})</h2>
    <div class="tablewrap" style="max-height:50vh"><table class="frames">${body}</table></div>`;
  wire(e);
  onPress($("recheck"), async () => {
    $("recheck").disabled = true;
    try { $("recheckMsg").textContent = await recheckMove(state.get().robot.folder, m.name) + ": open the library again when it's done (Experiments tab)."; }
    catch (err) { $("recheckMsg").textContent = err.message; $("recheck").disabled = false; }
  });
}
/** The Send and Simulate buttons of the move shown. @param {Entry} e */
function wire(e) {
  if (document.getElementById("libSend")) $("libSend").onclick = () => { if (!cantSend(e.basic)) command(e.basic.code); };
  if (e.lib) onPress($("simMove"), () => simulateMove(e.lib));
  updateSend();
}
/** The variant to simulate a move on: the one picked above the list if it can do the move,
 * else the first that can (stock first), or "" with none. */
function simBuild(m) {
  if (!m.variants) return "";
  const picked = $("libBuild").value;
  if (picked && m.variants[picked] && m.variants[picked].valid) return picked;
  const v = libVariants.find(x => m.variants[x.id] && m.variants[x.id].valid);
  return v ? v.id : "";
}
/** A variant's name (its id if the library doesn't list it). @param {string} id */
const variantName = id => { const v = libVariants.find(x => x.id === id); return v ? v.name : id; };
function simulateMove(m) {                            // the robot model: physics, HUD and the balance check
  openViewer(`physics=${encodeURIComponent(m.name)}&variant=${encodeURIComponent(simBuild(m))}&robot=${encodeURIComponent(state.get().robot.folder)}`);
}
$$("#sequences [data-seq]").forEach(b => b.onclick = () => openViewer("which=" + encodeURIComponent(b.dataset.seq)));

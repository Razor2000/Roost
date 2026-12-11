// @ts-check
// The Robot Control Room: a robot's Control page (proposal 0055, layout C), in place of Connect, Probe and Direct
// control. Down the left, always in view: the link, what the robot runs, its readings and the last 5 lines in. On the
// right, the work area: Probe | Drive | Terminal. It opens on the part that fits what the robot runs (Mapping-Robot.bas
// or any program speaking letters: Drive; Get-It-Working.bas, an SSC-32 or a Maestro: Probe; nothing known: Terminal). The part
// that doesn't fit is dimmed, saying what it needs; when the robot turns out to run another program, the left column
// OFFERS the part that fits (one click), and never switches by itself (the maintainer, 2026-12-01). Only the part
// shown takes keys; Esc is ALL OFF everywhere (js/link.js).
import { $, $$, esc } from "./util.js";
import { state } from "./state.js";
import { showProbe, openTab } from "./tabs.js";
import { robotSummary } from "./project.js";   // called, never at load
import { newState, read, knownPad, buttonName } from "./gamepad.js";
import { padDriver, defaults, padWhy, armed } from "./paddrive.js";
import { kinds } from "./kinds.js";
import { command, allOff, link } from "./link.js";
import { session } from "./python.js";
import { openPadDialog } from "./paddialog.js";
import { canSave } from "./store.js";
import { rows, currentStage, hasControlRows, linkRecord, recordText, recordGood, stamp, RECORD_OF, PROBE_BUTTON } from "./stagetodo.js";
import { servosRecord, sensorsRecord, nudgeRecord, sensorsOf, probeSignoff, NUDGE_BY, layoutExpect, layoutRecord, nudgeResults, rampSteps, rampRecord, rampPower, zeroPlan, zeroRecord, zeroChanges, ZERO_TOLERANCE, standPlan, standRecord, rangePlan, rangeRecord } from "./probecheck.js";
import { gate, gateOpen } from "./readiness.js";
import { signoffChange } from "./signoff.js";
import { openMeasure, MEASURE_STEPS } from "./measure.js";
import { linkTest, stopLinkTest } from "./link.js";
import { openOnStep } from "./project.js";

/** @typedef {"probe" | "drive" | "terminal"} Part */
/** What the robot runs, as Identify (or the first exchange) found it: "letters" (Mapping-Robot.bas), "probe"
 *  (Get-It-Working.bas), "unknown" (it answered something else), "" (not asked, or not connected). */
let runs = "";
/** The part shown. @type {Part} */
let shown = "drive";
/** Has the person picked a part themselves since connecting? Then the page only offers. */
let picked = false;

const NAMES = { probe: "Probe", drive: "Drive", terminal: "Terminal" };
/** The controllers the probe drives that aren't the robot's own program (robot.json's "probe" driver). */
const PROBE_BOARDS = ["ssc32", "maestro"];

/** The part that fits what the robot runs now. @returns {Part} */
export function fits() {
  if (state.get().link === "demo") return runs === "probe" ? "probe" : "drive";      // the demo robot speaks letters
  if (runs === "letters") return "drive";
  if (runs === "probe") return "probe";
  const pr = state.get().robot.probe || {};
  if (PROBE_BOARDS.includes(pr.driver)) return "probe";
  return state.get().connected ? "terminal" : "drive";
}
/** What a part needs that the robot isn't running (on Real, connected), or "". @param {Part} part */
function needs(part) {
  if (state.get().link === "demo" || !state.get().connected || !runs) return "";
  if (part === "drive" && runs !== "letters") return "Mapping-Robot.bas (or another program that speaks letters)";
  if (part === "probe" && runs !== "probe" && !PROBE_BOARDS.includes((state.get().robot.probe || {}).driver)) return "Get-It-Working.bas";
  return "";
}

/** Show one part. @param {Part} part @param {boolean} [byHand] the person chose it */
export function showPart(part, byHand = false) {
  shown = part;
  if (byHand) picked = true;
  $$("#ctlParts button").forEach(b => {
    const p = /** @type {Part} */ (b.dataset.part), need = needs(p);
    b.classList.toggle("on", p === part);
    b.classList.toggle("dim", !!need);
    b.textContent = NAMES[p] + (need ? ` (needs ${need.split(" (")[0]})` : "");
    b.setAttribute("aria-pressed", String(p === part));
  });
  $$(".ctlpart").forEach(d => d.classList.toggle("on", d.id === "part" + NAMES[part]));
  const need = needs(part), box = $("ctlNeeds");
  box.hidden = !need;
  if (need) box.innerHTML = `This part needs <b>${esc(need)}</b> on the robot, which runs something else now.
    <a href="#" id="ctlUpload">Upload it (Program ›)</a>. The page never uploads by itself.`;
  const up = document.getElementById("ctlUpload");
  if (up) up.onclick = e => { e.preventDefault(); openTab("program"); };
  if (part === "probe") showProbe();
  offer();
}
/** Is Drive the part shown on an open Control page? (its move keys work only then) */
export const driveShown = () => shown === "drive" && $("control").classList.contains("on");

/** The page opened: the part asked for (an old address: ?show=), else the one shown, else the one that fits.
 *  @param {string} [part] */
export function showControl(part) {
  robotSummary().then(linkWays, () => {});          // its ports, for the link column (once per robot and variant)
  showPart(part === "probe" || part === "drive" || part === "terminal" ? part : picked ? shown : fits());
}

/** Offer the part that fits, when it isn't the one shown (one click; never switched by itself). */
function offer() {
  const want = fits(), box = $("ctlOffer");
  const show = want !== shown && !!runs && state.get().connected;
  box.hidden = !show;
  if (!show) return;
  const what = runs === "letters" ? "a program that speaks letters" : runs === "probe" ? "Get-It-Working.bas" : "a program the Control Room doesn't know";
  box.innerHTML = `The robot runs ${esc(what)}: <button id="ctlOfferBtn">Show ${NAMES[want]}</button>`;
  $("ctlOfferBtn").onclick = () => showPart(want, true);
}

/** What the robot runs, found by Identify or the first exchange (js/link.js). @param {string} kind "letters" | "probe" | "unknown" | "" */
export function ranProgram(kind) {
  runs = kind;
  if (!kind) picked = false;                          // disconnected: the next connection opens on what fits again
  if ($("control").classList.contains("on")) {
    if (!picked && kind && fits() !== shown) showPart(fits()); else showPart(shown);   // first answer: open on what fits; later: offer
  }
}

// ---- the last 5 lines in, from any part: the robot's bytes, split into lines
const last = /** @type {string[]} */ ([]);
let partial = "";
const dec = new TextDecoder();
/** Bytes the robot sent (js/link.js raw()). @param {Uint8Array} bytes */
export function bytesIn(bytes) {
  partial += dec.decode(bytes, { stream: true });
  const lines = partial.split("\n");
  partial = /** @type {string} */ (lines.pop());
  for (const l of lines) { const s = l.trim(); if (s) last.push(s); }
  while (last.length > 5) last.shift();
  if (lines.length) $("lastIn").textContent = last.join("\n");
}

// ---- the terminal: the bytes as they came, or the lines as the Control Room read them
$$('input[name="termView"]').forEach(r => r.addEventListener("change", () => {
  const read = /** @type {HTMLInputElement | null} */ (document.querySelector('input[name="termView"]:checked'))?.value === "read";
  $("raw").style.display = read ? "none" : "";
  $("log").style.display = read ? "" : "none";
  $("log").style.height = "300px"; $("log").style.overflow = "auto";
}));

$$("#ctlParts button").forEach(b => b.addEventListener("click", () => showPart(/** @type {Part} */ (b.dataset.part), true)));
state.on("link", () => { runs = ""; picked = false; if ($("control").classList.contains("on")) showPart(fits()); });
state.on("connected", on => { if (!on) ranProgram(""); else if ($("control").classList.contains("on")) showPart(shown); });
state.on("robot", () => { picked = false; last.length = 0; $("lastIn").innerHTML = '<span class="muted">nothing yet</span>'; });

// ---- the link column: the variant's live ports by name, or how it shows its steps when it has none (proposal 0080, D5)
const SIGN_WORDS = /** @type {Record<string, string>} */ ({ beeps: "it beeps its steps (Listen, with the PC's microphone)", lcd: "it shows its steps on the LCD (Watch, with the camera)" });
/** @param {any} s the robot's summary for its variant */
function linkWays(s) {
  const el = $("linkWays"), t = s && s.talks;
  if (!t || !t.how || s.robot !== state.get().robot.folder) { el.textContent = ""; return; }
  const live = (s.ports || []).filter((/** @type {any} */ r) => r.pc && t.transports.includes(r.pc) && r.used > 0 || r.from && r.pc && t.transports.includes(r.pc));
  if (t.how === "live") {
    el.innerHTML = "On Real it's reached by " + live.map((/** @type {any} */ r) => `<b>${esc(r.by[0] || r.from || r.label)}</b> (${esc(r.label)}, ${esc(r.pc)}${r.baud ? `, ${esc(String(r.baud))} baud` : ""})`).join(" or ")
      + (live.length ? "" : esc(t.transports.join(", ")));
    const baud = live.map((/** @type {any} */ r) => r.baud).find(Boolean);
    if (baud && !state.get().connected) { const b = /** @type {HTMLSelectElement} */ ($("baudSel")); if ([...b.options].some(o => o.value === String(baud))) b.value = String(baud); }
  } else if (t.how === "signs") {
    el.innerHTML = `No live port on this variant: on Real ${esc(t.sign ? SIGN_WORDS[t.sign] || t.sign : "it has two signs: pick one on its project page's What it can do card")}.
      Following it here is proposal 0080's group F (not built yet): until then, tick what it shows.`;
  } else el.textContent = t.how === "nothing" ? "It says nothing while it runs: only Sim here, until it has a link, a buzzer or a display." : "";
}
state.on("summary", s => linkWays(s));

// ---- a gamepad on Drive (proposal 0100, step 3; the rules are js/paddrive.js's, Hazard Log M5 and M11)
const pad = { st: /** @type {any} */ (null), id: "", allOffSeen: false, binding: /** @type {any} */ (null), known: /** @type {any[]} */ ([]),
  saved: /** @type {Record<string, any>} */ ({}), saving: false, gp: /** @type {any} */ (null) };
canSave().then(s => { pad.saving = s; });
/** The robot's saved choices for its pads (its gamepad file, proposal 0100 step 4; the browser's on the hosted copy). */
async function loadPadChoices() {
  pad.saved = {}; pad.binding = null;
  const folder = state.get().robot.folder;
  if (!folder) return;
  try { const r = await fetch(`/api/gamepad?robot=${encodeURIComponent(folder)}`); if (r.ok) pad.saved = (await r.json()).pads || {}; } catch (e) {}
}
state.on("robot", () => { loadPadChoices(); });
loadPadChoices();
/** A pad's saved choices: its own, else "any", else this browser's (the hosted copy), else none. @param {string} id */
function savedBinding(id) {
  if (pad.saved[id] || pad.saved.any) return pad.saved[id] || pad.saved.any;
  try { const v = localStorage.getItem("rcr.gamepad." + state.get().robot.folder + "." + id); return v ? JSON.parse(v) : null; } catch (e) { return null; }
}
$("padBar").addEventListener("click", e => {                  // the Gamepad… dialog (js/paddialog.js)
  const t = /** @type {HTMLElement} */ (e.target);
  if (t.id !== "padDlgBtn" || !pad.gp || !session) return;
  openPadDialog({ pad: pad.gp, st: pad.st, known: knownPad(pad.gp.id, pad.known), moves: JSON.parse(session.moves_json()).moves, binding: pad.binding,
    robot: state.get().robot.folder, saving: pad.saving, onSaved: (b, allOffChanged) => {
      pad.binding = b; pad.saved[pad.gp.id] = b;
      if (allOffChanged) {                                       // a new ALL OFF button must be seen pressed before it drives
        try { localStorage.setItem("rcr.padsArmed", JSON.stringify(armedPads().filter(x => x !== pad.gp.id))); } catch (e) {}
        pad.allOffSeen = false;
      }
    } });
});
const driver = padDriver({ send: letter => command(letter), stop: () => allOff() });
fetch("gamepads.json").then(r => r.ok ? r.json() : { pads: [] }).then(j => { pad.known = j.pads || []; }, () => {});
/** The pads armed in this browser (seen to press their four directions and ALL OFF), by the name the browser gives them. */
const armedPads = () => { try { return /** @type {string[]} */ (JSON.parse(localStorage.getItem("rcr.padsArmed") || "[]")); } catch (e) { return []; } };
function keepArmed(/** @type {string} */ id) { try { localStorage.setItem("rcr.padsArmed", JSON.stringify([...new Set([...armedPads(), id])])); } catch (e) {} }
let shownText = "";
/** @param {string} html */
const say = html => { if (html !== shownText) { $("padBar").innerHTML = html; shownText = html; } };
function padFrame() {
  requestAnimationFrame(padFrame);
  const gp = /** @type {any} */ ([...(navigator.getGamepads ? navigator.getGamepads() : [])].find(Boolean));
  if (!gp) { if (pad.id) { driver.lost(); say("The gamepad has gone: nothing more is sent (the move in progress finishes)."); pad.id = ""; } return; }
  if (gp.id !== pad.id) { pad.id = gp.id; pad.st = newState(gp); pad.allOffSeen = false; pad.binding = null; driver.back(); }
  const r = read(gp, pad.st), k = knownPad(gp.id, pad.known), name = esc(k ? k.name : gp.id);
  if (!driveShown()) return;                           // only the part shown takes the pad, as with keys
  const s = session ? JSON.parse(session.moves_json()) : null;
  if (!s) { say(`${name} found. The robot's moves come with Python…`); return; }
  pad.gp = gp;
  if (!pad.binding) pad.binding = savedBinding(gp.id) || defaults(s.moves, gp.buttons.length);
  const b = pad.binding, offName = esc(buttonName(b.allOff, k));
  if (r.pressed.includes(b.allOff)) pad.allOffSeen = true;
  const isArmed = armedPads().includes(gp.id) || armed(pad.st.seen, pad.allOffSeen);
  if (isArmed && !armedPads().includes(gp.id)) keepArmed(gp.id);
  const why = padWhy(s.kind, !!(state.get().robot.rb && state.get().robot.rb.example), kinds()[s.kind] && kinds()[s.kind].gamepad);
  if (why) { say(`${name} found, but ${esc(why)}.`); return; }
  if (!isArmed) {
    const left = ["Up", "Down", "Left", "Right"].filter(n => !pad.st.seen.has(n));
    say(`${name} found. Before it drives: press ${left.length ? esc(left.join(", ")) : "no more directions"}${pad.allOffSeen ? "" : `${left.length ? " and " : ""}button <b>${offName}</b>, its ALL OFF`}
      once each, so we know they reach the computer. <a href="#" id="padTest">Test it first ›</a> <button id="padDlgBtn">Gamepad…</button>`);
    const t = document.getElementById("padTest"); if (t) t.onclick = e => { e.preventDefault(); openTab("gamepad"); };
    return;
  }
  if (!link) { say(`${name} is ready: connect to drive with it. Button <b>${offName}</b> is ALL OFF. <button id="padDlgBtn">Gamepad…</button>`); return; }
  const did = driver.step(b, r);
  say(`${name} drives: the stick walks and turns, its buttons are moves, button <b>${offName}</b> is ALL OFF.
    A held direction goes again only when the robot has answered.${did === "all off" ? " <b>ALL OFF sent.</b>" : ""} <button id="padDlgBtn">Gamepad…</button>`);
}
document.addEventListener("visibilitychange", () => { if (document.hidden) driver.lost(); else driver.back(); });
addEventListener("gamepaddisconnected", () => driver.lost());
requestAnimationFrame(padFrame);

// ---------------------------------------------------------------- the stage's to-do (proposal 0106)
// The robot's current stage, above the work area (js/stagetodo.js). The stop and the link test are done in the list
// and recorded in the variant's stage notes (serve.py /api/stage-record) on Real; on Sim they run on the demo robot and
// are kept only while the page is open (the records are the robot's, never the demo's). Hand ticks stay in this browser.
// Stage 2 for a robot that talks back (proposal 0107, Decision 0054) is the probe: each of its buttons (Find servos,
// Nudge each joint, Read the sensors) tells this page what it found (Robot-Probe/probe.html's messages), which is
// compared with the variant's drawing and add-ons (js/probecheck.js), saved (the findings to the robot's
// Media/Probe/, the row's record to the stage's notes) and shown in the row. When every recorded row is good the
// drawing is signed off (Real only). Nothing marks the stage: its status is worked out from its records and what it
// leaves (Software/robots.py stage_status, Decision 0056), so it's robot-tested once they're all in.
/** ALL OFF went out while the stop's row waits for its answer: {sent, demo}, or null. @type {any} */
let stopAsk = null;
/** The link test while it runs: {trips, seconds}, or null. @type {any} */
let testing = null;
/** The demo robot's stop and link test, this page only (never written). @type {any} */
const simRecords = {};
const tickKey = () => `roost-todo:${state.get().robot.folder}/${state.get().variant.id || ""}/${(currentStage(state.get().summary) || {}).key || ""}`;
/** @returns {Set<number>} */
function ticked() { try { return new Set(JSON.parse(localStorage.getItem(tickKey()) || "[]")); } catch (e) { return new Set(); } }
/** @param {Set<number>} set */
function keepTicked(set) { try { localStorage.setItem(tickKey(), JSON.stringify([...set])); } catch (e) { /* this browser keeps nothing */ } }
/** The stage as the list shows it: on Sim, with this page's demo records. */
function stageNow() {
  const st = currentStage(state.get().summary);
  return st && state.get().link === "demo" ? { ...st, ...simRecords } : st;
}
/** Record a measurement on the stage (the current one, or the one named: a stage done before, run again): written
 *  on Real, kept for this page on Sim. Returns what to say, or "". @param {string} key @param {any} value @param {string} [stage] */
async function record(key, value, stage) {
  if (state.get().link === "demo") { simRecords[key] = value; return "On Sim: tried on the demo robot, kept on this page only (the records are the robot's)."; }
  if (!(await canSave())) return "Not recorded: this copy can't write (run Roost on your PC).";
  const st = currentStage(state.get().summary), q = new URLSearchParams({ robot: state.get().robot.folder, variant: state.get().variant.id || "" });
  const r = await fetch("/api/stage-record?" + q, { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ stage: stage || st.key, key, value }) });
  if (!r.ok) return "Not recorded: " + ((await r.json().catch(() => ({}))).error || r.statusText);
  await robotSummary(true);
  return "";
}
let todoMsg = "";
/** The current stage's Sim readiness gate, from the variant's drawing (js/readiness.js): its measure rows' marks.
 *  @type {ReturnType<typeof gate> | null} */
let gateRows = null;
/** Is a row done? A measure row by its Sim readiness gate (the drawing's values), the others as js/stagetodo.js says.
 *  @param {any} r */
const rowDone = r => { const g = r.do === "measure" && (gateRows || []).find(x => x.step === r.step); return g ? g.met : r.done; };
/** @param {any} r a row (js/stagetodo.js) */
function rowHtml(r) {
  const on = state.get().connected;
  let act = "";
  const still = r.do === "measure";       // nothing moves: it never waits for the stop
  if (r.waits && !still) act = '<span class="muted">after the stop is tried</span>';
  else if (r.record === "stop") {
    act = r.recorded ? esc(recordText("stop", r.recorded)) + ' <button data-todo="stopAgain">Try again</button>'
      : stopAsk ? `ALL OFF went out (${esc(stopAsk.sent)}). <b>Did every servo go limp?</b> <button data-todo="limpYes">Yes</button> <button data-todo="limpNo">No</button>`
      : on ? 'With it lying down and a hand near its switch: <button class="stop" data-todo="allOff">ALL OFF</button> <span class="muted">(or the top bar\'s, or Esc)</span>'
      : '<span class="muted">Connect first (the side column), then ALL OFF</span>';
  } else if (r.record === "link") {
    act = testing ? `${Math.floor(testing.seconds / 60)}:${String(Math.floor(testing.seconds % 60)).padStart(2, "0")} of 5:00, ` +
        `${testing.trips.length} sent, ${testing.trips.filter((/** @type {any} */ t) => t !== null).length} answered <button data-todo="testStop">Stop</button>`
      : (r.recorded ? esc(recordText("link", r.recorded)) + " " : "") +
        (on ? `<button data-todo="testStart">${r.recorded ? "Run it again" : "Start the link test (5 min)"}</button>` : '<span class="muted">Connect first</span>');
  } else if (r.record in PROBE_BUTTON) {
    act = (r.recorded ? esc(recordText(r.record, r.recorded)) + " " : "") + (on
      ? `<button data-part="probe" data-todo="show">${r.recorded ? "Again" : "In the Probe"}: ${esc(PROBE_BUTTON[r.record])}</button>`
      : '<span class="muted">Connect first</span>');
  } else if (r.do === "measure" && MEASURE_STEPS.includes(r.step)) {
    const g = (gateRows || []).find(x => x.step === r.step);
    act = (g ? esc(g.met ? "done: " + g.why : g.why) + " " : "") + `<button data-todo="measure" data-step="${esc(r.step)}" data-say="${esc(r.say)}">${g && g.met ? "Change" : "Enter them"}…</button>`;
  } else if (r.here) act = `<button data-part="${esc(r.here)}" data-todo="show">Show it here</button>`;
  else if (r.page) act = `<a href="#" data-todo="open" data-page="${esc(r.page)}">Open ›</a>`;
  const gated = r.do === "measure" && (gateRows || []).find(x => x.step === r.step);
  const mark = r.record || gated ? `<span class="mark">${(gated ? gated.met : r.done) ? "✓" : "○"}</span>`
    : `<input type="checkbox" data-tick="${r.i}" ${r.done ? "checked" : ""} ${r.waits ? "disabled" : ""} title="Tick it when it's done (kept in this browser)">`;
  return `<li class="${r.waits ? "waits" : ""}">${mark} <span>${esc(r.say)}</span><span class="act">${act}</span></li>`;
}
/** Draw the to-do (or, for a stage with no Control rows, a line and a link; nothing once every stage is robot-tested). */
export function drawTodo() {
  const box = $("stageTodo"), st = stageNow();
  if (!st) { box.hidden = true; return; }
  box.hidden = false;
  const rs = rows(st, ticked());
  if (!hasControlRows(rs)) {
    box.innerHTML = `<p class="muted" style="margin:0">Now: stage ${esc(st.n)}, ${esc(st.name)}. <a href="#" id="todoOpen">Its steps are on the robot's page ›</a></p>`;
  } else {
    const lay = state.get().summary && state.get().summary.layout;
    const layLine = lay && rs.some(r => r.record === "layout") ? `<p class="muted" style="margin:2px 0"><b>Its start layout (${esc(lay.name)}):</b> ${esc(lay.say)}. By hand, servos off: nothing drives it there.</p>` : "";
    box.innerHTML = `<div class="row"><b>Stage ${esc(st.n)}, ${esc(st.name)}</b><span class="muted">${rs.filter(r => rowDone(r)).length} of ${rs.length} done</span>
      <a href="#" id="todoOpen">on the robot's page ›</a></div>${layLine}<ol class="todo">${rs.map(rowHtml).join("")}</ol>
      ${todoMsg ? `<p class="msg">${esc(todoMsg)}</p>` : ""}`;
  }
  $("todoOpen").onclick = e => { e.preventDefault(); openOnStep(st.key); };
}
$("stageTodo").addEventListener("change", e => {
  const t = /** @type {HTMLInputElement} */ (e.target);
  if (!t.dataset.tick) return;
  const set = ticked();
  if (t.checked) set.add(+t.dataset.tick); else set.delete(+t.dataset.tick);
  keepTicked(set); drawTodo();
});
$("stageTodo").addEventListener("click", async e => {
  const b = /** @type {HTMLElement} */ (e.target).closest("[data-todo]");
  if (!b) return;
  const what = /** @type {HTMLElement} */ (b).dataset.todo;
  if (what === "open" || what === "show") e.preventDefault();
  if (what === "show") showPart(/** @type {Part} */ (/** @type {HTMLElement} */ (b).dataset.part || "probe"), true);
  else if (what === "measure") {
    const { variantBody, forgetBody } = await import("./model.js");
    openMeasure({ step: /** @type {HTMLElement} */ (b).dataset.step || "", stepName: /** @type {HTMLElement} */ (b).dataset.say || "", variant: variantId(),
      body: await variantBody(), saving: await canSave(), direct: true,
      onSaved: async () => { forgetBody(); await refreshGate(); todoMsg = await finishStage(); drawTodo(); } });
  }
  else if (what === "open") openTab(/** @type {HTMLElement} */ (b).dataset.page || "robot");
  else if (what === "allOff") allOff();
  else if (what === "stopAgain") { if (state.get().link === "demo") delete simRecords.stop; stopAsk = null; todoMsg = "Press ALL OFF to try the stop again: the new answer replaces the old record."; drawTodo(); }
  else if (what === "limpYes" || what === "limpNo") {
    const yes = what === "limpYes", rec = { date: stamp(new Date()), how: "ALL OFF (the Control Room)", sent: stopAsk.sent, all_limp: yes };
    stopAsk = null;
    todoMsg = (yes ? "" : "Switch it off at its switch now, and find out why before anything else. ") + await record("stop", rec);
    drawTodo();
  } else if (what === "testStop") stopLinkTest();
  else if (what === "testStart") {
    testing = { trips: [], seconds: 0 }; todoMsg = ""; drawTodo();
    try {
      const res = await linkTest(5, t => { testing = t; drawTodo(); });
      const rec = linkRecord(res.trips, { date: stamp(new Date()), seconds: res.seconds, link: res.link, stoppedEarly: res.stoppedEarly });
      testing = null;
      todoMsg = await record("link", rec);
    } catch (err) { testing = null; todoMsg = /** @type {Error} */ (err).message; }
    drawTodo();
  }
});
// ALL OFF went out: the stop's row asks whether every servo went limp (only while it waits for that, or is tried again)
document.addEventListener("roost:alloff", e => {
  const st = stageNow();
  if (!st || !(st.actions || []).some((/** @type {any} */ a) => a.do === "stop") || (st.stop && !todoMsg.startsWith("Press ALL OFF"))) return;
  stopAsk = /** @type {CustomEvent} */ (e).detail; todoMsg = ""; drawTodo();
});
for (const c of /** @type {const} */ (["summary", "connected", "link"])) state.on(c, () => { if (c !== "connected") { stopAsk = null; todoMsg = ""; refreshGate(); } drawTodo(); });
drawTodo();

// ---------------------------------------------------------------- the probe's answers, and a stage that marks itself (proposal 0107)
async function refreshGate() {
  const st = currentStage(state.get().summary);
  if (!st || !st.leaves) { gateRows = null; return; }
  try { const { variantBody } = await import("./model.js"); gateRows = gate(await variantBody(), st.leaves); }
  catch (e) { gateRows = null; }
  drawTodo();
}
/** Does the stage have a row of this record? @param {any} st @param {string} key */
const hasRecord = (st, key) => !!st && (st.actions || []).some((/** @type {any} */ a) => RECORD_OF[a.do] === key);

/** The variant by its id: the one chosen, or (none chosen: the page shows the robot's main one) the one the
 *  summary is of. Never "": a save that names its variant needs the real id (found on the robot, 2026-12-03: the
 *  drawing's sign-off was refused for a variant called ''). */
const variantId = () => { const s = state.get(), sum = s.summary || {}; return s.variant.id || sum.variant || sum.main || ""; };

/** The stage whose list has a row of this record: the current one if it has, else the first that does (one done
 *  before: its probe row can be run again, as the power ramp was for its peak, 2026-12-03). @param {string} key */
function stageWith(key) {
  const st = stageNow(), sum = state.get().summary;
  return hasRecord(st, key) ? st : ((sum && sum.steps) || []).find((/** @type {any} */ x) => hasRecord(x, key)) || null;
}

/** Save the probe's findings to the robot's Media/Probe/. Returns what to say. @param {any} findings */
async function saveFindings(findings) {
  if (!(await canSave())) return "";
  const q = new URLSearchParams({ robot: state.get().robot.folder, variant: variantId() });
  const r = await fetch("/api/probe-findings?" + q, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(findings) });
  const out = await r.json().catch(() => ({}));
  return r.ok ? `Findings saved: ${out.written}.` : "Findings not saved: " + (out.error || r.statusText);
}

/** One of the probe's buttons finished: compare, save, record, and see whether the stage is done.
 *  @param {"servos" | "nudge" | "sensors" | "ramp" | "range" | "zeropose" | "stand"} kind @param {any} d the probe's message */
async function probeAnswered(kind, d) {
  const { variantBody } = await import("./model.js");
  const body = await variantBody(), date = stamp(new Date()), demo = state.get().link === "demo" || !!d.demo;
  const rec = kind === "servos" ? servosRecord(body, d.probeFound, date)
    : kind === "nudge" ? nudgeRecord(body, d.probeNudge, NUDGE_BY, date)
    : kind === "ramp" ? rampRecord(d.probeRamp, date)
    : kind === "range" ? rangeRecord(d.probeRange.joints, date)
    : kind === "zeropose" ? zeroRecord(d.probeZero.joints, date, d.probeZero.pose, d.probeZero.checks)
    : kind === "stand" ? standRecord(d.probeStand, date)
    : sensorsRecord(sensorsOf(d.sensors, body, demo), d.probeSensors, date);
  const saved = !demo && d.findings ? await saveFindings(d.findings) : "";
  const st = stageNow();
  if (!hasRecord(st, kind)) {
    const was = kind === "ramp" || kind === "range" || kind === "zeropose" || kind === "stand" ? stageWith(kind) : null;        // run again after its stage was done
    if (was && !demo) {
      const said = await record(kind, rec, was.key), wrote = !recordGood(kind, rec) || kind === "stand" || kind === "range" ? "" : kind === "ramp" ? await savePower(rec) : await saveZeros(rec);
      todoMsg = [`Stage ${was.n}'s ${PROBE_BUTTON[kind].toLowerCase()}, run again: ${recordText(kind, rec)}.`, said || "Recorded in place of the last.", wrote, saved].filter(Boolean).join(" ");
      drawTodo(); return;
    }
    if (saved) { todoMsg = saved; drawTodo(); }
    return;
  }
  const row = rows(st, ticked()).find(r => r.record === kind);
  if (row && row.waits) { todoMsg = `${PROBE_BUTTON[kind]} isn't recorded yet: try ALL OFF first (the row above). ${saved}`; drawTodo(); return; }
  const said = await record(kind, rec);
  let laid = "";
  const lay = state.get().summary && state.get().summary.layout;
  if (kind === "servos" && lay && hasRecord(st, "layout")) {       // the same readings, against the start layout
    const lr = layoutRecord(body, lay, d.probeFound, date);
    await record("layout", lr);
    laid = `Start layout: ${recordText("layout", lr)}.` + (lr.off.length ? " Lay those joints as the layout says, by hand with the servos off, then Find servos again." : "");
  }
  if (kind === "ramp" && !demo && recordGood("ramp", rec)) laid = await savePower(rec);       // the drawing's power, from its steps
  if (kind === "zeropose" && !demo && recordGood("zeropose", rec)) { laid = await saveZeros(rec); await tellLayout(); }   // the drawing's zeros; the standing test's pose follows them
  const after = await finishStage();
  todoMsg = [`${PROBE_BUTTON[kind]}: ${recordText(kind, rec)}.`, laid, said, saved, after].filter(Boolean).join(" ");
  tellLayout();
  drawTodo();
}
window.addEventListener("message", e => {
  const frame = /** @type {HTMLIFrameElement} */ ($("probeFrame")).contentWindow, d = e.data;
  if (e.origin !== location.origin || e.source !== frame || !d || d.robot !== state.get().robot.name) return;
  const kind = Array.isArray(d.probeFound) ? "servos" : Array.isArray(d.probeNudge) ? "nudge" : Array.isArray(d.probeSensors) ? "sensors"
    : d.probeRamp && Array.isArray(d.probeRamp.steps) ? "ramp" : d.probeRange && Array.isArray(d.probeRange.joints) ? "range" : d.probeZero && Array.isArray(d.probeZero.joints) ? "zeropose" : d.probeStand && Array.isArray(d.probeStand.joints) ? "stand" : "";
  if (kind) probeAnswered(kind, d).catch(err => { todoMsg = "Not recorded: " + err.message; drawTodo(); });
});

/** Write the drawing's power figures from a ramp that ran to its end (the same change the Measure dialog sends).
 *  Returns what to say. @param {any} rec the ramp's record */
async function savePower(rec) {
  const value = rampPower(rec);
  if (!value) return "The drawing's power wasn't written: the ramp has no held-still step with a reading.";
  if (!(await canSave())) return "";
  const robot = state.get().robot.folder;
  const change = { variants: [variantId()], part: null, field: "power", value, how: "measured", source: `the power ramp over its link, the meter typed in at each step, ${rec.date.slice(0, 10)}` };
  const r = await fetch(`/api/body?robot=${encodeURIComponent(robot)}`, { method: "POST", body: JSON.stringify({ changes: [change] }) });
  if (!r.ok) return "The drawing's power wasn't written: " + ((await r.json().catch(() => ({}))).error || r.statusText);
  (await import("./model.js")).forgetBody();
  return `The drawing's power is written: ${value.hold_a} A holding, ${value.max_a} A at most (step ${value.max_step}, ${value.volts_at_max} V).`;
}

/** Write a good zero pose's values as the drawing's zeros. Returns what to say. @param {any} rec the zero pose's record */
async function saveZeros(rec) {
  if (!(await canSave())) return "";
  const r = await fetch(`/api/body?robot=${encodeURIComponent(state.get().robot.folder)}`, { method: "POST", body: JSON.stringify({ changes: zeroChanges(rec, variantId()) }) });
  if (!r.ok) return "The drawing's zeros weren't written: " + ((await r.json().catch(() => ({}))).error || r.statusText);
  (await import("./model.js")).forgetBody();
  const n = rec.joints.filter((/** @type {any} */ j) => j.zero != null).length;
  return `The drawing's zeros are written: ${n} joints` + (n < rec.joints.length ? ` (${rec.joints.length - n} with no angle in the drawing were only held where they lay)` : "") + ".";
}

/** Tell the probe the start layout (proposal 0107): its words, where each joint should read and the way it's free
 *  to be nudged (js/probecheck.js layoutExpect, from the variant's drawing), and whether the nudge must wait for it:
 *  true while the current stage has a layout row with no good record. The demo robot lies in it; the real one is
 *  laid in it by hand. Sent when the stage or the link changes, and when the probe says it's ready. */
async function tellLayout() {
  const s = state.get(), lay = s.summary && s.summary.layout, st = stageNow();
  const frame = /** @type {HTMLIFrameElement} */ ($("probeFrame")).contentWindow;
  if (!frame) return;
  let expect = /** @type {any[]} */ ([]), nudged = /** @type {any[]} */ ([]), ramp = null, zero = null, range = null;
  const rdef = s.summary && s.summary.ramp;
  try {
    const { variantBody } = await import("./model.js"), body = await variantBody();
    if (lay) expect = layoutExpect(body, lay);
    nudged = nudgeResults(body, st && st.nudge);         // what the last nudge settled: the probe can nudge only the rest
    if (stageWith("zeropose")) zero = { tolerance: ZERO_TOLERANCE, poses: ((s.summary && s.summary.zero_poses) || []).map((/** @type {any} */ p) =>
      ({ key: p.key, name: p.name, how: p.how, say: p.say, image: p.image, joints: zeroPlan(body, 100, p) })),
      zerotest: (s.summary && s.summary.zero_test) || null,   // the zero write test (a quick test, proposal 0110): {channel, by, now}
      moves: (s.summary && s.summary.stored_moves) || [],      // its stored moves, run by number once it has stood true (proposal 0110, part B)
      checks: ((s.summary && s.summary.zero_checks) || []).map((/** @type {any} */ c) => ({ key: c.key, name: c.name, say: c.say, image: c.image, joints: zeroPlan(body, 100, c) })) };   // each joint's turn from its zero in the check
    const stt = s.summary && s.summary.stand_test;       // the standing test, its pose from the zeros in the drawing now
    if (zero && stt && stageWith("stand")) { const sp = standPlan(body, s.summary.standing_pose);
      if (sp.joints.length) zero.poses.push({ key: "stand", name: stt.name, how: "stand", say: stt.say, image: stt.image, joints: sp.joints, ready: sp.ready }); }   // its stage, or one done before
    if (stageWith("range")) range = { joints: rangePlan(body) };   // the range check, by hand with the servos off: its stage, or one done before
    if (rdef && stageWith("ramp")) ramp = { rock: rdef.rock, sag: rdef.sag, steps: rampSteps(body, rdef) };   // its stage, or one done before: it can be run again
  } catch (e) { /* no drawing: no layout to check, nothing nudged */ }
  const waits = !!lay && hasRecord(st, "layout") && !rows(st, ticked()).some(r => r.record === "layout" && r.done);
  const checks = (s.summary && s.summary.filmed_checks) || [];   // the checks kept in its link program (RoboNova proposal 0116)
  frame.postMessage({ roost: { robot: s.robot.name, layout: lay ? { name: lay.name, say: lay.say, tolerance: lay.tolerance, expect } : null, layoutFirst: waits, nudged, ramp, range, zero, checks } }, location.origin);
}
window.addEventListener("message", e => {
  if (e.origin === location.origin && e.source === /** @type {HTMLIFrameElement} */ ($("probeFrame")).contentWindow && e.data && e.data.roost === "ready") tellLayout();
});
for (const c of /** @type {const} */ (["summary", "connected", "link"])) state.on(c, () => { tellLayout(); });

/** A stage the probe records (its list has the probe's rows), once every recorded row is good: the drawing signed
 *  off (if it isn't), then what's left before its status, worked out, is robot-tested (Decision 0056: nothing
 *  marks it). Real only. Returns what to say. */
async function finishStage() {
  const st = stageNow();
  if (!st || !Object.keys(PROBE_BUTTON).some(k => hasRecord(st, k))) return "";
  const recorded = rows(st, ticked()).filter(r => r.record);
  if (!recorded.every(r => r.done)) return "";
  if (state.get().link === "demo") return "Every row is done on the demo robot. On the real robot this signs off the drawing, and the stage is robot-tested once what it leaves is met.";
  if (!(await canSave())) return "";
  const robot = state.get().robot.folder, variant = variantId(), today = stamp(new Date()).slice(0, 10);
  const { variantBody, forgetBody } = await import("./model.js");
  let body = await variantBody(), said = "";
  if (st.leaves.body && !(body && body.measured && body.measured.channels)) {
    const r = await fetch(`/api/body?robot=${encodeURIComponent(robot)}`, { method: "POST", body: JSON.stringify({ changes: [signoffChange(variant, probeSignoff(today))] }) });
    if (!r.ok) return "The drawing wasn't signed off: " + ((await r.json().catch(() => ({}))).error || r.statusText);
    forgetBody(); body = await variantBody(); said = "The drawing is signed off. ";
  }
  gateRows = gate(body, st.leaves);
  if (!gateOpen(gateRows)) return said + "Left before the stage is robot-tested: " + gateRows.filter(g => !g.met).map(g => `${g.step} (${g.why})`).join("; ") + ".";
  document.dispatchEvent(new CustomEvent("stageschange", { detail: robot }));
  const now = await robotSummary(true), done = (now && now.steps || []).find((/** @type {any} */ x) => x.key === st.key);
  return said + (done && done.status === "robot-tested" ? `Stage ${st.n}, ${st.name}: robot-tested ${done.date || today}, worked out from what was recorded.`
    : `Stage ${st.n}, ${st.name}: every row recorded; its status is ${done ? done.status : "worked out on the robot's page"}.`);
}
refreshGate();

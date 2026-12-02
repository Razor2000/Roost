// @ts-check
// A robot's checks (proposal 0099): what passes and fails on it as it is now, since when, and what that holds back.
// The detail on its Checks tab (one row per check, a variant's own where a check runs once per variant), a summary
// on its project page beside the stages (what fails and what it holds back), and the Roost's mark (home.js).
//
// They come from serve.py's /api/checks (Software/checks.py). The fast ones run when the page asks and a file in
// the robot's folder has changed since they last ran: on opening the page, after each save in the app (the save
// changes a file), and when a file changes outside the app (by hand or by git), which the page notices by asking
// again every WATCH_MS while the project page or the Checks tab is open. The slow ones (a simulator run, a test
// that takes seconds) are never run here: "Queue" puts them on the Experiments queue, and they run when the
// maintainer presses Start (Decision 0019). Stale saved results have Rerun, which queues them too.
// Without serve.py (the hosted copy) there are no checks to show: it says so.
import { $, esc, loadingHTML } from "./util.js";
import { state } from "./state.js";
import { canSave } from "./store.js";

/** How often the open page asks whether the robot's folder changed (the server runs the fast checks if it did). */
export const WATCH_MS = 15000;
/** The marks for each state. */
export const MARKS = /** @type {Record<string, string>} */ ({ passed: "✔", failed: "✗", "not run yet": "○" });

/** The last answer, per robot. @type {Record<string, any>} */
const seen = {};

/** A robot's checks from serve.py (null on the hosted copy). @param {string} robot @param {boolean} [run] */
export async function fetchChecks(robot, run = false) {
  if (!(await canSave())) return null;
  const r = await fetch(`/api/checks?robot=${encodeURIComponent(robot)}${run ? "&run=1" : ""}`, { cache: "no-store" });
  const d = await r.json();
  if (!r.ok) throw new Error(d.error || r.statusText);
  seen[robot] = d;
  return d;
}

/** A check's name with its variant, if it runs once per variant. @param {any} c */
const named = c => esc(c.name) + (c.variant ? ` <span class="muted">(${esc(c.variant)})</span>` : "");

/** What the failing checks hold back, in words (impact from Software/checks.py). @param {any} imp */
export function impactHTML(imp) {
  const parts = [];
  if (imp.stages.length) parts.push("<b>Stages:</b> " + imp.stages.map((/** @type {any} */ s) =>
    `<span class="tag bad" title="Waiting on: ${esc(s.by.join("; "))}">${esc(s.n)}. ${esc(s.name)}</span>`).join(" "));
  if (imp.moves.length) parts.push(`<b>Moves mapping leaves out:</b> ${esc(imp.moves.slice(0, 12).join(", "))}${imp.moves.length > 12 ? ` and ${imp.moves.length - 12} more` : ""}`);
  if (imp.tables.length) parts.push(`<b>Out of date:</b> ${esc(imp.tables.join("; "))}`);
  if (imp.programs.length) parts.push(`<b>Programs:</b> ${esc(imp.programs.join(", "))}`);
  return parts.join("<br>");
}

/** The summary on the project page: how many pass, what fails and what it holds back. @param {any} d */
export function summaryHTML(d) {
  if (!d) return "";
  const s = d.summary, link = `<a href="#robot/${esc(d.robot)}/checks" data-open-checks>Its checks ›</a>`;
  if (!s.failed) return `<div class="checksum ok"><b>Checks:</b> ${s.passed} of ${s.total} pass${s["not run yet"] ? `, ${s["not run yet"]} not run yet (slow: queued from its checks)` : ""}. ${link}</div>`;
  return `<div class="checksum bad"><b>Checks:</b> ${s.failed} of ${s.total} fail: ${esc(s.failing.join("; "))}. ${link}
    <div class="muted" style="margin-top:4px">What that holds back:</div><div>${impactHTML(d.impact) || '<span class="muted">nothing else</span>'}</div></div>`;
}

/** One check's row on the Checks tab. @param {any} c */
function rowHTML(c) {
  const cls = c.state === "passed" ? "ok" : c.state === "failed" ? "bad" : "";
  const lines = (c.state === "failed" ? c.why : c.note).map((/** @type {string} */ l) => `<div>${esc(l)}</div>`).join("");
  const stops = ["stages", "moves", "tables", "programs"].filter(k => c.stops[k].length).map(k =>
    `${k === "stages" ? "stages " + esc((c.stages_named || c.stops[k]).join(", ")) : esc(k) + ": " + esc(c.stops[k].slice(0, 8).join(", "))}`).join(" · ");
  const when = c.state === "failed" && c.since ? `<div class="muted">Failing since ${esc(c.since)}${c.last_pass ? `; last passed ${esc(c.last_pass)}` : ""}${
    c.change.length ? `<br>Since its last pass: ${esc(c.change.join("; "))}` : ""}</div>` : c.ran ? `<div class="muted">Ran ${esc(c.ran)}</div>` : "";
  const slow = c.slow ? (c.queued ? '<span class="tag">queued: runs at Start (Experiments)</span>'
    : `<button data-queue="${esc(c.id)}" title="Put it on the Experiments queue: it runs when Start is pressed (Decision 0019)">Queue</button>`) : "";
  const rerun = c.state === "failed" && c.rerun.length ? `<button data-rerun='${esc(JSON.stringify(c.rerun))}' title="Queue these results to be worked out again (they run at Start)">Rerun</button>` : "";
  return `<tr class="${cls}"><td class="mk">${MARKS[c.state] || ""}</td><td><b>${named(c)}</b>${c.slow ? ' <span class="tag">slow</span>' : ""}
      <div class="muted">${esc(c.about)}</div>${lines ? `<div class="chkwhy">${lines}</div>` : ""}${when}</td>
    <td class="muted">${stops ? "Holds back: " + stops : ""}</td><td>${slow} ${rerun}</td></tr>`;
}

/** The whole Checks tab. @param {any} d */
export function checksHTML(d) {
  const s = d.summary;
  return `<div class="row"><h2 style="margin:0">Checks</h2>
      <span class="muted">${s.passed} pass, ${s.failed} fail, ${s["not run yet"]} not run yet${d.ran ? ` · fast ones ran ${esc(d.ran)}` : ""}</span>
      <button id="checksRun" title="Run its fast checks again now (they run by themselves when a file in its folder changes)">Run the fast ones</button>
      <button id="checksQueue" title="Its slow checks onto the Experiments queue: they run when Start is pressed (Decision 0019)">Queue the slow ones</button>
      <span class="msg" id="checksMsg"></span></div>
    <p class="muted">What's true of this robot as it is now (proposal 0099). The developers' check tests the software on
      frozen test robots only; these test the robot. A fast check runs when its page opens, after a save and when a file in its folder changes.</p>
    ${s.failed ? `<div class="card"><b>What the failing checks hold back</b><div>${impactHTML(d.impact) || '<span class="muted">nothing else</span>'}</div></div>` : ""}
    <table class="checks"><thead><tr><th></th><th>Check</th><th>If it fails</th><th></th></tr></thead>
      <tbody>${d.checks.map(rowHTML).join("")}</tbody></table>`;
}

/** Draw the Checks tab for the robot chosen. @param {boolean} [run] */
export async function drawChecks(run = false) {
  const box = $("checksPage"), robot = state.get().robot.folder;
  if (!box) return;
  if (!robot) { box.innerHTML = '<p class="muted">A profile of your own has no robot folder, so no checks.</p>'; return; }
  if (!seen[robot] || run) box.innerHTML = loadingHTML(run ? "Running its fast checks…" : "Reading its checks (the fast ones run if anything changed)…");
  let d;
  try { d = await fetchChecks(robot, run); }
  catch (e) { box.innerHTML = `<p class="msg bad">Couldn't read its checks: ${esc(String(/** @type {Error} */ (e).message || e))}</p>`; return; }
  if (!d) { box.innerHTML = '<p class="muted">A robot\'s checks run on this PC: start the Control Room with serve.py (its run file).</p>'; return; }
  if (state.get().robot.folder !== robot) return;
  box.innerHTML = checksHTML(d);
  const say = (/** @type {string} */ t) => { $("checksMsg").textContent = t; };
  $("checksRun").onclick = () => drawChecks(true);
  const queue = async (/** @type {string} */ id) => {
    const r = await fetch(`/api/checks/queue?robot=${encodeURIComponent(robot)}${id ? "&id=" + encodeURIComponent(id) : ""}`, { method: "POST" });
    const j = await r.json();
    if (!r.ok) { say(j.error || r.statusText); return; }
    seen[robot] = j; box.innerHTML = checksHTML(j); wire(); say(j.ok + ": they run when Start is pressed (Experiments)");
  };
  const wire = () => {
    $("checksRun").onclick = () => drawChecks(true);
    $("checksQueue").onclick = () => queue("");
    box.querySelectorAll("[data-queue]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => queue(/** @type {HTMLElement} */ (b).dataset.queue || ""));
    box.querySelectorAll("[data-rerun]").forEach(b => /** @type {HTMLElement} */ (b).onclick = async () => {
      const said = [];
      for (const x of JSON.parse(/** @type {HTMLElement} */ (b).dataset.rerun || "[]")) {
        const r = await fetch(`/api/batch/rerun?kind=${encodeURIComponent(x.kind)}&name=${encodeURIComponent(x.name)}`, { method: "POST" });
        const j = await r.json();
        said.push(r.ok ? j.ok : j.error);
      }
      say(said.join("; ") + " (they run when Start is pressed: Experiments)");
    });
  };
  wire();
}

/** Fill the project page's summary box (id checksSum), then keep it current. */
export async function drawChecksSummary() {
  const box = document.getElementById("checksSum"), robot = state.get().robot.folder;
  if (!box || !robot) return;
  if (seen[robot]) box.innerHTML = summaryHTML(seen[robot]);
  else box.innerHTML = '<div class="checksum muted">Checks: reading them (the fast ones run if anything in its folder changed)…</div>';
  try {
    const d = await fetchChecks(robot);
    if (state.get().robot.folder === robot && document.getElementById("checksSum")) box.innerHTML = summaryHTML(d);
  } catch (e) { box.innerHTML = `<div class="checksum muted">Checks: couldn't read them (${esc(String(/** @type {Error} */ (e).message || e))})</div>`; }
}

/** Ask again every WATCH_MS while its project page or Checks tab is open: the server runs the fast checks only if a
 *  file in the robot's folder changed (by hand or by git), and the page redraws only if the answer did. */
export function watchChecks() {
  setInterval(async () => {
    const tab = state.get().tab, robot = state.get().robot.folder;
    if (document.hidden || !robot || !(tab === "robot" || tab === "checks")) return;
    const before = JSON.stringify(seen[robot] || null);
    try { await fetchChecks(robot); } catch (e) { return; }
    if (JSON.stringify(seen[robot]) === before) return;
    if (tab === "checks") drawChecks(); else if (document.getElementById("checksSum")) /** @type {HTMLElement} */ (document.getElementById("checksSum")).innerHTML = summaryHTML(seen[robot]);
  }, WATCH_MS);
}

// @ts-check
// The Roost (home.html, proposals 0037 and 0047): the Control Room's Home, and on its own the hosted
// copy's front page. Two parts, each drawn from the files that already say it, never copied
// (the mission has a tab of its own, mission.html):
//   1. The Roost: every robot folder (js/robotlist.js) as a box, a small logo and the basics: where
//      its main variant is now (its variants: js/variantsfile.js, through js/stages.js) and how many variants it
//      has; an empty box to add a robot; the demo robots in a row of their own at the bottom. A box
//      opens the robot's project page (in the app it asks the page around it, window.postMessage;
//      on its own it opens index.html#robot/<folder>). A robot taken out of the Roost (roost.json,
//      Software/roost.py, proposal 0052) isn't shown: its folder is kept. The empty box opens what's
//      here and not in the Roost yet (serve.py /api/roost): robots taken out, to put back; folders
//      under a kind with no robot.json yet; and every kind, with its demo robot to start from.
//      A robot whose checks fail (serve.py /api/checks/all, Software/checks.py, proposal 0099) has a mark on its
//      box, saying which and what they hold back; it opens its Checks tab. Only from their records: nothing is run.
//   2. Where everything is: home.json.
// postMessage: https://developer.mozilla.org/docs/Web/API/Window/postMessage
import { fetchJsonc } from "./js/jsonc.js";
import { fetchVariants, fetchDrawing } from "./js/variantsfile.js";
import { toHTML, esc } from "./js/markdown.js";
import { robotEntries } from "./js/robotlist.js";
import { robotStages, mainNotes, now, counted, statusClass, bestStatus, unitOf } from "./js/stages.js";
import { robotOrder } from "./js/choices.js";

const MAPPING = "../Mapping/", TOP = "../../";
const inApp = window.top !== window;
/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));

/** Open a tab of the app: in the app, ask it; on its own, open the app there. @param {string} tab */
function openTab(tab) {
  if (inApp) window.parent.postMessage({ openTab: tab }, location.origin);
  else location.href = "index.html#" + encodeURIComponent(tab);
}
/** Open a robot's project page, or one of its tabs. @param {string} folder @param {string} [tab] */
function openRobot(folder, tab = "robot") {
  if (inApp) window.parent.postMessage({ openRobot: { robot: folder, tab } }, location.origin);
  else location.href = "index.html#robot/" + folder + (tab === "robot" ? "" : "/" + tab);
}

/** A mark on each box whose robot's checks fail (proposal 0099), from their records (nothing run): which fail, and
 *  the stages they hold back; it opens the robot's Checks tab. Without serve.py (the hosted copy): no marks. */
export function checkMarkHTML(/** @type {any} */ r) {
  const s = r.summary, stages = r.impact.stages.map((/** @type {any} */ x) => `${x.n}. ${x.name}`);
  const says = `${s.failed} check${s.failed === 1 ? "" : "s"} failing: ${s.failing.join("; ")}${stages.length ? ". Holds back stages " + stages.join(", ") : ""}`;
  return `<span class="chk" role="link" tabindex="0" data-checks="${esc(r.robot)}" title="${esc(says)} (opens its checks)" aria-label="${esc(says)}">✗ ${s.failed}</span>`;
}
async function markChecks() {
  let d = null;
  try { const r = await fetch("/api/checks/all", { cache: "no-store" }); if (r.ok) d = await r.json(); } catch (e) {}
  if (!d) return;
  for (const r of d.robots) {
    const box = document.querySelector(`button[data-robot="${CSS.escape(r.robot)}"]`);
    if (!box || !r.summary.failed) continue;
    box.insertAdjacentHTML("beforeend", checkMarkHTML(r));
  }
  document.querySelectorAll("[data-checks]").forEach(m => {
    const go = (/** @type {Event} */ e) => { e.stopPropagation(); openRobot(/** @type {HTMLElement} */ (m).dataset.checks || "", "checks"); };
    /** @type {HTMLElement} */ (m).onclick = go;
    /** @type {HTMLElement} */ (m).onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(e); } };
  });
}
// a tab link anywhere on the page (data-tab): open it in the app
document.addEventListener("click", e => {
  const a = /** @type {HTMLElement} */ (e.target).closest("a[data-tab]");
  if (a) { e.preventDefault(); openTab(/** @type {HTMLElement} */ (a).dataset.tab || ""); }
});

// ------------------------------------------------------------------ 1. the Roost
/** A robot's box: logo, name, kind, where its main variant is now, how many variants. @param {any} r */
export function boxHTML(r) {
  const kindDir = r.robot.split("/")[0], at = now(r.stages), can = counted(r.stages);
  const done = can.filter(st => st.status === "robot-tested").length;
  const best = bestStatus(r.stages), n = r.variants || 1;
  const dotSays = best === "not started" ? "Not started yet" : `Furthest so far: ${best}`;
  return `<button class="box" data-robot="${esc(r.robot)}" title="Open its project page">
    <span class="dot ${statusClass(best)}" title="${esc(dotSays)}" role="img" aria-label="${esc(dotSays)}"></span>
    <img src="${TOP}${esc(kindDir)}/logo.svg" alt="">
    <h3>${esc(r.rb.name || r.name)}</h3>
    <span class="meta">${esc(r.rb.kind || "")}${r.rb.series ? ", series " + r.rb.series : ""}</span>
    ${r.rb.made_from && r.rb.made_from.robot ? `<span class="meta">made from ${esc(String(r.rb.made_from.robot).split("/").pop())}</span>` : ""}
    <span class="now" title="Counted over the ${can.length} stages it can do (a stage it hasn't what it needs for isn't counted)">${at ? `Stage ${esc(at.n)}: ${esc(at.name)} (${done} of ${can.length} done)` : "Every stage it can do robot-tested"}</span>
    <span class="meta">${n} variant${n === 1 ? "" : "s"}${at && at.status !== "not started" ? " · " + esc(at.status) : ""}</span></button>`;
}

/** Each robot's stages (its main variant's) and how many variants it has in the Roost (less those taken
 * out); those it can't do marked ("cant", from serve.py's /api/greyed; on the hosted copy none are).
 * @param {any} e @param {any} shared @param {Record<string, string>} [gone] its variants taken out
 * @param {Record<string, string>} [can] its stages it can't do: {key: what it needs} (undefined: not known, on the hosted copy) */
async function readRobot(e, shared, gone = {}, can) {
  const cant = can || {};
  e.stages = [];
  if (!e.robot || !e.rb || !e.rb.paths || !e.rb.paths.variants) return;
  try {
    const file = await fetchVariants(e.robot, TOP + e.robot + "/", e.rb), main = file.main || "stock";
    // its statuses worked out on its main variant's drawing (Decision 0056; a demo robot's run records stand)
    const drawn = e.rb.example ? { body: null, from: "" } : await fetchDrawing(e.robot, TOP + e.robot + "/", e.rb, file, main);
    e.stages = robotStages(shared, mainNotes(file), e.rb.kind || "", { body: drawn.body, sameUnit: !drawn.from || unitOf(file, drawn.from) === unitOf(file, main),
      talks: can ? !cant.talks : !!e.rb.talks_back,      // Talks to the Control Room greyed: it doesn't talk back
      example: !!e.rb.example, own: drawn.from === main }).map(st => cant[st.key] ? { ...st, cant: cant[st.key] } : st);
    e.variants = Object.keys(file.variants || {}).filter(k => !(k in gone)).length;
  } catch (err) {}
}

function drawRoost(/** @type {any[]} */ robots) {
  const real = robots.filter(r => !r.rb.example), demos = robots.filter(r => r.rb.example);
  el("roost").innerHTML = real.map(boxHTML).join("") +
    `<button class="box empty" id="addBox" aria-expanded="false" aria-controls="addPanel"
       title="What's here and not in the Roost yet: robots taken out, folders with no robot.json, and each kind"><b>+</b><span>Add a robot</span></button>`;
  el("demos").innerHTML = demos.map(boxHTML).join("");
  document.querySelectorAll("button[data-robot]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => openRobot(/** @type {HTMLElement} */ (b).dataset.robot || ""));
  el("addBox").onclick = () => {
    const panel = el("addPanel"), open = panel.hidden;
    panel.hidden = !open;
    el("addBox").setAttribute("aria-expanded", String(open));
    if (open) drawAdd();
  };
}

const STEPS = `${TOP}Development/Proposals/0002-add-a-robot-step-by-step.md`;
/** A kind's folder to its name on the Add a robot page (addrobot.py's FOLDERS, turned round). @type {Record<string, string>} */
const KIND_OF = { Humanoid: "humanoid", Arm: "arm", Car: "car", Hexapod: "hexapod", Flying: "quadcopter" };
/** The ＋ box's panel: what's here and not in the Roost yet (serve.py /api/roost, Software/roost.py
 * not_added). Without serve.py (the hosted copy), only how a robot is added. */
async function drawAdd() {
  const panel = el("addPanel");
  /** @type {any} */
  let n = null;
  try { const r = await fetch("/api/roost", { cache: "no-store" }); if (r.ok) n = await r.json(); } catch (e) {}
  const how = `<p class="muted">A new robot is a folder <code>&lt;Kind&gt;/&lt;Name&gt;/</code> with its <code>robot.json</code> and a stock variant,
    copied from its kind's demo robot: <a href="${STEPS}" target="_blank" rel="noopener">the steps (proposal 0002)</a>.</p>`;
  const start = `<p><a class="primary button" href="addrobot.html" target="_top" style="display:inline-block;padding:6px 12px;border-radius:8px;text-decoration:none"
    title="The Add a robot page: a new robot from one of its kind's examples, step by step (proposal 0049)">＋ Start a new robot</a></p>`;
  if (!n) { panel.innerHTML = start + how + '<p class="muted">Run the Control Room on the PC (serve.py) to see the folders and robots not in the Roost.</p>'; return; }
  const link = (/** @type {string} */ f, /** @type {string} */ t) => `<a href="${TOP}${esc(f)}" target="_blank" rel="noopener">${esc(t)}</a>`;
  panel.innerHTML = `${start}<h3>Taken out of the Roost</h3>${n.removed.length ? `<ul>${n.removed.map((/** @type {any} */ r) =>
      `<li><img src="${TOP}${esc(r.robot.split("/")[0])}/logo.svg" alt=""><b>${esc(r.name)}</b> <span class="muted">${esc(r.robot)}, out since ${esc(r.date)}${r.example ? ", a demo robot" : ""}</span>
        <button data-back="${esc(r.robot)}">Put it back</button></li>`).join("")}</ul>`
      : '<p class="muted">None: every robot with a folder is in the Roost. (A robot\'s project page can take it out; nothing is deleted.)</p>'}
    <h3>Folders with no robot.json yet</h3>${n.folders.length ? `<ul>${n.folders.map((/** @type {any} */ f) =>
      `<li><img src="${TOP}${esc(f.kind)}/logo.svg" alt=""><b>${esc(f.folder)}</b> ${f.readme ? link(f.readme, "its README") : ""}
        <span class="muted">: give it a robot.json, copied from its kind's demo robot</span></li>`).join("")}</ul>`
      : '<p class="muted">None.</p>'}
    <h3>The kinds</h3><ul>${n.kinds.map((/** @type {any} */ k) =>
      `<li><img src="${TOP}${esc(k.kind)}/logo.svg" alt=""><b>${esc(k.kind)}</b> <span class="muted">${k.robots ? `${k.robots} robot${k.robots === 1 ? "" : "s"} in the Roost` : "no robot of this kind yet"}</span>
        ${k.demo ? `<button data-demo="${esc(k.demo)}" title="Its demo robot: the one to copy a new ${esc(k.kind.toLowerCase())} from">Its demo robot</button>
          <a href="addrobot.html?kind=${esc(KIND_OF[k.kind] || "")}" target="_top" title="The Add a robot page, this kind picked">Start from this kind</a>` : ""}</li>`).join("")}</ul>
    ${how}<p class="msg" id="addMsg"></p>`;
  panel.querySelectorAll("button[data-demo]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => openRobot(/** @type {HTMLElement} */ (b).dataset.demo || ""));
  panel.querySelectorAll("button[data-back]").forEach(b => /** @type {HTMLElement} */ (b).onclick = async () => {
    try {
      const r = await fetch("/api/roost", { method: "POST", body: JSON.stringify({ robot: /** @type {HTMLElement} */ (b).dataset.back, removed: false }) });
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || r.statusText);
      await main(); el("addPanel").hidden = false; drawAdd();
    } catch (e) { el("addMsg").className = "msg bad"; el("addMsg").textContent = String(/** @type {Error} */ (e).message || e); }
  });
}

// ------------------------------------------------------------------ 2. where everything is
function drawPath(/** @type {any} */ home) {
  el("path").innerHTML = home.steps.map((/** @type {any} */ s) => `<div class="step"><h3>${esc(s.name)}</h3><p>${esc(s.about)}</p>` +
    `<p style="margin-top:6px">${s.docs.map((/** @type {string[]} */ [f, label]) => `<a href="${TOP}${esc(f)}" target="_blank" rel="noopener">${esc(label)}</a>`).join("")}</p></div>`).join("");
}

async function main() {
  const [home, shared, robots, rst, greyed] = await Promise.all([fetchJsonc("home.json"), fetchJsonc("../stages.json"), robotEntries(MAPPING),
    fetchJsonc(TOP + "roost.json").catch(() => ({})),
    fetch("/api/greyed", { cache: "no-store" }).then(r => r.ok ? r.json() : {}).catch(() => ({}))]);   // none on the hosted copy
  const out = /** @type {any} */ (rst).robots_removed || {};          // taken out of the Roost: their folders kept
  const withFolder = robotOrder(robots.filter(r => r.robot && r.rb && !(r.robot in out)));
  await Promise.all(withFolder.map(r => readRobot(r, shared, (/** @type {any} */ (rst).variants_removed || {})[r.robot], greyed[r.robot])));
  drawRoost(withFolder);
  drawPath(home);
  markChecks();
}
main().catch(e => { el("roost").innerHTML = `<p class="muted">Couldn't read the robots: ${esc(String(e.message || e))}</p>`; });

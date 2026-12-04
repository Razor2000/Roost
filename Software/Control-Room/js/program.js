// @ts-check
// The Robot Control Room: the Program tab. The robot's own programs in its native language
// (for the RoboNova: roboBASIC on the MR-C3024): choose one, change its settings (which
// regenerates it), check it before compiling, open it in roboBASIC, and record what was
// compiled and what's on the robot. Needs serve.py on this PC (Software/Programming/programs.py).
import { $, esc, noFolder, isExample, waitFor, loadingHTML, keyboardClick, onPress } from "./util.js";
import { state } from "./state.js";
import { robotSummary } from "./project.js";   // called, never at load: project.js imports this module

/** The page's Python maker (js/python.js), loaded only on the hosted copy, when it's first needed.
 *  @param {string} robot @param {string} variant @param {string} what */
const makeInPage = async (robot, variant, what) => (await import("./python.js")).makeInPage(robot, variant, what);

/** @type {any} */
let data = null;
let chosen = "";
/** The hosted copy (no serve.py): its programs are made in the page by Pyodide (proposal 0096, Decision 0052). */
let hosted = false;
/** A program to make for the variant as soon as its detail is drawn (a stage's Upload step, proposal 0096). */
let autoMake = "";

const STATUS = {
  "compiled": ["ok", "compiled"],
  "changed since compiled": ["warn", "changed since compiled"],
  "not recorded": ["", "not recorded (has an old .obj)"],
  "never compiled": ["", "never compiled"],
};

/** @param {string} text @param {boolean} [bad] */
function say(text, bad) {
  const m = $("progMsg");
  m.textContent = text;
  m.className = "msg " + (bad ? "bad" : "ok");
}

/** @param {string} path @param {RequestInit} [init] */
async function api(path, init) {
  const sep = path.includes("?") ? "&" : "?";
  const what = path.startsWith("/regenerate") || path.startsWith("/settings") ? "Regenerating the programs"
    : path.startsWith("/open") ? "Opening roboBASIC" : path.startsWith("/mark") ? "Recording it" : "Reading the programs";
  return waitFor(what, (async () => {
    const { robot, variant } = state.get();                // a variant's own folder, Programs/<variant>/ (proposal 0060)
    const r = await fetch("/api/programs" + path + sep + "robot=" + encodeURIComponent(robot.folder)
      + (variant.id ? "&variant=" + encodeURIComponent(variant.id) : ""), { cache: "no-store", ...init });
    const j = await r.json().catch(() => ({ error: "the server didn't answer (is serve.py running?)" }));
    if (!r.ok || j.error) throw new Error(j.error || r.statusText);
    return j;
  })());
}

/** Choose a program in the table before the tab opens (a step's "Upload a program": its program,
 *  as the stage's note names it, "Get-It-Working.bas" or "Probe"). @param {string} name */
export function chooseProgram(name) {
  chosen = name.replace(/\.[a-z]+$/i, "");
  autoMake = chosen;                                  // the Upload step: made for this variant now
  if (data) draw();
}

export async function loadPrograms() {
  if (isExample()) {                                 // an example profile: no programs to show
    data = null;
    $("progTable").querySelector("tbody").innerHTML = "";
    $("progDetail").innerHTML = "";
    $("progHead").innerHTML = noFolder("programs to compile or download");
    $("progRegen").disabled = $("progRefresh").disabled = true;
    return;
  }
  if (state.get().robot.rb && !state.get().robot.rb.programming) {           // a folder with no programs yet (the arms, the car)
    data = null;
    $("progTable").querySelector("tbody").innerHTML = "";
    $("progDetail").innerHTML = "";
    $("progHead").innerHTML = `<p class="muted"><b>${esc(state.get().robot.name)}</b> has no programs here yet (no "programming" section in
      its robot.json). Its firmware record, if it has one, is below.</p>`;
    $("progRegen").disabled = $("progRefresh").disabled = true;
    return;
  }
  $("progRegen").disabled = $("progRefresh").disabled = false;
  if (!data) $("progHead").innerHTML = loadingHTML(`Reading ${state.get().robot.name}'s programs…`);
  try {
    data = await api("");
  } catch (e) {
    $("progTable").querySelector("tbody").innerHTML = "";
    $("progDetail").innerHTML = "";
    const info = await fetch("/api/info", { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null);
    $("progHead").innerHTML = info && info.server === "serve.py"
      ? `<span class="tag warn">serve.py is an older copy</span> It was started before the Program tab was added: stop it and start it again `
        + "(<code>.venv/Scripts/python.exe Software/Control-Room/serve.py</code>), then <b>Refresh</b>. "
        + `<span class="muted">(${esc(/** @type {Error} */ (e).message)})</span>`
      : "";
    if (!info) await showHosted();                     // the hosted copy: made in the page
    return;
  }
  hosted = false;
  draw();
}

/** The hosted copy (no serve.py): the variant's programs listed and made in the page by Pyodide, the same maker as
 *  serve.py (proposal 0096 step 5, Decision 0052); a made one is shown and downloaded, never written. */
async function showHosted() {
  const { robot, variant } = state.get();
  hosted = true;
  $("progRegen").disabled = $("progRefresh").disabled = true;
  $("progHead").innerHTML = loadingHTML(`Loading ${robot.name}'s program maker in the page (Python: the first time about 10 MB)…`);
  try {
    const list = await makeInPage(robot.folder, variant.id || "", "list");
    $("progHead").innerHTML = `<b>${esc(robot.name)}</b>: on the hosted copy its programs are made here in the page, for <b>${esc(list.variant)}</b>,
      by the same maker as on the PC; download one to compile it in roboBASIC. (On the PC, <code>serve.py</code> keeps them in the project.)`
      + madeForHTML(list.made_for);
    $("progTable").querySelector("tbody").innerHTML = list.wanted.map((/** @type {string} */ n) =>
      `<tr data-prog="${esc(n)}" style="cursor:pointer"><td><b>${esc(n)}</b></td><td>made in the page</td><td></td><td></td></tr>`).join("");
    $("progTable").querySelectorAll("tr[data-prog]").forEach((/** @type {HTMLElement} */ tr) => tr.onclick = () => {
      const n = tr.dataset.prog || "";
      $("progDetail").innerHTML = `<h2>${esc(n)}</h2><div id="progMade"></div>`;
      makeIt(n, false);
    });
    keyboardClick($("progTable").querySelectorAll("tr[data-prog]"));
    if (autoMake && list.wanted.includes(autoMake)) { const n = autoMake; autoMake = ""; $("progDetail").innerHTML = `<h2>${esc(n)}</h2><div id="progMade"></div>`; makeIt(n, false); }
  } catch (e) {
    $("progHead").innerHTML = "The Program tab needs the app served by <code>serve.py</code> on this PC "
      + "(<code>.venv/Scripts/python.exe Software/Control-Room/serve.py</code>), or, on the hosted copy, Python in the page, which didn't load: "
      + `<span class="muted">${esc(/** @type {Error} */ (e).message)}</span>`;
  }
}

/** How the variant talks, and so which build its programs need (proposal 0080, step D5); each variant's are made for it (group E: Software/Programming/robobasic/). */
async function showTalks() {
  /** @type {any} */
  let s = null;
  try { s = await robotSummary(); } catch (e) { return; }
  const t = s && s.talks, el = document.getElementById("progTalks");
  if (!el || !t || !t.how) return;
  const v = (s.variants[s.variant] || {}).name || s.variant;
  const build = t.how === "live" ? `the live build (it answers over ${t.transports.join(", ")})`
    : t.how === "signs" ? (t.sign ? `the ${t.sign === "beeps" ? "beeps" : "LCD"} build` : "a build for one of its signs (picked on its How it talks card)")
    : "a build that says nothing (it can only be watched)";
  el.innerHTML = `<br>${esc(v)} talks: ${esc(t.why)}, so its programs need ${build}. <span class="muted">Its programs are made for it (proposal 0080, group E), where a template asks.</span>`;
}

/** What this variant's programs are made for (proposal 0080, step E5), worked out from its ports and add-ons, read-only.
 *  @param {any} m the overview's made_for (programs.py, maker.plan) */
function madeForHTML(m) {
  if (!m) return "";
  const said = { live: `over its live link (${m.baud} baud)`, beeps: "by beeps", lcd: "on its LCD" }[/** @type {string} */ (m.answers)] || "nothing (no way to answer)";
  const reads = Object.entries(m.reads || {}).map(([g, srcs]) => `${g}: ` + /** @type {any[]} */ (srcs).map(s => `${s.part} on AD${s.pin}`
    + (s.blocked ? ` (blocked ${Object.entries(s.blocked).map(([k, n]) => k + " " + n).join(", ")}${s.measured ? ", measured" : ""})` : "")).join(", "));
  return `<div class="muted" style="margin-top:4px" title="Worked out from the variant's ports and add-ons (Software/Programming/robobasic/maker.py): change them on the variant, not here">
    Its made programs answer <b>${esc(said)}</b>; hear ${esc((m.hears || []).map((/** @type {string} */ h) => h === "uart" ? "its link" : "the IR remote").join(" and ") || "nothing")};
    read ${esc(reads.join("; ") || "nothing")}.${(m.left_out || []).length ? ` Left out: ${esc(m.left_out.join("; "))}.` : ""}</div>`;
}

function draw() {
  const on = data.on_robot;
  $("progHead").innerHTML = `<b>${esc(data.robot)}</b>: ${esc(data.language)}. On the robot: `
    + (on ? `<b>${esc(on.program)}</b>, downloaded ${esc(on.date)}` + (on.variant && on.variant !== data.variant
      ? ` <span class="tag warn" title="What's on the robot was made for another variant: download this variant's before running it">made for ${esc(on.variant)}, not ${esc(data.variant)}</span>` : "") : "not recorded yet")
    + (data.tool ? "" : ` <span class="tag warn">roboBASIC not found on this PC</span>`)
    + ' <span id="progTalks"></span>' + madeForHTML(data.made_for);
  showTalks();
  if (!data.programs.some((/** @type {any} */ p) => p.name === chosen)) chosen = (data.programs.find((/** @type {any} */ p) => p.generated) || data.programs[0] || {}).name || "";
  $("progTable").querySelector("tbody").innerHTML = data.programs.map((/** @type {any} */ p) => {
    const [cls, label] = STATUS[/** @type {keyof typeof STATUS} */ (p.status)] || ["", p.status];
    return `<tr data-prog="${esc(p.name)}" class="${p.name === chosen ? "sel" : ""}" style="cursor:pointer">
      <td><b>${esc(p.name)}</b>${(p.missing || []).length ? ` <span class="tag warn" title="${esc(p.missing.join("; "))}">not for this variant</span>` : ""}${p.speaks ? ` <span class="tag" title="The dialect it speaks on its link (its ' Speaks: line; Software/Links/dialects/)">speaks ${esc(p.speaks)}</span>` : ""}${p.on_robot ? ` <span class="tag ${p.on_robot_changed ? "warn" : "ok"}">on the robot</span>` : ""}
        <div class="muted">${esc(p.summary || "No description available")}</div></td>
      <td>${p.generated ? "generated" : "by hand"}</td>
      <td><span class="tag ${cls}">${esc(label)}</span>${p.errors ? ` <span class="tag bad">${p.errors} won't compile</span>` : ""}</td>
      <td>${p.lines} lines${p.moves != null ? `, ${p.moves} moves` : ""}</td></tr>`;
  }).join("");
  $("progTable").querySelectorAll("tr[data-prog]").forEach((/** @type {HTMLElement} */ tr) => tr.onclick = () => { chosen = tr.dataset.prog || ""; draw(); });
  keyboardClick($("progTable").querySelectorAll("tr[data-prog]"));
  detail();
}

/** Make the chosen program for this variant now (proposal 0096: /api/programs/make, the one Python maker), show its
 *  check and what it was made from; Write it puts it in Programs/<variant>/ where it's new. @param {string} name @param {boolean} write */
async function makeIt(name, write) {
  const box = $("progMade");
  try {
    const { robot, variant } = state.get();
    const m = hosted ? await makeInPage(robot.folder, variant.id || "", name)
      : await api("/make?program=" + encodeURIComponent(name) + (write ? "&write=1" : ""), { method: "POST" });
    const errors = m.check.filter((/** @type {any} */ c) => c.level === "error"), notes = m.check.filter((/** @type {any} */ c) => c.level !== "error");
    box.innerHTML = `<p>${m.ok ? '<span class="tag ok">passes its check</span>' : `<span class="tag bad">${errors.length} won't pass</span>`}
        ${m.same || m.written ? `<span class="tag">the same as <code>${esc(m.file)}</code></span>` : `<span class="tag warn">differs from <code>${esc(m.file)}</code></span>`}
        <span class="muted">Made from ${esc(m.made_from)}.</span></p>
      ${[...errors, ...notes].map(c => `<div><span class="tag ${c.level === "error" ? "bad" : ""}">${esc(c.level)}</span> ${c.line ? `line ${c.line}: ` : ""}${esc(c.text)}</div>`).join("")}
      ${hosted ? `<div class="row"><a class="filebtn" id="progSaveAs" download="${esc(name)}.bas">Download it (${esc(name)}.bas)</a></div>`
        : !m.same && !m.written && m.ok ? `<div class="row"><button id="progWrite" class="primary">Write it to its variant's folder</button></div>` : ""}
      <details><summary>Its text (${m.text.split("\n").length} lines)</summary><pre style="max-height:40vh;overflow:auto;font:12px/1.4 ui-monospace,monospace">${esc(m.text)}</pre></details>`;
    if (m.written) { say(`${name}: written to ${m.file}`); data = await api(""); draw(); return; }
    const a = /** @type {HTMLAnchorElement | null} */ (document.getElementById("progSaveAs"));
    if (a) a.href = URL.createObjectURL(new Blob([m.text.replace(/\n/g, "\r\n")], { type: "text/plain" }));   // CRLF, as roboBASIC keeps them
    const w = document.getElementById("progWrite");
    if (w) onPress(w, () => makeIt(name, true));
  } catch (e) { box.innerHTML = `<p class="msg bad">${esc(/** @type {Error} */ (e).message)}</p>`; }
}

function detail() {
  const p = data.programs.find((/** @type {any} */ x) => x.name === chosen);
  if (!p) { $("progDetail").innerHTML = ""; return; }
  const c = p.compiled, file = "../../" + p.file;
  const facts = [
    ["File", `<a href="${esc(file)}" target="_blank">${esc(p.file)}</a> (${p.bytes.toLocaleString()} bytes)`],
    ...((p.needs || []).length ? [["Needs", esc(p.needs.join(", ")) + ((p.missing || []).length
      ? ` <span class="tag warn">this variant hasn't: ${esc(p.missing.join("; "))}</span>` : ' <span class="tag ok">this variant has it all</span>')]] : []),
    ["Made from", p.template ? esc(p.template) + (p.moves != null ? ` + ${p.moves} library moves` : "") : p.generated ? "its generator (see the file's first lines)" : "written by hand: change it in roboBASIC"],
    ["Last compiled", c ? `${esc(c.date)}${c.note ? " · " + esc(c.note) : ""}${p.status === "changed since compiled" ? ' <span class="tag warn">the text has changed since</span>' : ""}` : "not recorded"],
    ["Old .obj", p.obj ? `${esc(p.obj.date)}, ${p.obj.bytes.toLocaleString()} bytes (roboBASIC writes it when compiling)` : "none"],
  ];
  const checks = p.checks.length ? p.checks.map((/** @type {any} */ k) =>
    `<div><span class="tag ${k.level === "error" ? "bad" : ""}">${k.level}</span> ${k.line ? `line ${k.line}: ` : ""}${esc(k.text)}</div>`).join("")
    : '<div class="muted">nothing found</div>';
  const settings = p.settings.length ? `
    <h2 style="margin-top:14px">Settings <span class="muted">(in ${esc(p.template)}; saving regenerates the programs)</span></h2>
    <div class="tablewrap" style="max-height:40vh"><table class="facts" id="progSettings">${p.settings.map((/** @type {any} */ s) =>
      `<tr><td>${esc(s.name)}</td><td><input type="number" min="0" max="65535" step="1" value="${s.value}" data-set="${esc(s.name)}" data-was="${s.value}" style="width:90px"></td><td class="muted">${esc(s.note)}</td></tr>`).join("")}</table></div>
    <div class="row"><button id="progSave" class="primary">Save settings and regenerate</button><button id="progReset">Undo changes</button></div>` : "";
  $("progDetail").innerHTML = `
    <h2>${esc(p.name)}</h2>
    <div class="muted" style="white-space:pre-wrap;margin:0 0 10px;padding:8px;background:var(--sunken);border:1px solid var(--line);border-radius:8px;font:12px/1.45 ui-monospace,monospace;max-height:32vh;overflow:auto">${esc(p.about || "No description available (the program has no opening comment).")}</div>
    <table class="facts">${facts.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("")}</table>
    ${settings}
    <h2 style="margin-top:14px">Made for ${esc(data.variant || "")}</h2>
    <div class="row"><button id="progMake" title="Makes it now for this variant, from its add-ons, its moves and the templates (proposal 0096), and shows it">Make it for this variant</button></div>
    <div id="progMade"></div>
    <h2 style="margin-top:14px">Before compiling</h2>${checks}
    <h2 style="margin-top:14px">Compile and download, in roboBASIC</h2>
    <p class="muted">${esc(data.how)}</p>
    <div class="row">
      <button id="progOpen" ${data.tool ? "" : "disabled title=\"roboBASIC isn't installed where robot.json says\""}>Open in roboBASIC</button>
      <a class="filebtn" href="${esc(file)}" download="${esc(p.name)}.bas">Download the .bas</a>
    </div>
    <div class="row">
      <input id="progNote" placeholder="note (optional), e.g. compiled fine, 2 warnings" style="flex:1;min-width:180px">
      <button id="progCompiled">It compiled</button>
      <button id="progDownloaded" class="primary">It's on the robot</button>
    </div>
    <p class="muted">These record this exact text (a fingerprint), so the tab can tell when the program changes afterwards.</p>`;
  /** @param {string} path @param {BodyInit} [body] */
  const post = async (path, body) => {
    try { data = await api(path, { method: "POST", body }); say(data.ok); draw(); }
    catch (e) { say(/** @type {Error} */ (e).message, true); }
  };
  const q = "?program=" + encodeURIComponent(p.name);
  const note = () => "&note=" + encodeURIComponent($("progNote").value || "");
  onPress($("progOpen"), () => post("/open" + q));
  onPress($("progMake"), () => makeIt(p.name, false));
  if (autoMake === p.name) { autoMake = ""; makeIt(p.name, false); }
  onPress($("progCompiled"), () => post("/mark" + q + "&what=compiled" + note()));
  onPress($("progDownloaded"), () => post("/mark" + q + "&what=downloaded" + note()));
  if (p.settings.length) {
    const inputs = () => /** @type {HTMLInputElement[]} */ ([...$("progSettings").querySelectorAll("input[data-set]")]);
    inputs().forEach(i => i.oninput = () => { i.style.borderColor = i.value !== i.dataset.was ? "var(--warn)" : ""; });
    $("progReset").onclick = () => inputs().forEach(i => { i.value = i.dataset.was || ""; i.style.borderColor = ""; });
    onPress($("progSave"), () => {
      /** @type {Record<string, number>} */
      const values = {};
      for (const i of inputs()) {
        if (i.value === i.dataset.was) continue;
        const v = Number(i.value);
        if (!Number.isInteger(v) || v < 0 || v > 65535) { say(`${i.dataset.set}: a whole number from 0 to 65535`, true); return; }
        values[i.dataset.set || ""] = v;
      }
      if (!Object.keys(values).length) { say("nothing changed"); return; }
      $("progMsg").className = "msg"; $("progMsg").innerHTML = loadingHTML("Regenerating the programs…");
      return post("/settings" + q, JSON.stringify(values));
    });
  }
}

onPress($("progRegen"), async () => {
  $("progMsg").className = "msg"; $("progMsg").innerHTML = loadingHTML("Regenerating the programs…");
  try { data = await api("/regenerate", { method: "POST" }); say(data.ok); draw(); }
  catch (e) { say(/** @type {Error} */ (e).message, true); }
});
onPress($("progRefresh"), () => loadPrograms());
// each variant has its own folder of programs (proposal 0060): read it again when the variant changes, if the tab is open
state.on("variant", () => { if (state.get().tab === "program") loadPrograms(); });

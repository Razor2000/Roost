// @ts-check
// The Add an add-on page (addaddon.html, proposal 0112 step A1): pick the robot, pick an add-on to start from
// (serve.py GET /api/addaddon/starts: the generic ones and every robot's own), change it, and Create. The common
// fields have a form; the whole file is beside it as text, and either changes the other. Every change is checked by
// serve.py (POST /api/addaddon?check=1: Software/addaddon.py, nothing written); Create writes the folder.
// Without serve.py (the hosted copy) it says so: proposal 0112's step A5 makes it work there.
// ?robot=<Kind/Name> picks the robot (the variant dialog's link).

/** The add-on types and what an add-on gives (Software/addons.py TYPES and GIVES; test_addaddon_page.mjs keeps them the same). */
export const TYPES = ["distance", "scan", "heading", "position", "touch", "display", "link", "grip",
  "controller", "joints", "stronger", "power", "other"];
export const GIVES = ["touch", "distance", "scan", "heading", "position", "tilt", "grip", "onboard", "wireless", "display", "power",
  "launches", "hip_yaw", "light"];

/** A folder name from an add-on's name, as Software/addaddon.py default_folder() makes it. @param {string} name */
export function folderOf(name) {
  const words = String(name || "").match(/[A-Za-z0-9]+/g) || [];
  return words.map(w => w[0].toUpperCase() + w.slice(1)).join("-").slice(0, 60) || "New-Addon";
}

/** An id from an add-on's name: lower case, digits and dashes (Software/addons.py's rule). @param {string} name */
export function idOf(name) {
  return (String(name || "").toLowerCase().match(/[a-z0-9]+/g) || []).join("-").slice(0, 40);
}

/** "kind: count" lines (one or more, by commas or new lines) as {kind: count}; null if one can't be read.
 * @param {string} text */
export function countsOf(text) {
  /** @type {Record<string, number>} */
  const out = {};
  for (const part of String(text || "").split(/[,\n]/).map(s => s.trim()).filter(Boolean)) {
    const m = part.match(/^([A-Za-z0-9_-]+)\s*:\s*(\d+)$/);
    if (!m) return null;
    out[m[1]] = Number(m[2]);
  }
  return out;
}

/** {kind: count} as the form shows it. @param {any} counts */
export const countsText = counts => counts && typeof counts === "object"
  ? Object.entries(counts).filter(([, v]) => typeof v === "number").map(([k, v]) => `${k}: ${v}`).join(", ") : "";

/** The add-on with one form field set: a copy, its file's other keys kept; an empty value takes the key out.
 * @param {any} a @param {string} field @param {any} value */
export function withField(a, field, value) {
  const out = JSON.parse(JSON.stringify(a || {}));
  out.impact = out.impact || {};
  const empty = value === "" || value === null || value === undefined || (Array.isArray(value) && !value.length);
  const set = (/** @type {any} */ o, /** @type {string} */ k) => { if (empty) delete o[k]; else o[k] = value; };
  if (["id", "name", "part", "type", "about"].includes(field)) set(out, field);
  else if (["mass_g", "power_ma", "gives", "ports", "mounts"].includes(field)) set(out.impact, field);
  else if (field === "needs") {
    out.fits = out.fits || {};
    set(out.fits, "needs");
    if (!Object.keys(out.fits).length) delete out.fits;
  }
  if (!Object.keys(out.impact).length) delete out.impact;
  return out;
}

/** @param {unknown} s */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);
/** @param {string} id */
const el = id => /** @type {any} */ (document.getElementById(id));

const S = {
  /** @type {{from: string, folder: string, addon: any}[]} */ starts: [],
  /** @type {string[]} */ robots: [],
  robot: "", start: -1, folder: "", folderTyped: false, about: "",
  /** @type {any} */ addon: null,
  /** @type {any} */ check: null,
  /** @type {string[] | null} */ made: null,
  textBad: "",
};

/** Ask serve.py what Create would write (nothing written). */
let timer = 0;
function recheck() {
  clearTimeout(timer);
  timer = window.setTimeout(async () => {
    if (!S.addon || !S.robot) return;
    try {
      const r = await fetch("/api/addaddon?check=1", { method: "POST", body: JSON.stringify(answers()) });
      S.check = await r.json();
    } catch (e) { S.check = { problems: [String(e)], warnings: [] }; }
    showCheck();
  }, 250);
}

const answers = () => ({ robot: S.robot, addon: S.addon, folder: S.folder || folderOf(S.addon && S.addon.name), about: S.about });

function showCheck() {
  const c = S.check || {}, p = c.problems || [], w = c.warnings || [];
  const im = c.impact;
  el("check").innerHTML = `
    ${p.length ? `<ul class="problems">${p.map((/** @type {string} */ x) => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p>✓ Nothing wrong.</p>`}
    ${w.length ? `<ul class="warnings">${w.map((/** @type {string} */ x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
    ${im ? `<table><tbody>
      <tr><th>Weight</th><td>${esc(im.mass_g)} g</td><th>Power</th><td>${esc(im.power_ma)} mA</td></tr>
      <tr><th>Ports</th><td>${esc(countsText(im.ports) || "none")}</td><th>Mounts</th><td>${esc(countsText(im.mounts) || "its robot's own place")}</td></tr>
      <tr><th>Gives</th><td colspan="3">${esc((im.gives || []).join(", ") || "nothing")}</td></tr></tbody></table>
      <p class="muted">With its default settings. A variant fitting it redoes the stages this changes (<code>Software/addons.py</code>).</p>` : ""}
    ${c.files ? `<p class="muted">Create writes ${c.files.map((/** @type {string} */ f) => `<code>${esc(f)}</code>`).join(" and ")}.</p>` : ""}`;
  el("create").disabled = !!p.length || !!S.textBad;
}

function showForm() {
  const a = S.addon || {}, im = a.impact || {};
  el("f-name").value = a.name || ""; el("f-id").value = a.id || ""; el("f-part").value = a.part || "";
  el("f-type").value = a.type || "other"; el("f-mass").value = im.mass_g ?? ""; el("f-power").value = im.power_ma ?? "";
  el("f-ports").value = countsText(im.ports); el("f-needs").value = countsText((a.fits || {}).needs); el("f-mounts").value = countsText(im.mounts);
  el("f-folder").value = S.folder || folderOf(a.name);
  for (const g of GIVES) el("g-" + g).checked = (im.gives || []).includes(g);
  if (document.activeElement !== el("f-text")) el("f-text").value = JSON.stringify(a, null, 2);
}

/** Start again from one of the add-ons in the Roost. @param {number} i */
function startFrom(i) {
  S.start = i;
  const a = JSON.parse(JSON.stringify(S.starts[i].addon));
  a.name = "My " + (a.name || a.id);
  a.id = idOf(a.name);
  if (a.part === "generic") a.part = "";
  S.addon = a; S.folder = ""; S.folderTyped = false; S.textBad = ""; S.made = null;
  el("textBad").textContent = ""; el("made").textContent = "";
  showForm(); recheck();
}

/** @param {string} field @param {any} value */
function change(field, value) {
  const before = S.addon || {};
  S.addon = withField(before, field, value);
  if (field === "name" && idOf(before.name) === (before.id || "")) S.addon.id = idOf(value);   // the id follows the name until typed
  if (field === "name" && !S.folderTyped) S.folder = "";
  showForm(); recheck();
}

function draw(robots) {
  const groups = new Map();
  S.starts.forEach((s, i) => { if (!groups.has(s.from)) groups.set(s.from, []); groups.get(s.from).push(i); });
  const pre = new URLSearchParams(location.search).get("robot");
  S.robot = robots.includes(pre || "") ? /** @type {string} */ (pre) : robots[0] || "";
  el("main").innerHTML = `
    <div class="fields">
      <label>For the robot<select id="robot">${robots.map(r => `<option${r === S.robot ? " selected" : ""}>${esc(r)}</option>`).join("")}</select></label>
      <label class="wide">Start from<select id="start"><option value="-1">Choose an add-on…</option>${[...groups].map(([from, is]) =>
        `<optgroup label="${esc(from === "generic" ? "Generic (Software/Addons/)" : from)}">${is.map((/** @type {number} */ i) =>
          `<option value="${i}">${esc(S.starts[i].addon.name || S.starts[i].addon.id)}</option>`).join("")}</optgroup>`).join("")}</select></label>
    </div>
    <div id="editor" style="display:none">
      <div class="fields">
        <label class="wide">Name<input id="f-name"></label>
        <label>Id<input id="f-id" size="18"></label>
        <label class="wide">The real part<input id="f-part" placeholder="maker and model"></label>
        <label>Type<select id="f-type">${TYPES.map(t => `<option>${t}</option>`).join("")}</select></label>
        <label>Weight (g)<input id="f-mass" type="number" step="0.1" size="6"></label>
        <label>Power (mA)<input id="f-power" type="number" step="1" size="6"></label>
        <label>Ports it takes<input id="f-ports" placeholder="analog_in: 1" size="16"></label>
        <label>The robot must have<input id="f-needs" placeholder="analog_in: 1" size="16"></label>
        <label>Mounts it fills<input id="f-mounts" placeholder="chest: 1" size="14"></label>
        <label>Folder<input id="f-folder" size="22"></label>
      </div>
      <p style="margin:4px 0">It gives:</p>
      <div class="gives">${GIVES.map(g => `<label><input type="checkbox" id="g-${g}">${g}</label>`).join("")}</div>
      <div class="two" style="margin-top:12px">
        <div><p style="margin:4px 0">The whole file (settings, simulate, program, ...: <code>Software/addons.py</code> says the format)</p>
          <textarea id="f-text" rows="22" spellcheck="false"></textarea><p id="textBad" class="problems"></p></div>
        <div><p style="margin:4px 0">Its README: what it is, where to get it, how it's fitted</p>
          <textarea id="about" rows="6"></textarea>
          <h3>Check</h3><div id="check"></div></div>
      </div>
      <div class="nav"><span id="made" class="muted"></span><button id="create" class="primary" disabled>Create</button></div>
    </div>`;
  el("robot").onchange = () => { S.robot = el("robot").value; recheck(); };
  el("start").onchange = () => {
    const i = Number(el("start").value);
    el("editor").style.display = i < 0 ? "none" : "";
    if (i >= 0) startFrom(i);
  };
  /** @type {[string, string, (v: string) => any][]} */
  const inputs = [["f-name", "name", v => v], ["f-id", "id", v => v.trim()], ["f-part", "part", v => v], ["f-type", "type", v => v],
    ["f-mass", "mass_g", v => v === "" ? "" : Number(v)], ["f-power", "power_ma", v => v === "" ? "" : Number(v)]];
  for (const [id, field, how] of inputs) el(id).onchange = () => change(field, how(el(id).value));
  for (const [id, field] of [["f-ports", "ports"], ["f-needs", "needs"], ["f-mounts", "mounts"]]) el(id).onchange = () => {
    const c = countsOf(el(id).value);
    if (c === null) { el(id).setCustomValidity("kind: count, separated by commas"); el(id).reportValidity(); return; }
    el(id).setCustomValidity("");
    change(field, Object.keys(c).length ? c : "");
  };
  el("f-folder").onchange = () => { S.folder = el("f-folder").value.trim(); S.folderTyped = !!S.folder; recheck(); };
  for (const g of GIVES) el("g-" + g).onchange = () => change("gives", GIVES.filter(x => el("g-" + x).checked));
  el("f-text").oninput = () => {
    try {
      const a = JSON.parse(el("f-text").value);
      if (!a || typeof a !== "object" || Array.isArray(a)) throw new Error("it should be one object: { ... }");
      S.addon = a; S.textBad = ""; showForm(); recheck();
    } catch (e) { S.textBad = "The file isn't JSON yet: " + (/** @type {Error} */ (e).message); }
    el("textBad").textContent = S.textBad;
    el("create").disabled = !!S.textBad || !!(S.check && S.check.problems && S.check.problems.length);
  };
  el("f-text").onblur = () => { if (!S.textBad) showForm(); };
  el("about").oninput = () => { S.about = el("about").value; };
  el("create").onclick = create;
  if (pre && S.robot !== pre) el("made").textContent = `No robot ${pre} here: choose one.`;
}

async function create() {
  el("create").disabled = true;
  try {
    const r = await fetch("/api/addaddon", { method: "POST", body: JSON.stringify(answers()) });
    const out = await r.json();
    if (!r.ok) throw new Error(out.error || r.statusText);
    S.made = out.files;
    el("made").innerHTML = `Written: ${out.files.map((/** @type {string} */ f) => `<code>${esc(f)}</code>`).join(", ")}. ` +
      `It's offered in <a href="index.html#robot/${esc(S.robot)}">${esc(S.robot)}</a>'s variant dialog.`;
  } catch (e) {
    el("made").textContent = "Not written: " + (/** @type {Error} */ (e).message);
    el("create").disabled = false;
  }
}

async function load() {
  try {
    const r = await fetch("/api/addaddon/starts");
    if (!r.ok) throw new Error(r.statusText);
    S.starts = await r.json();
  } catch (e) {
    el("offline").style.display = "";
    el("main").innerHTML = "";
    return;
  }
  const { robotEntries } = await import("./robotlist.js");
  const entries = await robotEntries("../Mapping/");
  const robots = [...new Set(entries.filter(e => e.robot).map(e => e.robot))].sort();
  draw(robots);
}

if (typeof document !== "undefined") load();

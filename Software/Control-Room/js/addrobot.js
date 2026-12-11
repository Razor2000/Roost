// @ts-check
// The Add a robot page (addrobot.html, proposal 0049's "The page, designed"): five steps, each value
// grey while it's still the example's and coloured once it's yours, every change checked by the script
// itself (serve.py POST /api/addrobot?check=1: Software/addrobot.py, nothing written), and Create.
// Step 2 changes the drawing it starts with (js/bodyedit.js): kept unscaled, and sent with every length
// not typed by the person scaled to its size, as the script scales a drawing it starts from itself.
// Without serve.py (the hosted copy) it works through step 4, and step 5 gives answers.json to run on a PC.
// Step 2 can also Mirror a limb to the other side, and take a photo of the robot to draw over (made smaller here,
// written into its folder at Create). With ?edit=<robot>&variant=<id> the page is only that editor, for a robot
// already here: its variant's drawing, checked and saved whole after a review (serve.py POST /api/body?whole=1).
// What's chosen is kept in this browser (an unsent draft) until Create or Start again.
import { robotEntries } from "./robotlist.js";
import { fetchJsonc } from "./jsonc.js";
import { kinds, loadKinds } from "./kinds.js";
import { fetchVariants, fetchOwnDrawing } from "./variantsfile.js";
import { variantDrawing } from "./util.js";
import "../Robot-Probe/outlines.js";
import { whoseParts, setField, rename, removePart, addPart, moveTo, scaledFor, below, rootOf, axisOf, isJoint, NEW_PART, JOINT_AXES,
  mirror, otherSide } from "./bodyedit.js";

const TOP = "../../", MAPPING = "../Mapping/", DRAFT = "rcr.addRobotDraft";
/** The kinds and their folders (Software/kinds.json, as addrobot.py has them), in the Roost's order.
 *  @returns {Record<string, string>} */
export const kindFolders = () => Object.fromEntries(Object.entries(kinds()).map(([k, v]) => [k, v.folder]));
export const STEPS = ["Kind", "Body", "Controller", "Size and weight", "Check and create"];
const UNKNOWN = "unknown yet";

/** Which step a problem from the script belongs to (0 to 4), by what it names. @param {string} p */
export function stepOf(p) {
  if (/channel|body|drawing|part/i.test(p) && !/controller/i.test(p)) return 1;
  if (/controller/i.test(p)) return 2;
  if (/size_m|mass_g|weigh/i.test(p)) return 3;
  if (/kind|name|from|variant|folder|profile|robot\.json|summary|made_from/i.test(p)) return 0;
  return 4;
}

/** The answers to send: only what's been chosen (anything left out is the example's). @param {any} a */
export function answersOf(a) {
  /** @type {Record<string, any>} */
  const out = {};
  for (const [k, v] of Object.entries(a || {})) if (v !== undefined && v !== null && v !== "") out[k] = v;
  return out;
}

/** @param {unknown} s */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);
/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
/** The drawing's code (Robot-Probe/outlines.js), once the page has it. @returns {any} */
const ro = () => /** @type {any} */ (globalThis).RobotOutlines;

/** @typedef {{robot: string, name: string, kind: string, rb: any, variants: Record<string, any>, main: string}} Example */
/** The page's state: the answers, the step it's on, the steps seen, and what the last check said. */
const S = {
  /** @type {Record<string, any>} */ answers: {},
  step: 0,
  /** @type {number[]} */ seen: [0],
  /** @type {any} */ check: null,
  online: true,
  /** @type {Example[]} */ examples: [],
  /** @type {{name: string, channels: number, from: string}[]} */ controllers: [],
  /** @type {any} */ origin: null,       // made from a robot (a body change): {robot, variant, name, kind}
  /** @type {Record<string, any>} */ bodies: {},
  creating: false,
  /** Step 2's changes: the drawing as changed (unscaled: null while it's the one it starts with), the parts whose
   *  length was typed (never scaled), the part picked, a photo (a data URL). @type {{body: any, typed: string[], picked: string, photo: string, view?: string}} */
  edit: { body: null, typed: [], picked: "", photo: "", view: "main" },
  /** Changing a robot's own drawing (?edit=): {robot, variant, name, own: whether the variant has a drawing of its own}. @type {any} */
  editing: null,
  /** The last save's message (editing). */ saved: "",
};
const PHOTO = "photo-front.jpg", PHOTO_PX = 1200;   // a photo's file in the robot's folder; its longest side at most
const POINTS = ["forward", "back", "left", "right", "up", "down"];

/** The answers to send now: the chosen ones, and the changed drawing, scaled to its size (a length typed kept). */
function toSend() {
  const out = answersOf(S.answers);
  if (S.edit.photo) out.photo = { file: PHOTO, data: S.edit.photo.split(",")[1] };
  if (S.edit.body) {
    const from = S.check && S.check.size_m, s = out.size_m && from ? out.size_m / from : 1;
    out.body = scaledFor(S.edit.body, s, S.edit.typed);
  }
  return out;
}
/** Back to the drawing it starts with (after a different kind, example or variant). @param {boolean} [ask] */
function forgetDrawing(ask) {
  if (S.edit.body && ask && !confirm("Changing this starts the drawing again from its new example: your changes to it go. Go on?")) return false;
  S.edit = { body: null, typed: [], picked: "", photo: S.edit.photo || "" };   // the photo is of the robot: it stays
  return true;
}

/** The draft's key: a new robot's, or (editing) that robot's variant's drawing's. */
const draftKey = () => S.editing ? `rcr.drawingDraft|${S.editing.robot}|${S.editing.variant}` : DRAFT;
function keep() {
  try { localStorage.setItem(draftKey(), JSON.stringify({ answers: S.answers, step: S.step, seen: S.seen, edit: S.edit })); } catch (e) {}
}
function restore() {
  try {
    const d = JSON.parse(localStorage.getItem(draftKey()) || "null");
    if (d && d.answers) { S.answers = d.answers; S.step = d.step || 0; S.seen = d.seen || [0]; if (d.edit) S.edit = d.edit; }
  } catch (e) {}
}

/** The example chosen (or the kind's first), or null. @returns {Example | null} */
function example() {
  const a = S.answers, kind = a.kind || (S.origin && S.origin.kind);
  const of = S.examples.filter(e => e.kind === kind);
  return of.find(e => e.robot === a.from) || of[0] || null;
}
/** The variant it's built as. */
function variantId() { return S.answers.variant || "stock"; }

/** The drawing it starts from: the example's variant's (its own, else the example's), or the robot's it's made from. */
async function startDrawing() {
  const other = S.editing || S.origin;                    // a robot here: the one being changed, or made from
  const ex = other ? null : example();
  const robot = other ? other.robot : ex && ex.robot;
  if (!robot) return null;
  const key = robot + "|" + (other ? other.variant : variantId());
  if (key in S.bodies) return S.bodies[key];
  let b = await variantDrawing(robot, other ? other.variant : variantId());   // its own, or composed (serve.py)
  if (S.editing && b !== undefined) b = undefined;          // the one being changed: its own file, as it's saved
  if (b !== undefined) { S.bodies[key] = b; return b; }
  b = null;
  try {
    const rb = other ? await fetchJsonc(TOP + robot + "/robot.json") : /** @type {Example} */ (ex).rb;
    b = await fetchOwnDrawing(robot, TOP + robot + "/", rb, other ? other.variant : variantId())   // its own (proposal 0115)
      || (rb.paths && rb.paths.body ? await fetchJsonc(TOP + robot + "/" + rb.paths.body) : null);   // else stock's
  } catch (e) { b = null; }
  S.bodies[key] = b;
  return b;
}

let checkTimer = 0;
/** Ask the script what's wrong and what it would write (nothing written), a moment after the last change. */
function recheck() {
  clearTimeout(checkTimer);
  if (S.editing) { checkTimer = window.setTimeout(review, 300); return; }
  checkTimer = window.setTimeout(async () => {
    try {
      const r = await fetch("/api/addrobot?check=1", { method: "POST", body: JSON.stringify(toSend()) });
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || r.statusText);
      S.check = out; S.online = true;
    } catch (e) {
      S.online = false;
      S.check = { problems: localProblems(), folder: localFolder(), files: [] };
    }
    el("offline").style.display = S.online ? "none" : "";
    if (S.step === 3) drawSize();          // its scale and weight come from the check
    else if (S.step === 4) drawCheck();    // and the folder and files
    drawSteps(); drawProblems();
  }, 300);
}
/** Without serve.py: what the page itself can tell. */
function localProblems() {
  const a = S.answers, out = [];
  if (!a.kind && !a.made_from) out.push("pick a kind");
  if (!a.name || !String(a.name).trim()) out.push("a robot needs a name");
  if (a.size_m !== undefined && !(a.size_m > 0)) out.push("size_m should be a number above 0");
  if (S.edit.body && a.size_m) out.push("size_m: the changed drawing's lengths can only be scaled to it on the PC (serve.py): leave the size, or set the lengths");
  return out;
}
function localFolder() {
  const a = S.answers, kind = a.kind || (S.origin && S.origin.kind);
  const folder = kindFolders()[kind];
  if (!a.name || !folder) return "";
  return `${folder}/${a.folder || String(a.name).trim().replace(/[^A-Za-z0-9]+/g, "-").replace(/^-+|-+$/g, "")}`;
}

/** Set an answer (or clear it: the example's again), keep the draft, redraw this step and check. @param {string} k @param {any} v */
function set(k, v) {
  if (v === undefined || v === null || v === "") delete S.answers[k]; else S.answers[k] = v;
  keep(); draw(); recheck();
}

function drawSteps() {
  const probs = (S.check && S.check.problems) || [];
  el("steps").innerHTML = STEPS.map((n, i) => {
    const has = probs.some((/** @type {string} */ p) => stepOf(p) === i);
    return `<button data-go="${i}" class="${i === S.step ? "on" : ""}${S.seen.includes(i) ? " seen" : ""}${has ? " has-problem" : ""}"
      ${i === S.step ? 'aria-current="step"' : ""}>${i + 1} ${esc(n)}</button>`;
  }).join("");
  el("steps").querySelectorAll("button[data-go]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => go(Number(/** @type {HTMLElement} */ (b).dataset.go)));
  /** @type {HTMLButtonElement} */ (el("back")).disabled = S.step === 0;
  el("next").style.display = S.step === STEPS.length - 1 ? "none" : "";
}
function drawProblems() {
  const box = document.getElementById("problems");
  if (!box) return;
  const probs = ((S.check && S.check.problems) || []).filter((/** @type {string} */ p) => S.step === 4 || stepOf(p) === S.step);
  box.innerHTML = probs.map((/** @type {string} */ p) => `<li>${esc(p)}</li>`).join("");
  if (S.step === 4) drawCreate();
}
/** @param {number} i */
function go(i) {
  S.step = Math.max(0, Math.min(STEPS.length - 1, i));
  if (!S.seen.includes(S.step)) S.seen.push(S.step);
  keep(); draw();
}

/** A field's "the example's" or "yours", and its Reset. @param {string} k */
function whose(k) {
  if (k in S.answers) return `<span class="whose yours">yours <a href="#" data-reset="${esc(k)}">reset</a></span>`;
  return `<span class="whose">${k === "name" ? "needed" : k === "folder" ? "from the name" : k === "summary" ? "a line of its own" : theirs()}</span>`;
}
/** Where a value not yet changed comes from. */
const theirs = () => S.editing ? "as saved" : S.origin ? "the robot it's made from" : "the example's";

// ---------------------------------------------------------------- the steps
async function drawKind() {
  const a = S.answers, ex = example(), kind = a.kind || (S.origin && S.origin.kind);
  let html = "";
  if (S.origin) {
    html += `<h2>Made from ${esc(S.origin.name)} (a body change)</h2>
      <p class="muted">A new robot made from <b>${esc(S.origin.robot)}</b>'s <b>${esc(S.origin.variant)}</b> variant (Decision 0045): its drawing,
      size, weight and add-ons are that robot's; its profile and moves come from its kind's example. It's a ${esc(kind)}.</p>`;
  } else {
    html += `<h2>What kind of robot?</h2><div class="tiles">${Object.entries(kindFolders()).map(([k, dir]) =>
      `<button data-kind="${k}" class="${kind === k ? "on" : ""}"><img src="${TOP}${dir}/logo.svg" alt="">${esc(k)}</button>`).join("")}
      <button disabled title="A new kind starts from Other, later (proposal 0002)"><span style="font-size:32px">?</span>other (later)</button></div>`;
    if (kind) {
      const of = S.examples.filter(e => e.kind === kind);
      html += `<h2 style="margin-top:14px">Which example, and which of its variants?</h2>
        <p class="muted">It inherits everything that variant has, as its own stock (and only) variant.</p><div class="cards">${of.map(e => {
          const vids = Object.keys(e.variants);
          return `<div class="card${ex && ex.robot === e.robot ? " on" : ""}" data-from="${esc(e.robot)}"><b>${esc(e.name)}</b>
            <span class="muted">${esc(e.robot)}</span><div class="variants">${vids.map(v => {
              const vv = e.variants[v] || {}, checked = ex && ex.robot === e.robot && variantId() === v;
              return `<label title="${esc(vv.about || "")}"><input type="radio" name="variant" data-from="${esc(e.robot)}" value="${esc(v)}"${checked ? " checked" : ""}>
                ${esc(vv.name || v)} <span class="muted">${(vv.addons || []).length} add-on${(vv.addons || []).length === 1 ? "" : "s"}</span></label>`;
            }).join("")}</div></div>`;
        }).join("")}</div>`;
    }
  }
  const folder = (S.check && S.check.folder) || localFolder();
  html += `<div class="fields">
      <label class="wide">Its name ${whose("name")}<input id="fName" value="${esc(a.name || "")}" placeholder="My Biped" maxlength="60"></label>
      <label>Its folder ${whose("folder")}<input id="fFolder" value="${esc(a.folder || "")}" placeholder="${esc(folder.split("/")[1] || "from the name")}" maxlength="60"></label>
      <label class="wide">A line about it ${whose("summary")}<input id="fSummary" value="${esc(a.summary || "")}" placeholder="a ${esc(kind || "robot")}, made from the demo robot" maxlength="200"></label>
    </div><p class="muted">${folder ? `It goes in <code>${esc(folder)}/</code>.` : "Pick a kind and give it a name."}</p><ul class="problems" id="problems"></ul>`;
  el("step").innerHTML = html;
  el("step").querySelectorAll("button[data-kind]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => {
    const k = /** @type {HTMLElement} */ (b).dataset.kind;
    if (k !== S.answers.kind) { if (!forgetDrawing(true)) return; delete S.answers.from; delete S.answers.variant; }
    set("kind", k);
  });
  el("step").querySelectorAll(".cards .card").forEach(c => /** @type {HTMLElement} */ (c).onclick = e => {
    if (/** @type {HTMLElement} */ (e.target).tagName === "INPUT") return;
    const f = /** @type {HTMLElement} */ (c).dataset.from;
    if (f === (example() || {}).robot && !S.answers.variant) return;
    if (!forgetDrawing(true)) return;
    S.answers.from = f; delete S.answers.variant; set("from", f);
  });
  el("step").querySelectorAll("input[name=variant]").forEach(i => /** @type {HTMLInputElement} */ (i).onchange = () => {
    const inp = /** @type {HTMLInputElement} */ (i);
    if (!forgetDrawing(true)) { draw(); return; }
    S.answers.from = inp.dataset.from;
    set("variant", inp.value === "stock" ? undefined : inp.value);
  });
  for (const [id, k] of [["fName", "name"], ["fFolder", "folder"], ["fSummary", "summary"]]) {
    const inp = /** @type {HTMLInputElement} */ (el(id));
    inp.onchange = () => set(k, inp.value.trim());
  }
}

/** The drawing as it is now: the changed one, else the one it starts with. @param {any} b0 */
const drawingNow = b0 => S.edit.body || b0;
/** Change the drawing (f: the drawing to the new one), keep the draft, redraw and check. @param {any} b0 @param {(b: any) => any} f */
function change(b0, f) {
  try {
    S.edit.body = f(drawingNow(b0));
  } catch (e) { alert(String(/** @type {Error} */ (e).message || e)); return; }
  keep(); draw(); recheck();
}

async function drawBody() {
  const b0 = await startDrawing();
  if (S.step !== 1) return;
  if (!b0) { el("step").innerHTML = `<h2>Its body</h2><p class="muted">Pick a kind and an example first (step 1): its drawing is the start.</p>`; return; }
  const b = drawingNow(b0), { whose, gone } = whoseParts(b0, b), root = rootOf(b);
  if (!b.parts[S.edit.picked]) S.edit.picked = "";
  const pick = S.edit.picked, p = pick ? b.parts[pick] : null;
  const rows = Object.entries(b.parts).filter(([n]) => n !== root).map(([n, q]) => {
    const [ax, back] = axisOf(q);
    return `<tr data-part="${esc(n)}" class="${whose[n] === "theirs" ? "theirs" : "mine"}${n === pick ? " picked" : ""}">
      <td>${esc(n)}${whose[n] === "new" ? ' <span class="tag">new</span>' : ""}</td><td>${esc(q.type)}</td>
      <td>${q.channel ?? q.port ?? ("channel" in q || "port" in q ? "the probe finds it" : "")}</td><td>${esc(q.parent || "")}</td>
      <td>${esc(ax)}${back ? " (the other way)" : ""}</td><td>${q.length_mm != null ? esc(q.length_mm) + " mm" : ""}</td></tr>`;
  }).join("");
  const view = S.edit.view && (b.views || {})[S.edit.view] ? S.edit.view : "main";
  const shown = S.edit.photo && view === "main" ? { ...b, views: { ...(b.views || {}), main: { ...((b.views || {}).main || {}), photo: PHOTO } } } : b;
  const switcher = Object.keys(b.views || {}).length > 1 ? `<p class="row">${Object.keys(b.views).map(v => `<button data-view="${v}" class="${v === view ? "primary" : ""}"
    title="Draw and move the parts on this view">${esc(((b.views[v] || {}).from || v).replace(/^./, c => c.toUpperCase()))}</button>`).join(" ")}</p>` : "";
  const opts = { ...(pick ? { ring: [pick] } : {}), ...(S.edit.photo ? { photo: S.edit.photo } : {}) };
  el("step").innerHTML = `<h2>${S.editing ? `${esc(S.editing.name)}'s drawing: ${esc(S.editing.variant)}` : "Its body"}</h2>
    <p class="muted">The drawing ${S.editing ? "as saved" : `it starts with is ${esc(theirs())}`} (grey); what you change is coloured. Pick a part on the drawing or in
      the list to change it, drag it on the drawing to move it. A channel left empty is found by the probe${S.editing ? "" : " at stage 1"}.
      ${S.editing ? "" : "Lengths you leave are scaled to its size (step 4); one you type is kept as typed."}
      ${S.edit.body ? `<button id="drawingReset" title="Every change to the drawing undone">Back to the drawing ${S.editing ? "as saved" : "it started with"}</button>` : ""}</p>
    <div class="two"><div><div id="bodySvg" class="${S.edit.body ? "" : "theirs"}" style="touch-action:none">${ro().drawBody(shown, view, view === "main" ? opts : { ...(pick ? { ring: [pick] } : {}) })}</div>
      ${switcher}<div>${ro().keyHTML(ro().bodyKey(b, view, {}))}</div>
      ${S.editing ? "" : `<div class="fields"><label class="wide">A photo of the robot, from the front, to draw over (optional)
        <input id="photoIn" type="file" accept="image/jpeg,image/png"></label>${S.edit.photo ? '<label>&nbsp;<button id="photoOff">Take the photo off</button></label>' : ""}</div>
        <p class="muted">It's made smaller here (${PHOTO_PX} pixels at most) and goes in the robot's folder as <code>${PHOTO}</code>, so it's
          published with the project: check it shows nothing private (a room, a face, an address).</p>`}</div>
    <div><div id="partPanel">${p ? partPanel(b, pick, p, whose[pick]) : `<p class="muted">Pick a part to change it.</p>`}</div>
      <div class="fields"><label>Add a part, hanging from ${esc(pick || root)}<select id="addType">${Object.keys(NEW_PART).map(t =>
        `<option>${t}</option>`).join("")}</select></label><label>&nbsp;<button id="addPart">+ Add</button></label></div>
      ${gone.length ? `<p class="muted">Taken off: ${gone.map(esc).join(", ")}</p>` : ""}
      <div style="overflow-x:auto"><table class="parts"><tr><th>Part</th><th>Type</th><th>Channel</th><th>Hangs from</th><th>Turns</th><th>Length</th></tr>${rows}</table></div>
    </div></div><ul class="problems" id="problems"></ul>`;
  el("step").querySelectorAll("tr[data-part]").forEach(tr => /** @type {HTMLElement} */ (tr).onclick = () => {
    S.edit.picked = /** @type {HTMLElement} */ (tr).dataset.part || ""; keep(); draw();
  });
  const reset = document.getElementById("drawingReset");
  if (reset) reset.onclick = () => { if (confirm("Undo every change to the drawing?")) { forgetDrawing(false); keep(); draw(); recheck(); } };
  el("addPart").onclick = () => change(b0, d => {
    const [nb, name] = addPart(d, /** @type {HTMLSelectElement} */ (el("addType")).value, pick || root);
    S.edit.picked = name;
    return nb;
  });
  if (p) wirePanel(b0, b, pick, p);
  wireDrag(b0, b, view);
  el("step").querySelectorAll("button[data-view]").forEach(x => /** @type {HTMLElement} */ (x).onclick = () => {
    S.edit.view = /** @type {HTMLElement} */ (x).dataset.view || "main"; keep(); draw();
  });
  const photo = /** @type {HTMLInputElement | null} */ (document.getElementById("photoIn"));
  if (photo) photo.onchange = async () => {
    const f = photo.files && photo.files[0];
    if (!f) return;
    try { S.edit.photo = await smaller(f); } catch (e) { alert("That photo can't be read: " + String(/** @type {Error} */ (e).message || e)); return; }
    keep(); draw(); recheck();
  };
  const off = document.getElementById("photoOff");
  if (off) off.onclick = () => { S.edit.photo = ""; keep(); draw(); recheck(); };
  if (S.editing) drawReview();
}

/** A photo made smaller: its longest side at most PHOTO_PX, as a JPEG data URL. @param {File} f @returns {Promise<string>} */
async function smaller(f) {
  const url = URL.createObjectURL(f);
  try {
    const img = new Image();
    await new Promise((ok, bad) => { img.onload = ok; img.onerror = () => bad(new Error("not an image")); img.src = url; });
    const k = Math.min(1, PHOTO_PX / Math.max(img.naturalWidth, img.naturalHeight));
    const c = document.createElement("canvas");
    c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
    /** @type {CanvasRenderingContext2D} */ (c.getContext("2d")).drawImage(img, 0, 0, c.width, c.height);
    return c.toDataURL("image/jpeg", 0.85);
  } finally { URL.revokeObjectURL(url); }
}

// ---------------------------------------------------------------- changing a robot's own drawing (?edit=)
/** Ask the server what saving would change and whether it's sound (nothing written). */
async function review() {
  const b0 = await startDrawing();
  if (!b0) return;
  try {
    const r = await fetch(`/api/body?robot=${encodeURIComponent(S.editing.robot)}&whole=1&dry=1`,
      { method: "POST", body: JSON.stringify({ variant: S.editing.variant, drawing: drawingNow(b0) }) });
    const out = await r.json();
    S.online = true;
    S.check = r.ok ? { problems: [], review: out } : { problems: [String(out.error || r.statusText)], review: null };
  } catch (e) {
    S.online = false;
    S.check = { problems: ["Nothing can be saved from here: run the Control Room on the PC (serve.py)."], review: null };
  }
  drawProblems(); drawReview();
}
function drawReview() {
  const box = document.getElementById("review");
  if (!box) return;
  const rv = S.check && S.check.review, probs = (S.check && S.check.problems) || [];
  const any = rv && (rv.added.length || rv.gone.length || Object.keys(rv.changed).length || rv.others.length);
  box.innerHTML = `<h2>Review and save</h2>${!S.edit.body ? '<p class="muted">Nothing changed yet.</p>' : !rv ? "" : any ? `<ul>
      ${rv.added.map((/** @type {string} */ n) => `<li><b>${esc(n)}</b>: added</li>`).join("")}
      ${Object.entries(rv.changed).map(([n, f]) => `<li><b>${esc(n)}</b>: ${/** @type {string[]} */ (f).map(esc).join(", ")}</li>`).join("")}
      ${rv.gone.map((/** @type {string} */ n) => `<li><b>${esc(n)}</b>: taken off</li>`).join("")}
      ${rv.others.length ? `<li>the drawing's ${rv.others.map(esc).join(", ")}</li>` : ""}</ul>
      <p class="muted">Into <code>${esc(rv.file)}</code>, checked as <code>check_all.py</code> checks it (its wiring and joint map too).</p>`
      : '<p class="muted">The same as saved.</p>'}
    <p><button id="saveDrawing" class="primary"${!S.edit.body || probs.length || !any ? " disabled" : ""}>Accept and save</button>
      <a href="index.html#robot/${esc(S.editing.robot)}">Back to its page</a></p><p class="msg" id="saveMsg">${esc(S.saved)}</p>`;
  el("saveDrawing").onclick = async () => {
    const b0 = await startDrawing();
    try {
      const r = await fetch(`/api/body?robot=${encodeURIComponent(S.editing.robot)}&whole=1`,
        { method: "POST", body: JSON.stringify({ variant: S.editing.variant, drawing: drawingNow(b0) }) });
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || r.statusText);
      S.saved = `Saved: ${out.written.join(", ")}`;
      try { localStorage.removeItem(draftKey()); } catch (e) {}
      S.bodies = {}; forgetDrawing(false); draw(); recheck();
    } catch (e) {
      el("saveMsg").className = "msg bad";
      el("saveMsg").textContent = "Not saved, nothing written: " + String(/** @type {Error} */ (e).message || e);
    }
  };
}

/** The picked part's fields. @param {any} b @param {string} n @param {any} p @param {string} w */
function partPanel(b, n, p, w) {
  const [ax, back] = axisOf(p), up = new Set([n, ...below(b, n)]);
  const parents = Object.keys(b.parts).filter(x => !up.has(x));
  const num = (/** @type {string} */ id, /** @type {any} */ v, /** @type {string} */ ph = "") => `<input id="${id}" type="number" value="${esc(v ?? "")}" placeholder="${esc(ph)}">`;
  return `<h2 style="margin-top:0">${esc(n)} <span class="whose${w === "theirs" ? "" : " yours"}">${w === "theirs" ? theirs() : w === "new" ? "new" : "yours"}</span></h2>
    <div class="fields">
      <label>Name<input id="pName" value="${esc(n)}" maxlength="60"></label>
      <label>Type<input value="${esc(p.type)}" disabled></label>
      ${"channel" in p ? `<label>Channel${num("pChan", p.channel, "the probe finds it")}</label>` : ""}
      ${"port" in p ? `<label>Port${num("pPort", p.port, "the probe finds it")}</label>` : ""}
      <label>Hangs from<select id="pParent">${parents.map(x => `<option${x === p.parent ? " selected" : ""}>${esc(x)}</option>`).join("")}</select></label>
      ${isJoint(p) ? `<label>Turns about<select id="pAxis">${JOINT_AXES.map(x => `<option${x === ax ? " selected" : ""}>${x}</option>`).join("")}</select></label>
        <label style="flex-direction:row;align-items:center;gap:6px"><input id="pBack" type="checkbox"${back ? " checked" : ""}> the other way</label>
        <label>Range from (°)${num("pMin", (p.range_deg || [])[0])}</label><label>to (°)${num("pMax", (p.range_deg || [])[1])}</label>` : ""}
      ${p.type === "sensor" ? `<label>Points<select id="pPoints">${POINTS.map(x => `<option${x === p.points ? " selected" : ""}>${x}</option>`).join("")}</select></label>` : ""}
      <label>Length from its parent (mm)${num("pLen", p.length_mm)}</label>
    </div>
    ${otherSide(n) && !(otherSide(n) in b.parts) ? `<div class="fields"><label>Mirror to the other side (${esc(otherSide(n))}${below(b, n).length ? ` and the ${below(b, n).length} hanging from it` : ""}), its channels moved by
      <input id="pMirrorBy" type="number" placeholder="the probe finds them"></label><label>&nbsp;<button id="pMirror">Mirror</button></label></div>` : ""}
    <p>${below(b, n).length ? `<button id="pDelWith">Take off, with the ${below(b, n).length} hanging from it</button>
      <button id="pDelKeep">Take off, keeping those (they hang from ${esc(p.parent)})</button>` : `<button id="pDelWith">Take off</button>`}</p>`;
}
/** The panel's fields, each a change. @param {any} b0 @param {any} b @param {string} n @param {any} p */
function wirePanel(b0, b, n, p) {
  const val = (/** @type {string} */ id) => /** @type {HTMLInputElement} */ (el(id)).value;
  const whole = (/** @type {string} */ v) => v.trim() === "" ? null : Number(v);
  el("pName").onchange = () => change(b0, d => { const nb = rename(d, n, val("pName")); S.edit.picked = val("pName").trim();
    S.edit.typed = S.edit.typed.map(t => t === n ? S.edit.picked : t); return nb; });
  if ("channel" in p) el("pChan").onchange = () => change(b0, d => setField(d, n, "channel", whole(val("pChan"))));
  if ("port" in p) el("pPort").onchange = () => change(b0, d => setField(d, n, "port", whole(val("pPort"))));
  el("pParent").onchange = () => change(b0, d => setField(d, n, "parent", val("pParent")));
  if (isJoint(p)) {
    const axis = () => (/** @type {HTMLInputElement} */ (el("pBack")).checked ? "-" : "") + val("pAxis");
    el("pAxis").onchange = el("pBack").onchange = () => change(b0, d => setField(d, n, "axis", axis()));
    el("pMin").onchange = el("pMax").onchange = () => change(b0, d => setField(d, n, "range_deg", [Number(val("pMin")), Number(val("pMax"))]));
  }
  if (p.type === "sensor") el("pPoints").onchange = () => change(b0, d => setField(d, n, "points", val("pPoints")));
  el("pLen").onchange = () => change(b0, d => {
    const v = whole(val("pLen"));
    S.edit.typed = [...S.edit.typed.filter(t => t !== n), ...(v === null ? [] : [n])];
    let nb = setField(d, n, "length_mm", v === null ? undefined : v);
    if (Array.isArray(nb.parts[n].offset_mm)) nb = setField(nb, n, "offset_mm", undefined);   // a typed length: the drawing's direction again
    return nb;
  });
  el("pDelWith").onclick = () => { if (confirm(`Take off ${n}${below(b, n).length ? ` and the ${below(b, n).length} parts hanging from it` : ""}?`)) change(b0, d => removePart(d, n, "with")); };
  const mir = document.getElementById("pMirror");
  if (mir) mir.onclick = () => change(b0, d => { const nb = mirror(d, n, whole(val("pMirrorBy"))); S.edit.picked = otherSide(n); return nb; });
  const keepBtn = document.getElementById("pDelKeep");
  if (keepBtn) keepBtn.onclick = () => change(b0, d => removePart(d, n, "keep"));
}
/** Dragging a part on the drawing moves it (its "at" on the view shown); a press without a drag picks it.
 *  @param {any} b0 @param {any} b @param {string} view */
function wireDrag(b0, b, view) {
  const box = el("bodySvg"), svg = box.querySelector("svg");
  if (!svg) return;
  /** @param {PointerEvent} e @returns {number[]} */
  const at = e => { const m = svg.getScreenCTM(); if (!m) return [0, 0]; const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse()); return [q.x, q.y]; };
  /** @type {{part: string, moved: boolean, body: any} | null} */
  let drag = null;
  svg.addEventListener("pointerdown", e => {
    const [x, y] = at(e);
    let best = "", dist = 16;
    for (const [n, q] of Object.entries(b.parts)) {
      const xy = (/** @type {any} */ (q).at || {})[view];
      if (xy && Math.hypot(xy[0] - x, xy[1] - y) < dist) { best = n; dist = Math.hypot(xy[0] - x, xy[1] - y); }
    }
    if (!best) return;
    drag = { part: best, moved: false, body: b };
    svg.setPointerCapture(e.pointerId);
    e.preventDefault();
  });
  svg.addEventListener("pointermove", e => {
    if (!drag) return;
    drag.moved = true;
    drag.body = moveTo(drag.body, drag.part, view, at(e));
    const fresh = new DOMParser().parseFromString(ro().drawBody(drag.body, view, { ring: [drag.part] }), "image/svg+xml").documentElement;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    for (const c of [...fresh.childNodes]) svg.appendChild(document.importNode(c, true));
  });
  svg.addEventListener("pointerup", () => {
    if (!drag) return;
    const d = drag; drag = null;
    S.edit.picked = d.part;
    if (d.moved) change(b0, () => d.body); else { keep(); draw(); }
  });
}

function drawController() {
  const a = S.answers, ex = example(), c = a.controller;
  const theirs = S.origin ? "the robot it's made from's" : ex && ex.rb.controller ? `${ex.rb.controller.name}` : "its example's";
  const mode = !c ? "example" : c.name === UNKNOWN ? "unknown" : S.controllers.some(k => k.name === c.name && !c.link) ? "known" : "other";
  el("step").innerHTML = `<h2>Its controller</h2>
    <div class="fields" style="flex-direction:column">
      <label style="flex-direction:row;gap:8px"><input type="radio" name="ctl" value="example"${mode === "example" ? " checked" : ""}> The example's: <b>${esc(theirs)}</b></label>
      <label style="flex-direction:row;gap:8px"><input type="radio" name="ctl" value="known"${mode === "known" ? " checked" : ""}> One the project knows:
        <select id="fKnown">${S.controllers.map(k => `<option value="${esc(k.name)}"${c && c.name === k.name ? " selected" : ""}>${esc(k.name)} (${k.channels} channels; ${esc(k.from)})</option>`).join("")}</select></label>
      <label style="flex-direction:row;gap:8px"><input type="radio" name="ctl" value="other"${mode === "other" ? " checked" : ""}> Another:</label>
      <div class="fields" style="margin-left:24px">
        <label>Its name<input id="fCtlName" value="${esc(mode === "other" ? c.name : "")}" placeholder="MR-C3024"></label>
        <label>Channels<input id="fCtlCh" type="number" min="1" max="256" value="${esc(mode === "other" ? c.channels || "" : "")}" placeholder="24"></label>
        <label>How the PC reaches it<input id="fCtlLink" value="${esc(mode === "other" ? c.link || "" : "")}" placeholder="serial 9600"></label>
      </div>
      <label style="flex-direction:row;gap:8px"><input type="radio" name="ctl" value="unknown"${mode === "unknown" ? " checked" : ""}> Unknown yet: drawn and simulated, not yet connected</label>
    </div><ul class="problems" id="problems"></ul>`;
  const pick = () => {
    const m = /** @type {HTMLInputElement} */ (el("step").querySelector("input[name=ctl]:checked")).value;
    if (m === "example") return set("controller", undefined);
    if (m === "unknown") return set("controller", { name: UNKNOWN });
    if (m === "known") {
      const k = S.controllers.find(x => x.name === /** @type {HTMLSelectElement} */ (el("fKnown")).value);
      return set("controller", k ? { name: k.name, channels: k.channels } : undefined);
    }
    const name = /** @type {HTMLInputElement} */ (el("fCtlName")).value.trim(), ch = Number(/** @type {HTMLInputElement} */ (el("fCtlCh")).value);
    const link = /** @type {HTMLInputElement} */ (el("fCtlLink")).value.trim();
    set("controller", name ? { name, ...(ch ? { channels: ch } : {}), ...(link ? { link } : {}) } : undefined);
  };
  el("step").querySelectorAll("input[name=ctl]").forEach(i => /** @type {HTMLInputElement} */ (i).onchange = pick);
  for (const id of ["fKnown", "fCtlName", "fCtlCh", "fCtlLink"]) el(id).onchange = () => {
    const want = id === "fKnown" ? "known" : "other";
    const r = /** @type {HTMLInputElement} */ (el("step").querySelector(`input[name=ctl][value=${want}]`));
    r.checked = true; pick();
  };
}

function drawSize() {
  const a = S.answers, kind = a.kind || (S.origin && S.origin.kind) || "humanoid", ck = S.check || {};
  el("step").innerHTML = `<h2>Its size and weight</h2>
    <p class="muted">Its numbers are scaled from the ${S.origin ? "robot it's made from" : "example"} by its size; each stays a guess until measured.</p>
    <div class="fields">
      <label>${esc((kinds()[kind] && kinds()[kind].size.is) || "its size")}, in metres ${whose("size_m")}<input id="fSize" type="number" min="0.01" step="0.01" value="${esc(a.size_m ?? "")}" placeholder="${esc(ck.size_m ?? "")}"></label>
      <label>Its weight, in grams ${whose("mass_g")}<input id="fMass" type="number" min="1" step="10" value="${esc(a.mass_g ?? "")}" placeholder="weigh it later"></label>
    </div>
    <p class="muted">${ck.size_m ? `The ${S.origin ? "robot it's made from" : "example"} is ${esc(ck.size_m)} m; this is ×${esc(Math.round((ck.scale || 1) * 100) / 100)}.` : ""}
      ${ck.mass_g ? `It will weigh ${esc(ck.mass_g)} g${a.mass_g ? "" : " (the example's, scaled: a guess until it's weighed at stage 1)"}.` : ""}</p>
    <ul class="problems" id="problems"></ul>`;
  const size = /** @type {HTMLInputElement} */ (el("fSize")), mass = /** @type {HTMLInputElement} */ (el("fMass"));
  size.onchange = () => set("size_m", size.value ? Number(size.value) : undefined);
  mass.onchange = () => set("mass_g", mass.value ? Number(mass.value) : undefined);
}

async function drawCheck() {
  const b0 = await startDrawing(), b = b0 && drawingNow(b0);
  if (S.step !== 4) return;
  const a = S.answers, ck = S.check || {};
  const mine = [...Object.keys(answersOf(a)).filter(k => !["kind", "from", "variant", "made_from"].includes(k)), ...(S.edit.body ? ["its drawing"] : [])];
  el("step").innerHTML = `<h2>Check and create</h2>
    <div class="two"><div class="theirs">${b ? ro().drawBody(b, "main", {}) : ""}</div><div>
      <p><b>${esc(a.name || "(no name yet)")}</b>${ck.folder ? `, in <code>${esc(ck.folder)}/</code>` : ""}</p>
      <p class="muted">Yours: ${mine.length ? mine.map(k => `<span class="tag">${esc(k)}</span>`).join(" ") : "nothing yet (it's the example as it is)"}.
        Still ${esc(theirs())} guesses: its drawing's lengths and masses${a.mass_g ? "" : ", its weight"}, its servos' figures, its profile and moves:
        the physics and the balance check are only indicative until the stages measure them.</p>
      <ul class="problems" id="problems"></ul>
      <div id="create"></div>
      ${ck.files && ck.files.length ? `<details><summary class="muted">The ${ck.files.length} files it will write</summary><ul>${ck.files.map((/** @type {string} */ f) => `<li><code>${esc(f)}</code></li>`).join("")}</ul></details>` : ""}
    </div></div>`;
  drawProblems();
}
function drawCreate() {
  const box = document.getElementById("create");
  if (!box) return;
  const probs = (S.check && S.check.problems) || [];
  if (!S.online) {
    box.innerHTML = `<p><button id="download" class="primary">Download answers.json</button></p>
      <p class="muted">Then, on the PC: <code>.venv/Scripts/python.exe Software/addrobot.py answers.json</code></p>`;
    el("download").onclick = () => {
      const url = URL.createObjectURL(new Blob([JSON.stringify(toSend(), null, 2) + "\n"], { type: "application/json" }));
      const link = document.createElement("a");
      link.href = url; link.download = "answers.json"; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    };
    return;
  }
  box.innerHTML = `<p><button id="createBtn" class="primary"${probs.length || S.creating ? " disabled" : ""}>Create</button>
    <span class="muted">${probs.length ? "Fix what's listed first." : "Writes its folder; nothing already there is overwritten."}</span></p><p class="msg" id="createMsg"></p>`;
  el("createBtn").onclick = async () => {
    S.creating = true; drawCreate();
    try {
      const r = await fetch("/api/addrobot", { method: "POST", body: JSON.stringify(toSend()) });
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || r.statusText);
      try { localStorage.removeItem(DRAFT); } catch (e) {}
      location.href = `index.html#robot/${out.folder}`;
    } catch (e) {
      S.creating = false; drawCreate();
      el("createMsg").className = "msg bad";
      el("createMsg").textContent = "Not created, nothing written: " + String(/** @type {Error} */ (e).message || e);
    }
  };
}

function draw() {
  if (S.editing) { S.step = 1; drawBody().then(() => drawProblems()); return; }
  drawSteps();
  [drawKind, drawBody, drawController, drawSize, drawCheck][S.step]();
  drawProblems();
  el("step").querySelectorAll("a[data-reset]").forEach(x => /** @type {HTMLElement} */ (x).onclick = e => {
    e.preventDefault(); set(/** @type {HTMLElement} */ (x).dataset.reset || "", undefined);
  });
}

async function main() {
  const q = new URLSearchParams(location.search);
  await loadKinds();                                 // each kind's folder and size (Software/kinds.json)
  if (q.get("edit")) return mainEditing(q.get("edit") || "", q.get("variant") || "");
  restore();
  if (q.get("kind") && q.get("kind") in kindFolders() && !S.answers.made_from) {
    if (S.answers.kind !== q.get("kind")) { S.answers = { kind: q.get("kind") }; S.step = 0; S.seen = [0]; }
  }
  const entries = await robotEntries(MAPPING).catch(() => []);
  const seen = new Set();
  for (const e of entries) {
    if (!e.robot || !e.rb || seen.has(e.robot)) continue;
    seen.add(e.robot);
    const c = e.rb.controller;
    if (c && c.name && Array.isArray(c.channels) && !S.controllers.some(k => k.name === c.name))
      S.controllers.push({ name: c.name, channels: c.channels[1] - c.channels[0] + 1, from: e.rb.name || e.robot });
    if (!e.rb.example) continue;
    let variants = {}, main = "stock";
    try {
      const vf = await fetchVariants(e.robot, TOP + e.robot + "/", e.rb);
      variants = vf.variants || {}; main = vf.main || "stock";
    } catch (err) {}
    S.examples.push({ robot: e.robot, name: e.rb.name || e.robot, kind: e.rb.kind, rb: e.rb, variants, main });
  }
  const from = q.get("from");
  if (from) {
    try {
      const rb = await fetchJsonc(TOP + from + "/robot.json");
      const variant = q.get("variant") || "";
      S.origin = { robot: from, variant: variant || await mainOf(from, rb), name: rb.name || from, kind: rb.kind };
      if (!S.answers.made_from || S.answers.made_from.robot !== from) { S.answers = {}; S.step = 0; S.seen = [0]; forgetDrawing(false); }
      S.answers.made_from = { robot: from, ...(variant ? { variant } : {}) };
    } catch (e) {}
  } else if (S.answers.made_from) {
    const m = S.answers.made_from;
    try {
      const rb = await fetchJsonc(TOP + m.robot + "/robot.json");
      S.origin = { robot: m.robot, variant: m.variant || await mainOf(m.robot, rb), name: rb.name || m.robot, kind: rb.kind };
    } catch (e) { delete S.answers.made_from; }
  }
  el("back").onclick = () => go(S.step - 1);
  el("next").onclick = () => go(S.step + 1);
  el("restart").onclick = () => {
    if (!confirm("Clear everything chosen here and start again?")) return;
    try { localStorage.removeItem(DRAFT); } catch (e) {}
    S.answers = {}; S.step = 0; S.seen = [0]; S.origin = null; forgetDrawing(false);
    history.replaceState(null, "", location.pathname);
    draw(); recheck();
  };
  draw(); recheck();
}

/** A robot's main variant (its robot.json "variants" "main", else stock). @param {string} robot @param {any} rb */
async function mainOf(robot, rb) {
  return (rb && rb.variants && rb.variants.main) || "stock";
}

/** The page as the drawing's editor for a robot already here (?edit=<robot>&variant=<id>). @param {string} robot @param {string} variant */
async function mainEditing(robot, variant) {
  let rb;
  try { rb = await fetchJsonc(TOP + robot + "/robot.json"); } catch (e) {
    el("step").innerHTML = `<p class="msg bad">No robot called ${esc(robot)}.</p>`; return;
  }
  const vs = await fetchVariants(robot, TOP + robot + "/", rb).catch(() => ({}));
  const vid = variant || vs.main || "stock", v = (vs.variants || {})[vid] || {};
  document.title = "Change Its Drawing";
  /** @type {HTMLElement} */ (document.querySelector("h1")).textContent = `Change ${rb.name || robot}'s drawing`;
  el("steps").style.display = "none"; el("back").style.display = "none"; el("next").style.display = "none";
  el("restart").style.display = "none";
  const intro = /** @type {HTMLElement} */ (document.querySelector("h1 + p"));
  if (intro) intro.innerHTML = `Its <b>${esc(v.name || vid)}</b> variant's body drawing (proposal 0049): changed here, then checked and saved whole
    after a review, as <code>check_all.py</code> checks it (its wiring and joint map must still agree). Nothing is written until
    <b>Accept and save</b>; until then the changes are kept in this browser only.`;
  if (vid !== "stock" && !(await fetchOwnDrawing(robot, TOP + robot + "/", rb, vid))) {   // none in its folder (proposal 0115)
    el("step").innerHTML = `<p class="muted">The ${esc(v.name || vid)} variant has no drawing of its own: it uses stock's.
      <a href="addrobot.html?edit=${encodeURIComponent(robot)}&amp;variant=stock">Change stock's drawing</a>.</p>`;
    return;
  }
  S.editing = { robot, variant: vid, name: rb.name || robot };
  restore();
  el("step").insertAdjacentHTML("afterend", '<div class="card" id="review"></div>');
  draw(); recheck();
}

if (typeof document !== "undefined" && document.getElementById("step")) main();

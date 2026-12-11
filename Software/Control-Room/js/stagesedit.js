// @ts-check
// The Robot Control Room: a robot's main variant's notes on the stages every robot goes through (its
// variant.json, proposals 0048 and 0115), shown and edited in its ✎ dialog, beside its profile and wiring.
// One row per shared stage (Software/stages.json), in order, under its phase: the stage's number and
// name, how this robot does it, its run record (what was run: its status in the project's words, the date, what
// happened; proposal 0117), and a note (its "was", its program and its records are kept as they are). Its status
// isn't edited here: it's worked out from what the stage collects, its records and its run record (Decision 0056;
// the project page shows it). "Save to the project" sends it to serve.py, which checks it as check_all.py does (real
// stages, none not for its kind, run records in their format), writes it, and writes README.md's robot table again;
// without serve.py, Download.
import { $, esc, waitFor, loadingHTML, onPress } from "./util.js";
import { canSave } from "./store.js";
import { fetchJsonc } from "./jsonc.js";
import { fetchVariants, folderName } from "./variantsfile.js";
import { stageList, applies, RUN_STATUSES } from "./stages.js";

/** What the card shows. @type {{box: HTMLElement, robot: string, kind: string, notes: Record<string, any>, rb: any} | null} */
let shown = null;
/** @type {any[]} */ let STAGES = [];
let fixed = /** @type {string[]} */ ([]);
let variant = "stock";   // the variant whose notes these are: the robot's main one

/** Show a robot's stage notes in its ✎ dialog. @param {HTMLElement} box @param {any} entry its robot list entry (js/robotlist.js) */
export async function showStages(box, entry) {
  const rb = entry && entry.rb, rel = rb && rb.paths && rb.paths.variants;
  if (!entry || !entry.robot || !rel) {
    box.innerHTML = '<h2>Stages</h2><p class="muted">A profile of your own has no robot folder, so no notes of its own on the stages: copy a robot folder (its kind\'s example) to give it some.</p>';
    shown = null;
    return;
  }
  if (shown && shown.robot === entry.robot) return;                    // as it is (typing in the profile)
  box.innerHTML = "<h2>Stages</h2>" + loadingHTML("Reading the stages…");
  try {
    const data = await fetchJsonc("../stages.json");
    STAGES = stageList(data); fixed = data.fixed_kinds || [];
    const file = await fetchVariants(entry.robot, "../../" + entry.robot + "/", rb);
    const notes = /** @type {Record<string, any>} */ ({});
    variant = file.main || "stock";
    // Its own notes only: these are saved back, so never the ones mainNotes() fills in from the variant it was made from.
    for (const [k, v] of Object.entries(((file.variants || {})[variant] || {}).notes || {})) notes[k] = { ...v };
    shown = { box, robot: entry.robot, kind: rb.kind || "", notes, rb };
  } catch (e) {
    box.innerHTML = `<h2>Stages</h2><p class="msg bad">Couldn't read ${esc(entry.robot)}'s stage notes: ${esc(String(/** @type {Error} */ (e).message || e))}</p>`;
    return;
  }
  await draw(rel);
}

/** Problems the page can see before sending (serve.py checks it all again). @param {Record<string, any>} notes */
function problems(notes) {
  const out = [];
  for (const st of STAGES) {
    const r = (notes[st.key] || {}).run;
    if (r && r.status === "robot-tested" && !/^\d{4}-\d{2}-\d{2}( \d{2}:\d{2})?$/.test(r.date || "")) out.push(`stage ${st.n}: a robot-tested run needs its date`);
  }
  return out;
}

/** The notes as they'll be saved, in the stages' order: empty fields left out, every other field (its program, its
 * records) kept as it was, and a stage with nothing to say left out altogether. */
function cleaned() {
  const out = /** @type {Record<string, any>} */ ({});
  for (const st of STAGES) {
    const n = (shown && shown.notes[st.key]) || {}, o = /** @type {any} */ ({});
    if (n.how && n.how.trim() && n.how.trim() !== st.name) o.how = n.how.trim();
    for (const [k, v] of Object.entries(n)) if (!["how", "note", "run"].includes(k) && v !== undefined && v !== "") o[k] = v;
    if (n.note && n.note.trim()) o.note = n.note.trim();
    const r = n.run || {};
    if (RUN_STATUSES.includes(r.status)) o.run = { ...(r.date ? { date: r.date } : {}), status: r.status, ...(r.note && r.note.trim() ? { note: r.note.trim() } : {}),
      how: r.how || "typed in the Control Room" };
    if (Object.keys(o).length || st.key in ((shown && shown.notes) || {})) out[st.key] = o;
  }
  return out;
}

/** @param {string} rel its variants' folder (Variants), from the robot's folder */
async function draw(rel) {
  if (!shown) return;
  const s = shown, saving = await canSave(), errs = problems(s.notes);
  let phase = "";
  const rows = STAGES.map(st => {
    const n = s.notes[st.key] || {}, forIt = applies(st, s.kind, fixed);
    const head = st.phase !== phase ? `<tr><th colspan="7" class="muted">${esc(st.phase_name)}</th></tr>` : "";
    phase = st.phase;
    if (!forIt) return head + `<tr><td>${esc(st.n)}</td><td>${esc(st.name)}</td><td colspan="5" class="muted">not for a ${esc(s.kind)}</td></tr>`;
    const r = n.run || {}, ran = r.status || "";
    return head + `<tr>
      <td>${esc(st.n)}</td><td title="${esc(st.test || "")}">${esc(st.name)}</td>
      <td><input data-k="how" data-s="${esc(st.key)}" value="${esc(n.how || "")}" placeholder="${esc(st.name)}" style="min-width:200px"></td>
      <td><select data-k="run.status" data-s="${esc(st.key)}" title="${esc(r.how ? "recorded: " + r.how : "")}"><option value="" ${ran ? "" : "selected"}>none</option>${RUN_STATUSES.map(w => `<option ${w === ran ? "selected" : ""}>${w}</option>`).join("")}</select></td>
      <td><input type="date" data-k="run.date" data-s="${esc(st.key)}" value="${esc(String(r.date || "").slice(0, 10))}" ${ran ? "" : "disabled"}></td>
      <td><input data-k="run.note" data-s="${esc(st.key)}" value="${esc(r.note || "")}" ${ran ? "" : "disabled"} style="min-width:140px"></td>
      <td><input data-k="note" data-s="${esc(st.key)}" value="${esc(n.note || "")}" style="min-width:140px"></td></tr>`;
  }).join("");
  s.box.innerHTML = `<h2>Stages: ${esc(s.robot)}, variant ${esc(variant)}</h2>
    <p class="muted">The stages every robot goes through, in their four phases (proposal 0048), with this robot's main variant's notes on each:
      how it does it (blank: the stage's name), its run record (what was run on it, how it went and when: a robot-tested run needs its date), and a note.
      A stage's status is worked out from what it collects, its records and its run record (Decision 0056): its project page shows it.
      The file: <code>${esc(s.robot + "/" + rel + "/" + folderName(variant) + "/variant.json")}</code>. Saving also rewrites README.md's robot table.</p>
    <div class="tablewrap"><table class="stagesEdit"><thead><tr><th>#</th><th>Stage</th><th>How this robot does it</th><th>Its run</th><th>On</th><th>What happened</th><th>Note</th></tr></thead><tbody>
    ${rows}
    </tbody></table></div>
    <div class="msg ${errs.length ? "bad" : "muted"}" id="stagesMsg">${errs.length ? esc(errs.join("; ")) : ""}</div>
    <div class="row">
      ${saving ? '<button id="stagesSave" class="primary">Save to the project</button>' : ""}
      <button id="stagesDown">Download</button>
      <button id="stagesUndo" title="Back to the project's file">Undo edits</button>
    </div>`;
  s.box.querySelectorAll("input[data-k], select[data-k]").forEach(el => /** @type {HTMLInputElement} */ (el).onchange = () => {
    const x = /** @type {HTMLInputElement} */ (el), key = x.dataset.s || "";
    const n = s.notes[key] = s.notes[key] || {}, k = x.dataset.k || "";
    if (k.startsWith("run.")) {
      const r = n.run = { ...(n.run || {}) }, f = k.slice(4);
      if (f === "status" && !x.value) delete n.run;
      else { r[f] = x.value; if (f !== "how") r.how = "typed in the Control Room"; }
    } else n[k] = x.value;
    draw(rel);
  });
  const text = () => JSON.stringify({ variant, notes: cleaned() }, null, 2);
  onPress($("stagesSave"), async () => {
    if (problems(s.notes).length) return;
    const msg = $("stagesMsg");
    msg.className = "msg"; msg.innerHTML = loadingHTML("Saving…");
    try {
      const r = await waitFor("Saving the stage notes", fetch(`/api/save?kind=stages&file=${encodeURIComponent(s.robot)}`, { method: "POST", body: text() }));
      const where = await r.text();
      if (!r.ok) throw new Error(where);
      msg.className = "msg ok"; msg.textContent = `Saved to ${where}, and README.md's robot table with it. Run Development/check_all.py before committing it.`;
      document.dispatchEvent(new CustomEvent("stageschange", { detail: s.robot }));    // Home draws it again
    } catch (e) { msg.className = "msg bad"; msg.textContent = "Not saved: " + /** @type {Error} */ (e).message; }
  });
  $("stagesDown").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text() + "\n"], { type: "application/json" }));
    a.download = "variant-notes.json"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  $("stagesUndo").onclick = () => { const robot = s.robot; shown = null; showStages(s.box, { robot, rb: s.rb }); };
}

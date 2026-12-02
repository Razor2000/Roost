// @ts-check
// The Robot Control Room: a robot's Variants page (#robot/<Kind>/<Name>/variants, proposal 0052), under
// its project page. Every variant as a family tree, each indented under the one it was made from (stock
// first): what it adds to that one, what it redoes, where it is now, how many stages it's robot-tested
// on itself. Each row: Open (its project page on that variant), ✎ (change it), ★ (make it main: the one
// the Roost shows), ＋ (a new variant from it), and Take out / Put back.
//
// Nothing is deleted: a variant taken out is listed in roost.json (Software/roost.py), its notes kept in
// its variants file, and shown here greyed, to put back. Stock, the main one and one a variant still in
// the Roost was made from can't be taken out (the button says why). What it reads is serve.py's
// /api/robot (js/project.js readRobot); without serve.py (the hosted copy) only the tree, no buttons.
import { $, esc } from "./util.js";
import { canSave } from "./store.js";
import { robotSummary, roostPost, makeMain, variantDialog, openOnVariant } from "./project.js";
import { state } from "./state.js";

let saving = false;
canSave().then(s => { saving = s; });

/** The variants in tree order: [[id, depth]], each after the one it was made from. @param {Record<string, any>} vs */
export function treeOrder(vs) {
  /** @type {[string, number][]} */
  const out = [];
  const seen = new Set();
  const walk = (/** @type {string} */ id, /** @type {number} */ d) => {
    if (seen.has(id)) return;
    seen.add(id); out.push([id, d]);
    for (const [k, v] of Object.entries(vs)) if (v.from === id) walk(k, d + 1);
  };
  for (const [k, v] of Object.entries(vs)) if (!v.from || !(v.from in vs)) walk(k, 0);
  for (const k of Object.keys(vs)) walk(k, 0);                 // anything left (a loop): at the top, so it's seen
  return out;
}

/** What a variant adds to (and drops from) the one it was made from, in words. @param {any} v @param {any} parent */
export function addsHTML(v, parent) {
  const mine = v.addons || [], theirs = (parent && parent.addons) || [];
  const key = (/** @type {any} */ f) => f.addon + JSON.stringify(f.settings || {});
  if (!parent) return mine.length ? mine.map((/** @type {any} */ f) => esc(f.name)).join(", ") : '<span class="muted">nothing added</span>';
  const added = mine.filter((/** @type {any} */ f) => !theirs.some((/** @type {any} */ t) => key(t) === key(f)));
  const dropped = theirs.filter((/** @type {any} */ t) => !mine.some((/** @type {any} */ f) => f.addon === t.addon));
  const parts = added.map((/** @type {any} */ f) => `<b>+ ${esc(f.name)}</b>${theirs.some((/** @type {any} */ t) => t.addon === f.addon) ? " (set up differently)" : ""}`)
    .concat(dropped.map((/** @type {any} */ f) => `<s>${esc(f.name)}</s>`));
  return parts.length ? parts.join(", ") : '<span class="muted">the same add-ons</span>';
}

/** A variant's budget in words, used/have for each kind of port its add-ons use ("uart 1/1, analog_in 5/8"): from
 *  serve.py's /api/variant/fit (proposal 0087, step D4). A kind it has too few of is bold, with its problems on mouse-over;
 *  a robot that lists no ports gives just what is used; no fit (the hosted copy) a dash. @param {any} fit */
export function budgetHTML(fit) {
  if (!fit || !fit.used) return '<span class="muted">—</span>';
  const have = fit.have && fit.have.ports, used = fit.used.ports || {};
  const kinds = Object.keys(used);
  if (!kinds.length) return '<span class="muted">no ports</span>';
  const text = kinds.map(k => {
    const t = have ? `${esc(k)} ${used[k]}/${esc(have[k] || 0)}` : `${esc(k)} ${used[k]}`;
    return have && used[k] > (have[k] || 0) ? `<b class="bad">${t}</b>` : t;
  }).join(", ");
  const bad = (fit.problems || []).join("; ");
  return bad ? `<span title="${esc(bad)}">${text}</span>` : text;
}

/** Each variant's fit from serve.py, by id (none for one it can't read, or at all on the hosted copy). @param {string} robot @param {string[]} ids */
async function readFits(robot, ids) {
  /** @type {Record<string, any>} */
  const out = {};
  await Promise.all(ids.map(async id => {
    try {
      const r = await fetch(`/api/variant/fit?robot=${encodeURIComponent(robot)}&variant=${encodeURIComponent(id)}`, { cache: "no-store" });
      if (r.ok) out[id] = await r.json();
    } catch (e) { /* no server: no budget */ }
  }));
  return out;
}

/** Draw the page for the robot chosen. @param {boolean} [fresh] read its summary again (after a change on disk) */
export async function showVariants(fresh = false) {
  const box = $("variantsPage");
  if (!state.get().robot.folder) { box.innerHTML = '<p class="muted">A profile of your own has no robot folder, so no variants.</p>'; return; }
  box.innerHTML = '<div class="loading">Reading the robot…</div>';
  /** @type {any} */
  let S;
  try { S = await robotSummary(fresh); }
  catch (e) { box.innerHTML = `<p class="msg bad">Couldn't read ${esc(state.get().robot.folder)}: ${esc(String(/** @type {Error} */ (e).message || e))}</p>`; return; }
  const can = saving && !S.hosted, vs = S.variants;
  const fits = can ? await readFits(S.robot, Object.keys(vs)) : {};
  const stageName = (/** @type {string} */ k) => (S.steps.find((/** @type {any} */ s) => s.key === k) || {}).name || k;
  const row = (/** @type {string} */ id, /** @type {number} */ d) => {
    const v = vs[id], parent = v.from ? vs[v.from] : null;
    const redo = !parent ? "every stage is its own" : v.redo === "all" ? `<b>every stage</b> <span class="muted">(${esc((v.why || []).join("; "))})</span>`
      : v.redo === "some" ? esc((v.redo_stages || []).map(stageName).join(", ") || "nothing") : "";
    const now = v.now ? `${esc(v.now.n)}. ${esc(v.now.name)}` : v.now === null ? "every stage robot-tested" : '<span class="muted">—</span>';
    const out = v.removed
      ? `<button data-back="${esc(id)}" ${v.cant ? `disabled title="${esc(v.cant)}"` : 'title="Back in the picker and the Roost"'}>Put back</button>`
      : `<button data-out="${esc(id)}" ${v.cant ? `disabled title="Can't be taken out: ${esc(v.cant)}"` : 'title="Out of the picker and the Roost; nothing is deleted (roost.json lists it)"'}>Take out</button>`;
    return `<tr class="${id === S.main ? "main" : ""} ${v.removed ? "out" : ""}">
      <td class="name">${d ? `<span class="up" style="padding-left:${(d - 1) * 16}px">└ </span>` : ""}<b>${esc(v.name || id)}</b> <span class="muted">${esc(id)}</span>
        ${v.removed ? `<span class="tag warn">out since ${esc(v.removed)}</span>` : ""}${v.part_not_chosen ? ' <span class="tag warn">part not chosen</span>' : ""}</td>
      <td>${addsHTML(v, parent)}${v.about ? `<div class="muted">${esc(v.about)}</div>` : ""}</td>
      <td>${budgetHTML(fits[id])}</td>
      <td>${redo}</td><td>${now}</td><td>${v.own_tested === undefined ? '<span class="muted">—</span>' : esc(v.own_tested)}</td>
      <td class="acts"><button data-open="${esc(id)}" title="Its project page on this variant">Open</button>
        ${can ? `<button data-edit="${esc(id)}" title="Change its name, what it's about, its add-ons">✎</button>
          <button data-main="${esc(id)}" ${id === S.main ? 'disabled title="The main variant already"' : v.removed ? 'disabled title="Put it back first"' : 'title="Make it main: the variant the Roost shows"'}>★</button>
          <button data-new="${esc(id)}" title="A new variant made from this one">＋</button> ${out}` : ""}</td></tr>`;
  };
  const order = treeOrder(vs);
  const shown = order.filter(([id]) => !vs[id].removed), gone = order.filter(([id]) => vs[id].removed);
  const head = '<thead><tr><th>Variant</th><th>Adds to the one it came from</th><th title="Ports its add-ons use / the controller has (proposal 0087)">Budget</th><th>Redoes</th><th>Now</th><th title="Stages robot-tested on this variant itself (not kept from the one it came from)">Robot-tested itself</th><th></th></tr></thead>';
  box.innerHTML = `<h2>${esc(S.name)}: its variants</h2>
    <p class="muted">Each variant under the one it was made from; ★ is the main one, the one the Roost shows. A variant keeps the stages its
      add-ons don't change from the one it came from, and redoes the rest (proposal 0048).
      ${can ? "Taking one out deletes nothing: roost.json lists it, its notes are kept, and it can be put back." : S.hosted ? "On the hosted copy: the tree only (changing variants needs serve.py on the PC)." : ""}</p>
    <div class="tablewrap card"><table class="vtree">${head}<tbody>${shown.map(([id, d]) => row(id, d)).join("")}</tbody></table></div>
    ${gone.length ? `<h2 style="margin-top:14px">Out of the Roost</h2>
      <div class="tablewrap card"><table class="vtree">${head}<tbody>${gone.map(([id]) => row(id, 0)).join("")}</tbody></table></div>` : ""}
    <div class="msg" id="vpMsg"></div>
    <dialog id="variantDlg2"></dialog>`;
  const msg = $("vpMsg");
  const fail = (/** @type {any} */ e) => { msg.className = "msg bad"; msg.textContent = String(e.message || e); };
  const dlg = /** @type {HTMLDialogElement} */ ($("variantDlg2"));
  const each = (/** @type {string} */ attr, /** @type {(id: string) => void} */ fn) =>
    box.querySelectorAll(`button[data-${attr}]`).forEach(b => /** @type {HTMLElement} */ (b).onclick = () => fn(/** @type {HTMLElement} */ (b).dataset[attr] || ""));
  each("open", openOnVariant);
  each("edit", id => variantDialog(S, id, id, dlg, () => showVariants(true)));
  each("new", id => variantDialog(S, id, "", dlg, () => showVariants(true)));
  each("main", async id => { try { await makeMain(S.robot, id); showVariants(true); } catch (e) { fail(e); } });
  each("out", async id => {
    if (!confirm(`Take ${vs[id].name || id} out of the Roost? Nothing is deleted: its notes stay in the variants file, and it can be put back here.`)) return;
    try { await roostPost({ robot: S.robot, variant: id, removed: true }); if (state.get().variant.id === id) state.set({ variant: { ...state.get().variant, id: S.main } }); showVariants(true); } catch (e) { fail(e); }
  });
  each("back", async id => { try { await roostPost({ robot: S.robot, variant: id, removed: false }); showVariants(true); } catch (e) { fail(e); } });
}

state.on("tab", t => { if (t === "variants") showVariants(); });
state.on("robot", () => { if ($("variants").classList.contains("on")) showVariants(); });

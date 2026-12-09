// @ts-check
// The Robot Control Room: the ✎ / ＋ New variant dialog (proposal 0087, built as 0080's steps D2 and D3; drawn in 0080
// and agreed by the maintainer, 2026-12-01). At the top, what's left: the budget bar (its ports, mounts and current,
// used / have, a full one ●, one over in red naming who shares it) and what it would redo, both worked out again on
// every change (GET /api/variant/fit, and a dry run of POST /api/variant). Below, the fitted add-ons (each opens into
// a form made from its settings: a number box with its unit and range, a pick list, a tick, a row per item of a list
// with ＋ another and ✕; the JSON behind Show the JSON; ✕ to take it off; Swap for… one of the same type) and the
// add-ons to add from, by type, with a search (one that wouldn't fit is greyed, why on hover, and can still be added
// to swap). Save stays off while anything is over. Stock, and a variant the move library stands for, can change their
// add-ons too, with a warning naming what goes out of date; on Save those results are queued again (never run: the
// maintainer presses Start, Decision 0019).
import { $, esc, waitFor } from "./util.js";

/** A fitted add-on. @typedef {{addon: string, settings: any}} Fit */

/** One setting's input, from its spec (addons.py: default, min, max, choices, unit, about; list + each).
 * @param {string} path where it is in the settings ("sensors.0.direction_deg") @param {any} spec @param {any} value */
function fieldHTML(path, spec, value) {
  const v = value === undefined ? spec.default : value, about = spec.about ? ` title="${esc(spec.about)}"` : "";
  if (spec.choices) return `<select data-set="${esc(path)}"${about}>${spec.choices.map((/** @type {any} */ c) =>
    `<option value="${esc(String(c))}"${String(c) === String(v) ? " selected" : ""}>${esc(String(c))}</option>`).join("")}</select>`;
  if (typeof spec.default === "boolean") return `<input type="checkbox" data-set="${esc(path)}" data-bool="1"${v ? " checked" : ""}${about}>`;
  const range = spec.min !== undefined || spec.max !== undefined ? ` <span class="muted">(${spec.min ?? ""}–${spec.max ?? ""})</span>` : "";
  return `<input type="number" step="any" data-set="${esc(path)}" value="${v === undefined || v === null ? "" : esc(String(v))}"
    ${spec.min !== undefined ? `min="${spec.min}"` : ""} ${spec.max !== undefined ? `max="${spec.max}"` : ""} style="width:90px"${about}>${spec.unit ? " " + esc(spec.unit) : ""}${range}`;
}
/** An add-on's settings as a form. @param {any} specs its "settings" @param {any} settings @param {number} i its place in the fitted list */
function formHTML(specs, settings, i) {
  const rows = Object.entries(specs || {}).map(([k, spec]) => {
    const s = /** @type {any} */ (spec);
    if (s.list) {
      const items = /** @type {any[]} */ (settings[k] ?? s.default ?? []);
      return `<div><b>${esc(k)}</b>${s.about ? ` <span class="muted">${esc(s.about)}</span>` : ""}
        ${items.map((it, j) => `<div class="row" style="margin-left:12px">${Object.entries(s.each || {}).map(([f, fs]) =>
          `<label class="muted">${esc(f)} ${fieldHTML(`${k}.${j}.${f}`, fs, it[f])}</label>`).join(" ")}
          ${items.length > (s.min ?? 0) ? `<button data-listdel="${i}:${esc(k)}:${j}" title="Take this one off">✕</button>` : ""}</div>`).join("")}
        ${items.length < (s.max ?? 99) ? `<button data-listadd="${i}:${esc(k)}" style="margin-left:12px">＋ another</button>` : ""}</div>`;
    }
    return `<div class="row"><label class="muted">${esc(k)} ${fieldHTML(k, s, settings[k])}</label></div>`;
  });
  return rows.length ? rows.join("") : '<p class="muted">No settings.</p>';
}
/** Read a form back into settings (only what differs from each default is kept). @param {Element} box @param {any} specs @param {any} was */
function readForm(box, specs, was) {
  const out = JSON.parse(JSON.stringify(was || {}));
  box.querySelectorAll("[data-set]").forEach(el => {
    const inp = /** @type {HTMLInputElement} */ (el), path = (inp.dataset.set || "").split(".");
    const spec = path.length === 3 ? specs[path[0]].each[path[2]] : specs[path[0]];
    let v = /** @type {any} */ (inp.dataset.bool ? inp.checked : inp.type === "number" ? (inp.value === "" ? undefined : +inp.value) : inp.value);
    if (path.length === 3) {
      const list = out[path[0]] = out[path[0]] || JSON.parse(JSON.stringify(specs[path[0]].default || []));
      const item = list[+path[1]] = list[+path[1]] || {};
      if (v === undefined) delete item[path[2]]; else item[path[2]] = v;
    } else if (v === undefined || v === spec.default) delete out[path[0]];
    else out[path[0]] = v;
  });
  return out;
}

/** ＋ New variant from one, or ✎ change one (edit: its id). Shared with the Variants page (js/variants.js).
 * @param {any} st a robot's page as readRobot gives it @param {string} base the variant it starts from
 * @param {string} edit the variant changed ("" for a new one) @param {HTMLDialogElement} dlg
 * @param {(id: string) => void} done called with the variant's id once it's saved */
export async function variantDialog(st, base, edit, dlg, done) {
  const v = st.variants[base] || {};
  let known = /** @type {any[]} */ ([]);
  try { known = await (await fetch(`/api/robot/addons?name=${encodeURIComponent(st.robot)}`)).json(); } catch (e) {}
  if (!Array.isArray(known)) known = [];
  known.sort((a, b) => +(a.part === "generic") - +(b.part === "generic"));      // a real robot's own parts first
  const byId = Object.fromEntries(known.map(a => [a.id, a]));
  /** @type {Fit[]} */
  let fitted = (v.addons || []).map((/** @type {any} */ f) => ({ addon: f.addon, settings: JSON.parse(JSON.stringify(f.settings || {})) }));
  const was = JSON.stringify(fitted);
  const stageName = (/** @type {string} */ k) => (st.steps.find((/** @type {any} */ s) => s.key === k) || {}).name || k;
  // D3: what goes out of date if Stock, or a variant the move library stands for, changes its add-ons
  const kids = Object.entries(st.variants).filter(([, x]) => /** @type {any} */ (x).from === base).map(([, x]) => /** @type {any} */ (x).name);
  const stands = edit && (!v.from || v.build);
  const staleWords = stands ? [v.build ? `its build in the move library (${v.build})` : "", "its arena and move-check results",
    !v.from && kids.length ? `${kids.join(" and ")}, which ${kids.length > 1 ? "keep" : "keeps"} its notes` : ""].filter(Boolean) : [];
  let fit = /** @type {any} */ (null), redoText = "", open = -1, showJson = -1, query = "";
  const title = edit ? `Change ${esc(v.name || edit)} (${esc(st.name)})` : `New variant of ${esc(st.name)}, from ${esc(v.name || base)}`;

  dlg.innerHTML = `<div class="dhead"><h2>${title}</h2><button id="nvClose">Close</button></div>
    <div class="dbody">
      ${staleWords.length ? `<div class="msg warn" id="nvStale" hidden>⚠ Changing ${esc(v.name || base)}'s add-ons puts ${esc(staleWords.join(", "))} out of date.
        Saving queues them again (nothing runs until you press Start on the Experiments tab).</div>` : ""}
      <div id="nvBudget" class="muted">Working out what's left…</div>
      <div id="nvRedo" class="muted"></div>
      <div class="vdgrid">
        <div><h3>Fitted</h3><div id="nvFitted"></div></div>
        <div><h3>Add</h3><input id="nvSearch" placeholder="search the add-ons" style="width:100%;box-sizing:border-box"><div id="nvAdd" class="vdadd"></div>
          <p class="muted"><a href="addaddon.html?robot=${encodeURIComponent(st.robot)}" title="A real part this robot can take, not listed here yet (the Add an add-on page)">＋ A new add-on…</a></p></div>
      </div>
      <div class="row"><label class="muted">Id <input id="nvId" ${edit ? `value="${esc(edit)}" disabled title="Its id stays: links and the simulator use it"` : 'placeholder="two-sonars"'}></label>
        <label class="muted" style="flex:1">Name <input id="nvName" ${edit ? `value="${esc(v.name || "")}"` : 'placeholder="Two sonars, angled"'} style="width:100%"></label></div>
      <div class="row"><label class="muted" style="flex:1">About <input id="nvAbout" value="${esc(edit ? v.about || "" : "")}" placeholder="What it adds, in a line" style="width:100%"></label></div>
      ${edit ? `<p class="muted"><a href="addrobot.html?edit=${encodeURIComponent(st.robot)}&amp;variant=${encodeURIComponent(edit)}">Change its drawing…</a></p>` : ""}
      <div class="msg muted" id="nvMsg"></div>
      <div class="row"><button id="nvCheck">Check</button><button id="nvCancel">Cancel</button><button id="nvSave" class="primary">${edit ? "Save the changes" : "Save the variant"}</button></div>
    </div>`;
  dlg.showModal();
  const q = (/** @type {string} */ id) => /** @type {HTMLInputElement} */ (dlg.querySelector("#" + id));
  q("nvClose").onclick = q("nvCancel").onclick = () => dlg.close();

  /** What's left of each kind: have − used, from the last fit. @param {string} group "ports" | "mounts" @param {string} k */
  const left = (group, k) => {
    if (!fit || !fit.have || !fit.have[group]) return Infinity;
    const h = fit.have[group][k]; return h === undefined ? 0 : h - ((fit.used[group] || {})[k] || 0);
  };
  /** Who has a kind now (the fitted add-ons that take it). @param {string} group @param {string} k */
  const who = (group, k) => fitted.filter(f => {
    const im = (byId[f.addon] || {}).impact || {};
    return group === "ports" ? (im.ports || {})[k] : ((im.mounts || {})[st.kind] || {})[k];
  }).map(f => (byId[f.addon] || {}).name || f.addon).join(", ");
  /** Why an add-on wouldn't fit now, or "". @param {any} a */
  const wouldnt = a => {
    const im = a.impact || {};
    for (const [k, n] of Object.entries(im.ports || {})) if (left("ports", k) < /** @type {number} */ (n)) return `needs a ${k} port${who("ports", k) ? `: ${who("ports", k)} has it` : ""}`;
    for (const [k, n] of Object.entries((im.mounts || {})[st.kind] || {})) if (left("mounts", k) < /** @type {number} */ (n)) return `needs the ${k}${who("mounts", k) ? `: ${who("mounts", k)} has it` : ""}`;
    return "";
  };

  function drawBudget() {
    const box = q("nvBudget");
    if (!fit) return;
    const part = (/** @type {string} */ group) => Object.entries(fit.have[group] || fit.used[group] || {}).filter(([k]) => (fit.used[group] || {})[k] || (fit.have[group] || {})[k])
      .map(([k]) => {
        const u = (fit.used[group] || {})[k] || 0, h = (fit.have[group] || {})[k];
        const over = h !== undefined && u > h, full = h !== undefined && u === h && u > 0;
        return `<span style="display:inline-block;margin-right:10px${over ? ";color:var(--bad);font-weight:600" : ""}" title="${esc(over ? "over: " + who(group, k) : full ? "full" : "")}">${esc(k)} ${u}/${h ?? "?"}${full ? " ●" : ""}</span>`;
      }).join(" ");
    const ma = fit.used.current_ma !== undefined ? `Current ${fit.used.current_ma}${fit.have.current_ma ? " / " + fit.have.current_ma : ""} mA` : "";
    box.innerHTML = `<div><b>Ports</b> ${part("ports") || '<span class="muted">none listed</span>'}</div><div><b>Mounts</b> ${part("mounts") || "—"}</div>
      ${ma ? `<div>${ma}</div>` : ""}
      ${fit.problems.length ? `<div class="msg bad">${fit.problems.map((/** @type {string} */ p) => esc(p)).join("<br>")}</div>` : ""}`;
    q("nvSave").disabled = !!fit.problems.length;
    q("nvSave").title = fit.problems.length ? "Fix what's over first" : "";
  }
  function drawLists() {
    q("nvFitted").innerHTML = fitted.length ? fitted.map((f, i) => {
      const a = byId[f.addon] || { name: f.addon, settings: {}, type: "" };
      const swaps = known.filter(x => x.type === a.type && x.id !== f.addon);
      return `<details data-i="${i}" ${open === i ? "open" : ""} class="vdfit"><summary><b>${esc(a.name)}</b> <span class="muted">${esc(a.type || "")}</span>
          <button data-del="${i}" title="Take it off" style="float:right">✕</button></summary>
        <div class="vdform">${showJson === i ? `<textarea data-json="${i}" rows="5" style="width:100%;font-family:ui-monospace,monospace">${esc(JSON.stringify(f.settings, null, 1))}</textarea>`
          : formHTML(a.settings, f.settings, i)}
          <div class="row">${swaps.length ? `<select data-swap="${i}"><option value="">Swap for…</option>${swaps.map(x => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</select>` : ""}
            <button data-jsontoggle="${i}">${showJson === i ? "Back to the form" : "Show the JSON"}</button></div></div></details>`;
    }).join("") : '<p class="muted">None: the robot as it is.</p>';
    const groups = /** @type {Record<string, any[]>} */ ({});
    for (const a of known) {
      if (fitted.some(f => f.addon === a.id) && !a.many) continue;
      if (query && !(a.name + " " + a.type + " " + a.id).toLowerCase().includes(query)) continue;
      (groups[a.type || "other"] = groups[a.type || "other"] || []).push(a);
    }
    q("nvAdd").innerHTML = Object.entries(groups).map(([type, list]) => `<div><b>${esc(type)}</b>${list.map(a => {
      const why = wouldnt(a);
      return `<div class="row"${why ? ` style="opacity:.55" title="${esc(why)}"` : ""}><span style="flex:1">${esc(a.name)}${a.part === "generic" && !st.example ? ' <span class="muted">(generic)</span>' : ""}</span>
        <button data-add="${esc(a.id)}" title="${esc(why ? why + " (it can still be added, to swap)" : "Fit it, with its defaults")}">＋</button></div>`;
    }).join("")}</div>`).join("") || '<p class="muted">Nothing matches.</p>';
    wire();
  }
  function keepForm() {                                   // the open form's values back into fitted, before redrawing
    dlg.querySelectorAll("details.vdfit").forEach(d => {
      const i = +(/** @type {HTMLElement} */ (d).dataset.i || 0), a = byId[fitted[i].addon];
      const ta = /** @type {HTMLTextAreaElement | null} */ (d.querySelector("textarea[data-json]"));
      if (ta) { try { fitted[i].settings = JSON.parse(ta.value || "{}"); } catch (e) {} }
      else if (a) fitted[i].settings = readForm(d, a.settings || {}, fitted[i].settings);
    });
  }
  function changed() { keepForm(); drawLists(); refresh(); }
  function wire() {
    dlg.querySelectorAll("details.vdfit").forEach(d => d.addEventListener("toggle", () => { if (/** @type {HTMLDetailsElement} */ (d).open) open = +(/** @type {HTMLElement} */ (d).dataset.i || 0); }));
    dlg.querySelectorAll("[data-del]").forEach(b => /** @type {HTMLElement} */ (b).onclick = e => { e.preventDefault(); keepForm(); fitted.splice(+(/** @type {HTMLElement} */ (b).dataset.del || 0), 1); open = -1; drawLists(); refresh(); });
    dlg.querySelectorAll("[data-add]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => { keepForm(); fitted.push({ addon: /** @type {HTMLElement} */ (b).dataset.add || "", settings: {} }); open = fitted.length - 1; drawLists(); refresh(); });
    dlg.querySelectorAll("[data-swap]").forEach(s => s.addEventListener("change", () => {
      const sel = /** @type {HTMLSelectElement} */ (s); if (!sel.value) return;
      keepForm(); fitted[+(sel.dataset.swap || 0)] = { addon: sel.value, settings: {} }; drawLists(); refresh();
    }));
    dlg.querySelectorAll("[data-jsontoggle]").forEach(b => /** @type {HTMLElement} */ (b).onclick = e => {
      e.preventDefault(); keepForm(); const i = +(/** @type {HTMLElement} */ (b).dataset.jsontoggle || 0); showJson = showJson === i ? -1 : i; open = i; drawLists();
    });
    dlg.querySelectorAll("[data-listadd]").forEach(b => /** @type {HTMLElement} */ (b).onclick = e => {
      e.preventDefault(); keepForm(); const [i, k] = (/** @type {HTMLElement} */ (b).dataset.listadd || "").split(":"); const a = byId[fitted[+i].addon];
      const list = fitted[+i].settings[k] = fitted[+i].settings[k] || JSON.parse(JSON.stringify(a.settings[k].default || []));
      list.push(Object.fromEntries(Object.entries(a.settings[k].each || {}).filter(([, s]) => /** @type {any} */ (s).default !== undefined).map(([f, s]) => [f, /** @type {any} */ (s).default])));
      drawLists(); refresh();
    });
    dlg.querySelectorAll("[data-listdel]").forEach(b => /** @type {HTMLElement} */ (b).onclick = e => {
      e.preventDefault(); keepForm(); const [i, k, j] = (/** @type {HTMLElement} */ (b).dataset.listdel || "").split(":"); const a = byId[fitted[+i].addon];
      const list = fitted[+i].settings[k] = fitted[+i].settings[k] || JSON.parse(JSON.stringify(a.settings[k].default || []));
      list.splice(+j, 1); drawLists(); refresh();
    });
    dlg.querySelectorAll(".vdform input, .vdform select").forEach(el => el.addEventListener("change", () => { keepForm(); refresh(); }));
  }
  /** The add-ons as the server takes them. */
  const addonsBody = () => fitted.map(f => Object.keys(f.settings || {}).length ? { addon: f.addon, settings: f.settings } : { addon: f.addon });
  const body = () => {
    const out = /** @type {any} */ ({ name: q("nvName").value.trim(), about: q("nvAbout").value.trim(), addons: addonsBody() });
    if (!edit) { out.id = q("nvId").value.trim(); out.from = base; }
    return out;
  };
  let timer = 0, asked = 0;
  function refresh() {
    const stale = dlg.querySelector("#nvStale");
    if (stale) /** @type {HTMLElement} */ (stale).hidden = JSON.stringify(fitted) === was;
    clearTimeout(timer);
    timer = window.setTimeout(async () => {
      const n = ++asked;
      try {                                               // the budget: the add-ons as they'd be, on the variant it starts from
        const r = await fetch(`/api/variant/fit?robot=${encodeURIComponent(st.robot)}&variant=${encodeURIComponent(edit || base)}&addons=${encodeURIComponent(JSON.stringify(addonsBody()))}`);
        const out = await r.json();
        if (n !== asked) return;
        if (!r.ok) { q("nvBudget").innerHTML = `<span class="msg bad">${esc(out.error || r.statusText)}</span>`; q("nvSave").disabled = true; return; }
        fit = out; drawBudget(); drawLists();
      } catch (e) {}
      try {                                               // what it would redo: a dry run of the save (a placeholder id for a new one)
        const b = body(); if (!edit && !b.id) b.id = "new-variant-check";
        const r = await fetch(`/api/variant?robot=${encodeURIComponent(st.robot)}${edit ? "&edit=" + encodeURIComponent(edit) : ""}&dry=1`, { method: "POST", body: JSON.stringify(b) });
        const out = await r.json();
        if (n !== asked || !r.ok) { if (r.ok === false && n === asked) q("nvRedo").textContent = ""; return; }
        const x = out.variant, from = x.from ? (st.variants[x.from] || {}).name || x.from : "";
        redoText = !x.from ? "The first variant: every stage is its own."
          : x.redo === "all" ? "Would redo every stage: " + x.why.join("; ") + "."
          : "Would redo " + (x.redo_stages.map(stageName).join(", ") || "nothing") + "; keeps the rest from " + from + ".";
        q("nvRedo").textContent = redoText;
      } catch (e) {}
    }, 250);
  }
  q("nvSearch").addEventListener("input", () => { query = q("nvSearch").value.trim().toLowerCase(); keepForm(); drawLists(); });
  const send = async (/** @type {boolean} */ dry) => {
    const msg = /** @type {HTMLElement} */ (dlg.querySelector("#nvMsg"));
    keepForm();
    try {
      const b = body();
      const r = await waitFor(dry ? "Checking the variant" : "Saving the variant", fetch(`/api/variant?robot=${encodeURIComponent(st.robot)}${edit ? "&edit=" + encodeURIComponent(edit) : ""}${dry ? "&dry=1" : ""}`,
        { method: "POST", body: JSON.stringify(b) }));
      const out = await r.json();
      if (!r.ok) throw new Error(out.error || r.statusText);
      msg.className = "msg ok"; msg.textContent = (dry ? "Fine. " : "") + redoText + (out.written ? ` Saved to ${out.written}.` : "");
      if (out.written) {
        const pr = out.programs;                          // its programs made again (proposal 0096, step 4)
        if (pr && (pr.changed.length || pr.failed.length))
          alert(`Its programs were made again for it: ${pr.changed.length ? pr.changed.length + " changed in its Programs folder" : "none changed"}`
            + (pr.failed.length ? `; not made: ${pr.failed.join("; ")}` : "") + ".");
        if (stands && JSON.stringify(fitted) !== was) {   // D3: what it puts out of date, queued again (never run)
          try { await fetch("/api/batch/rerun_all?note=" + encodeURIComponent(`${st.name}'s ${v.name || base} changed its add-ons`), { method: "POST" }); } catch (e) {}
          alert(`Saved. ${staleWords.join(", ")} ${staleWords.length > 1 ? "are" : "is"} out of date and queued again: press Start on the Experiments tab to run them.`);
        }
        dlg.close(); document.dispatchEvent(new CustomEvent("roostchange", { detail: st.robot })); done(edit || b.id);
      }
    } catch (e) { msg.className = "msg bad"; msg.textContent = (dry ? "" : "Not saved: ") + /** @type {Error} */ (e).message; }
  };
  q("nvCheck").onclick = () => send(true);
  q("nvSave").onclick = () => send(false);
  drawLists(); refresh();
  void $;
}

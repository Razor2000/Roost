// @ts-check
// The Experiments page: what's scheduled, a Start button, progress, results.
// Talks to serve.py's /api/batch endpoints (Software/Mapping/batch.py does the runs).
"use strict";
import { onPress } from "./js/util.js";

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
/** @param {unknown} s */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

/** @typedef {{key: string, label: string, shown?: string}} Option */
/** One robot's variant the simulator can run: "robonova1/stock".
 * What the physics check says of it (proposal 0089): ready (the moves left out), its move check needed first, or refused.
 * @typedef {{key: string, robot: string, variant: string, name: string, folder?: string,
 *   physics?: {state: "ready" | "needs_check" | "refused", why: string, left_out: string[]}}} VariantOption */
/**
 * @typedef {{arenas: Option[], robots: Option[], modes: Option[], variants: VariantOption[], limits: Record<string, number[]>, max_runs: number}} Options */
/** @typedef {{experiment: string, note: string, by: string, scheduled: string, runs: number}} QueueItem */
/** @typedef {{running?: boolean, experiment?: string, done?: number, total?: number, cached?: number, started?: string, last?: string, last_seconds?: number, error?: string, stop?: boolean, starting?: boolean}} Status */
/** @typedef {{robot: string, name: string, moves: string[], variants: {key: string, name: string}[], results: string}} MoveRobot */
/** One saved result and whether it's up to date (Software/Mapping/freshness.py).
 * @typedef {{kind: "experiment" | "arena" | "moves" | "player", name: string, label: string, state: "current" | "stale" | "untracked" | "none",
 *   reasons: string[], runs: number, to_compute: number, queued: boolean, written?: string, stale_rows?: string[], stale?: Record<string, string[]>}} Fresh */
/** @typedef {{queue: QueueItem[], status: Status, arenas: {arena: string, written: string, rows: number}[], options: Options, move_checks: {robots: MoveRobot[], mujoco: boolean}, freshness: {items: Fresh[], out_of_date: number}, ok?: string, error?: string}} State */

/** @type {State | null} */
let state = null;

/** @param {string} path @param {RequestInit} [opts] @returns {Promise<State>} */
async function api(path, opts) {
  const r = await fetch(path, opts);
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}

async function refresh() {
  try {
    state = await api("/api/batch");
    el("offline").style.display = "none";
    render();
  } catch (e) {
    el("offline").style.display = "";
    if (!state) await staticResults();
  }
  drawn();
  setTimeout(refresh, state && (state.status.running || state.status.starting) ? 1000 : 5000);
}

const RESULTS = "../Mapping/results/";
const params = new URLSearchParams(location.search);
const wanted = params.get("arena") || (params.get("result") ? "*" : "");   // ?arena=<arena> (or the old ?result=): open its results
/** The filters as they were before a reload (a convenience: the page works without storage). @type {any} */
const KEPT = (() => { try { return JSON.parse(localStorage.getItem("rcr.expFilters") || "{}") || {}; } catch (e) { return {}; } })();
/** Remember the filters (called whenever a list is drawn). */
function keepFilters() {
  try { localStorage.setItem("rcr.expFilters", JSON.stringify({ arenaF, physFilter, physQuery, pageSize })); } catch (e) {}
}
/** Without serve.py (a hosted copy): the arenas' tables already worked out can still be read. @type {{arena: string, written: string}[]} */
let staticArenas = [];
async function staticResults() {
  try {
    const arenas = /** @type {any[]} */ (await fetch(RESULTS + "arenas/index.json").then(r => r.ok ? r.json() : []).catch(() => []));
    staticArenas = arenas.map(r => ({ arena: r.arena, written: r.written }));
    renderTabs([]);
    if (resTab === "arena") showArena();
  } catch (e) { el("table").innerHTML = "<span class='muted'>No results found.</span>"; }
}

// ---- The filter, the same everywhere: a line per group (its name, All, then each value with how
// many it would show), a search, how many are shown, and Clear. Pressing a value picks it; All undoes.
/** @typedef {{v: string, label?: string, title?: string, n: number}} FValue */
/** @typedef {{key: string, label: string, on: string, values: FValue[]}} FGroup */
/** @param {string} name @param {FGroup[]} groups @param {string} query @param {string} placeholder @param {string} shownText */
function filterBar(name, groups, query, placeholder, shownText) {
  const any = groups.some(g => g.on) || query;
  return `<div class="filters" data-filter="${esc(name)}">${groups.filter(g => g.values.length > 2 || g.on).map(g =>
    `<div class="chips"><span class="lbl">${esc(g.label)}</span>${g.values.map(x =>
      `<button data-fg="${esc(g.key)}" data-fv="${esc(x.v)}" class="${g.on === x.v ? "on" : ""}"${x.title ? ` title="${esc(x.title)}"` : ""}>${
        esc(x.label || x.v || "All")}<span class="n">${x.n}</span></button>`).join("")}</div>`).join("")}
    <div class="row" style="margin:0"><input type="search" class="fsearch" placeholder="${esc(placeholder)}" value="${esc(query)}">
      <span class="muted">${esc(shownText)}</span>${any ? '<button class="fclear">Clear the filter</button>' : ""}</div></div>`;
}
/** A group's values: All, then each one, with how many rows each would leave (the other groups as they are).
 * @param {any[]} rows @param {(x: any) => string} val @param {(x: any) => boolean} others @param {string[]} [order] @param {(v: string) => string} [title] */
function values(rows, val, others, order, title) {
  const keep = rows.filter(others), vs = order || [...new Set(rows.map(val))];
  return [{ v: "", n: keep.length }, ...vs.map(v => ({ v, n: keep.filter(x => val(x) === v).length, title: title ? title(v) : "" }))];
}
/** Wire a filter bar. @param {Element} box @param {(key: string, value: string) => void} pick @param {(q: string) => void} search @param {() => void} clear */
function wireFilter(box, pick, search, clear) {
  box.querySelectorAll("[data-fg]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    const h = /** @type {HTMLElement} */ (b).dataset; pick(h.fg || "", h.fv || ""); });
  const sb = /** @type {HTMLInputElement | null} */ (box.querySelector(".fsearch"));
  if (sb) sb.oninput = () => search(sb.value);
  const c = /** @type {HTMLButtonElement | null} */ (box.querySelector(".fclear"));
  if (c) c.onclick = clear;
}
/** Set a part of the page only if it changed (so a menu or a search being typed in isn't redrawn
 * under the cursor), keeping the typing where it was. @param {HTMLElement} box @param {string} html */
function setHtml(box, html) {
  if (box.dataset.html === html) return false;
  const a = /** @type {HTMLInputElement | null} */ (document.activeElement), typing = a && a.classList.contains("fsearch") && box.contains(a);
  const at = typing && a ? a.selectionStart || 0 : 0;
  box.innerHTML = html; box.dataset.html = html;
  if (typing) { const sb = /** @type {HTMLInputElement | null} */ (box.querySelector(".fsearch")); if (sb) { sb.focus(); sb.setSelectionRange(at, at); } }
  return true;
}

// ---- Pages: the results a page at a time (proposal 0079), the page size the same for both
const SIZES = [25, 50, 100, 200];
let pageSize = SIZES.includes(Number(KEPT.pageSize)) ? Number(KEPT.pageSize) : 50;
let arPage = 1, physPage = 1;
/** The pages to offer: the first, the last and the two either side of this one, with … between.
 * @param {number} page @param {number} pages @returns {(number | string)[]} */
function pageList(page, pages) {
  const want = [...new Set([1, pages, ...[-2, -1, 0, 1, 2].map(d => page + d)])].filter(n => n >= 1 && n <= pages).sort((a, b) => a - b);
  return want.flatMap((n, i) => i && n - want[i - 1] > 1 ? ["…", n] : [n]);
}
/** The pager under a table: ‹ Prev, the pages, Next ›, which rows, and how many a page.
 * @param {number} page @param {number} total @param {string} what (rows, moves) */
function pager(page, total, what) {
  if (total <= SIZES[0]) return "";
  const pages = Math.max(1, Math.ceil(total / pageSize)), from = (page - 1) * pageSize + 1, to = Math.min(total, page * pageSize);
  return `<div class="row pager">${pages > 1 ? `<button data-pg="${page - 1}"${page === 1 ? " disabled" : ""}>‹ Prev</button>` +
      pageList(page, pages).map(n => typeof n === "string" ? '<span class="gap">…</span>'
        : `<button data-pg="${n}" class="${n === page ? "on" : ""}"${n === page ? ' aria-current="page"' : ""}>${n}</button>`).join("") +
      `<button data-pg="${page + 1}"${page === pages ? " disabled" : ""}>Next ›</button>` : ""}
    <span class="muted at">${what} ${from} to ${to} of ${total}</span>
    <label class="muted">a page <select data-psize>${SIZES.map(n => `<option${n === pageSize ? " selected" : ""}>${n}</option>`).join("")}</select></label></div>`;
}
/** The page a pager asks for, within the pages there are. @param {number} page @param {number} total */
const clampPage = (page, total) => Math.min(Math.max(1, page), Math.max(1, Math.ceil(total / pageSize)));
/** Wire a pager. @param {Element} box @param {(page: number) => void} go */
function wirePager(box, go) {
  box.querySelectorAll("[data-pg]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => go(Number(/** @type {HTMLElement} */ (b).dataset.pg)));
  const sz = /** @type {HTMLSelectElement | null} */ (box.querySelector("[data-psize]"));
  if (sz) sz.onchange = () => { pageSize = Number(sz.value); keepFilters(); go(1); };
}

// ---- Results: two tabs, the arenas' (every experiment's table, one filter) and the physics' (every move on every variant)
let resTab = "arena", physRobot = "", tabsSig = "";
/** @param {{robot: string, name: string}[]} robotsP */
function renderTabs(robotsP) {
  const sig = resTab + robotsP.length;
  if (sig === tabsSig) return;
  tabsSig = sig;
  el("resTabs").innerHTML = `<button role="tab" data-rt="arena" class="${resTab === "arena" ? "on" : ""}">Arena results</button>` +
    (robotsP.length ? `<button role="tab" data-rt="physics" class="${resTab === "physics" ? "on" : ""}">Physics results</button>` : "");
  el("resTabs").querySelectorAll("[data-rt]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    if (/** @type {HTMLElement} */ (b).dataset.rt === "physics") showPhysics(physRobot || (robotsP[0] || { robot: "" }).robot);
    else showArena();
  });
}

const BLANK = { arena: "", robot: "", variant: "", mode: "", rows: "", q: "" };
/** What the arena results show. @type {Record<string, string>} */
let arenaF = wanted ? { ...BLANK, arena: wanted === "*" ? "" : wanted } : { ...BLANK, ...(KEPT.arenaF || {}) };
delete arenaF.experiment;                              // kept from before proposal 0079
delete arenaF.stage;                                   // and from before runs were by variant
/** Every row shown: each arena's table's (Software/Mapping/results/arenas/, proposal 0079). @type {any[]} */
let allRows = [];
let rowsSig = "";
/** Read the arenas' tables (again only when one has been written since). */
async function loadAllRows() {
  const arenas = state ? state.arenas : staticArenas;
  const sig = arenas.map(a => a.arena + a.written).join("|");
  if (sig === rowsSig) return false;
  const ats = await Promise.all(arenas.map(a => fetch(RESULTS + "arenas/" + encodeURIComponent(a.arena) + ".json", { cache: "no-cache" })
    .then(x => x.ok ? x.json() : null).catch(() => null)));
  allRows = [];
  for (const t of ats) if (t) for (const x of t.rows) allRows.push({ ...x, moves: x.max_moves || 800 });
  rowsSig = sig;
  return true;
}
async function showArena() {
  resTab = "arena";
  tabsSig = "";
  renderTabs(state ? state.move_checks.robots : []);
  if (!el("arIntro")) el("table").innerHTML = '<div id="arIntro"></div><div id="arFilter"></div><div id="arTable"></div>';
  await loadAllRows();
  drawArena();
}
/** Is this row out of date (what it was worked out from has changed since)? @param {any} x */
function rowStale(x) {
  const f = freshOf("arena", x.arena);
  return !!f && (f.state === "untracked" || (f.stale_rows || []).includes([x.robot, rowVariant(x), x.mode, x.moves].join("|")));
}
const AR_KEYS = /** @type {const} */ (["arena", "robot", "variant", "mode"]);
/** A row's variant id; a row saved before runs were by variant has only its old stage key ("stage 6x", as batch.row_variant says). @param {any} x */
const rowVariant = x => x.variant || "stage " + x.stage;
/** @param {any} x @param {string} k */
const arVal = (x, k) => k === "variant" ? rowVariant(x) : x[k];
/** The name a row is shown by: its variant's (a what if marked); a row saved before variants has only its
 * old stage key, shown as "stage 6x". @param {any} x */
const rowName = x => x.variant ? (x.name || x.variant) + (x.whatif ? " (what if)" : "") : "stage " + x.stage;
const arText = (/** @type {any} */ x) => [x.arena, x.robot, x.variant || x.stage, rowName(x), x.mode].join(" ").toLowerCase();
/** The rows shown in the table, the last time it was drawn. @type {any[]} */
let arShown = [];
function drawArena() {
  if (resTab !== "arena" || !el("arIntro")) return;
  keepFilters();
  const q = arenaF.q.trim().toLowerCase();
  const passes = (/** @type {any} */ x, /** @type {string} */ skip) => AR_KEYS.every(k => k === skip || !arenaF[k] || arVal(x, k) === arenaF[k])
    && (skip === "rows" || !arenaF.rows || rowStale(x)) && (!q || arText(x).includes(q));
  const anyStale = allRows.some(rowStale);
  /** @type {FGroup[]} */
  const groups = AR_KEYS.map(k => ({ key: k, label: k[0].toUpperCase() + k.slice(1), on: arenaF[k],
    values: values(allRows, x => arVal(x, k), x => passes(x, k)).map(o => k === "variant" && o.v
      ? { ...o, label: [...new Set(allRows.filter(x => rowVariant(x) === o.v).map(rowName))].join(" / ") } : o) }));
  if (anyStale) groups.push({ key: "rows", label: "Rows", on: arenaF.rows,
    values: [{ v: "", label: "All", n: allRows.filter(x => passes(x, "rows")).length },
             { v: "stale", label: "Only out of date", n: allRows.filter(x => passes(x, "rows") && rowStale(x)).length }] });
  arShown = allRows.filter(x => passes(x, ""));
  arPage = clampPage(arPage, arShown.length);
  const arenasShown = [...new Set(arShown.map(x => x.arena))];
  setHtml(el("arIntro"), (allRows.length ? `<p class="muted">Every combination run, averaged over its runs, a row per arena, robot, variant and mode: ${allRows.length} rows
        (each arena's table, <code>Software/Mapping/results/arenas/</code>). Narrow it with the buttons (each says how many rows it would leave) or the search.</p>`
      : `<p class="muted">Nothing run yet in the new style (proposal 0079): + New or + Everything, then ▶ Start, fills each arena's table.</p>`)
    + `<p class="muted">A count like 18/30 (42-75 %) shows the range it really supports: two rows differ only if their ranges don't overlap.
      <b>Done</b>: did what its mode is for, judged on where it really went (map: mapped 95 % and got home; route: every route point
      in order and home; find: reached the finish and home; home = within 30 cm of the start); <b>End</b>: came within 30 cm of the
      finish (– if the arena has none); <b>thought done</b>: the robot believed it had finished, wherever it really was; <b>walls</b>: how far
      the mapped walls are from the real ones; <b>bumps</b>: the average (and the middle 80 % of runs); <b>home</b>: how far from the start it ended.
      <b>▶</b> watches one run (pick its seed) and <b>▶ All</b> every run of the row at once, simulated again with today's simulator
      (the viewer says whether it still matches the table).</p>`
    + arenasShown.map(a => staleNote(freshOf("arena", a), `Rows of ${esc(a)} marked in the table may no longer be right; ▶ simulates them as they are now.`)).join(""));
  setHtml(el("arFilter"), filterBar("arena", groups, arenaF.q, "Search: an arena, robot, variant or mode",
    `${arShown.length} of ${allRows.length} rows`));
  wireFilter(el("arFilter"), (k, v) => { arenaF[k] = arenaF[k] === v ? "" : v; arPage = 1; drawArena(); },
    v => { arenaF.q = v; arPage = 1; drawArena(); }, () => { arenaF = { ...BLANK }; arPage = 1; drawArena(); });
  const head = `<tr><th>Arena</th><th>Robot</th><th>Variant</th><th>Mode</th><th>Done</th><th>End</th><th>Thought done</th><th>Mapped</th><th>Walls</th><th>Bumps</th><th>Home</th><th>Blocks found</th><th>Minutes</th><th>Watch</th></tr>`;
  const rowHtml = (/** @type {any} */ x, /** @type {number} */ i) => `<tr class="${rowStale(x) ? "stale" : ""}">
    <td>${esc(x.arena)}</td><td>${esc(x.robot)}</td><td title="${x.variant ? esc(x.whatif ? "a what if: add-ons no variant has together" : "the robot's variant " + x.variant) : "saved before runs were by variant: run it again"}">${esc(rowName(x))}</td><td>${esc(x.mode)}</td>` + (x.runs
    ? `<td class="num" title="${esc(x.task || "")}">${x.done == null ? "–" : count(x.done, x.runs, x.done_range)}</td><td class="num">${x.reached_end == null ? "–" : count(x.reached_end, x.runs, x.end_range)}</td><td class="num">${count(x.finished, x.runs, x.finished_range)}</td>
      <td class="num">${Math.round(x.coverage * 100)} %</td><td class="num">${x.wall_cm == null ? "–" : Math.round(x.wall_cm) + " cm"}</td>
      <td class="num">${Math.round(x.bumps)}${x.bumps_range ? ` <span class="muted">(${x.bumps_range[0]}-${x.bumps_range[1]})</span>` : ""}</td>
      <td class="num">${Math.round(x.home_cm)} cm</td><td class="num">${x.boxes_found}/${x.boxes}</td><td class="num">${x.minutes}</td>
      <td style="white-space:nowrap">${watchCell(x, i)}</td></tr>`
    : `<td colspan="10" class="muted">${esc(x.note)}</td></tr>`);
  const first = (arPage - 1) * pageSize;
  setHtml(el("arTable"), `<div style="overflow:auto"><table>${head}${arShown.length
    ? arShown.slice(first, first + pageSize).map((x, i) => rowHtml(x, first + i)).join("") : `<tr><td colspan="14" class="muted">No rows match the filter.</td></tr>`}</table></div>`
    + pager(arPage, arShown.length, "rows"));
  wirePager(el("arTable"), n => { arPage = clampPage(n, arShown.length); drawArena(); });
  wireWatch();
  wireRerun();
}
/** The seed menu fills in when it's opened (a long table would otherwise hold thousands of options). */
function wireWatch() {
  el("arTable").querySelectorAll("select[data-ri]").forEach(s => {
    const sel = /** @type {HTMLSelectElement} */ (s);
    sel.onfocus = sel.onmousedown = () => { if (sel.options.length < 2) { const v = sel.value; sel.innerHTML = seedOptions(arShown[+(sel.dataset.ri || 0)]); sel.value = v; } };
  });
  el("arTable").querySelectorAll("[data-watch]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
    const h = /** @type {HTMLElement} */ (b).dataset, x = arShown[+(h.watch || 0)];
    const sel = /** @type {HTMLSelectElement | null} */ (b.parentElement && b.parentElement.querySelector("select"));
    const run = [x.arena, x.robot, rowVariant(x), x.mode].map(encodeURIComponent).join("/");
    const allBtn = /** @type {HTMLElement | null} */ (b.parentElement && b.parentElement.querySelector("[data-all]"));
    const seeds = allBtn ? allBtn.dataset.all || "" : "";       // the row's seeds: the viewer can switch between one and all
    watch((h.all ? `runs=${run}/${h.all}/${x.moves}` : `run=${run}/${sel ? sel.value : 1}/${x.moves}`) +
      `&seeds=${encodeURIComponent(seeds)}`);   // the viewer checks the run against its arena's table
  });
}

/** @param {string} path */
async function post(path) {
  try {
    state = await api(path, { method: "POST" });
    el("msg").textContent = state.ok || "";
    render();
  } catch (e) { el("msg").textContent = e instanceof Error ? e.message : String(e); }
}

/** The saved result for an experiment ("experiment") or a robot's physics ("moves").
 * @param {string} kind @param {string} name @returns {Fresh | undefined} */
const freshOf = (kind, name) => state ? state.freshness.items.find(i => i.kind === kind && i.name === name) : undefined;
const OUT = new Set(["stale", "untracked"]);
/** A small badge: out of date (or never tracked), queued, up to date. @param {Fresh | undefined} f */
function badge(f) {
  if (!f) return "";
  if (f.queued) return ' <span class="tag" title="Queued to run again">queued</span>';
  if (f.state === "current") return ' <span class="tag ok" title="Nothing it was made from has changed">up to date</span>';
  if (f.state === "none") return ' <span class="tag" title="Never run">not run</span>';
  return ` <span class="tag warn" title="${esc(f.reasons.join("; "))}">${f.state === "stale" ? "out of date" : "not tracked"}</span>`;
}
/** The button that queues it again and starts the queue. @param {Fresh | undefined} f @param {string} [label] */
function rerunButton(f, label = "↻ Rerun now") {
  if (!f || f.state === "current" || f.queued) return "";
  return `<button data-rerun="${esc(f.kind)}" data-rname="${esc(f.name)}" title="Queue it and start: ${f.state === "stale"
    ? `${f.to_compute} of ${f.runs} to work out again` : "work it out again"}">${f.state === "none" ? "▶ Run now" : label}</button>`;
}
/** A banner over a table that's out of date. @param {Fresh | undefined} f @param {string} what */
function staleNote(f, what) {
  if (!f || !OUT.has(f.state)) return "";
  return `<p class="note">⚠ <b>${f.state === "stale" ? "Out of date" : "Not tracked"}:</b> ${esc(f.reasons.join("; "))}. ${what}
    ${f.queued ? '<span class="tag">queued</span>' : rerunButton(f)}</p>`;
}
function wireRerun() {
  document.querySelectorAll("[data-rerun]").forEach(b => onPress(/** @type {HTMLElement} */ (b), () => {
    const h = /** @type {HTMLElement} */ (b).dataset;
    return post(`/api/batch/rerun?kind=${encodeURIComponent(h.rerun || "")}&name=${encodeURIComponent(h.rname || "")}&start=1`);
  }));
}
function renderFresh() {
  if (!state) return;
  const f = state.freshness, n = f.out_of_date;
  el("fresh").style.display = "";
  el("freshTitle").textContent = n ? `Up to date? ${n} saved result${n === 1 ? " is" : "s are"} out of date` : "Up to date? Every saved result is";
  /** @type {HTMLButtonElement} */ (el("rerunAll")).disabled = !f.items.some(i => OUT.has(i.state) && !i.queued);
  el("freshList").innerHTML = "<tr><th>Saved result</th><th>State</th><th>Why</th><th>To work out</th><th></th></tr>" + f.items.map(i =>
    `<tr class="${OUT.has(i.state) ? "stale" : ""}"><td><b>${esc(i.label)}</b>${i.written ? `<div class="muted why">written ${esc(i.written)}</div>` : ""}</td>
      <td>${badge(i)}</td><td class="muted why">${esc(i.reasons.join("; "))}</td>
      <td class="num">${i.state === "current" ? "–" : i.kind === "player" ? "all" : `${i.to_compute} of ${i.runs}`}</td>
      <td>${rerunButton(i)}</td></tr>`).join("");
  if (window.parent !== window) window.parent.postMessage({ outOfDate: n }, location.origin);   // the app's tab badge
}
onPress(el("rerunAll"), () => post("/api/batch/rerun_all?start=1"));

function render() {
  if (!state) return;
  renderFresh();
  const st = state.status, q = state.queue, busy = !!(st.running || st.starting);
  el("queue").innerHTML = q.length
    ? "<tr><th>#</th><th>Experiment</th><th>Runs</th><th>By</th><th>When</th><th>Note</th><th></th></tr>" +
      q.map((item, i) => `<tr><td>${i + 1}</td><td><b>${esc(item.experiment)}</b></td><td class="num">${item.runs}</td>
        <td>${esc(item.by)}</td><td>${esc(item.scheduled)}</td><td class="muted">${esc(item.note)}</td>
        <td>${busy && i === 0 ? `<span class="tag"><span class="spinner"></span> ${st.running ? "running" : "starting"}</span>` : `<button data-un="${i}">Remove</button>`}</td></tr>`).join("")
    : "<tr><td class='muted'>Nothing scheduled.</td></tr>";
  document.querySelectorAll("[data-un]").forEach(b => onPress(/** @type {HTMLElement} */ (b), () =>
    post(`/api/batch/unschedule?i=${/** @type {HTMLElement} */ (b).dataset.un}`)));
  /** @type {HTMLButtonElement} */ (el("start")).disabled = busy || !q.length;
  /** @type {HTMLButtonElement} */ (el("stopAfter")).disabled = !busy;
  /** @type {HTMLButtonElement} */ (el("stopNow")).disabled = !busy;
  el("progress").style.display = busy ? "" : "none";
  if (st.starting) {                                 // the runner has started but not written its status yet
    el("pName").innerHTML = '<span class="spinner"></span> ' + esc(q.length ? q[0].experiment : "");
    el("pText").textContent = "Starting…";
    el("pBar").style.width = "0%";
  } else if (st.running) {
    const done = st.done || 0, total = st.total || 1;
    el("pName").innerHTML = '<span class="spinner"></span> ' + esc(st.experiment || "");
    el("pText").textContent = `${done} of ${total} runs (${st.cached || 0} from the cache)${st.stop ? ", stopping after this one" : ""}`;
    el("pBar").style.width = `${Math.round(100 * done / total)}%`;
  } else if (st.last) {
    el("msg").textContent = `Last: ${st.last} in ${st.last_seconds} s.` + (st.error ? ` Error: ${st.error}` : "");
  }
  renderTabs(state.move_checks.robots);
  if (resTab === "arena") { if (!el("arIntro")) showArena(); else loadAllRows().then(drawArena); }
  wireRerun();
}

// ---- Move check: the physics test ladder (Software/Simulation/physics/matrix.py), queued like an experiment
function openMoves() {
  if (!state) return;
  const mc = state.move_checks;
  if (!mc.robots.length) { el("msg").textContent = "No robot has a move library and a model to check."; return; }
  el("mNoMujoco").style.display = mc.mujoco ? "none" : "";
  el("mRobot").innerHTML = mc.robots.map(r => `<option value="${esc(r.robot)}">${esc(r.name)}</option>`).join("");
  mRobot();
  el("mMsg").textContent = ""; input("mNote").value = "";
  el("mform").style.display = "";
  el("mform").scrollIntoView({ behavior: "smooth" });
}
function mChosen() { return state && state.move_checks.robots.find(r => r.robot === input("mRobot").value); }
function mRobot() {                                  // the robot's variants and moves
  const r = mChosen();
  if (!r) return;
  el("mVariants").innerHTML = r.variants.map(v =>
    `<label title="On the weights its add-ons give"><input type="checkbox" data-mb value="${esc(v.key)}" checked>
      <span><b>${esc(v.name)}</b> <span class="muted">${esc(v.key)}</span></span></label>`).join("");
  el("mMoves").innerHTML = r.moves.map(m => `<label><input type="checkbox" data-mm value="${esc(m)}"><span>${esc(m)}</span></label>`).join("");
  el("mform").querySelectorAll("input").forEach(i => { if (i.id !== "mNote") i.oninput = mTotal; });
  mTotal();
}
/** @param {string} sel */
const ticked = sel => [...document.querySelectorAll(sel + ":checked")].map(b => /** @type {HTMLInputElement} */ (b).value);
/** @returns {string} what's wrong, or "" */
function mTotal() {
  const r = mChosen(), all = /** @type {HTMLInputElement} */ (el("mAll")).checked;
  el("mMoves").style.display = all ? "none" : ""; el("mFilter").style.display = all ? "none" : "";
  const f = input("mFilter").value.trim().toLowerCase();
  el("mMoves").querySelectorAll("label").forEach(l => /** @type {HTMLElement} */ (l).style.display = !f || (l.textContent || "").includes(f) ? "" : "none");
  const picked = ticked("[data-mb]"), moves = all ? (r ? r.moves : []) : ticked("[data-mm]");
  el("mTotal").textContent = `${moves.length * picked.length} simulations`;
  const why = !picked.length ? "Tick at least one variant." : !moves.length ? "Tick at least one move (or every move)." : "";
  el("mWhy").textContent = why || `${moves.length} move${moves.length === 1 ? "" : "s"} × ${picked.length} variant${picked.length === 1 ? "" : "s"} (a move a variant can't do is skipped).`;
  /** @type {HTMLButtonElement} */ (el("mSchedule")).disabled = !!why;
  return why;
}
async function scheduleMoves() {
  if (mTotal()) return;
  const r = mChosen(), all = /** @type {HTMLInputElement} */ (el("mAll")).checked;
  const body = { robot: r ? r.robot : "", moves: all ? [] : ticked("[data-mm]"), variants: ticked("[data-mb]") };
  try {
    state = await api(`/api/batch/moves?note=${encodeURIComponent(input("mNote").value)}`,
      { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    el("msg").textContent = state.ok || "";
    el("mform").style.display = "none";
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (e) { el("mMsg").textContent = e instanceof Error ? e.message : String(e); }
}

/** A physics cell's kind: ok (stays up, gets up, flies), bad (falls, fails to get up, a flight's failure), floor, or na (not for that variant).
 * @param {string} v */
const physKind = v => !v || v === "-" ? "na" : /^(FALLS|fails|LEAVES|TIPS|LANDS|NO HEADROOM|can't|PROFILE OFF|OVER TORQUE|HITS THE DESK|DROPS IT)/.test(v) ? "bad"
  : /^(up|stands|flies|drives|holds|carries)/.test(v) ? "ok" : "floor";   // a flight's, a drive's and an arm's words too (proposals 0083-0085)
let physFilter = String(KEPT.physFilter || "all"), physQuery = String(KEPT.physQuery || "");

/** The physics results: every move on every variant, on the weights its add-ons give (the robot's results.json, written by matrix.py),
 * summed up per variant and per move, every cell a button to watch that run in the model viewer.
 * @param {string} robot */
async function showPhysics(robot) {
  const a0 = /** @type {HTMLInputElement | null} */ (document.activeElement);
  const refocus = a0 && a0.classList.contains("fsearch") && a0.closest("#physFilterBox") ? (a0.selectionStart || 0) + 0.0001 : 0;   // typing: keep it
  resTab = "physics"; physRobot = robot; tabsSig = "";
  renderTabs(state ? state.move_checks.robots : []);
  const r = state && state.move_checks.robots.find(x => x.robot === robot);
  try {
    if (!r) throw new Error("no such robot");
    const res = await fetch("../../" + r.results, { cache: "no-cache" });
    if (!res.ok) {                                   // nothing simulated yet: say what comes next, not a file
      const all = state ? state.move_checks.robots : [], ready = all.filter(x => (freshOf("moves", x.robot) || {}).state === "current");
      const f = freshOf("moves", robot), next = f && f.queued ? "▶ Start runs the queued move checks." : "+ Move check queues one; ▶ Start runs it.";
      throw new Error(ready.length ? `No physics results yet for ${r.name}. ${next}`
        : `None of the robots' physics results are ready yet (${all.length} robots, every one waiting for its move check). ${next}`);
    }
    const d = /** @type {any} */ (await res.json()), names = Object.keys(d.moves).sort();
    // a column per variant, in its file's order
    const keys = (r.variants || []).map(v => v.key), vname = Object.fromEntries((r.variants || []).map(v => [v.key, v.name]));
    if (!keys.length) throw new Error(`${r.name} has no variants`);
    if (!names.some(n => keys.some(k => (d.moves[n] || {})[k] !== undefined)))
      throw new Error(`${r.name}'s saved results are from before the physics took each variant's weights from its add-ons: start the queued move check to make them again`);
    const ladder = keys;                                              // the variants in their file's order (stock first)
    const vn = (/** @type {string} */ k) => vname[k] || k;
    const cell = (/** @type {string} */ n, /** @type {string} */ k) => (d.moves[n] || {})[k] || "-";
    const getUp = (/** @type {string} */ n) => n.includes("standup");
    /** what one move does across the variants, in a few words, and whether it falls anywhere */
    const about = (/** @type {string} */ n) => {
      const valid = keys.filter(k => physKind(cell(n, k)) !== "na"), bad = valid.filter(k => physKind(cell(n, k)) === "bad");
      if (!valid.length) return { text: "not valid for any variant", bad: false };
      if (valid.every(k => physKind(cell(n, k)) === "floor")) {
        const ends = [...new Set(valid.map(k => cell(n, k).replace("floor: ends ", "").split(" (")[0]))];
        return { text: `floor move: ends ${ends.join(" or ")}`, bad: false };
      }
      if (!bad.length) return { text: `${getUp(n) ? "gets up" : "stays up"} on all ${valid.length}`, bad: false };
      if (bad.length === valid.length) return { text: `${getUp(n) ? "fails" : "falls"} on all ${valid.length}`, bad: true };
      const lv = ladder.filter(k => valid.includes(k)), first = lv.findIndex(k => bad.includes(k));
      const word = getUp(n) ? "fails" : "falls";
      if (first > 0 && first === lv.length - 1 && bad.length === 1) return { text: `${word} only on ${vn(lv[first])}, the last variant`, bad: true };
      if (first > 0 && lv.slice(first).every(k => bad.includes(k)))
        return { text: `${word} from ${vn(lv[first])} on (${bad.length} of ${valid.length})`, bad: true };
      return { text: `${word} on ${bad.map(vn).join(", ")} (${bad.length} of ${valid.length})`, bad: true };
    };
    const summary = Object.fromEntries(names.map(n => [n, about(n)]));
    // per variant: how many of each kind
    const count = (/** @type {string} */ k, /** @type {(n: string, v: string) => boolean} */ f) => names.filter(n => f(n, cell(n, k))).length;
    const perVariant = [
      ["stays up", (/** @type {string} */ n, /** @type {string} */ v) => v === "up"],
      ["falls", (/** @type {string} */ n, /** @type {string} */ v) => v.startsWith("FALLS")],
      ["gets up", (/** @type {string} */ n, /** @type {string} */ v) => v.startsWith("stands")],
      ["fails to get up", (/** @type {string} */ n, /** @type {string} */ v) => v.startsWith("fails")],
      ["floor moves", (/** @type {string} */ n, /** @type {string} */ v) => physKind(v) === "floor"],
      ["not for this variant", (/** @type {string} */ n, /** @type {string} */ v) => physKind(v) === "na"]];
    const falls = keys.map(k => count(k, (n, v) => physKind(v) === "bad"));
    const worst = keys[falls.indexOf(Math.max(...falls))], best = keys[falls.indexOf(Math.min(...falls))];
    const everywhere = names.filter(n => summary[n].bad && /on all/.test(summary[n].text));
    const fromLadder = names.filter(n => / from | only on /.test(summary[n].text));
    const somewhere = names.filter(n => summary[n].bad && !everywhere.includes(n) && !fromLadder.includes(n));
    const fine = names.filter(n => !summary[n].bad && !/^floor|not valid/.test(summary[n].text));
    const pressed = names.flatMap(n => keys.map(k => {
      const m = /\((\d+) N on the backpack\)/.exec(cell(n, k));
      return m ? { n, k, N: +m[1] } : null;
    })).filter(x => x).sort((a, b) => /** @type {any} */ (b).N - /** @type {any} */ (a).N);
    const sims = names.reduce((t, n) => t + keys.filter(k => physKind(cell(n, k)) !== "na").length, 0);
    const list = (/** @type {string[]} */ xs) => xs.map(x => `<code>${esc(x)}</code>`).join(", ");
    const findings = `<ul style="margin:6px 0 10px 18px;padding:0">
      <li><b>${names.length} moves × ${keys.length} variants</b>: ${sims} simulations (the rest aren't valid for their variant).</li>
      <li><b>${fine.length} moves stay up (or get up) on every variant</b> they can be done on; ${names.length - fine.length - everywhere.length - fromLadder.length - somewhere.length} are floor moves or not valid.</li>
      ${everywhere.length ? `<li><b>Fall on every variant (${everywhere.length}):</b> ${list(everywhere)}</li>` : ""}
      ${fromLadder.length ? `<li><b>Start falling as add-ons go on (${fromLadder.length}):</b> ${fromLadder.map(n => `<code>${esc(n)}</code> ${esc(summary[n].text.replace(/^(falls|fails) /, ""))}`).join("; ")}</li>` : ""}
      ${somewhere.length ? `<li><b>Fall on some variants (${somewhere.length}):</b> ${somewhere.map(n => `<code>${esc(n)}</code> ${esc(summary[n].text.replace(/^(falls|fails) on /, ""))}`).join("; ")}</li>` : ""}
      <li><b>Fewest falls:</b> ${esc(vn(best))} (${Math.min(...falls)}); <b>most:</b> ${esc(vn(worst))} (${Math.max(...falls)}).</li>
      ${pressed.length ? `<li><b>Hardest push on the LCD backpack:</b> ${pressed.slice(0, 3).map(x => `<code>${esc(/** @type {any} */ (x).n)}</code> on ${esc(vn(/** @type {any} */ (x).k))}, ${/** @type {any} */ (x).N} N`).join("; ")}.</li>` : ""}
    </ul>`;
    const fr = freshOf("moves", robot), staleCells = (fr && fr.stale) || {};
    const isStale = (/** @type {string} */ n, /** @type {string} */ k) => !!fr && (fr.state === "untracked" || (staleCells[n] || []).includes(k));
    const kinds = /** @type {[string, string, (n: string) => boolean][]} */ ([
      ["all", "Every move", () => true],
      ["bad", "Falls somewhere", n => summary[n].bad],
      ["ok", "Never falls", n => fine.includes(n)],
      ["floor", "Floor moves or not valid", n => !summary[n].bad && !fine.includes(n)],
      ...(Object.keys(staleCells).length || (fr && fr.state === "untracked") ? [["stale", "Out of date", (/** @type {string} */ n) => keys.some(k => isStale(n, k))]] : [])]);
    if (!kinds.some(k => k[0] === physFilter)) physFilter = "all";
    keepFilters();
    const pq = physQuery.trim().toLowerCase();
    const pass = (/** @type {string} */ n, /** @type {boolean} */ skipShow) =>
      (skipShow || physFilter === "all" || (kinds.find(k => k[0] === physFilter) || kinds[0])[2](n)) && (!pq || n.toLowerCase().includes(pq));
    const shownNames = names.filter(n => pass(n, false));
    physPage = clampPage(physPage, shownNames.length);
    const robotsP = state ? state.move_checks.robots : [];
    const bar = filterBar("physics", [
      ...(robotsP.length > 1 ? [{ key: "robot", label: "Robot", on: robot, values: robotsP.map(x => ({ v: x.robot, label: x.name, n: x.moves.length })) }] : []),
      { key: "show", label: "Show", on: physFilter === "all" ? "" : physFilter,
        values: [{ v: "", label: "Every move", n: names.filter(n => pass(n, true)).length },
                 ...kinds.slice(1).map(([k, label, f]) => ({ v: k, label, n: names.filter(n => pass(n, true) && f(n)).length }))] }],
      physQuery, "Search moves, e.g. walk", `${shownNames.length} of ${names.length} moves`);
    const rows = shownNames.slice((physPage - 1) * pageSize, physPage * pageSize).map(n => `<tr><td><b>${esc(n)}</b><div class="muted" style="${summary[n].bad ? "color:var(--bad)" : ""}">${esc(summary[n].text)}</div></td>` + keys.map(k => {
      const v = cell(n, k), kind = physKind(v);
      return `<td>${kind === "na" ? '<span class="muted" title="not valid for this variant">–</span>'
        : `<button class="cell ${kind}${isStale(n, k) ? " stale" : ""}" data-pw="${esc(n)}" data-pb="${esc(k)}" title="▶ Watch ${esc(n)} on ${esc(vn(k))}: ${esc(v)}${isStale(n, k) ? " (out of date: the move, the model or the physics changed since)" : ""}">${esc(v.split(" (")[0].replace("floor: ends ", ""))} ▶</button>`}</td>`;
    }).join("") + "</tr>").join("");
    el("table").innerHTML = `<p class="muted">${esc(r.name)}: every library move in the physics simulation (MuJoCo) on each
      of its variants, on the weights its add-ons give (<code>matrix.py</code>). <b>up</b> stays up;
      <b>FALLS</b> tips over; <b>stands</b> / <b>fails</b>: a get-up; a floor move shows how it ends; – not valid for that
      variant. <b>Click any cell to watch that run</b> on the robot model. Evidence, not proof: check on the robot, held.</p>
      ${staleNote(fr, `Cells with a dashed outline may no longer be right (${fr && fr.state === "stale" ? fr.to_compute : "all"}); watching one simulates it as it is now.`)}
      ${findings}
      <div id="physFilterBox">${bar}</div>
      <div style="overflow:auto"><table><tr><th>Move</th>${keys.map(k => `<th title="variant ${esc(k)}">${esc(vname[k] || k)}</th>`).join("")}</tr>
      ${perVariant.map(([label, f]) => `<tr><td class="muted">${label}</td>${keys.map(k => `<td class="num">${count(k, /** @type {any} */ (f))}</td>`).join("")}</tr>`).join("")}
      ${rows}</table></div>${pager(physPage, shownNames.length, "moves")}`;
    wirePager(el("table"), n => { physPage = n; showPhysics(robot); });
    const pb = el("physFilterBox");
    wireFilter(pb, (k, v) => { physPage = 1; if (k === "robot") { showPhysics(v); return; } physFilter = v && physFilter !== v ? v : "all"; showPhysics(robot); },
      v => { physQuery = v; physPage = 1; showPhysics(robot); }, () => { physFilter = "all"; physQuery = ""; physPage = 1; showPhysics(robot); });
    if (refocus) { const sb = /** @type {HTMLInputElement | null} */ (pb.querySelector(".fsearch")); const at = Math.floor(refocus);
      if (sb) { sb.focus(); sb.setSelectionRange(at, at); } }
    wireRerun();
    el("table").querySelectorAll("[data-pw]").forEach(b => /** @type {HTMLButtonElement} */ (b).onclick = () => {
      const h = /** @type {HTMLElement} */ (b).dataset;
      watch(`physics=${encodeURIComponent(h.pw || "")}&variant=${encodeURIComponent(h.pb || "")}&robot=${encodeURIComponent(robot)}`);
    });
  } catch (e) { el("table").textContent = e instanceof Error ? e.message : String(e); }
}
el("newMoves").onclick = openMoves;
el("everything").onclick = () => {
  if (confirm("Queue every combination: every robot's every variant, in every arena and mode, 30 runs each? Nothing runs until you press Start.")) post("/api/batch/everything");
};
el("mRobot").onchange = mRobot;
onPress(el("mSchedule"), scheduleMoves);
el("mCancel").onclick = () => { el("mform").style.display = "none"; };

/** @param {number} k @param {number} n @param {number[] | undefined} r */
const count = (k, n, r) => `${k}/${n}` + (r ? ` <span class="muted">(${Math.round(r[0] * 100)}-${Math.round(r[1] * 100)} %)</span>` : "");

/** A row's seeds as menu options: each run's result when the table has them. @param {any} x */
function seedOptions(x) {
  const each = /** @type {any[]} */ (x.each || Array.from({ length: x.runs }, (_, i) => ({ seed: i + 1 })));
  return each.map(e => `<option value="${e.seed}">seed ${e.seed}` + (e.coverage == null ? "" :
    `: ${e.done ? "✓" : "✗ " + esc(e.why || "")} · ${Math.round(e.coverage * 100)} %, ${e.bumps} bump${e.bumps === 1 ? "" : "s"}`) + "</option>").join("");
}
/** The Watch cell of a results row: a seed to watch (the menu fills in when opened), or all of them.
 * @param {any} x @param {number} i the row's place in the shown rows */
function watchCell(x, i) {
  if (!x.variant) return '<span class="muted" title="saved before runs were by variant">run it again to watch</span>';
  const each = /** @type {any[]} */ (x.each || Array.from({ length: x.runs }, (_, k) => ({ seed: k + 1 })));
  const seeds = each.map(e => e.seed), first = seedOptions({ ...x, each: each.slice(0, 1) });
  const all = seeds.every((sd, k) => sd === seeds[0] + k) ? `${seeds[0]}-${seeds[seeds.length - 1]}` : seeds.join(",");
  return `<select data-ri="${i}" title="Which run: ✓ = did what the mode asks (reached the end, or explored and got back)">${first}</select>
    <button data-watch="${i}" title="Watch this run">▶</button>
    <button data-watch="${i}" data-all="${esc(all)}" title="Watch all ${seeds.length} runs at once (moves: ${x.moves})">▶ All</button>`;
}

/** Open the simulation viewer: in the app's Simulation tab, or (this page on its own) a new window.
 * @param {string} query */
function watch(query) {
  if (window.parent !== window) window.parent.postMessage({ viewer: query }, location.origin);
  else if (query.startsWith("physics=")) window.open("../Simulation/urdf/urdf-viewer.html?" + query + "&autoplay=1", "_blank");
  else window.open("../Simulation/player/sim-player.html?view=1&" + query + "&autoplay=1", "_blank");
}

// ---- + New: the arenas, each robot's own variants and the modes, and how many times to run each
// combination; no name (proposal 0079). A run is a robot with one of its variants, never another's.
const PARTS = /** @type {const} */ (["arenas", "variants", "modes"]);
const BOX = { arenas: "fArenas", modes: "fModes" };
/** @param {string} id */
const input = id => /** @type {HTMLInputElement} */ (el(id));

function openForm() {
  if (!state) return;
  const o = state.options;
  for (const part of /** @type {const} */ (["arenas", "modes"])) {
    const on = new Set(part === "modes" ? ["map"] : []);
    el(BOX[part]).innerHTML = o[part].map(x => `<label title="${esc(x.label)}"><input type="checkbox" data-part="${part}" value="${esc(x.key)}"${on.has(x.key) ? " checked" : ""}>
      <span><b>${esc(x.shown || x.key)}</b>${x.label ? ` <span class="muted">${esc(x.label)}</span>` : ""}</span></label>`).join("");
  }
  const names = Object.fromEntries(o.robots.map(r => [r.key, r.label]));
  const robotsV = [...new Set(o.variants.map(v => v.robot))];
  el("fVariants").innerHTML = robotsV.length ? robotsV.map(r => `<div class="vrobot"><b>${esc(names[r] || r)} <span class="muted">${esc(r)}</span></b>
    <div class="picks">${o.variants.filter(v => v.robot === r).map(v => variantPick(v)).join("")}</div>
    ${o.variants.some(v => v.robot === r && v.physics && v.physics.state === "needs_check" && v.folder)
      ? `<button class="small" data-movecheck="${esc((o.variants.find(v => v.robot === r) || {}).folder || "")}">+ Move check</button>` : ""}</div>`).join("")
    : '<p class="muted">No robot has a variant the simulator can run (its Variants/ folders).</p>';
  el("fVariants").querySelectorAll("[data-movecheck]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => {
    el("form").style.display = "none";
    openMoves();
    input("mRobot").value = /** @type {HTMLElement} */ (b).dataset.movecheck || "";
    mRobot();
  });
  input("fSeeds").value = "30";
  input("fMoves").value = "800";
  input("fNote").value = "";
  el("fMsg").textContent = "";
  el("form").style.display = "";
  el("form").querySelectorAll("input").forEach(i => i.oninput = total);
  total();
  el("form").scrollIntoView({ behavior: "smooth" });
}

/** One variant in + New: greyed with why if the physics check refuses it (proposal 0089); a note if its move check
 * runs first, or which moves the physics left out.
 * @param {VariantOption} v */
function variantPick(v) {
  const p = v.physics || { state: "ready", why: "", left_out: [] };
  const off = p.state === "refused";
  const note = off ? `can't run: ${p.why}` : p.state === "needs_check" ? p.why
    : p.left_out.length ? `without ${p.left_out.join(", ")} (the physics left ${p.left_out.length === 1 ? "it" : "them"} out)` : "";
  return `<label title="${esc(v.name + (note ? ": " + note : ""))}"${off ? ' class="off"' : ""}>
      <input type="checkbox" data-part="variants" value="${esc(v.key)}"${off ? " disabled" : ""}><span><b>${esc(v.name)}</b> <span class="muted">${esc(v.variant)}</span>
      ${note ? `<br><span class="muted small">${esc(note)}</span>` : ""}</span></label>`;
}

/** What the form says: the options, as batch.check_spec wants them. */
function spec() {
  /** @param {string} part */
  const ticked = part => [...document.querySelectorAll(`[data-part="${part}"]:checked`)].map(b => /** @type {HTMLInputElement} */ (b).value);
  return { arenas: ticked("arenas"), variants: ticked("variants"), modes: ticked("modes"),
           seeds: Number(input("fSeeds").value), max_moves: Number(input("fMoves").value) };
}

/** The total number of runs, and what's still missing. @returns {string} what's wrong, or "" */
function total() {
  const s = spec(), combos = s.arenas.length * s.variants.length * s.modes.length;
  const n = combos * (Number.isInteger(s.seeds) ? s.seeds : 0), max = state ? state.options.max_runs : 20000;
  el("fTotal").textContent = `${n} runs`;
  const missing = PARTS.filter(p => !s[p].length);
  const why = missing.length ? `Pick at least one of the ${missing.join(", ")}.`
    : !(Number.isInteger(s.seeds) && s.seeds >= 1 && s.seeds <= 200) ? "Run each combination 1 to 200 times."
    : !(Number.isInteger(s.max_moves) && s.max_moves >= 50 && s.max_moves <= 5000) ? "The move limit is 50 to 5000."
    : n > max ? `More than ${max} runs: fewer combinations or times.` : "";
  el("fWhy").textContent = why || `${combos} combination${combos === 1 ? "" : "s"} × ${s.seeds} time${s.seeds === 1 ? "" : "s"}. Runs already worked out come from the cache.`
    + (!why && s.seeds < 30 ? " Fewer than 30 times is a quick look: not in the arenas' tables." : "");
  /** @type {HTMLButtonElement} */ (el("fSchedule")).disabled = !!why;
  return why;
}

async function scheduleForm() {
  if (total()) return;
  try {
    state = await api(`/api/batch/schedule?note=${encodeURIComponent(input("fNote").value)}`,
      { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(spec()) });
    el("msg").textContent = state.ok || "";
    el("form").style.display = "none";
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (e) { el("fMsg").textContent = e instanceof Error ? e.message : String(e); }
}

el("new").onclick = () => openForm();
onPress(el("fSchedule"), scheduleForm);
el("fCancel").onclick = () => { el("form").style.display = "none"; };

onPress(el("start"), () => post("/api/batch/start"));
// scroll to it once the table and the lists above it are both drawn (this frame only, not the app)
let waiting = wanted ? 2 : 0;
function drawn() {
  if (waiting && --waiting === 0) window.scrollTo(0, el("table").getBoundingClientRect().top + window.scrollY - 60);
}
if (wanted) showArena().then(drawn);
el("stopAfter").onclick = () => post("/api/batch/stop");
el("stopNow").onclick = () => post("/api/batch/stop?now=1");
refresh();

export {};

// @ts-check
// The Timeline tab: robot variants, the software's size, and what happened and why.
// Reads Development/Timeline/timeline-built.json (make_timeline.py makes it from timeline.json).
"use strict";
import "./key.js";                        // DiagramKey: each chart's key (Coding-Standards.md, principle 7)
/** @param {any[]} items @param {string} what */
const keyHTML = (items, what) => /** @type {any} */ (globalThis).DiagramKey.html(items, what);

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
/** @param {unknown} s */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

/** @typedef {{id: string, date: string, track: "robot"|"software", title: string, why?: string, what?: string, kind?: string, link?: string, source?: string, overridden?: string[], status?: string, note?: string, addons?: string[]}} Entry */
/** @typedef {{date: string, estimated?: boolean, source?: string, [k: string]: any}} Metric */
/** @typedef {{written: string, entries: Entry[], variants: Entry[], metrics: Metric[], metrics_names: Record<string,string>, metrics_note: string}} Timeline */

const STATUS = {
  "planned": "○ planned", "next": "▶ next", "simulated": "◐ simulated", "robot-tested": "● robot-tested",
};
let track = "both";
/** @type {Timeline | null} */
let data = null;

/** @param {Entry} e */
function meta(e) {
  const bits = [`<code>${esc(e.id)}</code>`];
  if (e.source === "by hand") bits.push('<span class="tag">by hand</span>');
  if (e.overridden) bits.push(`<span class="tag">overridden: ${e.overridden.map(esc).join(", ")}</span>`);
  if (e.link) bits.push(`<a href="../../${esc(e.link)}" target="_blank">${esc(e.link.split("/").pop())}</a>`);
  return `<div class="meta">${bits.join(" ")}</div>`;
}

/** @param {Entry} e */
function eventHtml(e) {
  const lane = e.track === "robot" ? "🤖 Robot" : "💻 Software";
  return `<div class="ev ${e.track} ${esc(e.kind || "")}">
    <div class="t"><span class="tag lanetag">${lane}</span>${e.kind === "pressure" ? "⚠ " : ""}${esc(e.title)}</div>
    ${e.why ? `<div class="why"><b>Why:</b> ${esc(e.why)}</div>` : ""}
    ${e.what ? `<div>${esc(e.what)}</div>` : ""}${meta(e)}</div>`;
}

function renderLanes() {
  if (!data) return;
  const showDec = /** @type {HTMLInputElement} */ (el("showDec")).checked;
  const list = data.entries.filter(e => (track === "both" || e.track === track) && (showDec || e.kind !== "decision"));
  /** @type {Map<string, Entry[]>} */
  const days = new Map();
  list.forEach(e => { const d = days.get(e.date) || []; d.push(e); days.set(e.date, d); });
  const lanes = track === "both" ? ["robot", "software"] : [track];
  const lanesEl = el("lanes");
  lanesEl.style.gridTemplateColumns = track === "both" ? "" : "110px minmax(0,1fr)";
  let html = '<div class="head">Day</div>' + lanes.map(l =>
    `<div class="head lane">${l === "robot" ? "🤖 Robot" : "💻 Software"}</div>`).join("");
  days.forEach((evs, day) => {
    html += `<div class="day">${esc(day)}</div>` + lanes.map(l =>
      `<div class="cell">${evs.filter(e => e.track === l).map(eventHtml).join("")}</div>`).join("");
  });
  lanesEl.innerHTML = list.length ? html : "<p class='muted'>Nothing to show.</p>";
  // the key to the cards' colours: only what's shown
  const bar = (/** @type {string} */ c, /** @type {string} */ bg) => `<rect x="2" y="2" width="22" height="16" rx="3" fill="${bg}" stroke="var(--line)"/><rect x="2" y="2" width="4" height="16" fill="${c}"/>`;
  const items = [];
  if (lanes.includes("robot") && list.some(e => e.track === "robot")) items.push({ svg: bar("var(--robot)", "var(--raised)"), says: "🤖 on a robot" });
  if (lanes.includes("software") && list.some(e => e.track === "software")) items.push({ svg: bar("var(--software)", "var(--raised)"), says: "💻 in the software" });
  if (list.some(e => e.kind === "decision")) items.push({ svg: bar("var(--muted)", "none"), says: "no fill: a decision (Development/Decisions/)" });
  if (list.some(e => e.kind === "pressure")) items.push({ svg: bar("var(--muted)", "var(--warn-bg)"), says: "⚠ yellow: something pressing" });
  el("laneKey").innerHTML = items.length ? keyHTML(items, "the cards") : "";
}

function renderLadder() {
  if (!data) return;
  el("ladder").innerHTML = data.variants.map(b => `<div class="build">
    <div class="t"><b>${esc(b.title)}</b></div>
    <div class="st">${esc(STATUS[/** @type {keyof typeof STATUS} */ (b.status || "planned")] || b.status)}${b.date ? " " + esc(b.date) : ""}</div>
    ${b.note ? `<div class="muted">${esc(b.note)}</div>` : ""}${meta(b)}</div>`).join("");
}

// One small bar chart per measure (one series each), with one key under them all: solid bars were
// counted, hatched bars are estimates.
function renderMetrics() {
  if (!data) return;
  const ms = data.metrics, tip = el("tip");
  el("metrics").innerHTML = Object.entries(data.metrics_names).map(([key, name]) => {
    const pts = ms.filter(m => m[key] != null);
    if (!pts.length) return "";
    const max = Math.max(...pts.map(m => m[key])), W = 200, H = 80, gap = 2;
    const bw = Math.min(36, (W - gap * (pts.length - 1)) / pts.length);
    const bars = pts.map((m, i) => {
      const h = Math.max(2, (H - 14) * m[key] / (max || 1)), x = i * (bw + gap), y = H - 14 - h;
      const r = Math.min(4, bw / 2, h);
      const path = `M${x},${H - 14} V${y + r} Q${x},${y} ${x + r},${y} H${x + bw - r} Q${x + bw},${y} ${x + bw},${y + r} V${H - 14} Z`;
      const label = `${m.date}: ${Number(m[key]).toLocaleString()} ${name.toLowerCase()}${m.estimated ? " (estimated)" : m.source === "by hand" ? " (by hand)" : ""}`;
      return `<path d="${path}" fill="${m.estimated ? "url(#hatch)" : "var(--software)"}" stroke="${m.estimated ? "var(--software)" : "none"}" stroke-width="1"/>
        <rect x="${x}" y="0" width="${bw + gap}" height="${H}" fill="transparent" data-tip="${esc(label)}"/>
        <text x="${x + bw / 2}" y="${H - 2}" fill="var(--muted)" font-size="9" text-anchor="middle">${esc(m.date.slice(5))}</text>`;
    }).join("");
    const last = pts[pts.length - 1];
    return `<div class="chart"><h3>${esc(name)}</h3><div class="now">${Number(last[key]).toLocaleString()}</div>
      <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${esc(name)} by day">
      <defs><pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <rect width="5" height="5" style="fill:var(--sel)"/><line x1="0" y1="0" x2="0" y2="5" stroke="var(--software)" stroke-width="2"/></pattern></defs>
      <line x1="0" x2="${W}" y1="${H - 14}" y2="${H - 14}" stroke="var(--grid)"/>${bars}</svg></div>`;
  }).join("");
  el("mnote").textContent = data.metrics_note || "";
  el("mkey").innerHTML = keyHTML([
    { svg: `<rect x="5" y="3" width="16" height="14" rx="2" fill="var(--software)"/>`, says: "counted that day" },
    ...(ms.some(m => m.estimated) ? [{ svg: `<defs><pattern id="hatchk" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" style="fill:var(--sel)"/><line x1="0" y1="0" x2="0" y2="5" stroke="var(--software)" stroke-width="2"/></pattern></defs><rect x="5" y="3" width="16" height="14" rx="2" fill="url(#hatchk)" stroke="var(--software)"/>`, says: "hatched: an estimate" }] : []),
    { svg: `<text x="13" y="14" text-anchor="middle" style="font:9px system-ui;fill:var(--muted)">11-26</text>`, says: "under each bar: its date (month-day)" }], "the charts");
  el("metrics").querySelectorAll("[data-tip]").forEach(r => {
    const t = /** @type {HTMLElement} */ (/** @type {unknown} */ (r));
    t.addEventListener("mousemove", ev => {
      tip.textContent = t.dataset.tip || "";
      tip.style.display = "block";
      tip.style.left = `${Math.min(ev.clientX + 12, innerWidth - tip.offsetWidth - 8)}px`;
      tip.style.top = `${ev.clientY + 12}px`;
    });
    t.addEventListener("mouseleave", () => { tip.style.display = "none"; });
  });
}

el("seg").querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
  track = b.dataset.v || "both";
  el("seg").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b));
  renderLanes();
}));
el("showDec").addEventListener("change", renderLanes);

fetch("../../Development/Timeline/timeline-built.json", { cache: "no-cache" })
  .then(r => { if (!r.ok) throw new Error(r.statusText); return r.json(); })
  .then(/** @param {Timeline} t */ t => {
    data = t;
    el("written").textContent = `Built ${t.written} by make_timeline.py.`;
    renderLadder(); renderMetrics(); renderLanes();
  })
  .catch(e => { el("lanes").textContent = "Couldn't load the timeline (run make_timeline.py): " + e.message; });

export {};

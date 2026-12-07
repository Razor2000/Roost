// @ts-check
// The Robot Control Room: a robot's wiring, which channel and AD port each of its parts is on
// (Software/Control-Room/Robot-Probe/outlines.js has the parts of each kind of robot). Shown and edited, with
// the robot drawn, in the robot's ✎ dialog; Control's Probe part uses it and can change
// it too, and its demo robot is wired the same way. Kept in this browser as soon as it's changed;
// "Save to the project" writes the file the robot's robot.json names (an example's: its
// robots/index.json entry; serve.py), or it downloads.
import "../Robot-Probe/outlines.js";
import "../key.js";                       // DiagramKey: the drawing's key
import { $, esc, MAPPING, waitFor, loadingHTML, onPress, variantDrawing } from "./util.js";
import { keep, forget, kept, canSave } from "./store.js";
import { parseJsonc } from "./jsonc.js";
import { state } from "./state.js";
import { bridge } from "./bridge.js";
import { currentStage, recordGood } from "./stagetodo.js";

/** @type {{OUTLINES: Record<string, {lines: string[], slots: Record<string, number[]>}>, partKind: (n: string) => string,
 *   parts: (k: string) => {servos: string[], sensors: string[]}, defaultWiring: (k: string) => any, checkWiring: (w: any) => string[]}} */
const RO = /** @type {any} */ (globalThis).RobotOutlines;
export const OUTLINES = RO.OUTLINES;
const CHANNELS = 32, PORTS = 8;

/** A robot's wiring: yours from this browser, else the project's file, else 0, 1, 2... in order.
 * @param {string} file the profile's file @param {any} entry its robots/index.json entry (robotlist.js) @param {string} kind
 * @returns {Promise<{wiring: any, mine: boolean}>} */
export async function loadWiring(file, entry, kind) {
  const mine = kept("wiring").find(r => r.file === file);
  if (mine) try { return { wiring: parseJsonc(mine.text), mine: true }; } catch (e) {}
  if (entry && entry.wiring) try {
    const r = await fetch(MAPPING + "robots/" + entry.wiring, { cache: "no-cache" });
    if (r.ok) { const w = await r.json(); return { wiring: { servos: w.servos || {}, sensors: w.sensors || {} }, mine: false }; }
  } catch (e) {}
  return { wiring: RO.defaultWiring(kind), mine: false };
}

/** Must ALL OFF be tried before the probe may nudge? (proposal 0107) True while the robot's current stage has a
 *  stop row with no good record yet: the Control Room moves nothing on the real robot until its stop is proved.
 *  @param {any} summary */
function stopFirst(summary) {
  const st = currentStage(summary);
  return !!st && (st.actions || []).some((/** @type {any} */ a) => a.do === "stop") && !recordGood("stop", st.stop);
}
/** The Probe tab's frame, to send it the wiring. */
const probeWin = () => /** @type {HTMLIFrameElement} */ ($("probeFrame")).contentWindow;
/** Tell the probe the chosen robot's wiring and whether the link is open (js/bridge.js): when it opens, when either
 *  changes, and when asked. Inside the app the probe has no Connect of its own: it connects and disconnects with the
 *  link (Sim: its own demo robot; Real: through the link, js/probelink.js). */
const tellProbe = bridge(probeWin, ["robot", "connected", "summary"], s => ({ robot: s.robot.name, wiring: s.robot.wiring, connected: s.connected,
  sensors: (s.summary && s.summary.sensors) || null, extras: (s.summary && s.summary.drawn_addons) || [], stopFirst: stopFirst(s.summary) }));   // [] once known to have none   // the variant's sensors, from its add-ons (proposal 0105)
// Its variant's body drawing too (proposal 0111): the probe's live view is drawn from it, so it shows this robot's own
// joints and parts. Fetched (serve.py composes it), so sent by itself: when the probe says it's ready, and when the
// robot, its variant or its summary changes. null for a robot with no drawing: the probe keeps its kind's picture.
let bodyAsk = 0;
async function tellProbeBody() {
  const s = state.get(), n = ++bodyAsk, body = s.robot.folder ? await variantDrawing(s.robot.folder, s.variant.id) : null, w = probeWin();
  if (w && n === bodyAsk) w.postMessage({ roost: { robot: s.robot.name, body: body || null } }, location.origin);
}
for (const c of /** @type {const} */ (["robot", "variant", "summary"])) state.on(c, tellProbeBody);
window.addEventListener("message", e => { if (e.origin === location.origin && e.source === probeWin() && e.data && e.data.roost === "ready") tellProbeBody(); });
document.addEventListener("roost:probe-back", () => tellProbe());   // the link test is done with the link: the probe takes it again

// The side column's sensors (proposal 0105): the variant's, by name and port, with the last reading the probe read on
// each (its Read the sensors, or every second). The mapping program's own readings stay in the stats above them.
/** @type {Record<number, number>} */
const lastRaw = {};
let lastDemo = false;                                  // read from the demo robot: only what the simulator models
function drawSensors() {
  const list = /** @type {any[]} */ ((state.get().summary && state.get().summary.sensors) || []);
  $("sensorList").innerHTML = !list.length ? "" : `<table><thead><tr><th>Sensor or input</th><th>Port</th><th>Last read</th></tr></thead><tbody>${
    list.map(x => `<tr><td>${esc(x.name)}${x.input ? ' <span class="muted">(input)</span>' : ""}</td><td>${x.port != null ? "AD" + x.port : "–"}</td>
      <td>${lastDemo && (x.input || !x.simulated) ? '<span class="muted">not simulated</span>' : x.port != null && lastRaw[x.port] != null ? lastRaw[x.port] : '<span class="muted">–</span>'}</td></tr>`).join("")}</tbody></table>
    <p class="muted">Read on the Probe part (Read the sensors); what each means is shown there.</p>`;
}
window.addEventListener("message", e => {
  if (e.origin !== location.origin || e.source !== probeWin() || !e.data || !Array.isArray(e.data.probeReadings)) return;
  if (e.data.robot && e.data.robot !== state.get().robot.name) return;
  lastDemo = !!e.data.demo;
  for (const r of e.data.probeReadings) lastRaw[r.port] = r.raw;
  drawSensors();
});
state.on("summary", () => { for (const k of Object.keys(lastRaw)) delete lastRaw[+k]; drawSensors(); });

/** Change a robot's wiring: kept in this browser, and the probe told if it's the robot chosen above.
 * @param {string} file @param {any} wiring @param {boolean} [fromProbe] */
async function setWiring(file, wiring, fromProbe) {
  await keep("wiring", file, JSON.stringify(wiring));
  if (file === state.get().robot.file) state.set({ robot: { ...state.get().robot, wiring } });   // the bridge tells the probe
  if (shown && shown.file === file) { shown.wiring = wiring; shown.mine = true; draw(); }
}

// the probe says when its parts are put on other channels (it's told the wiring through the bridge above)
window.addEventListener("message", e => {
  if (e.origin !== location.origin || !e.data || e.source !== probeWin()) return;
  if (e.data.probeWiring && e.data.robot === state.get().robot.name && state.get().robot.file) setWiring(state.get().robot.file, e.data.probeWiring, true);
});

/** What the ✎ dialog shows. @type {{box: HTMLElement, file: string, entry: any, kind: string, name: string, wiring: any, mine: boolean} | null} */
let shown = null;
let saving = false;

/** Show a robot's wiring in the ✎ dialog. @param {HTMLElement} box @param {string} file @param {any} entry @param {any} profile */
export async function showWiring(box, file, entry, profile) {
  const kind = (profile && profile.kind) || "free";
  if (shown && shown.file === file && shown.kind === kind) return;     // as it is (typing in the profile)
  box.innerHTML = "<h2>Wiring</h2>" + loadingHTML("Reading the wiring…");
  saving = await canSave();
  const { wiring, mine } = await waitFor("Reading the wiring", loadWiring(file, entry, kind));
  shown = { box, file, entry, kind, name: (profile && profile.name) || file, wiring, mine };
  draw();
}

function draw() {
  if (!shown) return;
  const { box, kind, wiring, mine, entry } = shown, o = OUTLINES[kind] || OUTLINES.free, p = RO.parts(kind);
  if (!p.servos.length && !p.sensors.length) {
    box.innerHTML = `<h2>Wiring</h2><p class="muted">No drawing for a robot of kind <b>${esc(kind)}</b> yet (outlines in
      <code>Software/Control-Room/Robot-Probe/outlines.js</code>), so no parts to wire. The probe still lists every channel.</p>`;
    return;
  }
  const where = (/** @type {string} */ n) => RO.partKind(n) === "servo" ? wiring.servos[n] : RO.partKind(n) === "sensor" ? wiring.sensors[n] : undefined;
  const svg = o.lines.map(d => `<path d="${d}" fill="none" stroke="var(--muted)" stroke-width="2" opacity=".45"/>`).join("") +
    Object.entries(o.slots).map(([n, [x, y]]) => {
      const k = RO.partKind(n), v = where(n), set = v != null;
      const mark = k === "servo" ? `<circle cx="${x}" cy="${y}" r="11" fill="${set ? "#9aa3b2" : "none"}" stroke="${set ? "#000" : "var(--muted)"}" stroke-dasharray="${set ? "" : "3 3"}"/>`
        : k === "sensor" ? `<rect x="${x - 10}" y="${y - 10}" width="20" height="20" fill="${set ? "#fbbf24" : "none"}" stroke="${set ? "#000" : "var(--muted)"}" stroke-dasharray="${set ? "" : "3 3"}"/>`
        : `<circle cx="${x}" cy="${y}" r="4" fill="var(--muted)" opacity=".5"/>`;
      const num = set ? `<text x="${x}" y="${y + 3.5}" text-anchor="middle" style="font:600 10px system-ui;fill:#000;pointer-events:none">${k === "sensor" ? "A" : ""}${v}</text>` : "";
      const label = `<text x="${x + 14}" y="${y + 3}" style="font-size:9px;fill:var(--muted)">${esc(n)}</text>`;
      return `<g data-wpart="${esc(n)}" style="cursor:${k === "other" ? "default" : "pointer"}"><title>${esc(n)}${set ? `: ${k === "sensor" ? "AD" : "channel "}${v}` : k === "other" ? "" : ": not wired"}</title>${mark}${num}${label}</g>`;
    }).join("");
  // its key (every diagram has one: Coding-Standards.md), only the marks this drawing has
  const marks = Object.keys(o.slots).map(n => { const k = RO.partKind(n); return k + (k === "other" ? "" : where(n) != null ? ":set" : ":unset"); });
  const KEYS = /** @type {Record<string, any>} */ ({
    "servo:set": { svg: `<circle cx="13" cy="10" r="8" fill="#9aa3b2" stroke="#000"/><text x="13" y="13.5" text-anchor="middle" style="font:600 9px system-ui;fill:#000">3</text>`, says: "a servo or motor, on the channel shown" },
    "servo:unset": { svg: `<circle cx="13" cy="10" r="8" fill="none" stroke="currentColor" stroke-dasharray="3 3"/>`, says: "a servo or motor not wired yet" },
    "sensor:set": { svg: `<rect x="4" y="2" width="18" height="16" fill="#fbbf24" stroke="#000"/><text x="13" y="13.5" text-anchor="middle" style="font:600 8px system-ui;fill:#000">A3</text>`, says: "a sensor, on the AD port shown" },
    "sensor:unset": { svg: `<rect x="5" y="2" width="16" height="16" fill="none" stroke="currentColor" stroke-dasharray="3 3"/>`, says: "a sensor not wired yet" },
    other: { svg: `<circle cx="13" cy="10" r="4" fill="currentColor" opacity=".5"/>`, says: "another part: nothing to wire" },
  });
  const keyItems = [{ line: "currentColor", width: 2, says: `the outline of a ${kind}` },
    ...Object.keys(KEYS).filter(k => marks.includes(k)).map(k => KEYS[k])];
  const sel = (/** @type {string} */ n, /** @type {"servos"|"sensors"} */ key) => {
    const n2 = key === "servos" ? CHANNELS : PORTS, v = wiring[key][n];
    return `<select data-wire="${esc(n)}" data-key="${key}"><option value="">—</option>${[...Array(n2).keys()].map(i =>
      `<option value="${i}" ${i === v ? "selected" : ""}>${key === "servos" ? "ch " : "AD"}${i}</option>`).join("")}</select>`;
  };
  const rows = (/** @type {string[]} */ names, /** @type {"servos"|"sensors"} */ key, /** @type {string} */ title) => names.length
    ? `<table><tr><th>${title}</th><th>${key === "servos" ? "Channel" : "Port"}</th></tr>${names.map(n => `<tr><td>${esc(n)}</td><td>${sel(n, key)}</td></tr>`).join("")}</table>` : "";
  const errors = RO.checkWiring(wiring);
  box.innerHTML = `<h2>Wiring: which channel and port each part is on</h2>
    <p class="muted">The parts of a ${esc(kind)} (the probe's outline); Control's Probe part and its demo robot use this,
      and putting a part on a channel there changes it here. ${mine ? "<b>Yours</b>, kept in this browser" + (saving ? " (not saved to the project yet)" : "") + "."
      : entry && entry.wiring ? `The project's: <code>${esc(entry.wiring.replace(/^(\.\.\/)+/, ""))}</code>.` : "Not set yet: each part in order on channel 0, 1, 2…"}</p>
    <div class="grid2">
      <div><svg viewBox="0 0 400 420" style="width:100%;max-height:440px;background:var(--sunken);border-radius:8px">${svg}</svg>
        ${/** @type {any} */ (globalThis).DiagramKey.html(keyItems, "the wiring drawing")}</div>
      <div><div class="tablewrap" style="max-height:440px">${rows(p.servos, "servos", "Servos and motors")}${rows(p.sensors, "sensors", "Sensors")}</div></div>
    </div>
    <div class="msg ${errors.length ? "bad" : "muted"}" id="wireMsg">${errors.length ? esc(errors.join("; ")) : ""}</div>
    <div class="row">
      ${saving ? '<button id="wireSave" class="primary">Save to the project</button>' : ""}
      <button id="wireDown">Download</button>
      <button id="wireOrder" title="Each servo on channel 0, 1, 2…, each sensor on AD0, AD1…">In order from 0</button>
      ${mine ? '<button id="wireForget" title="Back to the project\'s wiring">Forget mine</button>' : ""}
    </div>`;
  const b = shown.box;
  b.querySelectorAll("select[data-wire]").forEach(s => /** @type {HTMLSelectElement} */ (s).onchange = () => {
    const el = /** @type {HTMLSelectElement} */ (s), key = /** @type {"servos"|"sensors"} */ (el.dataset.key), part = el.dataset.wire || "";
    const w = { servos: { ...wiring.servos }, sensors: { ...wiring.sensors } };
    if (el.value === "") delete w[key][part];
    else {
      for (const [other, v] of Object.entries(w[key])) if (v === +el.value && other !== part) delete w[key][other];   // one part per channel
      w[key][part] = +el.value;
    }
    if (shown) setWiring(shown.file, w);
  });
  b.querySelectorAll("g[data-wpart]").forEach(g => /** @type {HTMLElement} */ (g).onclick = () => {
    const s = /** @type {HTMLSelectElement | null} */ (b.querySelector(`select[data-wire="${CSS.escape(/** @type {HTMLElement} */ (g).dataset.wpart || "")}"]`));
    if (s) { s.focus(); s.scrollIntoView({ block: "nearest" }); }
  });
  const file = shown.file, text = () => JSON.stringify(Object.assign({ about: `Which channel and AD port each part of ${shown ? shown.name : file} is on (Software/Control-Room/Robot-Probe/outlines.js).` }, wiring), null, 2);
  onPress($("wireSave"), async () => {
    if (errors.length) return;
    const msg = $("wireMsg");
    msg.className = "msg"; msg.innerHTML = loadingHTML("Saving…");
    try {
      const r = await waitFor("Saving the wiring", fetch(`/api/save?kind=wiring&file=${encodeURIComponent(file)}`, { method: "POST", body: text() }));
      const where = await r.text();
      if (!r.ok) throw new Error(where);
      await forget("wiring", file);
      if (shown) { shown.mine = false; if (shown.entry && !shown.entry.wiring && !shown.entry.robot) shown.entry.wiring = "wiring/" + file; }
      draw();
      $("wireMsg").className = "msg ok"; $("wireMsg").textContent = `Saved to ${where}. Run Development/check_all.py before committing it.`;
    } catch (e) { msg.className = "msg bad"; msg.textContent = "Not saved: " + /** @type {Error} */ (e).message; }
  });
  $("wireDown").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text() + "\n"], { type: "application/json" }));
    a.download = file.replace(/\.json$/, "") + "-wiring.json"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  $("wireOrder").onclick = () => { if (shown) setWiring(shown.file, RO.defaultWiring(shown.kind)); };
  onPress($("wireForget"), async () => {
    if (!shown) return;
    await forget("wiring", shown.file);
    const s = shown;
    shown = null;
    await showWiring(s.box, s.file, s.entry, { kind: s.kind, name: s.name });
    if (s.file === state.get().robot.file && shown) { state.set({ robot: { ...state.get().robot, wiring: /** @type {any} */ (shown).wiring } }); }   // the bridge tells the probe
  });
}
/** The dialog shows another robot (or closes): read its wiring again next time. */
export function forgetShown() { shown = null; }

// @ts-check
// The Robot Control Room: the link to the robot (Web Serial, or the demo robot), commands, and Control.
import { $, log, waitFor, mapsRobot, noMapping, onPress, LINKS } from "./util.js";
import { driveText } from "./driving.js";                 // how the link's robot is driven (proposal 0109)
import { session, newSession, py } from "./python.js";
import { configText } from "./editors.js";
import { telemetry, drawMap, showStatus, stopExploring, updateButtons, robotAlert, exploring, afterExchange, replyMs, resetWarnings } from "./remote.js";
import { recordedFirmware } from "./firmware.js";
import { Transport as SerialTransport } from "../../Links/transports/serial.js";   // proposal 0041
import { Transport as DemoTransport } from "../../Links/transports/demo.js";
import { state } from "./state.js";
import * as letters from "../../Links/dialects/letters.js";   // one letter out, lines back up to D
import { probeLink } from "./probelink.js";
import { bytesIn, ranProgram, driveShown } from "./control.js";

// The controller's firmware, as recorded in the robot's firmware.json: the robot programs have
// no command that reports it, so Control shows what was read in roboBASIC.
const showFirmware = () => recordedFirmware().then(t => { $("cFirmware").textContent = t; });
showFirmware();
state.on("robot", () => showFirmware());
// how the PC reaches the variant shown (proposal 0080, step A2e: its live ports' transports, from serve.py)
const showLinks = () => {
  $("cLinks").textContent = state.get().variant.links === null || state.get().variant.links === undefined
    ? "not listed yet, so Real and Sim as always" + (state.get().variant.linksWhy ? `. ${state.get().variant.linksWhy[0].toUpperCase()}${state.get().variant.linksWhy.slice(1)}.` : "")
    : state.get().variant.links.length ? state.get().variant.links.join(", ") : `none, so Sim only: ${state.get().variant.linksWhy || "no live link"}.`;
};
showLinks();
state.on("variant", () => showLinks());
// A mapping session on connecting asks for the sensor and makes a first scan, which can move the robot. On Real it's
// ticked only once this variant's stage 8, Talks to the Control Room, is robot-tested: its first connection is made
// lying down, ALL OFF tried before anything moves (Software/stages.json), so until then connecting only asks what it
// runs. On Sim it's always ticked. Set again when the link or the variant's summary changes; ticking it by hand works.
const talksDone = () => ((state.get().summary || {}).steps || []).some((/** @type {any} */ s) => s.key === "talks" && s.status === "robot-tested");
function sessionDefault() {
  const on = state.get().link !== "serial" || talksDone();
  /** @type {HTMLInputElement} */ ($("startSession")).checked = on;
  $("sessionWhy").textContent = on ? "" : "Off on Real until stage 8, Talks to the Control Room, is robot-tested: connecting only asks what it runs.";
}
sessionDefault();
for (const c of /** @type {const} */ (["link", "summary"])) state.on(c, sessionDefault);

// ---------------------------------------------------------------- the link: serial or demo
/** The open link (SerialLink or DemoLink), or null. @type {any} */
export let link = null;
export let busy = false;
/** Web Serial (not in TypeScript's DOM types). @type {any} */
export const serial = /** @type {any} */ (navigator).serial;

// The transports themselves are in Software/Links/transports/ (proposal 0041): these pass them the page's
// choices (the port, its baud, the demo robot's variant, in its session) and its raw log
class SerialLink extends SerialTransport {
  async open() {
    if (!serial) throw new Error("This browser has no Web Serial: use Chrome or Edge (PC, or Android with Bluetooth).");
    chosenPort = chosenPort || await serial.requestPort();
    await super.open({ port: chosenPort, baudRate: +$("baudSel").value || 4800, onBytes: raw });
  }
}
export class DemoLink extends DemoTransport {
  async open() { await super.open({ session, seed: 1, onBytes: raw }); }
}

// ---------------------------------------------------------------- the probe on this link (proposal 0055, js/probelink.js)
/** The probe's frame. */
const probeFrame = () => /** @type {HTMLIFrameElement | null} */ (document.getElementById("probeFrame"))?.contentWindow;
/** A controller's all-off, from serve.py (Software/Links/commands.py), for the robot's variant. @param {string} controller */
async function allOffBytes(controller) {
  const r = await fetch("/api/command", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ robot: state.get().robot.folder, variant: state.get().variant.id, controller, probe: true, do: "all_off" }) });
  const out = await r.json();
  if (!r.ok) throw new Error(out.error || r.statusText);
  return new Uint8Array(out.bytes);
}
export const probeOnLink = probeLink({
  send: async b => { if (link) await link.send(b); },
  why: () => !link ? "Connect first (Real), in the side column" : link instanceof DemoLink ? "the demo robot speaks letters, not the probe's commands: under Sim the probe has its own demo robot" : "",
  post: m => { const w = probeFrame(); if (w) w.postMessage(m, location.origin); },
  allOffBytes,
  log,
});
window.addEventListener("message", e => {
  if (e.origin === location.origin && e.source === probeFrame()) probeOnLink.onMessage(e.data).then(showDrive);
});

// one letter out, lines in up to "D" (or "S ..." for the header), all fed to the mapper; the top
// bar shows it's waiting for the robot while a move runs
export function exchange(letter, header) {
  const name = session ? JSON.parse(session.moves_json()) : null;
  const move = name && Object.entries(name.moves).find(([, m]) => m.code === letter);
  return waitFor(`Waiting for the robot: ${move ? move[0].replace(/_/g, " ") : letter}`, exchangeNow(letter, header));
}
async function exchangeNow(letter, header) {
  const l = link;                                  // this exchange's link, even if Disconnect is pressed meanwhile
  if (!l) { log("Connect first.", "err"); return false; }
  drainWaiting();
  log("> " + letter, "out");
  document.dispatchEvent(new CustomEvent("linksent", { detail: letter }));   // the Model tab draws what it's told (js/model.js)
  const timeout = l instanceof DemoLink ? 2000 : replyMs();
  const GONE = "disconnected";                     // Disconnect pressed while it waited: stop quietly
  // the letters dialect (Software/Links/dialects/letters.js): one letter out, lines back up to "D"; each
  // line logged, then (unless another program answered, or the sensor is one the mapping code doesn't
  // know) fed to the map
  const out = await letters.exchange(l, letter, {
    header, timeoutMs: timeout,
    onRaw: line => { if (link === l) log("< " + line); },
    onLine: line => {
      if (link !== l) return GONE;
      const model = letters.sensorOf(line);
      if (model && !knownSensors().includes(model))
        return `The robot says its sensor is "${model}", which the mapping code doesn't know ` +
          "(Software/Mapping/rnmap/protocol.py, SENSORS). Check the program's sensor setting.";
      session.feed(line);
      telemetry(line);
    },
  });
  if (!out.ok) {
    if (link !== l || out.why === GONE) return false;
    if (out.timedOut) {
      log(`no reply to '${letter}'`, "err");
      robotAlert(`No reply from the robot to '${letter}' in ${Math.round(timeout / 1000)} s${exploring ? ": exploring stopped" : ""}. ` +
        "Check it's switched on and running its program, then Identify on Control.");
    } else {
      const wrong = letters.wrongProgram(out.lines[out.lines.length - 1] || "", letter, header);
      robotAlert(wrong ? wrong[0].toUpperCase() + wrong.slice(1) + ". Mapping can't start." : out.why);
    }
    return false;                                  // the explorer stops on a false
  }
  afterExchange(out.lines);
  drawMap(); showStatus();
  return true;
}
/** @type {string[] | null} */
let sensors = null;
/** The sensor models the mapping code knows (rnmap/protocol.py SENSORS). */
function knownSensors() {
  if (!sensors) sensors = JSON.parse(py.runPython("import json; from rnmap.protocol import SENSORS; json.dumps(list(SENSORS))"));
  return /** @type {string[]} */ (sensors);
}

// lines that arrived outside a command (the raw terminal, a late reply): map them now, so the
// next command reads only its own reply
function drainWaiting() {
  while (link && link.lines && link.lines.length) {
    const line = link.lines.shift();
    log("< " + line); if (session) session.feed(line); telemetry(line);
  }
}

export async function command(letter) {
  if (busy) return;
  busy = true;
  try { await exchange(letter, headerLetter()); } finally { busy = false; }
}
/** The chosen variant as the menu shows it ("Gyros, compass, turning head: Sharp GP2Y0A02 IR, MaxSonar-EZ1"). */
function stageText() {
  const o = /** @type {HTMLSelectElement} */ ($("stageSel")).selectedOptions[0];
  return o ? o.textContent : `variant ${$("stageSel").value}`;
}
export function headerLetter() { return (JSON.parse(session.moves_json()).commands || {}).header || "?"; }

onPress($("connectBtn"), async () => {
  try {
    if (link) { stopExploring(); await link.close(); link = null; setConnected(false); showConnState(); log("Disconnected."); return; }
    const prof = await configText("robots", state.get().robot.file);
    if (!mapsRobot(prof)) { log(noMapping(JSON.parse(prof).name), "err"); return; }
    await newSession();
    link = state.get().link === "demo" ? new DemoLink() : new SerialLink();
    await waitFor(state.get().link === "demo" ? "Starting the demo robot" : "Connecting to the robot", link.open());
    setConnected(true);
    log(link instanceof DemoLink ? `Demo robot, ${stageText()}.` : "Connected to the robot.");
    showConnState();
    if (!$("startSession").checked) { log("Connected without starting a mapping session (Control)."); setTimeout(() => identify(true), 0); return; }
    const info = JSON.parse(session.moves_json()), cmds = info.commands;
    busy = true;
    try {
      // the wrong program, an unknown sensor or no answer: the banner says which, and no scan follows
      if (!(await exchange(cmds.header || "?", cmds.header || "?"))) {
        log("Connected, but mapping hasn't started: see the warning above the tabs.", "err");
        setTimeout(() => identify(true), 0);           // what does it run? (Control offers the part that fits)
        return;
      }
      ranProgram("letters"); $("cProg").textContent = `a program that speaks letters (v${letters.VERSION})`;
      if (info.flies) { log("Taking off."); await exchange(info.takeoff); }   // a quadcopter scans in the air
      await exchange(cmds.scan || "R");
    } finally { busy = false; }
  } catch (e) { log(e.message, "err"); advise(e.message); link = null; setConnected(false); showConnState(); }
});
/** Run something with the link marked busy (one command at a time). @template T @param {() => Promise<T>} fn */
export async function whileBusy(fn) {
  busy = true;
  try { return await fn(); } finally { busy = false; }
}
// Another robot chosen: the link is closed first (never carried over to the new robot), then what the last one said is
// cleared: the terminal (both views), the counters, what it runs, the readings and any warning (the maintainer, 2026-12-01).
// A change that keeps the robot (its wiring saved) is not a switch.
let robotWas = state.get().robot.folder + "|" + state.get().robot.file;
state.on("robot", async r => {
  const now = r.folder + "|" + r.file;
  if (now === robotWas) return;
  robotWas = now;
  await letGo("robot");
});
// ...and another variant of the same robot: its ports may differ, so the same (the maintainer, 2026-12-01). The variant
// being found when a robot's page first opens ("" to its id) isn't a switch.
let variantWas = state.get().variant.id, variantRobot = robotWas;
state.on("variant", async v => {
  const was = variantWas, sameRobot = variantRobot === robotWas;
  variantWas = v.id; variantRobot = robotWas;
  if (!was || !sameRobot || v.id === was) return;
  await letGo("variant");
});
/** Another robot or variant: what the last one said cleared, and the link let go of at once (the new one's map is made
 *  next, and must not find it open), then closed. @param {string} what "robot" or "variant" */
async function letGo(what) {
  clearForRobot();
  if (!link) return;
  stopExploring();
  const l = link;
  probeOnLink.drop(); link = null; setConnected(false); showConnState();
  try { await l.close(); } catch (e) {}
  log(`Disconnected: another ${what} was chosen. Connect again for it.`);
}
/** Empty what the last robot said. */
function clearForRobot() {
  $("raw").textContent = ""; $("log").textContent = "";
  resetCounters();
  ["cProg", "cRtt"].forEach(id => $(id).textContent = "–");
  ["sDist", "sBatt", "sTilt", "sState", "sPose"].forEach(id => $(id).textContent = "–");
  $("sMoves").textContent = "0";
  advise(""); robotAlert(""); resetWarnings();
}
export async function disconnect() {
  if (link) { probeOnLink.drop(); await link.close(); link = null; setConnected(false); showConnState(); }
}
/** @param {boolean} on */
export function setConnected(on) {
  if (!on) resetCounters(); else { robotAlert(""); resetWarnings(); }   // a fresh link: the last one's problems are gone
  document.body.classList.toggle("connected", on);     // ALL OFF stays on the Project pages while connected
  $("dot").classList.toggle("on", on);
  $("connectBtn").textContent = on ? "Disconnect" : "Connect";
  ["stageSel", "arenaSel", "robotApply", "arenaApply"].forEach(id => $(id).disabled = on);
  state.set({ connected: on });                        // the tabs that follow the link hear it (proposal 0075)
  updateButtons();                                     // every button that needs the link (and the port and baud) follows it
}
/** ALL OFF: the top bar's button, Esc, and a gamepad's ALL OFF button (js/paddrive.js) all come here. */
export async function allOff() {
  stopExploring();
  stopLinkTest();
  // the probe has the link: its controller's own all-off, never the mapping program's stop letter (js/probelink.js)
  if (probeOnLink.attached) {
    const ctl = probeOnLink.controller;
    if (await probeOnLink.allOff()) { log("> all off for the probe's " + ctl + "  (ALL OFF)", "out"); sentAllOff(`the probe's all-off (${ctl})`); }
    return;
  }
  if (link && session) {
    const stop = JSON.parse(session.moves_json()).commands.stop || "X";
    try { await link.send(stop); log("> " + stop + "  (ALL OFF)", "out"); sentAllOff(`the stop letter (${stop})`); } catch (e) {}
  }
}
/** ALL OFF went out on the link (what was sent): the stage's to-do hears it, for its Try ALL OFF row (proposal 0106).
 *  @param {string} what */
function sentAllOff(what) {
  document.dispatchEvent(new CustomEvent("roost:alloff", { detail: { sent: what, demo: link instanceof DemoLink } }));
}
$("stopBtn").onclick = allOff;
document.addEventListener("keydown", e => {
  if (e.key === "Escape") { allOff(); return; }
  if (["INPUT", "TEXTAREA", "SELECT"].includes(/** @type {HTMLElement} */ (e.target).tagName) || document.querySelector("dialog[open]") || !session || !link) return;
  if (!driveShown()) return;                           // the move keys only while Drive is shown (proposal 0055)
  const k = e.key.toUpperCase(), mv = JSON.parse(session.moves_json()).moves;
  if (Object.values(mv).some(m => m.code === k)) { e.preventDefault(); command(k); }
});

// ---------------------------------------------------------------- Control
/** @type {any} */
let chosenPort = null;
/** @type {any[]} */
let knownPorts = [];
const counters = { out: 0, in: 0, last: null };
function raw(bytes, dir) {
  // the probe's replies go to it, and aren't left for the mapping code to read as its own lines
  if (dir === "in" && probeOnLink.onBytes(bytes) && link && link.lines) link.lines.length = 0;
  if (dir === "in") bytesIn(bytes);                   // Control's "last in" (js/control.js)
  const el = $("raw"), d = document.createElement("span");
  const text = $("rawHex").checked ? [...bytes].map(b => b.toString(16).padStart(2, "0")).join(" ") + " "
                                   : new TextDecoder().decode(bytes).replace(/\r/g, "");
  d.textContent = text;
  if (dir === "out") d.style.color = "var(--accent)";
  el.appendChild(d);
  while (el.childNodes.length > 2000) el.removeChild(el.firstChild);
  el.scrollTop = el.scrollHeight;
  if (dir === "out") counters.out += bytes.length; else { counters.in += bytes.length; counters.last = Date.now(); }
  $("cOut").textContent = counters.out; $("cIn").textContent = counters.in;
}
// "last byte in" ticks only while connected; disconnecting clears the counters (resetCounters)
setInterval(() => { if (link) $("cLast").textContent = counters.last ? ((Date.now() - counters.last) / 1000).toFixed(0) + " s ago" : "–"; }, 1000);
function resetCounters() {
  counters.out = 0; counters.in = 0; counters.last = null;
  ["cOut", "cIn"].forEach(id => $(id).textContent = "0");
  ["cLast", "cProg", "cRtt"].forEach(id => $(id).textContent = "–");
  advise("");
}

function portLabel(p, i) {
  const info = p.getInfo ? p.getInfo() : {};
  if (info.bluetoothServiceClassId) return `Bluetooth serial port ${i + 1}`;
  if (info.usbVendorId) return `USB ${info.usbVendorId.toString(16).padStart(4, "0")}:${(info.usbProductId || 0).toString(16).padStart(4, "0")}`;
  return `Port ${i + 1}`;
}
export async function refreshPorts() {
  if (!serial) { $("portInfo").textContent = "This browser has no Web Serial (use Chrome or Edge). The demo robot still works."; return; }
  knownPorts = await serial.getPorts();
  $("knownPorts").innerHTML = '<option value="">(no port chosen)</option>' +
    knownPorts.map((p, i) => `<option value="${i}" ${p === chosenPort ? "selected" : ""}>${portLabel(p, i)}</option>`).join("");
}
onPress($("pickPortBtn"), async () => {
  try { chosenPort = await serial.requestPort(); await refreshPorts(); describePort(); }
  catch (e) { advise(e.name === "NotFoundError" ? "No port chosen." : e.message); }
});
$("knownPorts").onchange = () => { chosenPort = knownPorts[+$("knownPorts").value] || null; describePort(); };
function describePort() {
  if (!chosenPort) { $("portInfo").textContent = "No port chosen."; return; }
  const info = chosenPort.getInfo();
  $("portInfo").textContent = info.bluetoothServiceClassId ? `Bluetooth serial (service ${info.bluetoothServiceClassId}).`
    : info.usbVendorId ? `USB device ${info.usbVendorId.toString(16)}:${(info.usbProductId || 0).toString(16)} (a USB serial adapter or the programming cable).`
    : "A serial port (for a Bluetooth module paired in Windows, a COM port).";
}
function advise(text) { $("connAdvice").textContent = text; }
$("connBtn2").onclick = () => $("connectBtn").onclick();
function showConnState() {
  $("dot2").classList.toggle("on", !!link);
  $("connState").textContent = !link ? "not connected" : link instanceof DemoLink ? `demo robot, ${stageText()}` : "connected";
  $("connBtn2").textContent = link ? "Disconnect" : "Connect";
  showDrive();
}

/** How the link's robot is driven, and what that way can do (proposal 0109, section B): from its dialect's line in
 *  Software/Links/links.json (make_links.py): the probe's controller's (probe, ssc32, maestro) while the probe has
 *  the link, else the letters (the mapping program's). */
/** @type {Record<string, any> | null} */
let dialectWays = null;
async function showDrive() {
  const el = document.getElementById("linkDrive");
  if (!el) return;
  if (!link) { el.textContent = ""; return; }
  if (!dialectWays) {
    try { dialectWays = (await (await fetch(LINKS + "links.json", { cache: "no-store" })).json()).dialects; } catch (e) { dialectWays = {}; }
  }
  const name = probeOnLink.attached ? probeOnLink.controller : "letters";
  el.textContent = driveText((dialectWays || {})[name]);
}

// identify: send the header letter and see who answers
async function identify(quiet) {
  if (!link) { advise("Connect first."); return null; }
  if (busy) { advise("Busy: wait for the current move to finish."); return null; }
  busy = true;
  drainWaiting();
  const t0 = performance.now();
  try {
    await link.send("?");
    const line = await waitFor("Waiting for the robot to answer ?", link.readLine(link instanceof DemoLink ? 1500 : 3000));
    const ms = performance.now() - t0;
    if (line === null) {
      $("cProg").textContent = "no reply"; $("cRtt").textContent = "–"; ranProgram("unknown");
      if (!quiet) advise("No reply in 3 s. Check: the robot is switched on and running a program that listens " +
        "(Mapping-Robot.bas or Get-It-Working.bas); this is the right port (the Bluetooth module's outgoing port on Windows); " +
        "the baud rate is 4800; no other program has the port open. If bytes arrive but look like rubbish, the baud rate is wrong.");
      return null;
    }
    let prog = "unknown program";
    if (line.startsWith("S ")) { prog = `Mapping-Robot (speaks letters v${letters.VERSION}, sensor ${line.slice(2)})`; if (session) session.feed(line); }
    else if (line.startsWith("I PROBE")) prog = "Get-It-Working.bas (speaks probe): the Probe part";
    while (true) { const extra = await link.readLine(150); if (extra === null) break; if (extra === "D" || extra.startsWith("D")) break; }
    $("cProg").textContent = prog; $("cRtt").textContent = ms.toFixed(0) + " ms";
    ranProgram(line.startsWith("S ") ? "letters" : line.startsWith("I PROBE") ? "probe" : "unknown");
    if (!quiet) advise(prog.startsWith("unknown") ? `The robot answered "${line}", which isn't a known reply. It may be running another program.` : "Connected and talking.");
    return ms;
  } finally { busy = false; }
}
onPress($("identifyBtn"), () => identify(false));
/** Ping ×5 running (its button is then its ■ Stop). */
export let pinging = false;
$("pingBtn").onclick = async () => {
  if (pinging) { pinging = false; return; }          // Stop
  pinging = true; $("pingBtn").textContent = "■ Stop ping";
  const times = [];
  let sent = 0;
  try {
    for (; sent < 5 && pinging && link; sent++) { const ms = await identify(true); if (ms !== null) times.push(ms); await new Promise(r => setTimeout(r, 200)); }
  } finally { pinging = false; $("pingBtn").textContent = "Ping ×5"; }
  if (sent < 5) { advise(`Ping stopped after ${sent}: ${times.length} replies.`); return; }
  if (!times.length) { advise("Ping: no replies out of 5. See Identify for what to check."); return; }
  const avg = times.reduce((a, b) => a + b) / times.length;
  $("cRtt").textContent = `${avg.toFixed(0)} ms avg`;
  advise(`Ping: ${times.length} of 5 replies, ${Math.min(...times).toFixed(0)}-${Math.max(...times).toFixed(0)} ms.` +
    (times.length < 5 ? " Some went missing: a weak Bluetooth link, or the robot busy with a move." : ""));
};
// The link test (proposal 0106): Identify once a second for five minutes, each round trip timed; one with no answer
// in Identify's time (3 s on a real link) is a dropout. If the probe holds the link it lets go first (its replies would
// go to it) and is given it back after. ALL OFF, or Stop, ends it early.
let linkTesting = false;
export function stopLinkTest() { linkTesting = false; }
/** @param {number} minutes @param {(t: {trips: (number | null)[], seconds: number}) => void} onTick
 *  @returns {Promise<{trips: (number | null)[], seconds: number, stoppedEarly: boolean, link: string}>} */
export async function linkTest(minutes, onTick) {
  if (!link) throw new Error("Connect first.");
  const hadProbe = probeOnLink.attached;
  if (hadProbe) probeOnLink.drop();
  linkTesting = true;
  /** @type {(number | null)[]} */
  const trips = [];
  const t0 = performance.now(), end = t0 + minutes * 60000;
  const what = link instanceof DemoLink ? "the demo robot" : `serial, ${$("baudSel").value} baud`;
  try {
    while (linkTesting && link && performance.now() < end) {
      const s = performance.now();
      while (busy && linkTesting) await new Promise(r => setTimeout(r, 50));
      trips.push(await identify(true));
      onTick({ trips, seconds: (performance.now() - t0) / 1000 });
      const wait = 1000 - (performance.now() - s);
      if (wait > 0) await new Promise(r => setTimeout(r, wait));
    }
  } finally {
    linkTesting = false;
    if (hadProbe) document.dispatchEvent(new CustomEvent("roost:probe-back"));   // js/wiring.js tells the probe the link is open again
  }
  return { trips, seconds: (performance.now() - t0) / 1000, stoppedEarly: performance.now() < end, link: what };
}
onPress($("rawSend"), async () => {
  if (!link) return;                                 // disabled until connected
  const text = $("rawText").value + ($("rawEol").checked ? "\r\n" : "");
  if (text) await link.send(text);
});
$("rawText").onkeydown = e => { if (e.key === "Enter") $("rawSend").onclick(); };
$("rawClear").onclick = () => { $("raw").innerHTML = ""; };

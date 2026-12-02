// @ts-check
// The Robot Control Room: Control's Drive part (move buttons, what the robot says) and the Map tab (the map, exploring).
import { $, $$, log,  onPress } from "./util.js";
import "../key.js";                       // DiagramKey: the map's key
import { session, newSession, noMapReason, sessionVariant } from "./python.js";
import { link, busy, pinging, DemoLink, command, exchange, headerLetter, whileBusy, disconnect } from "./link.js";
import { state } from "./state.js";
import { updateSend } from "./library.js";   // called, never at load: the two import each other

// ---------------------------------------------------------------- remote buttons from the profile
export function buildPad(info) {
  // a flying robot: ALL OFF must land it (its profile's stop letter), never cut the motors
  $("stopBtn").textContent = info.flies ? "LAND" : "ALL OFF";
  $("stopBtn").title = info.flies ? "Stops exploring and sends the land command (Esc)" : "Stops exploring and sends the servos-off command (Esc)";
  const mv = info.moves, byRole = r => Object.entries(mv).filter(([, m]) => m.role === r && m.code);
  const fwd = byRole("forward")[0], back = byRole("backward")[0];
  const turns = byRole("turn"), strafes = byRole("strafe");
  const left = turns.find(([n]) => /left/.test(n)), right = turns.find(([n]) => /right/.test(n));
  const sl = strafes.find(([n]) => /left/.test(n)), sr = strafes.find(([n]) => /right/.test(n));
  const rest = byRole("rest")[0];
  const cell = e => e ? `<button data-code="${e[1].code}" title="${e[0]}">${e[0].replace(/_/g, " ")}<span class="k">${e[1].code}</span></button>` : "<span></span>";
  $("pad").innerHTML = [sl, fwd, sr, left, rest, right, null, back, null].map(cell).join("");
  const shown = new Set([fwd, back, left, right, sl, sr, rest].filter(Boolean).map(e => e[0]));
  $("extraMoves").innerHTML = Object.entries(mv).filter(([n, m]) => m.code && !shown.has(n))
    .map(e => `<button data-code="${e[1].code}">${e[0].replace(/_/g, " ")} <span class="muted">${e[1].code}</span></button>`).join("");
  $$("#control [data-code]").forEach(b => b.onclick = () => command(b.dataset.code));
  updateButtons();
}
$("headerBtn").onclick = () => session && command(headerLetter());
$("scanBtn").onclick = () => session && command(JSON.parse(session.moves_json()).commands.scan || "R");

// ---------------------------------------------------------------- telemetry
export function telemetry(line) {
  const p = line.split(" ");
  if (p[0] === "A" || p[0] === "R") $("sDist").textContent = `${p[2]} raw @ ${p[1]}°`;
  if (p[0] === "V") { const v = 10 * +p[1] / 256; $("sBatt").textContent = v.toFixed(2) + " V"; checkBattery(v); }
  if (p[0] === "T") $("sTilt").textContent = p[1];
  if (p[0] === "B") $("sState").textContent = "blocked";
  if (p[0] === "F") {
    $("sState").textContent = "FALLEN";
    // fallen, it obeys only the get-up move (protocol.py): stop the explorer, and say so on any tab
    const wasExploring = exploring;
    if (exploring) stopExploring();
    robotAlert(`The robot has fallen${wasExploring ? ": exploring stopped" : ""}. It obeys only the get-up move (U, on Drive) until it's up.`);
  }
  if (p[0] === "M") { $("sState").textContent = "moved"; if (/fallen/.test($("robotAlertText").textContent)) robotAlert(""); }
}
// ---------------------------------------------------------------- the robot's problems, on whichever tab is open
/** Show a problem with the robot in the banner under the tabs ("" hides it). It stays until
 *  dismissed, the problem clears (a move after a fall) or the next Connect. @param {string} text */
export function robotAlert(text) {
  $("robotAlertText").textContent = text ? "⚠ " + text : "";
  $("robotAlert").hidden = !text;
}
$("robotAlertClose").onclick = () => robotAlert("");

// ---------------------------------------------------------------- the robot's warnings (its robot.json)
// Battery: each pack's warn_v and stop_v (electrics.batteries); the pack is the session's variant's
// (variant_battery: the demo robot's later stages), else default_battery. Stuck: blocked
// warnings.stuck_after moves in a row (5 without one). Reply time: warnings.reply_s, else the
// profile's slowest move x 2 + 10 s. A robot with no robot.json gets the defaults and no battery check.
const DEFAULT_STUCK = 5;
let batteryShown = "", blockedRun = 0;
/** Start a connection's warnings afresh. */
export function resetWarnings() { batteryShown = ""; blockedRun = 0; }
/** The pack this session runs on, with its name, or null. @returns {{key: string, name: string, warn_v?: number, stop_v?: number} | null} */
function pack() {
  const el = state.get().robot.rb && state.get().robot.rb.electrics;
  if (!el || !el.batteries) return null;
  const key = (link instanceof DemoLink && sessionVariant && (el.variant_battery || {})[sessionVariant]) || el.default_battery;
  return el.batteries[key] ? { key, ...el.batteries[key] } : null;
}
/** @param {number} v the battery's volts */
function checkBattery(v) {
  const b = pack();
  if (!b) return;
  if (b.stop_v && v <= b.stop_v) {
    if (batteryShown === "stop") return;
    batteryShown = "stop";
    const was = exploring;
    if (exploring) stopExploring(); else updateButtons();   // Start exploring is disabled from now on
    robotAlert(`Battery empty: ${v.toFixed(2)} V (${b.name}: stop at ${b.stop_v} V)${was ? ": exploring stopped" : ""}. ` +
      "Charge or swap it before it browns out mid-move.");
  } else if (b.warn_v && v <= b.warn_v && !batteryShown) {
    batteryShown = "warn";
    robotAlert(`Battery low: ${v.toFixed(2)} V (${b.name}: warn at ${b.warn_v} V, empty at ${b.stop_v} V). Finish this run and charge it.`);
  }
}
/** After each exchange: blocked this move? (lines: what the robot sent) @param {string[]} lines */
export function afterExchange(lines) {
  if (lines.includes("B")) blockedRun++;
  else if (lines.some(l => l.startsWith("M"))) blockedRun = 0;      // it moved (a scan alone changes nothing)
  const after = (state.get().robot.rb && state.get().robot.rb.warnings && state.get().robot.rb.warnings.stuck_after) || DEFAULT_STUCK;
  if (blockedRun === after) {
    const was = exploring;
    if (exploring) stopExploring();
    robotAlert(`Stuck: blocked ${after} moves in a row${was ? ": exploring stopped" : ""}. Turn it or move it by hand, then carry on.`);
  }
}
/** How long to wait for the real robot's reply (ms): robot.json's warnings.reply_s, else its slowest move x 2 + 10 s. */
export function replyMs() {
  const set = state.get().robot.rb && state.get().robot.rb.warnings && state.get().robot.rb.warnings.reply_s;
  if (set) return set * 1000;
  const moves = Object.values((state.get().robot.profile && state.get().robot.profile.moves) || {});
  const slowest = Math.max(1, ...moves.map((/** @type {any} */ m) => +m.time_s || 1));
  return Math.round((slowest * 2 + 10) * 1000);
}
export function showStatus() {
  if (!session) return;
  const s = JSON.parse(session.status());
  $("sMoves").textContent = s.moves;
  $("sPose").textContent = `${s.x_cm.toFixed(0)}, ${s.y_cm.toFixed(0)} cm`;
  const sc = s.score;
  $("scoreBox").innerHTML = `<div class="stat"><b>${s.moves}</b><span>moves</span></div>
    <div class="stat"><b>${s.done ? "done" : exploring ? (s.phase === "route" ? "on the route" : "exploring") : "–"}</b><span>explorer</span></div>
    <div class="stat"><b>${$("sState").textContent}</b><span>the robot's last report</span></div>` +
    (s.route.length || s.route_left ? `<div class="stat"><b>${s.route.filter(r => r === "reached").length} / ${s.route.length + s.route_left}</b><span>${s.route.length + s.route_left > 1 ? "route points" : "finish"} reached${s.route.includes("skipped") ? ` (${s.route.filter(r => r === "skipped").length} skipped)` : ""}</span></div>` : "") +
    (sc ? `<div class="stat"><b>${Math.round(sc.coverage * 100)} %</b><span>coverage (demo)</span></div>
     <div class="stat"><b>${sc.wall_error_cm.toFixed(0)} cm</b><span>wall error (demo)</span></div>
     <div class="stat"><b>${sc.boxes_found}/${sc.boxes}</b><span>boxes found (demo)</span></div>
     <div class="stat"><b>${sc.return_cm.toFixed(0)} cm</b><span>from the start (demo)</span></div>` : "");
}
let mapUrl = null;
export function drawMap() {
  if (!session) return;
  const proxy = session.png(!link), bytes = proxy.toJs(); proxy.destroy();
  if (mapUrl) URL.revokeObjectURL(mapUrl);
  mapUrl = URL.createObjectURL(new Blob([bytes], { type: "image/png" }));
  $("mapimg").src = mapUrl;
  $("mapWait").hidden = true;
  // its key, from rnmap/png.py beside the colours it paints (only what this picture has)
  const items = /** @type {[string, string][]} */ (JSON.parse(session.key(!link)));
  $("mapKey").innerHTML = /** @type {any} */ (globalThis).DiagramKey.html(items.map(([c, says]) =>
    c.startsWith("ring:") ? { ring: c.slice(5), says } : { square: c, says }), "the map");
}

// ---------------------------------------------------------------- which buttons can be used now
// Every button that talks to the robot needs the link (the demo robot or the real one): without it
// it's disabled and says why, rather than only logging "Connect first." when pressed. While
// exploring, the explorer has the link: the move buttons and tests wait for ■ Stop.
export let exploring = false;
/** Why buttons that talk to the robot can't be used now ("" when they can). */
export function cantTalk() {
  if (!link) return noMapReason || "Connect first (Connect at the top: the demo robot or the real one).";
  if (exploring) return "Exploring: press ■ Stop on the Map tab first.";
  return "";
}
/** Enable or disable every link-dependent control, with the reason in its title and beside it. */
export function updateButtons() {
  const why = cantTalk(), connected = !!link, demo = state.get().link === "demo";
  /** @param {string} id @param {boolean} off @param {string} title */
  const set = (id, off, title) => { $(id).disabled = off; $(id).title = off ? title : ""; };
  // an empty battery: no more exploring this connection (Drive still works, to walk it back)
  const exploreWhy = why || (batteryShown === "stop" ? "The battery is empty: charge or swap it, then Connect again." : "");
  set("exploreBtn", !!exploreWhy, exploreWhy); set("stepBtn", !!exploreWhy, exploreWhy);
  $("pauseBtn").disabled = !exploring;
  set("headerBtn", !!why, why); set("scanBtn", !!why, why);
  $$("#control [data-code]").forEach(b => { b.disabled = !!why; });
  $("padWhy").textContent = why; $("exploreWhy").textContent = exploreWhy;
  // Control's tests (Ping stays pressable while it runs: it's its own ■ Stop)
  const testWhy = !connected ? "Connect first." : exploring ? "Exploring: press ■ Stop on the Map tab first." : "";
  set("identifyBtn", !!testWhy, testWhy); set("pingBtn", !!testWhy && !pinging, testWhy);
  set("rawSend", !connected, "Connect first.");
  $("testWhy").textContent = testWhy;
  // the port and baud are for the real robot's serial link, and fixed while connected
  const portWhy = connected ? "Disconnect first." : demo ? "The demo robot needs no port (choose the real robot at the top)." : "";
  ["pickPortBtn", "knownPorts", "baudSel"].forEach(id => set(id, !!portWhy, portWhy));
  // a robot whose profile doesn't map can't be connected here
  const connWhy = !connected && noMapReason ? noMapReason : "";
  set("connectBtn", !!connWhy, connWhy); set("connBtn2", !!connWhy, connWhy);
  updateSend();                                        // the Move library's Send follows it too
}
export function stopExploring() { exploring = false; updateButtons(); }
async function exploreStep() {
  const letter = session.next_letter();
  if (!letter) {
    log("Explored, and back at the start.");
    const info = JSON.parse(session.moves_json());
    if (info.flies) { log("Landing."); await whileBusy(() => exchange(info.land)); }
    exploring = false; updateButtons(); showStatus(); return false;
  }
  return await whileBusy(() => exchange(letter, headerLetter()));
}
$("exploreBtn").onclick = async () => {
  if (cantTalk() || busy) return;                  // disabled then; busy: a move button's reply is still coming
  exploring = true; updateButtons();
  const max = +$("maxMoves").value || 300;
  while (exploring && JSON.parse(session.status()).moves < max) {
    if (!(await exploreStep())) break;
  }
  exploring = false; updateButtons(); showStatus();
};
$("pauseBtn").onclick = () => { exploring = false; updateButtons(); };
$("stepBtn").onclick = () => { if (!cantTalk() && !busy) exploreStep(); };   // one at a time: a press while a move runs is ignored
onPress($("resetBtn"), async () => {
  exploring = false; updateButtons();
  const demo = link instanceof DemoLink;
  await disconnect();
  await newSession();
  log(demo ? "New map: connect the demo robot again." : "New map: connect again.");
});

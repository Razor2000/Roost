// @ts-check
// The Robot Control Room: the Program tab's Firmware card. What firmware each of the robot's
// controllers runs (as recorded), the builds that exist, and which add-ons need which, from
// the robot's firmware.json (robot.json's paths.firmware; checked by
// Software/Programming/firmware.py). Information only: nothing here flashes anything. A static
// read of the robot's folder, so it works without serve.py.
import { $, esc,  robotDir, noFolder, loadingHTML } from "./util.js";
import { state } from "./state.js";
import { fetchJsonc } from "./jsonc.js";   // robot.json and firmware.json may carry // comments

/** @type {any} */
let record;   // the robot's firmware.json, null if it has none, undefined until loaded
let recordFor = "";   // the robot folder it was loaded for

/** The robot's firmware record (loaded once). @returns {Promise<any>} */
export async function firmwareRecord() {
  if (record !== undefined && recordFor === state.get().robot.folder) return record;
  recordFor = state.get().robot.folder;
  if (!state.get().robot.folder) return record = null;
  const ROBOT = robotDir();
  try {
    const rb = await fetchJsonc(ROBOT + "robot.json");   // hand-edited files: // comments allowed
    const rel = (rb.paths || {}).firmware;
    record = rel ? await fetchJsonc(ROBOT + rel) : null;
  } catch (e) { record = null; }
  return record;
}

/** One line on the main controller's firmware as recorded, for Control. */
export async function recordedFirmware() {
  const f = await firmwareRecord();
  const c = f && f.controllers[0];
  if (!c) return "not recorded";
  const o = c.on_robot, b = c.builds.find((/** @type {any} */ x) => x.id === o.build);
  return o.version ? `${o.version}${b ? ", " + o.certainty + " " + b.name : ""} (recorded ${o.recorded})` : o.certainty;
}

/** A link to a file in the robot's folder (relative paths in firmware.json are from there). @param {string} rel */
const link = rel => `<a href="${esc(robotDir() + rel)}" target="_blank">${esc(rel)}</a>`;

export async function drawFirmware() {
  const box = $("fwCard");
  if (record === undefined || recordFor !== state.get().robot.folder) box.innerHTML = "<h2>Firmware</h2>" + loadingHTML("Reading the firmware record…");
  const f = await firmwareRecord();
  if (!state.get().robot.folder) { box.innerHTML = '<h2>Firmware</h2>' + noFolder("firmware record"); return; }
  if (!f) { box.innerHTML = '<h2>Firmware</h2><p class="muted">This robot has no firmware record (a firmware.json named in its robot.json).</p>'; return; }
  const names = Object.fromEntries(f.controllers.flatMap((/** @type {any} */ c) => c.builds.map((/** @type {any} */ b) => [b.id, b.name])));
  const controllers = f.controllers.map((/** @type {any} */ c) => {
    const o = c.on_robot;
    const on = o.version
      ? `<b>${esc(o.version)}</b>${o.build ? ` · ${esc(o.certainty)} <b>${esc(names[o.build])}</b>` : ""}${o.recorded ? ` · recorded ${esc(o.recorded)}` : ""}`
      : `<span class="muted">${esc(o.certainty)}</span>`;
    const builds = c.builds.map((/** @type {any} */ b) => `<tr${b.id === o.build ? ' class="sel"' : ""}>
        <td><b>${esc(b.name)}</b>${b.id === o.build ? ' <span class="tag ok">on the robot (' + esc(o.certainty) + ")</span>" : ""}
          <div class="muted">${esc(b.adds)}</div></td>
        <td>${esc(b.by)}${b.ours ? "" : b.official ? "" : ' <span class="tag warn">unofficial</span>'}</td>
        <td>${b.file ? link(b.file) : `<span class="muted">${esc(b.where)}</span>`}</td></tr>`).join("");
    return `<h3 style="margin:14px 0 4px">${esc(c.name)}
        <span class="tag ${c.flashing === "never" ? "bad" : "ok"}">${c.flashing === "never" ? "never flashed" : "flashed routinely"}</span></h3>
      <div class="muted">${esc(c.role)}</div>
      <table class="facts">
        <tr><td>On the robot</td><td>${on}</td></tr>
        <tr><td>How we know</td><td>${esc(o.how)}</td></tr>
        ${o.read_with ? `<tr><td>Read it with</td><td>${esc(o.read_with)}</td></tr>` : ""}
        <tr><td>Flashed with</td><td>${esc(c.tool)}</td></tr>
        ${c.readme ? `<tr><td>More</td><td>${link(c.readme)}</td></tr>` : ""}
      </table>
      <div class="tablewrap" style="max-height:none"><table><thead><tr><th>Build</th><th>By</th><th>File</th></tr></thead><tbody>${builds}</tbody></table></div>`;
  }).join("");
  const addons = f.addons.length ? `<h3 style="margin:14px 0 4px">Which add-ons need which firmware</h3>
    <div class="tablewrap" style="max-height:none"><table><thead><tr><th>Add-on</th><th>Needs</th><th>Why</th></tr></thead><tbody>${
      f.addons.map((/** @type {any} */ a) => `<tr><td>${a.readme ? `<a href="${esc(robotDir() + a.readme)}" target="_blank">${esc(a.name)}</a>` : esc(a.name)}</td>
        <td>${a.needs.length ? a.needs.map((/** @type {string} */ n) => `<b>${esc(names[n])}</b>`).join(", ") : '<span class="tag ok">no change</span>'}</td>
        <td class="muted">${esc(a.why)}</td></tr>`).join("")}</tbody></table></div>` : "";
  box.innerHTML = `<h2>Firmware <span class="muted">(information only: this page never flashes anything)</span></h2>
    <p class="muted">${esc(f.policy)}${f.decision ? ` (${link(f.decision)})` : ""}</p>
    ${controllers}${addons}`;
}

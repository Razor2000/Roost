// @ts-check
// The Robot Control Room: the Gamepad… dialog (proposal 0100, step 4), opened from Control's Drive part. The pad live
// beside the robot's moves: press a button and its row lights and its pick list takes the focus, then pick its move;
// the stick's four directions the same; one button is ALL OFF and can't be given a move (Hazard Log M5). Reset puts
// back the defaults from the robot's moves. Saved in the robot's folder (the gamepad file its robot.json names,
// through serve.py), or in this browser on the hosted copy, which can't save. A new ALL OFF button has to be seen
// pressed again before the pad drives.
import { $, esc, waitFor } from "./util.js";
import { buttonName } from "./gamepad.js";
import { defaults } from "./paddrive.js";

/** @typedef {import("./paddrive.js").Binding} Binding */

/** Open it. @param {{pad: any, st: any, known: any, moves: Record<string, {code: string, role: string}>, binding: Binding,
 *  robot: string, saving: boolean, onSaved: (b: Binding, allOffChanged: boolean) => void}} o */
export function openPadDialog(o) {
  let dlg = /** @type {HTMLDialogElement | null} */ (document.getElementById("padDlg"));
  if (!dlg) { dlg = document.createElement("dialog"); dlg.id = "padDlg"; document.body.appendChild(dlg); }
  const d = dlg, n = o.pad.buttons.length;
  let b = /** @type {Binding} */ (JSON.parse(JSON.stringify(o.binding)));
  const moveList = Object.entries(o.moves).filter(([, m]) => m.code);
  const pick = (/** @type {string} */ key, /** @type {string} */ value) => `<select data-pick="${esc(key)}"><option value="">(nothing)</option>${moveList.map(([name, m]) =>
    `<option value="${esc(m.code)}"${m.code === value ? " selected" : ""}>${esc(name.replace(/_/g, " "))} (${esc(m.code)})</option>`).join("")}</select>`;
  function draw() {
    d.innerHTML = `<div class="dhead"><h2>Gamepad: ${esc(o.known ? o.known.name : o.pad.id)}</h2><button id="padClose">Close</button></div>
      <div class="dbody">
        <p class="muted">Press a button on the pad: its row lights, then pick its move. Button <b>${esc(buttonName(b.allOff, o.known))}</b> is ALL OFF
          and can't be given a move. Saved ${o.saving ? "in the robot's folder (its gamepad file)" : "in this browser (the hosted copy can't save to the project)"}.
          <a href="#" id="padTestLink">Test the pad ›</a></p>
        <table class="facts"><tr><th>Stick</th><th></th></tr>
          ${["up", "down", "left", "right"].map(k => `<tr data-dir="${k}"><td>${k}</td><td>${pick(k, /** @type {any} */ (b)[k])}</td></tr>`).join("")}
          <tr><th>Buttons</th><th></th></tr>
          ${[...Array(n).keys()].map(i => `<tr data-row="${i}"><td>${esc(buttonName(i, o.known))}</td><td>${i === b.allOff ? "<b>ALL OFF</b>"
            : pick("b" + i, b.buttons[String(i)] || "")}</td></tr>`).join("")}
        </table>
        <div class="row"><label class="muted">ALL OFF is button <select id="padOff">${[...Array(n).keys()].map(i =>
          `<option value="${i}"${i === b.allOff ? " selected" : ""}>${esc(buttonName(i, o.known))}</option>`).join("")}</select></label></div>
        <div class="msg muted" id="padMsg"></div>
        <div class="row"><button id="padReset">Reset to the defaults</button><button id="padSave" class="primary">Save</button></div>
      </div>`;
    /** @type {HTMLElement} */ (d.querySelector("#padClose")).onclick = () => d.close();
    /** @type {HTMLElement} */ (d.querySelector("#padTestLink")).onclick = e => { e.preventDefault(); d.close(); import("./tabs.js").then(t => t.openTab("gamepad")); };
    d.querySelectorAll("select[data-pick]").forEach(s => s.addEventListener("change", () => {
      const sel = /** @type {HTMLSelectElement} */ (s), k = sel.dataset.pick || "";
      if (k.startsWith("b")) { if (sel.value) b.buttons[k.slice(1)] = sel.value; else delete b.buttons[k.slice(1)]; }
      else /** @type {any} */ (b)[k] = sel.value;
    }));
    /** @type {HTMLSelectElement} */ (d.querySelector("#padOff")).onchange = e => {
      b.allOff = +(/** @type {HTMLSelectElement} */ (e.target).value); delete b.buttons[String(b.allOff)]; draw();
    };
    /** @type {HTMLElement} */ (d.querySelector("#padReset")).onclick = () => { b = defaults(o.moves, n); draw(); };
    /** @type {HTMLElement} */ (d.querySelector("#padSave")).onclick = save;
  }
  async function save() {
    const msg = /** @type {HTMLElement} */ (d.querySelector("#padMsg"));
    const changed = b.allOff !== o.binding.allOff;
    try {
      if (o.saving) {
        const r = await waitFor("Saving the gamepad's choices", fetch(`/api/gamepad?robot=${encodeURIComponent(o.robot)}&pad=${encodeURIComponent(o.pad.id)}`,
          { method: "POST", body: JSON.stringify(b) }));
        const out = await r.json();
        if (!r.ok) throw new Error(out.error || r.statusText);
      } else {
        try { localStorage.setItem("rcr.gamepad." + o.robot + "." + o.pad.id, JSON.stringify(b)); } catch (e) {}
      }
      o.onSaved(b, changed);
      d.close();
    } catch (e) { msg.className = "msg bad"; msg.textContent = "Not saved: " + /** @type {Error} */ (e).message; }
  }
  draw();
  d.showModal();
  // the pad live: a held button's row lit, and a new press takes its pick list's focus
  const prev = o.pad.buttons.map(() => false);
  (function live() {
    if (!d.open) return;
    const gp = [...(navigator.getGamepads ? navigator.getGamepads() : [])].find(x => x && x.id === o.pad.id);
    if (gp) gp.buttons.forEach((btn, i) => {
      const row = d.querySelector(`tr[data-row="${i}"]`);
      if (row) row.classList.toggle("sel", btn.pressed);
      if (btn.pressed && !prev[i]) /** @type {HTMLElement | null} */ (d.querySelector(`select[data-pick="b${i}"]`))?.focus();
      prev[i] = btn.pressed;
    });
    requestAnimationFrame(live);
  })();
  void $;
}

// @ts-check
// The Robot Control Room: reading a gamepad and drawing it (proposal 0100, step 1), one file for the gamepad test page
// (gamepad-test.html) and, later, Control's Drive part and its Gamepad… dialog. The browser reads every pad plugged
// into the computer (the Gamepad API: no driver, no download) once one of its buttons is pressed with the page open;
// this module turns what it reads into a direction (the d-pad buttons 12-15 of a "standard" pad, else the first two
// axes, else a POV hat reported as one axis, as some pads do on Windows) and button presses, and draws a pad's card.
// Its reading parts have no browser parts, so test_gamepad.mjs runs them in Node with made-up pads. It sends nothing.

/** Anything past half counts: an arcade stick is digital (-1, 0 or 1). */
export const DEAD = 0.5;
/** The eight directions, in the order the test page shows them. */
export const DIRECTIONS = ["Up", "Down", "Left", "Right", "Up-Left", "Up-Right", "Down-Left", "Down-Right"];
const BY_XY = /** @type {Record<string, string>} */ ({ "0,-1": "Up", "0,1": "Down", "-1,0": "Left", "1,0": "Right",
  "-1,-1": "Up-Left", "1,-1": "Up-Right", "-1,1": "Down-Left", "1,1": "Down-Right" });
/** A hat's eight steps, from Up, clockwise. */
const HAT = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];

/** What's kept about one pad between readings. @typedef {{prev: boolean[], counts: number[], seen: Set<string>, lastDir: string, hatAxis?: number}} PadState */
/** A pad as the browser gives it (only what's read). @typedef {{id: string, index: number, mapping: string, buttons: {pressed: boolean}[], axes: number[]}} Pad */

/** A new pad's state. @param {Pad} gp @returns {PadState} */
export const newState = gp => ({ prev: gp.buttons.map(() => false), counts: gp.buttons.map(() => 0), seen: new Set(), lastDir: "", hatAxis: undefined });

/** The direction a pad points now: {x, y} each -1, 0 or 1, its name ("" at the centre) and where it came from.
 * @param {Pad} gp @param {PadState} st (remembers which axis is a hat: one that rests above 1) */
export function direction(gp, st) {
  let x = 0, y = 0, src = "";
  const b = (/** @type {number} */ i) => !!(gp.buttons[i] && gp.buttons[i].pressed);
  if (gp.mapping === "standard" && (b(12) || b(13) || b(14) || b(15))) {
    y = b(12) ? -1 : b(13) ? 1 : 0; x = b(14) ? -1 : b(15) ? 1 : 0; src = "d-pad buttons 12-15";
  } else if (gp.axes.length >= 2 && (Math.abs(gp.axes[0]) > DEAD || Math.abs(gp.axes[1]) > DEAD)) {
    x = gp.axes[0] > DEAD ? 1 : gp.axes[0] < -DEAD ? -1 : 0;
    y = gp.axes[1] > DEAD ? 1 : gp.axes[1] < -DEAD ? -1 : 0; src = "axes 0 and 1";
  } else {
    // a POV hat read as one axis (Chrome on Windows): resting above 1, else -1..1 in eight steps from Up, clockwise
    for (let i = 0; i < gp.axes.length; i++) {
      const v = gp.axes[i];
      if (st.hatAxis === undefined && v > 1.1) st.hatAxis = i;
      if (i === st.hatAxis && v <= 1.01) {
        const xy = HAT[Math.round((v + 1) / (2 / 7))];
        if (xy) [x, y] = xy;
        src = `hat on axis ${i}`;
      }
    }
  }
  return { x, y, name: BY_XY[`${x},${y}`] || "", src };
}

/** One reading of a pad: the buttons pressed and released since the last one (counts kept), and its direction
 *  (each new one marked seen). @param {Pad} gp @param {PadState} st */
export function read(gp, st) {
  const pressed = /** @type {number[]} */ ([]), released = /** @type {number[]} */ ([]);
  gp.buttons.forEach((b, i) => {
    if (b.pressed && !st.prev[i]) { st.counts[i]++; pressed.push(i); }
    if (!b.pressed && st.prev[i]) released.push(i);
    st.prev[i] = b.pressed;
  });
  const d = direction(gp, st), turned = d.name !== st.lastDir;
  st.lastDir = d.name;
  if (d.name) st.seen.add(d.name);
  return { pressed, released, dir: d, turned };
}

// ---- known pads' button names (proposal 0100, step 2): gamepads.json; any other pad by number
/** @typedef {{name: string, match: string[], buttons: Record<string, string>}} KnownPad */
/** The known pad a browser's name for a pad is, or null. Matched by any of its "match" texts (case ignored),
 *  such as the USB ids "16d0" and "0ec4" both in it. @param {string} id @param {KnownPad[]} known */
export function knownPad(id, known) {
  const low = id.toLowerCase();
  return known.find(k => k.match.length && k.match.every(m => low.includes(m.toLowerCase()))) || null;
}
/** A button's name: the known pad's, else its number. @param {number} i @param {KnownPad | null} k */
export const buttonName = (i, k) => (k && k.buttons[String(i)]) || String(i);

// ---- drawing a pad's card (the test page now; the Gamepad… dialog later): browser only
const esc = (/** @type {string} */ s) => s.replace(/[&<>"]/g, c => /** @type {Record<string, string>} */ ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
/** A pad's card: its name, stick (the eight directions as chips), buttons and axes. @param {Pad} gp @param {KnownPad | null} [k] */
export function cardHTML(gp, k = null) {
  return `<h2>${esc(k && !gp.id.includes(k.name) ? `${k.name} (${gp.id})` : gp.id)}</h2>
    <div class="muted">Slot ${gp.index} · mapping: ${esc(gp.mapping || "none (the browser's raw order)")} · ${gp.buttons.length} buttons · ${gp.axes.length} axes</div>
    <div class="grid" style="margin-top:12px">
      <div><h2>Stick</h2>
        <div class="stick"><div class="dot"></div></div>
        <div class="dir"></div><div class="muted" style="text-align:center;font-size:12px" data-src></div>
        <div class="seen">${DIRECTIONS.map(n => `<span class="chip" data-dir="${n}">${n}</span>`).join("")}</div>
      </div>
      <div><h2>Buttons <span class="muted" style="font-weight:normal">(${k ? "named from its panel" : "number = the browser's index"}; count = presses)</span></h2>
        <div class="buttons">${gp.buttons.map((_, i) => `<div class="btn" data-b="${i}"><b>${esc(buttonName(i, k))}</b><span>0</span></div>`).join("")}</div>
        <h2 style="margin-top:14px">Axes</h2>
        <div>${gp.axes.map((_, i) => `<div class="axis"><span>axis ${i}</span><div class="bar"><i data-a="${i}"></i></div><span data-v="${i}">0</span></div>`).join("")}</div>
      </div>
    </div>`;
}
/** Draw one reading into a pad's card. @param {HTMLElement} el @param {Pad} gp @param {PadState} st @param {ReturnType<typeof read>} r */
export function drawCard(el, gp, st, r) {
  gp.buttons.forEach((b, i) => {
    const box = /** @type {HTMLElement} */ (el.querySelector(`[data-b="${i}"]`));
    if (!box) return;
    if (r.pressed.includes(i)) box.classList.add("tested");
    box.classList.toggle("down", b.pressed);
    /** @type {HTMLElement} */ (box.querySelector("span")).textContent = String(st.counts[i]);
  });
  gp.axes.forEach((v, i) => {
    const bar = /** @type {HTMLElement | null} */ (el.querySelector(`[data-a="${i}"]`)), c = Math.max(-1, Math.min(1, v));
    if (!bar) return;
    bar.style.left = (50 + Math.min(0, c) * 50) + "%"; bar.style.width = Math.abs(c) * 50 + "%";
    /** @type {HTMLElement} */ (el.querySelector(`[data-v="${i}"]`)).textContent = v.toFixed(2);
  });
  const dot = /** @type {HTMLElement} */ (el.querySelector(".dot"));
  dot.style.left = (77 + r.dir.x * 70) + "px"; dot.style.top = (77 + r.dir.y * 70) + "px";
  /** @type {HTMLElement} */ (el.querySelector(".dir")).textContent = r.dir.name || "centre";
  /** @type {HTMLElement} */ (el.querySelector("[data-src]")).textContent = r.dir.src ? "from " + r.dir.src : "";
  if (r.dir.name) el.querySelector(`[data-dir="${r.dir.name}"]`)?.classList.add("ok");
}

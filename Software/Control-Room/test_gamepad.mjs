// Tests js/gamepad.js (proposal 0100, step 1): made-up pads (a standard d-pad, two axes, a POV hat on one axis),
// the direction each gives, presses counted once, directions marked seen, and known pads' button names (gamepads.json).
//     node Software/Control-Room/test_gamepad.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { direction, read, newState, knownPad, buttonName, DIRECTIONS } from "./js/gamepad.js";
import { defaults, padDriver, padWhy, armed, dirLetter } from "./js/paddrive.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
let passed = 0, failed = 0;
/** @param {string} name @param {any} ok @param {string} [detail] */
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  (" + detail + ")" : ""}`);
}
/** A made-up pad. @param {{mapping?: string, pressed?: number[], axes?: number[], n?: number}} o */
const pad = o => ({ id: "Made-up pad (Vendor: 16d0 Product: 0ec4)", index: 0, mapping: o.mapping || "",
  buttons: [...Array(o.n || 16)].map((_, i) => ({ pressed: (o.pressed || []).includes(i) })), axes: o.axes || [0, 0] });

// a standard pad's d-pad (buttons 12 up, 13 down, 14 left, 15 right)
const cases = [[[12], "Up"], [[13], "Down"], [[14], "Left"], [[15], "Right"], [[12, 14], "Up-Left"], [[13, 15], "Down-Right"]];
for (const [p, want] of cases) {
  const gp = pad({ mapping: "standard", pressed: /** @type {number[]} */ (p) });
  const d = direction(gp, newState(gp));
  check(`d-pad ${JSON.stringify(p)} is ${want}`, d.name === want && d.src.includes("d-pad"), d.name);
}
{
  const gp = pad({ pressed: [12] }); const d = direction(gp, newState(gp));
  check("buttons 12-15 aren't a d-pad on a pad without the standard mapping", d.name === "", d.name);
}
// two axes, an arcade stick's -1, 0, 1, with the dead zone
for (const [axes, want] of [[[0, -1], "Up"], [[1, 1], "Down-Right"], [[-1, 0], "Left"], [[0.3, -0.4], ""], [[0.6, 0], "Right"]]) {
  const gp = pad({ axes: /** @type {number[]} */ (axes) }); const d = direction(gp, newState(gp));
  check(`axes ${JSON.stringify(axes)} are ${want || "the centre"}`, d.name === want, d.name);
}
// a POV hat on one axis: resting above 1, then -1 (Up) to 1 (Up-Left) in eight steps, clockwise
{
  const gp = pad({ axes: [0, 0, 0, 0, 0, 0, 0, 0, 0, 1.2857] }), st = newState(gp);
  check("a hat resting (above 1) is the centre, and its axis is found", direction(gp, st).name === "" && st.hatAxis === 9, String(st.hatAxis));
  const at = (/** @type {number} */ v) => { gp.axes[9] = v; return direction(gp, st).name; };
  const steps = [-1, -1 + 2 / 7, -1 + 4 / 7, -1 + 6 / 7, -1 + 8 / 7, -1 + 10 / 7, -1 + 12 / 7, 1];
  const got = steps.map(at);
  check("the hat's eight steps from Up, clockwise", got.join() === "Up,Up-Right,Right,Down-Right,Down,Down-Left,Left,Up-Left", got.join());
  gp.axes[9] = 1.2857;
  check("...and back to the centre at rest", direction(gp, st).name === "");
}
// presses counted once, released seen, directions marked
{
  const gp = pad({ axes: [0, -1], pressed: [3] }), st = newState(gp);
  let r = read(gp, st);
  check("a press counted on the reading it starts", r.pressed.join() === "3" && st.counts[3] === 1 && r.dir.name === "Up" && r.turned);
  r = read(gp, st);
  check("held: not counted again, and the direction isn't new", r.pressed.length === 0 && st.counts[3] === 1 && !r.turned);
  gp.buttons[3].pressed = false; gp.axes[0] = 1;
  r = read(gp, st);
  check("let go: released, and a new direction marked seen", r.released.join() === "3" && st.seen.has("Up") && st.seen.has("Up-Right"), [...st.seen].join());
  check("the eight directions, as the test page shows them", DIRECTIONS.length === 8 && new Set(DIRECTIONS).size === 8);
}
// known pads (gamepads.json)
{
  const file = JSON.parse(fs.readFileSync(path.join(HERE, "gamepads.json"), "utf8"));
  const k = knownPad("Made-up pad (Vendor: 16D0 Product: 0EC4)", file.pads);
  check("gamepads.json: the Picade Player X found by its USB ids (case ignored)", !!k && k.name === "Picade Player X");
  check("...another pad isn't", knownPad("Xbox 360 Controller (XInput STANDARD GAMEPAD)", file.pads) === null);
  check("a button's name: the known pad's, else its number", buttonName(2, { name: "x", match: ["a"], buttons: { "2": "top-left red" } }) === "top-left red"
    && buttonName(5, k) === "5" && buttonName(1, null) === "1");
  check("gamepads.json: every pad has a name, match texts and buttons by number",
    file.pads.every((/** @type {any} */ p) => typeof p.name === "string" && Array.isArray(p.match) && p.match.length
      && typeof p.buttons === "object" && Object.keys(p.buttons).every(n => /^\d+$/.test(n))));
}

// ---- the pad driving a robot (js/paddrive.js, proposal 0100 step 3; Hazard Log M5, M11)
{
  const moves = { forward_walk: { code: "W", role: "forward" }, backward_walk: { code: "S", role: "backward" },
    left_turn: { code: "A", role: "turn" }, right_turn: { code: "D", role: "turn" }, left_shift: { code: "Q", role: "strafe" },
    right_shift: { code: "E", role: "strafe" }, standard_pose: { code: "P", role: "rest" }, get_up: { code: "U", role: "recover" } };
  const b = defaults(moves, 12);
  check("defaults: up/down the walks, left/right the turns, shoulders the side steps, the last button ALL OFF",
    b.up === "W" && b.down === "S" && b.left === "A" && b.right === "D" && b.buttons["4"] === "Q" && b.buttons["5"] === "E" && b.allOff === 11, JSON.stringify(b));
  check("...the rest of the move pad on the other buttons, never on ALL OFF's",
    Object.values(b.buttons).includes("P") && Object.values(b.buttons).includes("U") && !("11" in b.buttons));
  check("a diagonal: up and down win", dirLetter(b, { x: -1, y: -1 }) === "W" && dirLetter(b, { x: 1, y: 0 }) === "D" && dirLetter(b, { x: 0, y: 0 }) === "");
  check("who it drives: a humanoid and the demo robots; a car not yet; a flying robot never by default",
    padWhy("humanoid", false, "yes") === "" && padWhy("car", true, "later") === "" && /isn't driven/.test(padWhy("car", false, "later"))
    && /never/.test(padWhy("quadcopter", true, "never")) && /doesn't know|isn't a kind/.test(padWhy("boat", true)));
  check("armed only once the four directions and the ALL OFF button were seen",
    !armed(new Set(["Up", "Down", "Left"]), true) && !armed(new Set(["Up", "Down", "Left", "Right"]), false) && armed(new Set(["Up", "Down", "Left", "Right"]), true));

  const sent = /** @type {string[]} */ ([]); let stops = 0, answer = () => {};
  const d = padDriver({ send: l => { sent.push(l); return new Promise(r => { answer = () => r(true); }); }, stop: () => { stops++; } });
  const held = { pressed: /** @type {number[]} */ ([]), dir: { x: 0, y: -1 } };
  const tick = () => new Promise(r => setTimeout(r, 0));
  check("a held direction sends its move", d.step(b, held) === "W" && sent.join() === "W");
  for (let i = 0; i < 50; i++) d.step(b, held);
  check("...and nothing more while the robot hasn't answered (fifty readings, one move)", sent.length === 1 && d.waiting);
  answer(); await tick();
  check("...again once it has answered", d.step(b, held) === "W" && sent.length === 2);
  check("ALL OFF at once, even part-way through a move", d.step(b, { pressed: [11], dir: { x: 0, y: -1 } }) === "all off" && stops === 1);
  answer(); await tick();
  d.lost();
  check("the pad gone (or the page hidden): nothing more is sent", d.step(b, held) === "" && sent.length === 2);
  check("...but its ALL OFF still stops", d.step(b, { pressed: [11], dir: { x: 0, y: 0 } }) === "all off" && stops === 2);
  d.back();
  check("a button's move", d.step(b, { pressed: [4], dir: { x: 0, y: 0 } }) === "Q");
  answer(); await tick();
  check("...let go: nothing is sent", d.step(b, { pressed: [], dir: { x: 0, y: 0 } }) === "" && sent.join() === "W,W,Q", sent.join());
}

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

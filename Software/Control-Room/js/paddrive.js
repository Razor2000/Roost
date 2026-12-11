// @ts-check
// The Robot Control Room: a gamepad driving the robot on Control's Drive part (proposal 0100, step 3). This module
// decides; js/control.js reads the pad (js/gamepad.js) and passes each reading in. No browser parts, so
// test_gamepad.mjs drives it with a made-up pad and a made-up robot.
//
// THE RULES (Hazard Log M5 and M11):
//  - One button is always ALL OFF, and can't be given anything else; it's acted on at once, even part-way through a move.
//  - A held direction sends its move again only once the robot has answered the last one (the reply the move pad's
//    buttons already wait for), never on a timer, so a held stick can't queue moves faster than the robot makes them.
//  - Letting go sends nothing more; the move in progress finishes. The pad unplugged or the page hidden: the same, and
//    the page says so. ALL OFF isn't sent by itself: on a humanoid it drops the robot (the maintainer, 2026-12-01).
//  - The pad drives nothing until it has been seen to press its four directions and its ALL OFF button (armed), once
//    per pad, kept in the browser by its caller.
//  - Humanoids and the demo robots only, for now; a flying robot never by default.

/** A move as the profile gives it (app.py moves_json): its letter and role. @typedef {{code: string, role: string}} Move */
/** What each part of the pad sends: a letter per direction, per button, and the ALL OFF button.
 *  @typedef {{up: string, down: string, left: string, right: string, buttons: Record<string, string>, allOff: number}} Binding */

/** Can a pad drive this robot (yet)? "" if so, else why not. Its kind's "gamepad" (Software/kinds.json, proposal 0119)
 *  says: "yes"; "later", only its demo robots for now; "never", not by default (a flying robot).
 *  @param {string} kind the profile's kind @param {boolean} example a demo robot @param {string} [policy] its kind's "gamepad" */
export function padWhy(kind, example, policy) {
  if (policy === "never") return `a ${kind || "robot of this kind"} is never driven by a gamepad by default`;
  if (policy === "yes" || (policy === "later" && example)) return "";
  if (!policy) return `a ${kind || "robot of this kind"} isn't a kind the Control Room knows (Software/kinds.json)`;
  return `a ${kind || "robot of this kind"} isn't driven by a gamepad yet (its demo robots first: proposal 0100)`;
}

/** The defaults from a robot's moves: up and down the forward and backward moves, left and right the turns, the
 *  shoulder buttons (4 and 5) the side steps, the rest of the move pad on the other buttons in order, and the last
 *  button ALL OFF. @param {Record<string, Move>} moves by name @param {number} nButtons @returns {Binding} */
export function defaults(moves, nButtons) {
  const list = Object.entries(moves).filter(([, m]) => m.code);
  const side = (/** @type {string} */ role, /** @type {string} */ way) =>
    (list.find(([n, m]) => m.role === role && n.toLowerCase().includes(way)) || [])[1]?.code || "";
  const first = (/** @type {string} */ role) => (list.find(([, m]) => m.role === role) || [])[1]?.code || "";
  const b = /** @type {Binding} */ ({ up: first("forward"), down: first("backward"), left: side("turn", "left"),
    right: side("turn", "right"), buttons: {}, allOff: Math.max(0, nButtons - 1) });
  const strafeL = side("strafe", "left"), strafeR = side("strafe", "right");
  if (strafeL && nButtons > 4) b.buttons["4"] = strafeL;
  if (strafeR && nButtons > 5) b.buttons["5"] = strafeR;
  const used = new Set([b.up, b.down, b.left, b.right, strafeL, strafeR]);
  const rest = list.map(([, m]) => m.code).filter(c => !used.has(c) && !["takeoff", "land"].includes(/** @type {any} */ (list.find(([, m]) => m.code === c) || [])[1]?.role));
  for (let i = 0; i < nButtons && rest.length; i++)
    if (i !== b.allOff && !(String(i) in b.buttons)) b.buttons[String(i)] = /** @type {string} */ (rest.shift());
  return b;
}

/** A direction's letter: up and down win over left and right on a diagonal. @param {Binding} b @param {{x: number, y: number}} d */
export const dirLetter = (b, d) => d.y < 0 ? b.up : d.y > 0 ? b.down : d.x < 0 ? b.left : d.x > 0 ? b.right : "";

/** Has a pad been seen to press what arms it? @param {Set<string>} seen directions seen @param {boolean} allOffSeen */
export const armed = (seen, allOffSeen) => ["Up", "Down", "Left", "Right"].every(n => seen.has(n)) && allOffSeen;

/** The driver. send(letter) resolves once the robot has answered (or failed); stop() is ALL OFF.
 * @param {{send: (letter: string) => Promise<any>, stop: () => any}} robot */
export function padDriver(robot) {
  let waiting = false, gone = false;
  return {
    /** Waiting for the robot's answer to the last move? */
    get waiting() { return waiting; },
    /** One reading of the pad. @param {Binding} b @param {{pressed: number[], dir: {x: number, y: number}}} r
     *  @returns {string} what it did: "all off", a letter sent, or "" */
    step(b, r) {
      if (r.pressed.includes(b.allOff)) { robot.stop(); return "all off"; }   // at once, even part-way through a move
      if (gone || waiting) return "";
      const button = r.pressed.map(i => b.buttons[String(i)]).find(Boolean);
      const letter = button || dirLetter(b, r.dir);
      if (!letter) return "";
      waiting = true;
      Promise.resolve(robot.send(letter)).catch(() => {}).finally(() => { waiting = false; });
      return letter;
    },
    /** The pad unplugged or the page hidden: nothing more is sent until it's back (step() with a reading again after back()). */
    lost() { gone = true; },
    back() { gone = false; },
    get gone() { return gone; },
  };
}

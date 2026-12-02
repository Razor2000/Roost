// @ts-check
// The Robot Control Room's shared choices, in one place (proposal 0075, Decision 0048).
//
// The tabs share a few CHOICES: the robot and its variant, Sim or Real, the arena, the demo robot's
// stage, the run and look-around, the open tab. They live here, and every tab reads and hears about
// them the same way:
//
//     import { state } from "./state.js";
//     state.get().robot.folder            // read: what's chosen now
//     state.set({ link: "demo" });        // change: one or several choices at once
//     state.on("robot", r => redraw(r));  // hear: called with the new value whenever it changes
//
// Five rules (what to keep to, and why):
//  1. Only set() changes a choice, and a choice is a value: set({ robot: {...r} }), never
//     state.get().robot.variant = x. get() returns a frozen copy, so editing it in place throws
//     (in strict mode, which modules are) instead of quietly working on a copy nobody hears about.
//  2. Listeners hear after the whole change. set({ robot, variant }) changes both, THEN calls the
//     robot and variant listeners, so none of them sees a new robot with the old variant.
//  3. Nothing is heard when nothing changed (the same value as before, compared by what's in it, not
//     by identity), so a redraw that sets the choice it was just told can't start a loop.
//  4. What's remembered is listed once (REMEMBERED below), kept in localStorage through the "rcr."
//     helpers in util.js, and read once, when this module starts. Storage missing or blocked (a
//     private window) is fine: the choices just aren't remembered (Coding-Standards.md).
//  5. Things that happen are not choices. A letter sent to the robot, a file saved on disk, are
//     events, not state, and stay events; this module holds only what is chosen now.
//
// No browser parts at import time, so Node can import and test it (test_state.mjs).
import { recall, remember } from "./util.js";

/** The robot chosen: its profile file, folder (at the top of the repository: "" for a profile of your own), name,
 *  profile (its JSON), rb (its folder's robot.json, or null), probe (its index entry's "probe"), wiring (which
 *  channel and port each part is on). @typedef {{file: string, folder: string, name: string, profile: any, rb: any, probe: any, wiring: any}} Robot */
/** The robot's variant: its id and name, whether it has an add-on whose part isn't chosen yet, and the links its live ports
 *  give (null: not known; Software/robots.py links()). @typedef {{id: string, name: string, partNotChosen: boolean, links: string[] | null, linksWhy: string}} Variant */
/** Every choice (the state's one shape: a misspelt choice is a type error, and set() throws on one at run time).
 *  link: "demo" (Sim) or "serial" (Real). summary: the robot's summary for its variant (/api/robot), or null until fetched.
 *  connected: whether the link is open. arena: the arena's file; stage: the demo robot's stage (variant); run: the Map page's mode
 *  ("" is map, "route", "find"); look: look-around degrees, "0" or "30"; tab: the open tab's id.
 *  @typedef {{robot: Robot, variant: Variant, link: "demo" | "serial", summary: any, connected: boolean,
 *             arena: string, stage: string, run: string, look: string, tab: string}} State */
/** @typedef {keyof State} Choice */

/** @returns {State} */
const defaults = () => ({
  robot: { file: "", folder: "", name: "", profile: null, rb: null, probe: {}, wiring: null },   // none until the list is read (roost.json's default)
  variant: { id: "", name: "", partNotChosen: false, links: null, linksWhy: "" },
  link: "demo", summary: null, connected: false, arena: "", stage: "", run: "", look: "0", tab: "home",
});

/** The choices kept across a reload, and nothing else (rule 4). key: the name under "rcr." in localStorage (the
 *  names the pickers have always used); save: what's written; load: the choice from what was written, or undefined
 *  when it isn't usable. The variant isn't kept: nothing keeps it today (the project page opens on the robot's main one).
 *  @type {{[K in Choice]?: {key: string, save: (v: State[K]) => any, load: (v: any, now: State) => State[K] | undefined}}} */
const REMEMBERED = {
  robot: { key: "robotSel", save: r => r.file, load: (v, now) => typeof v === "string" && v ? { ...now.robot, file: v } : undefined },
  link: { key: "linkSel", save: v => v, load: v => v === "demo" || v === "serial" ? v : undefined },
  arena: { key: "arenaSel", save: v => v, load: v => typeof v === "string" ? v : undefined },
  stage: { key: "stageSel", save: v => v, load: v => typeof v === "string" ? v : undefined },
  run: { key: "modeSel", save: v => v, load: v => typeof v === "string" ? v : undefined },
  look: { key: "lookSel", save: v => v, load: v => typeof v === "string" ? v : undefined },
  tab: { key: "tab", save: v => v, load: v => typeof v === "string" && v ? v : undefined },
};

/** A copy of a value, frozen all the way down (plain objects and arrays; anything else is kept as it is). @param {any} v @returns {any} */
function frozenCopy(v) {
  if (Array.isArray(v)) return Object.freeze(v.map(frozenCopy));
  if (v && typeof v === "object" && Object.getPrototypeOf(v) === Object.prototype)
    return Object.freeze(Object.fromEntries(Object.entries(v).map(([k, x]) => [k, frozenCopy(x)])));
  return v;
}
/** The same by what's in them. @param {any} a @param {any} b @returns {boolean} */
function same(a, b) {
  if (a === b) return true;
  if (!a || !b || typeof a !== "object" || typeof b !== "object" || Array.isArray(a) !== Array.isArray(b)) return false;
  const ka = Object.keys(a), kb = Object.keys(b);
  return ka.length === kb.length && ka.every(k => Object.prototype.hasOwnProperty.call(b, k) && same(a[k], b[k]));
}
/** What tabs.js has always written for the tab: the bare id, not JSON. @returns {any} */
function rawTab() {
  try { return localStorage.getItem("rcr.tab"); } catch (e) { return null; }
}

/** A state of its own (the app has one, `state`; the test makes more). Reads what's remembered once, now. */
export function createState() {
  /** @type {State} */
  let now = defaults();
  for (const [name, r] of Object.entries(REMEMBERED)) {
    let v = r.load(recall(r.key), now);
    if (v === undefined && name === "tab") v = r.load(rawTab(), now);
    if (v !== undefined) now = { ...now, [name]: v };
  }
  now = frozenCopy(now);
  /** @type {{[name: string]: Set<(value: any) => void>}} */
  const listeners = {};
  return {
    /** What's chosen now: a frozen copy (editing it throws). @returns {Readonly<State>} */
    get: () => now,
    /** Change one or several choices at once; listeners are called afterwards, once each, only for those that changed.
     *  @param {Partial<State>} changes */
    set(changes) {
      const known = defaults();
      const changed = /** @type {Choice[]} */ ([]);
      let next = { ...now };
      for (const [name, v] of Object.entries(changes)) {
        if (!(name in known)) throw new Error(`state.set: "${name}" is not a choice`);
        if (same(now[/** @type {Choice} */ (name)], v)) continue;
        next = { ...next, [name]: frozenCopy(v) };
        changed.push(/** @type {Choice} */ (name));
      }
      if (!changed.length) return;
      now = Object.freeze(next);
      for (const name of changed) {
        const r = /** @type {any} */ (REMEMBERED)[name];
        if (r) remember(r.key, r.save(now[name]));
      }
      for (const name of changed) {
        for (const fn of [...(listeners[name] || [])]) {
          try { fn(now[name]); } catch (e) { console.error(`state.on("${name}"):`, e); }   // one listener's fault doesn't stop the others
        }
      }
    },
    /** Hear a choice change: fn(newValue). Returns a function that stops listening.
     *  @template {Choice} K @param {K} name @param {(value: State[K]) => void} fn @returns {() => void} */
    on(name, fn) {
      (listeners[name] = listeners[name] || new Set()).add(fn);
      return () => { listeners[name].delete(fn); };
    },
  };
}

export const state = createState();

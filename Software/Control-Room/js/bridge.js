// @ts-check
// The Robot Control Room: one way for the pages in iframes to get the choices they need from js/state.js
// (proposal 0075, step 5). Those pages (the probe, the 3D model viewer, the camera page, the simulation player) also open
// on their own, so each reads its address first (?robot=..., ?variant=...) and works without the app. Inside the app, a
// page that wants the choices live says {roost: "ready"} once it listens; the app then sends it {roost: {...}} with what
// it needs, and again whenever one of those choices changes. Today the probe is the one page that listens (for its
// robot's wiring); the others are given their choices in their address and opened again when they change (js/tabs.js).
//
// Things that happen are not choices (js/state.js, rule 5): a pose told to the model, a move to play, a reading from the
// probe keep their own messages.
import { state } from "./state.js";

/** @typedef {import("./state.js").State} State */
/** @typedef {import("./state.js").Choice} Choice */

/** Send a page in an iframe its choices: when it says it's ready, and whenever one of `choices` changes.
 * @param {() => Window | null | undefined} win the frame's window (looked up each time: a frame opened again is a new one)
 * @param {Choice[]} choices the choices it follows
 * @param {(s: Readonly<State>) => any} pick what it's sent, from the choices now
 * @returns {() => void} send it now (after a change the state doesn't hold, if any) */
export function bridge(win, choices, pick) {
  const send = () => {
    const w = win();
    if (w) w.postMessage({ roost: pick(state.get()) }, location.origin);
  };
  for (const c of choices) state.on(c, send);
  window.addEventListener("message", e => {
    if (e.origin === location.origin && e.source === win() && e.data && e.data.roost === "ready") send();
  });
  return send;
}

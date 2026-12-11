// @ts-check
// The kinds of robot (Software/kinds.json, proposal 0119, part A): each kind's folder, what its size is, its
// gamepad policy and its figure in the 3D arena, read from the same file the engines read (Software/kinds.py), so
// the page keeps no copy of its own. Fetched once as a plain file (it works on the hosted copy too).
//
//   await loadKinds();                 // before anything reads it (main.js and the Add a robot page start it)
//   kinds()                            // {humanoid: {folder: "Humanoid", ...}, ...}, {} until loaded
import { fetchJsonc } from "./jsonc.js";

/** One kind's entry (Software/kinds.json says each field).
 *  @typedef {{folder: string, size: {is: string}, gamepad: "yes" | "later" | "never",
 *             figure: {draw: string, colour: number[], says: string, eye_m: number, flies?: boolean}}} Kind */

/** @type {Record<string, Kind> | null} */
let got = null;
/** @type {Promise<Record<string, Kind>> | null} */
let loading = null;

/** Read Software/kinds.json (once). @param {string} [url] where it is from this page */
export function loadKinds(url = "../kinds.json") {
  if (!loading) loading = fetchJsonc(url).then(d => (got = d.kinds));
  return loading;
}
/** The kinds, once loaded ({} before). @returns {Record<string, Kind>} */
export const kinds = () => got || {};
/** Set them directly (the tests, which read the file themselves). @param {Record<string, Kind>} k */
export function setKinds(k) { got = k; loading = Promise.resolve(k); }

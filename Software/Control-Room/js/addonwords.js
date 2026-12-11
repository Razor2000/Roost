// @ts-check
// The add-on words (Software/Addons/types.json, proposal 0119 part C): every type an add-on may be, every word for
// what it gives, and the signs a variant may show its steps by, read from the same file the engines read
// (Software/addons.py WORDS), so the page keeps no copy of its own. Fetched once as a plain file (it works on the
// hosted copy too).
//
//   await loadWords();          // before anything reads them (the Add an add-on page, the project page)
//   types(), gives()            // ["distance", ...], in the file's order; [] until loaded
//   signs()                     // {beeps: {pc, says, seen_by}, ...}
import { fetchJsonc } from "./jsonc.js";

/** @typedef {{types: Record<string, {about: string}>, gives: Record<string, Record<string, any>>,
 *             signs: Record<string, {pc: string, says: string, seen_by: string}>}} Words */

/** @type {Words | null} */
let got = null;
/** @type {Promise<Words> | null} */
let loading = null;

/** Read Software/Addons/types.json (once). @param {string} [url] where it is from this page */
export function loadWords(url = "../Addons/types.json") {
  if (!loading) loading = fetchJsonc(url).then(d => (got = d));
  return loading;
}
/** The types, in order. @returns {string[]} */
export const types = () => Object.keys((got && got.types) || {});
/** What an add-on may give, in order. @returns {string[]} */
export const gives = () => Object.keys((got && got.gives) || {});
/** The signs. @returns {Words["signs"]} */
export const signs = () => (got && got.signs) || {};
/** Set them directly (the tests, which read the file themselves). @param {Words} w */
export function setWords(w) { got = w; loading = Promise.resolve(w); }

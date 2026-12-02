// @ts-check
// The Robot Control Room: small helpers every module uses.
import { parseJsonc } from "./jsonc.js";   // profiles may carry // comments
import { state } from "./state.js";               // the robot chosen and its variant (proposal 0075)

/** An element by its id. @param {string} id @returns {any} */
export const $ = id => document.getElementById(id);
/** Every element matching a selector. @param {string} sel @param {ParentNode} [root] @returns {any[]} */
export const $$ = (sel, root) => [...(root || document).querySelectorAll(sel)];
export const MAPPING = "../Mapping/";
export const RNMAP_FILES = ["__init__.py", "sim.py", "mapper.py", "explorer.py", "score.py", "png.py", "protocol.py", "profile.py"];
// Software/Mapping files beside them (fits.json: what the demo robot is fitted with, by variant, from make_fits.py)
export const MAPPING_FILES = ["run_robot.py", "fits.json"];
// Software/ files the Python above imports (jsonc: JSON files with // comments, Decision 0029)
export const SHARED = "../";
export const SHARED_FILES = ["jsonc.py", "sensors.json"];
// Software/Links/ (proposal 0041): the loader and the simulated robot's transport, which run_robot.py (the demo
// robot) finds at ../Links from where it sits: written to /Links/ in Pyodide's file system
export const LINKS = "../Links/";
export const LINKS_FILES = ["links.py", "transports/sim.py", "dialects/letters.py"];
// The robot chosen and its variant live in js/state.js (proposal 0075): state.get().robot (its profile file,
// folder at the top of the repository: "" for a profile of your own, name, profile, robot.json, probe, wiring)
// and state.get().variant. The helpers below read it.
/** A robot's variant's drawing from serve.py (GET /api/body: its own, or composed from the drawing it was made from and
 *  its add-ons' parts, Software/body.py drawing(), proposal 0049); undefined without serve.py (the hosted copy), when
 *  the page reads the files itself. @param {string} robot @param {string} variant @returns {Promise<any>} */
export async function variantDrawing(robot, variant) {
  try {
    const r = await fetch(`/api/body?robot=${encodeURIComponent(robot)}&variant=${encodeURIComponent(variant || "")}`, { cache: "no-store" });
    if (r.ok) return (await r.json()).drawing;
  } catch (e) {}
  return undefined;
}
/** The chosen robot's folder as a URL from this page ("" when it has none). */
export const robotDir = () => state.get().robot.folder ? "../../" + state.get().robot.folder + "/" : "";
/** Is the chosen robot an example (its robot.json says "example": true), or a profile of your own with no folder? */
export const isExample = () => !state.get().robot.folder || !!(state.get().robot.rb && state.get().robot.rb.example);
/** What a tab says when the chosen robot is an example or has no folder. @param {string} what e.g. "programs" */
export const noFolder = what => `<p class="muted"><b>${esc(state.get().robot.name)}</b> is ${state.get().robot.folder ? "an example" : "a profile of your own"} for mapping, not a
  real robot, so no ${what}. Its moves are on Control's Drive part, and it maps on the Map tab with the demo robot.</p>`;
/** Does this profile (its JSON text) map? A profile with "maps": false (an arm; a car whose
 *  control isn't built yet) is listed with its folder, but never mapped, connected for mapping or
 *  flown through an arena (Software/Mapping/rnmap/profile.py). @param {string} text */
export function mapsRobot(text) {
  try { return parseJsonc(text).maps !== false; } catch (e) { return true; }
}
/** What Control and Map say for a robot that doesn't map. @param {string} name */
export const noMapping = name => `${name} doesn't map (its profile says "maps": false): it has no moves for Drive (Control) `
  + "or the explorer yet, and it can't be connected here until its driver exists. Its folder's pages (Control's Probe part, Program's firmware record) work.";
export const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
/** The project on GitHub, for the header logo's link (published 2026-12-02; "" would show the logo
 * without a link). */
export const REPO_URL = "https://github.com/Razor2000/Roost";

// ---------------------------------------------------------------- the keyboard
/** Clickable rows or headers (not buttons) work from the keyboard too: Tab reaches each, Enter or
 *  Space presses it. If pressing redraws the table, the same row (by its first data- attribute) keeps the focus.
 * @param {Iterable<HTMLElement>} els */
export function keyboardClick(els) {
  for (const e of els) {
    e.tabIndex = 0;
    e.onkeydown = ev => {
      if ((ev.key !== "Enter" && ev.key !== " ") || ev.target !== e) return;
      ev.preventDefault();
      const attr = [...e.attributes].find(a => a.name.startsWith("data-"));
      e.click();
      if (attr) requestAnimationFrame(() => {
        if (document.contains(e)) return;
        /** @type {HTMLElement | null} */ (document.querySelector(`${e.tagName}[${attr.name}="${CSS.escape(attr.value)}"]`))?.focus();
      });
    };
  }
}

// ---------------------------------------------------------------- choices kept across a reload
// A convenience (Coding-Standards.md): the page works the same when storage is blocked or empty.
/** A choice remembered in this browser, or null. @param {string} key */
export function recall(key) {
  try { const v = localStorage.getItem("rcr." + key); return v === null ? null : JSON.parse(v); } catch (e) { return null; }
}
/** Remember a choice in this browser. @param {string} key @param {any} value */
export function remember(key, value) {
  try { localStorage.setItem("rcr." + key, JSON.stringify(value)); } catch (e) {}
}
/** A <select> as a view of one of the choices in js/state.js (proposal 0075): picking in it sets the choice, and the
 *  choice changed anywhere else is shown in it (no fake "change" event: whoever needs the choice listens to the state).
 *  @param {HTMLSelectElement} sel @param {"arena" | "stage" | "run" | "look"} choice */
export function pickerOf(sel, choice) {
  sel.addEventListener("change", () => state.set(/** @type {any} */ ({ [choice]: sel.value })));
  const show = (/** @type {string} */ v) => { if (sel.value !== v) pickIfThere(sel, v); };
  state.on(choice, show);
  show(state.get()[choice]);
}
/** Set a <select> to a remembered value, if it's still one of its options. @param {HTMLSelectElement} sel @param {any} v */
export function pickIfThere(sel, v) {
  if (v !== null && v !== undefined && [...sel.options].some(o => o.value === v && !o.disabled)) sel.value = v;
}

// ---------------------------------------------------------------- waiting
// Anything the page waits for (Python loading, a file, the robot's reply, the server) goes
// through waitFor: the top bar shows a spinner and what it's waiting for, from 200 ms on (so a
// quick wait doesn't flicker), until it's done.
/** @type {Map<number, string>} */
const waits = new Map();
let waitId = 0;
function showWaits() {
  const el = $("waitPill");
  if (!el) return;
  const labels = [...new Set(waits.values())];
  el.hidden = !labels.length;
  el.innerHTML = labels.length ? `<span class="spinner"></span> ${esc(labels.join(" · "))}` : "";
  el.title = labels.join("\n");
}
/** Wait for something, showing it in the top bar. @template T
 * @param {string} label e.g. "Reading the programs" @param {Promise<T> | (() => Promise<T>)} work @returns {Promise<T>} */
export async function waitFor(label, work) {
  const id = ++waitId;
  const t = setTimeout(() => { waits.set(id, label); showWaits(); }, 200);
  try { return await (typeof work === "function" ? work() : work); }
  finally { clearTimeout(t); if (waits.delete(id)) showWaits(); }
}
// A button that starts something taking time (a request to the server, a reply from the robot,
// Python) can't be pressed again until it's done: it shows a spinner and ignores presses
// (Coding-Standards.md, "Buttons"). Stop buttons are never made busy: they must always work.
/** Do the work with the button busy; a press while it's busy is ignored. @template T
 * @param {HTMLElement} b @param {() => T | Promise<T>} work @returns {Promise<T | undefined>} */
export async function press(b, work) {
  if (b.classList.contains("busy")) return undefined;
  b.classList.add("busy"); b.setAttribute("aria-busy", "true");
  try { return await work(); }
  finally { b.classList.remove("busy"); b.removeAttribute("aria-busy"); }
}
/** Set a button's click to the work, done with press. @param {HTMLElement | null} b @param {() => any} work */
export function onPress(b, work) { if (b) b.onclick = () => press(b, work); }
/** A block saying what it's waiting for, with a spinner. @param {string} text */
export const loadingHTML = text => `<div class="loading">${esc(text)}</div>`;
/** Give the page a moment to draw (a spinner) before Python works without a break. */
export const breathe = () => new Promise(r => setTimeout(r, 30));
/** Load a page into a frame, with a spinner over it until it has loaded. @param {any} fr @param {string} src @param {string} [what] */
export function loadFrame(fr, src, what) {
  fr.src = src;
  const box = fr.parentElement;
  box.classList.add("framewait");
  let sp = /** @type {HTMLElement | null} */ (box.querySelector(`.loading[data-for="${fr.id || "frame"}"]`));
  if (!sp) { sp = document.createElement("div"); sp.className = "loading"; sp.dataset.for = fr.id || "frame"; box.appendChild(sp); }
  sp.textContent = "Opening " + (what || "the page") + "…";
  sp.hidden = fr.style.display === "none";
  const done = () => { sp.remove(); fr.removeEventListener("load", done); };
  fr.addEventListener("load", done);
  waitFor("Opening " + (what || "the page"), new Promise(r => { fr.addEventListener("load", r, { once: true }); setTimeout(r, 30000); }));
}

// ---------------------------------------------------------------- logging
/** A line in Control's Drive part's log. @param {string} text @param {string} [kind] "out" or "err" */
export function log(text, kind) {
  const el = $("log"), line = document.createElement("div");
  line.textContent = text;
  if (kind === "out") line.style.color = "var(--accent)";
  if (kind === "err") line.style.color = "var(--bad)";
  el.appendChild(line);
  while (el.childNodes.length > 400) el.removeChild(el.firstChild);
  el.scrollTop = el.scrollHeight;
}

/** Text made safe to put into HTML. @param {unknown} s */
export const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

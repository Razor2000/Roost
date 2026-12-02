// @ts-check
// The Robot Control Room: are the saved simulation results up to date? Asks serve.py
// (GET /api/freshness: Software/Mapping/freshness.py) and queues them again (POST /api/batch/rerun).
// A hosted copy has no serve.py: then nothing is shown, and the tables are as saved.
import { $, esc } from "./util.js";

/** One saved result: an experiment's table, an arena's table, a robot's physics results or its player data.
 * @typedef {{kind: "experiment" | "arena" | "moves" | "player", name: string, label: string, state: "current" | "stale" | "untracked" | "none",
 *   reasons: string[], runs: number, to_compute: number, queued: boolean, written?: string, arenas?: string[], robots?: string[],
 *   stale_rows?: string[], stale?: Record<string, string[]>}} Fresh */
/** @typedef {{items: Fresh[], out_of_date: number}} Freshness */

/** @type {Freshness | null} */
let cache = null;
let at = 0;

/** Every saved result's state (asked again after 10 s, or at once with force). Null without serve.py.
 * @param {boolean} [force] @returns {Promise<Freshness | null>} */
export async function freshness(force) {
  if (!force && Date.now() - at < 10000) return cache;
  try {
    const r = await fetch("/api/freshness" + (force ? "?force=1" : ""), { cache: "no-store" });
    cache = r.ok ? await r.json() : null;
  } catch (e) { cache = null; }
  at = Date.now();
  showCount(cache ? cache.out_of_date : 0);
  return cache;
}

/** @param {Freshness | null} f @param {string} kind @param {string} name */
export const find = (f, kind, name) => f ? f.items.find(i => i.kind === kind && i.name === name) : undefined;
/** Out of date, or saved before results recorded what they were made from. @param {Fresh | undefined} i */
export const isOut = i => !!i && (i.state === "stale" || i.state === "untracked");

/** A small badge for a saved result. @param {Fresh | undefined} i */
export function badge(i) {
  if (!i) return "";
  if (i.queued) return '<span class="tag" title="Queued to run again">queued</span>';
  if (i.state === "current") return '<span class="tag ok" title="Nothing it was made from has changed">up to date</span>';
  if (i.state === "none") return '<span class="tag">not run</span>';
  return `<span class="tag warn" title="${esc(i.reasons.join("; "))}">${i.state === "stale" ? "out of date" : "not tracked"}</span>`;
}

/** @param {string} path @param {RequestInit} [init] @returns {Promise<string>} the server's message */
async function post(path, init) {
  const r = await fetch(path, { method: "POST", ...init });
  const d = await r.json().catch(() => ({ error: r.statusText }));
  if (!r.ok) throw new Error(d.error || r.statusText);
  return d.ok || "";
}

/** Queue a saved result again and start the queue (only what changed is worked out).
 * @param {string} kind @param {string} name */
export async function rerun(kind, name) {
  const msg = await post(`/api/batch/rerun?kind=${encodeURIComponent(kind)}&name=${encodeURIComponent(name)}&start=1`);
  await freshness(true);
  return msg;
}

/** Check one move again on every variant in the physics simulation, and start the queue.
 * @param {string} robot @param {string} move */
export async function recheckMove(robot, move) {
  const msg = await post(`/api/batch/moves?note=${encodeURIComponent("recheck " + move)}`,
    { headers: { "Content-Type": "application/json" }, body: JSON.stringify({ robot, moves: [move], variants: [] }) });
  await post("/api/batch/start");
  await freshness(true);
  return msg + "; started";
}

/** The tab bar's "⚠ N out of date", which opens the Experiments tab. @param {number} n */
function showCount(n) {
  const b = $("staleLink");
  if (!b) return;
  b.hidden = !n;
  b.textContent = `⚠ ${n} out of date`;
  b.title = `${n} saved simulation result${n === 1 ? " is" : "s are"} out of date: the Experiments tab lists them, with ↻ Rerun`;
}
// the Experiments page (in its frame) says how many when it redraws
window.addEventListener("message", e => {
  if (e.origin === location.origin && e.data && typeof e.data.outOfDate === "number") showCount(e.data.outOfDate);
});
freshness(true);
setInterval(() => freshness(true), 60000);

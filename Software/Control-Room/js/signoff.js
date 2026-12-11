// @ts-check
// Stage 2's sign-off of the body drawing (proposal 0061; Decision 0056): the checklist the project
// page shows, and what it writes. Each joint in the drawing is ticked three times (it moved, it's the
// joint the drawing says, it went the way the drawing says) and each sensor twice (it answered, on the
// port the drawing says), against the probe's answers or the show-me probe's film (RoboNova proposal
// 0076). When every tick is in, the sign-off is written into the variant's drawing as measured,
// "channels": how and when ("probe, 2026-11-27", or "show-me, <the film>, 2026-11-27"), through
// serve.py's /api/body. Its Sim readiness steps, The body drawing and its servo setup, are then met
// (js/readiness.js), and with them what stage 2 leaves: its status is worked out from them (js/stages.js).
// The ticks themselves aren't saved: only the sign-off is. Kept free of the page: test_signoff.mjs.

/** @typedef {{name: string, kind: "joint" | "sensor", where: string, way: string, checks: string[]}} Item */

const JOINTS = ["servo", "stepper"];
/** What's ticked for a joint, and for a sensor, in words. */
export const CHECKS = {
  joint: ["it moved", "it's the joint the drawing says", "it went the way the drawing says"],
  sensor: ["it answered", "on the port the drawing says"],
};
/** How the drawing was checked: the probe (a robot that talks back) or the show-me film (one that doesn't). */
export const HOWS = { probe: "the probe's answers", "show-me": "the show-me probe's film" };

/** The checklist for a drawing: every joint and sensor, in the drawing's order, with where it's
 *  plugged in and which way + turns it. @param {any} body @returns {Item[]} */
export function signoffItems(body) {
  return Object.entries((body && body.parts) || {}).filter(([, p]) => JOINTS.includes(p.type) || p.type === "sensor").map(([name, p]) => {
    const joint = JOINTS.includes(p.type);
    return { name, kind: joint ? "joint" : "sensor",
      where: p.channel != null ? `channel ${p.channel}` : p.port != null ? `port ${p.port}` : "not plugged in, in the drawing",
      way: joint ? (p.axis ? `turns in ${String(p.axis).replace(/^-/, "")}${String(p.axis).startsWith("-") ? " (the other way)" : ""}` : "") : (p.points ? `points ${p.points}` : ""),
      checks: joint ? CHECKS.joint : CHECKS.sensor };
  });
}

/** A tick's key. @param {string} item @param {number} i the check's place */
export const tickKey = (item, i) => `${item}|${i}`;

/** Every tick in? @param {Item[]} items @param {Set<string>} ticks */
export const allTicked = (items, ticks) => items.length > 0 && items.every(it => it.checks.every((_, i) => ticks.has(tickKey(it.name, i))));

/** How many are left to tick. @param {Item[]} items @param {Set<string>} ticks */
export const left = (items, ticks) => items.reduce((n, it) => n + it.checks.filter((_, i) => !ticks.has(tickKey(it.name, i))).length, 0);

/** The sign-off's source: how and when, naming the film for the show-me probe ("" if the film isn't
 *  named). @param {string} how "probe" or "show-me" @param {string} film @param {string} date YYYY-MM-DD */
export function signoffSource(how, film, date) {
  if (how === "show-me") return film.trim() ? `show-me, ${film.trim()}, ${date}` : "";
  return `probe, ${date}`;
}

/** The change /api/body takes for it, on one variant's drawing. @param {string} variant @param {string} source */
export const signoffChange = (variant, source) =>
  ({ variants: [variant], part: null, field: "channels", value: true, how: "measured", source });

// @ts-check
// A robot's variants as one file (proposal 0115): {about, mass_g, move_channels, main, variants: {id: {...}}}, as
// Software/robots.py file() gives it, made from robot.json's "variants" ({about, mass_g, move_channels, main, order})
// and one Variants/<Folder>/variant.json a variant. Every page reads a robot's variants through here: from serve.py
// (/api/robot/variants, which lists the folders), else, on the hosted copy (a web host can't list a folder), each id
// in robot.json's "order" from its folder: the one its "folders" names ({"robonova-1b": "RoboNova-1B"}: a hand-named
// one), else named as a new variant's folder is (folderName). A variant's own files sit beside its variant.json
// (its body.json: fetchOwnDrawing).
import { fetchJsonc } from "./jsonc.js";   // robot.json and variant.json may carry // comments

/** A variant's folder from its id: a capital at the start and after each "-" ("gyros-head" is "Gyros-Head");
 *  its id is the folder's name in small letters (Software/robots.py folder_name). @param {string} id */
export const folderName = id => id.split("-").map(p => p.charAt(0).toUpperCase() + p.slice(1)).join("-");

/** A variant's folder's name: robot.json "variants" "folders" names a hand-named one, else folderName (as
 *  Software/robots.py folder_of). @param {any} rbj its robot.json @param {string} id */
export const folderOf = (rbj, id) => ((((rbj && rbj.variants) || {}).folders || {})[id]) || folderName(id);

/** The variants as one file, from robot.json and each variant's variant.json by id ({id: variant}, as its folders
 *  hold them): in "order", then any other by id (as Software/robots.py file()). @param {any} rbj its robot.json
 *  @param {Record<string, any>} byId @returns {any} */
export function fromParts(rbj, byId) {
  const section = (rbj && rbj.variants) || {}, out = /** @type {any} */ ({}), order = section.order || [];
  for (const [k, v] of Object.entries(section)) if (k !== "order" && k !== "folders") out[k] = v;
  out.variants = {};
  for (const id of [...order, ...Object.keys(byId).filter(id => !order.includes(id)).sort()]) if (id in byId) out.variants[id] = byId[id];
  return out;
}

/** The variants as one file, from robot.json and a reader of each variant's variant.json (one that can't be read
 *  is left out). @param {any} rbj its robot.json @param {(id: string, folder: string) => Promise<any> | any} read
 *  @returns {Promise<any>} */
export async function assemble(rbj, read) {
  const byId = /** @type {Record<string, any>} */ ({});
  for (const id of ((rbj && rbj.variants) || {}).order || []) {
    try { byId[id] = await read(id, folderOf(rbj, id)); } catch (e) { /* not there: left out */ }
  }
  return fromParts(rbj, byId);
}

/** A robot's variants as one file. robot: its folder ("Humanoid/RoboNova1"); dir: its folder's URL, ending in "/";
 *  rbj: its robot.json if already read. @param {string} robot @param {string} dir @param {any} [rbj]
 *  @returns {Promise<any>} */
export async function fetchVariants(robot, dir, rbj) {
  try {
    const r = await fetch("/api/robot/variants?name=" + encodeURIComponent(robot), { cache: "no-store" });
    if (r.ok) return await r.json();
  } catch (e) { /* no serve.py: the hosted copy */ }
  const rb = rbj || await fetchJsonc(dir + "robot.json", { cache: "no-cache" });
  const top = dir + ((rb.paths && rb.paths.variants) || "Variants") + "/";
  return assemble(rb, (_, folder) => fetchJsonc(top + folder + "/variant.json", { cache: "no-cache" }));
}

/** A variant's own body drawing (Software/body.py own_file, proposal 0115), or null if it has none (not drawn yet: a
 *  page composes it through serve.py's /api/body): from serve.py when it's there, else the body.json in its folder;
 *  stock's, without one there, is robot.json's "paths": "body". robot: its folder; dir: its folder's URL, ending in
 *  "/"; rbj: its robot.json. @param {string} robot @param {string} dir @param {any} rbj @param {string} id
 *  @returns {Promise<any>} */
export async function fetchOwnDrawing(robot, dir, rbj, id) {
  try {
    const r = await fetch(`/api/body?robot=${encodeURIComponent(robot)}&variant=${encodeURIComponent(id)}`, { cache: "no-store" });
    if (r.ok) { const j = await r.json(); return j.own ? j.drawing : null; }
  } catch (e) { /* no serve.py: the hosted copy */ }
  const paths = (rbj && rbj.paths) || {};
  try { return await fetchJsonc(dir + (paths.variants || "Variants") + "/" + folderOf(rbj, id) + "/body.json", { cache: "no-cache" }); }
  catch (e) { /* none in its folder */ }
  if (id !== "stock" || !paths.body) return null;
  try { return await fetchJsonc(dir + paths.body, { cache: "no-cache" }); } catch (e) { return null; }
}

/** The drawing a variant is judged on (Software/body.py drawing, without the add-ons' parts it composes): its own,
 *  else the nearest up its "from" line that has one, with the variant it's from ({body: null, from: ""} if none).
 *  robot, dir, rbj: as fetchOwnDrawing; file: its variants as one file (fetchVariants). @param {string} robot
 *  @param {string} dir @param {any} rbj @param {any} file @param {string} id @returns {Promise<{body: any, from: string}>} */
export async function fetchDrawing(robot, dir, rbj, file, id) {
  const vs = (file && file.variants) || {}, seen = new Set();
  for (let at = id; at && !seen.has(at); at = (vs[at] || {}).from) {
    seen.add(at);
    const b = await fetchOwnDrawing(robot, dir, rbj, at);
    if (b) return { body: b, from: at };
    if (!vs[at] || !vs[at].from) break;
  }
  return { body: null, from: "" };
}

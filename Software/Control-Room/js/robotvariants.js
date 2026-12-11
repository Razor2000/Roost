// @ts-check
// A robot's variants as the simulations use them (proposal 0079): each variant's id and name; the
// simulators run every one from its add-ons (proposal 0091). Every page that offers a simulation offers these, never the simulator's or
// the physics' own lists.
// Read from the robot's own files, so a hosted copy (no serve.py) has them too.
import { fetchJsonc } from "./jsonc.js";   // robot.json may carry // comments
import { fetchVariants } from "./variantsfile.js";

/** @typedef {{id: string, name: string}} SimVariant */

/** A robot's variants, in its file's order (stock first); [] for a robot with no folder or no
 * variants. Read afresh each time (an edit on the Variants page shows at once).
 * @param {string} folder the robot's folder, e.g. "Humanoid/RoboNova1" @returns {Promise<SimVariant[]>} */
export async function robotVariants(folder) {
  if (!folder) return [];
  try {
    const rbj = await fetchJsonc("../../" + folder + "/robot.json");
    if (!rbj.paths || !rbj.paths.variants) return [];
    const file = await fetchVariants(folder, "../../" + folder + "/", rbj);
    return Object.entries(file.variants || {}).map(([id, v]) => ({ id, name: (/** @type {any} */ (v)).name || id }));
  } catch (e) { return []; }
}

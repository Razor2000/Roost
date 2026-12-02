// @ts-check
// The Robot Control Room: the list of robot profiles (Software/Mapping/robots/index.json), with
// each robot folder's own files filled in from its robot.json.
//
// A robot with a folder ("robot": "Humanoid/RoboNova1") is found and described from that folder
// alone (proposal 0001): its robot.json names its profile, wiring and filmed sessions ("paths")
// and its probe driver ("probe"). The pages were written for an index that held those paths
// itself, relative to robots/, so this fills them in the same way: "path", "wiring",
// "sessions_built" (relative to robots/), "probe", and "rb" (the robot.json). The examples'
// entries already have theirs. Works without serve.py (the hosted copy): it only reads files.
import { fetchJsonc } from "./jsonc.js";

/** Every robot profile, each robot folder's paths filled in from its robot.json.
 * @param {string} mapping the URL of Software/Mapping/, ending in "/" (from the page asking)
 * @returns {Promise<any[]>} */
export async function robotEntries(mapping) {
  const index = /** @type {{files: any[]}} */ (await fetchJsonc(mapping + "robots/index.json"));
  await Promise.all(index.files.filter(e => e.robot).map(async e => {
    const up = "../../../" + e.robot + "/";            // from robots/ to the robot's folder
    try {
      const rb = await fetchJsonc(mapping + "robots/" + up + "robot.json");
      const paths = rb.paths || {};
      e.rb = rb;
      for (const key of ["wiring", "sessions_built"]) if (paths[key]) e[key] = up + paths[key];
      if (paths.profile) e.path = up + paths.profile;
      if (rb.probe) e.probe = rb.probe;
    } catch (err) { e.missing = String(err); }         // listed, but its robot.json can't be read
  }));
  return index.files;
}

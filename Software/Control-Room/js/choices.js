// @ts-check
// The choices the top bar's pickers and Home's guided start both offer, by one rule (index.html's
// robot and stage pickers, home.js's questions 2 and 4), so the two never offer different things:
//   - which robots a link can have: the demo robot can be any of them; a real link only a real
//     robot (an example has nothing to plug in);
//   - the stages: all 18 every robot goes through (Software/stages.json), in their four phases;
//     the demo robot's simulations are the Map stage's variants (proposal 0048), by name, the ones
//     whose fit it can speak (proposal 0091); a stage it can't simulate is shown, off, saying why.
// Plain ES module with no browser parts: test_home.mjs runs it in Node.
import { stageList } from "./stages.js";

/** Is this robot entry an example (simulated only)? @param {any} e a robot entry (js/robotlist.js) */
export const isExample = e => !!(e && e.rb && e.rb.example);

/** Can this robot be chosen on this link ("demo" or "serial")? @param {any} e @param {string} link */
export const choosable = (e, link) => link === "demo" || !isExample(e);

/** The robots in the order both show them: the real robots first, then the examples, each by
 * series. @param {any[]} entries */
export const robotOrder = entries => [...entries].sort((a, b) => +isExample(a) - +isExample(b)
  || ((a.rb && a.rb.series) || 99) - ((b.rb && b.rb.series) || 99));

/** Every one of the 18 stages, in its phase, with what the demo robot can simulate of it:
 * [{key, name, stages: [{n, key, name, options: [{value, shown, label}], why}]}]. A robot's variants
 * are what the simulator runs (proposal 0048): each the demo robot can speak is an option of the Map
 * stage, shown by its name ("Gyros, compass, turning head"); Route and Find use the same, with the
 * Map tab's mode; every other stage says why it has none ("why").
 * @param {any} shared stages.json
 * @param {[string, string, string][]} list [variant id, its name, what it is fitted with]: the variants the
 *   demo robot can speak (app.variants_json: those with "demo")
 * @param {number} total how many variants there are (some the demo robot can't speak) */
export function stageMenu(shared, list, total) {
  const stages = stageList(shared);
  const phases = /** @type {any[]} */ ([]);
  for (const st of stages) {
    if (!phases.length || phases[phases.length - 1].key !== st.phase) phases.push({ key: st.phase, name: st.phase_name, stages: [] });
    const options = st.key === "map" ? list.map(([value, shown, label]) => ({ value, shown, label })) : [];
    const why = options.length ? "" : st.key === "map" ? (total ? "the demo robot can't speak these variants' sensors" : "not simulated yet")
      : st.key === "route" || st.key === "find" ? "a variant under Map, with the Map tab's mode" : "not simulated yet (proposal 0046)";
    phases[phases.length - 1].stages.push({ n: st.n, key: st.key, name: st.name, options, why });
  }
  return phases;
}

/** A phase's heading: "Use it (stages 9-12)". @param {{name: string, stages: {n: string}[]}} ph */
export const phaseTitle = ph => ph.stages.length === 1 ? `${ph.name} (stage ${ph.stages[0].n})`
  : `${ph.name} (stages ${ph.stages[0].n}-${ph.stages[ph.stages.length - 1].n})`;

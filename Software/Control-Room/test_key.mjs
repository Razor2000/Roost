// Tests for the diagrams' keys (Development/Coding-Standards.md, principle 7: every diagram has a
// key): key.js lays a key out the same way on every page; the arena's 3D view (Arena3D.key) lists
// only what its arena has. Run: node Software/Control-Room/test_key.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import "./key.js";
import { Arena3D } from "./js/arena3d.js";
import { setKinds } from "./js/kinds.js";
import { parseJsonc } from "./js/jsonc.js";

const D = /** @type {any} */ (globalThis).DiagramKey;
const HERE = path.dirname(fileURLToPath(import.meta.url));
setKinds(parseJsonc(fs.readFileSync(path.join(HERE, "..", "kinds.json"), "utf8")).kinds);   // each kind's figure (Software/kinds.json)
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}

const html = D.html([{ dot: "#5fd38d", says: "the start" }, { ring: "#ffd54f", says: "the finish" },
  { square: "#8a6a43", says: "a box" }, { line: "#e9e4d8", width: 5, says: "a wall" }, { line: "#ffd54f", dash: true, says: "the route" },
  { svg: '<circle cx="13" cy="10" r="3"/>', says: "anything <else>" }], "the plan");
check("a list named for its diagram, one line per mark", /^<ul class="diagram-key" aria-label="Key to the plan">/.test(html) && (html.match(/<li>/g) || []).length === 6);
check("each kind of mark drawn: dot, ring, square, line, dashed line, its own SVG",
  /<circle cx="13" cy="10" r="5.5" fill="#5fd38d"/.test(html) && /fill="none" stroke="#ffd54f"/.test(html) && /<rect[^>]*fill="#8a6a43"/.test(html)
  && /stroke-width="5"/.test(html) && /stroke-dasharray="5 4"/.test(html) && /r="3"/.test(html));
check("what it says is escaped", html.includes("anything &lt;else&gt;"));

const arena = JSON.parse(fs.readFileSync(path.join(HERE, "../Mapping/arenas/arena_e.json"), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
let says = Arena3D.key(arena).map(k => k.says);
check("the 3D view's key: the floor, walls and the start; boxes only if it has some", says[0].startsWith("the floor") && says.includes("a wall")
  && says.includes("the start") && says.includes("a box") === (arena.boxes || []).length > 0, says.join("; "));
check("no robot in the key until a run is loaded", !says.some(s => s.includes("robot")));
says = Arena3D.key({ ...arena, zones: [{ kind: "rug" }], finish: [1, 1], route: [[0, 0], [1, 1]] }, "car").map(k => k.says);
check("a rug, the finish, the route and the car (and red for touching) once they're there",
  ["a rug", "the finish", "the route", "the car"].every(s => says.includes(s)) && says.some(s => s.startsWith("red")), says.join("; "));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

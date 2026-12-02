// Tests for the Site map tab: js/markdown.js reads Markdown as the project's docs write it, and
// Product/Site-Map.md lists exactly the tabs index.html has (so the map can't drift from the app);
// and the Glossary tab's doc, Development/Glossary.md, draws.
// Run: node Software/Control-Room/test_sitemap.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { toHTML, inline } from "./js/markdown.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const plain = (h, t) => `<a href="${h}">${t}</a>`;

// 1. The Markdown the docs use
check("code spans keep their contents", inline("`**x**` and **y**", plain) === "<code>**x**</code> and <b>y</b>", inline("`**x**` and **y**", plain));
check("links and italics", inline("*see* [the map](Site-Map.md)", plain) === '<i>see</i> <a href="Site-Map.md">the map</a>', inline("*see* [the map](Site-Map.md)", plain));
check("HTML in a doc is shown as text", !toHTML("<script>alert(1)</script>").html.includes("<script>"));
const t = toHTML("# Top\n\nA para\nthat goes on.\n\n| a | b |\n|---|---|\n| 1 | `2` |\n\n- one\n  more\n- two\n\n```mermaid\nx\n```\n", { fence: l => l === "mermaid" ? "<div>drawn</div>" : null });
check("heading with an id", t.html.includes('<h1 id="top">Top</h1>') && t.headings.length === 1, t.html);
check("paragraph joins its lines", t.html.includes("<p>A para that goes on.</p>"), t.html);
check("table", t.html.includes("<th>a</th>") && t.html.includes("<td><code>2</code></td>"), t.html);
check("list with a carried-on line", t.html.includes("<li>one more</li><li>two</li>"), t.html);
check("a fence the page draws itself", t.html.includes("<div>drawn</div>") && !t.html.includes("mermaid"), t.html);

// 2. The site map and the app agree on the tabs
const index = fs.readFileSync(path.join(HERE, "index.html"), "utf8");
const appTabs = new Set([...index.matchAll(/<button data-tab="([a-z]+)"/g)].map(m => m[1]));
const map = fs.readFileSync(path.join(REPO, "Product", "Site-Map.md"), "utf8");
const tabsTable = map.slice(map.indexOf("### The tabs"), map.indexOf("### The dialogs"));
const docTabs = new Set([...tabsTable.matchAll(/\(`([a-z]+)`\)/g)].map(m => m[1]));
const missing = [...appTabs].filter(x => !docTabs.has(x)), extra = [...docTabs].filter(x => !appTabs.has(x));
check(`Site-Map.md lists every tab in index.html (${appTabs.size})`, !missing.length && !extra.length,
  `missing from the doc: ${missing.join(", ") || "none"}; in the doc but not the app: ${extra.join(", ") || "none"}`);
const drawn = toHTML(map, { link: plain, fence: l => l === "mermaid" ? "<div>map</div>" : null });
check("Site-Map.md draws (headings, tables, the map in place of its diagram)",
  drawn.headings.length > 5 && (drawn.html.match(/<table>/g) || []).length >= 4 && drawn.html.includes("<div>map</div>"));

// 3. The Glossary tab's doc draws: a word per table row, in its sections
const gloss = toHTML(fs.readFileSync(path.join(REPO, "Development", "Glossary.md"), "utf8"), { link: plain });
check("Glossary.md draws (sections, a table per section, a word per row)",
  gloss.headings.filter(h => h.level === 2).length >= 5 && (gloss.html.match(/<table>/g) || []).length >= 5 &&
  gloss.html.includes("<td><b>Arena</b>"), gloss.headings.map(h => h.text).join(", "));

console.log(`${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

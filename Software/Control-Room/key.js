// @ts-check
// A diagram's key (Development/Coding-Standards.md, principle 7: every diagram has a key): a list of
// marks, each drawn small beside what it means. Each drawing makes its own list, beside the code
// that draws it, with only the marks it has; this file only lays the list out, the same way on every
// page. A classic script, so any page can use it (globalThis.DiagramKey), an ES module by importing
// it for its side effect (import "../key.js"), and a test from Node.
//
//   DiagramKey.html([
//     { dot: "#5fd38d", says: "the start" },              // a filled dot of that colour
//     { ring: "#ffd54f", says: "the finish" },            // an open ring
//     { square: "#8a6a43", says: "a box" },               // a filled square (an area, a sensor)
//     { line: "#e9e4d8", width: 5, says: "a wall" },      // a line; dash: true for a dashed one
//     { svg: "<circle .../>", says: "anything else" },    // the mark itself, in a 26 x 20 box
//   ])
//
// The marks are drawn in a 26 x 20 SVG with class "keymark"; the list has class "diagram-key"
// (its style in shared.css).
(() => {
  /** @param {any} s */
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

  /** @typedef {{says: string, dot?: string, ring?: string, square?: string, line?: string, width?: number, dash?: boolean, svg?: string, label?: string}} KeyItem */

  /** One mark, as a small SVG. @param {KeyItem} k */
  function mark(k) {
    let m = "";
    if (k.svg) m = k.svg;
    else if (k.dot) m = `<circle cx="13" cy="10" r="5.5" fill="${esc(k.dot)}"/>`;
    else if (k.ring) m = `<circle cx="13" cy="10" r="6" fill="none" stroke="${esc(k.ring)}" stroke-width="2.5"${k.dash ? ' stroke-dasharray="3 2"' : ""}/>`;
    else if (k.square) m = `<rect x="5" y="3" width="16" height="14" rx="2" fill="${esc(k.square)}" stroke="currentColor" stroke-opacity="${k.dash ? 1 : 0.35}"${k.dash ? ' fill-opacity="0" stroke-dasharray="3 2"' : ""}/>`;
    else if (k.line) m = `<line x1="2" y1="10" x2="24" y2="10" stroke="${esc(k.line)}" stroke-width="${k.width || 3}" stroke-linecap="round"${k.dash ? ' stroke-dasharray="5 4"' : ""}/>`;
    if (k.label) m += `<text x="13" y="14" text-anchor="middle" style="font:600 10px system-ui;fill:currentColor">${esc(k.label)}</text>`;
    return `<svg viewBox="0 0 26 20" class="keymark" aria-hidden="true">${m}</svg>`;
  }

  /** The key as a list, to go beside its diagram. @param {KeyItem[]} items @param {string} [what] what it's the key to */
  const html = (items, what = "the drawing") => `<ul class="diagram-key" aria-label="Key to ${esc(what)}">${items.map(k =>
    `<li>${mark(k)}<span>${esc(k.says)}</span></li>`).join("")}</ul>`;

  /** @type {any} */ (globalThis).DiagramKey = { html, mark };
})();

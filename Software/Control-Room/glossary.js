// @ts-check
// The Glossary page (glossary.html): what the project calls things, drawn from
// Development/Glossary.md so each word is written once.
//
// How it works:
//   1. Fetch the doc and turn its Markdown into HTML (js/markdown.js, as the Site map does).
//   2. Its links are worked out from the doc's own folder and open in a new tab.
//   3. The box at the top finds a word: each table row (one word) that doesn't contain what's
//      typed is hidden, a section with nothing left is hidden too, and the matches are marked
//      (<mark>, wrapped round the matching text only, so the doc's own links and code stay).
// TreeWalker (to visit only the text): https://developer.mozilla.org/docs/Web/API/TreeWalker
"use strict";
import { toHTML, esc } from "./js/markdown.js";

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
const DOC = new URL("../../Development/Glossary.md", location.href);

/** A link in the doc: worked out from the doc's folder; a page outside opens in a new tab.
 *  @param {string} href @param {string} text */
function docLink(href, text) {
  if (href.startsWith("#")) return `<a href="${esc(href)}">${text}</a>`;
  return `<a href="${esc(String(new URL(href, DOC)))}" target="_blank" rel="noopener">${text}</a>`;
}

/** The doc's sections: each h2 with everything up to the next one. @type {{head: HTMLElement, parts: HTMLElement[]}[]} */
let sections = [];

async function draw() {
  let md;
  try { md = await fetch(DOC).then(r => { if (!r.ok) throw new Error(r.status + " " + r.statusText); return r.text(); }); }
  catch (e) { el("doc").innerHTML = `<p class="bad">Couldn't read the glossary: ${esc(/** @type {Error} */ (e).message)}</p>`; return; }
  const { html, headings } = toHTML(md, { link: docLink });
  el("doc").innerHTML = html.replace(/<table>/g, `<div class="wrap"><table>`).replace(/<\/table>/g, "</table></div>");
  el("toc").innerHTML = headings.filter(h => h.level === 2).map(h => `<a href="#${h.id}">${esc(h.text)}</a>`).join("");
  const h1 = el("doc").querySelector("h1");
  h1?.after(el("find"));                 // the box and the sections' links under the title, as on the other pages
  el("find").after(el("toc"));
  sections = [];
  for (const node of Array.from(el("doc").children)) {
    const n = /** @type {HTMLElement} */ (node);
    if (n.tagName === "H2") sections.push({ head: n, parts: [] });
    else if (sections.length) sections[sections.length - 1].parts.push(n);
  }
  const q = new URLSearchParams(location.search).get("q");    // glossary.html?q=arena opens with a word found
  if (q) { /** @type {HTMLInputElement} */ (el("q")).value = q; find(q); }
}

/** Take out the marks of the last search. */
function unmark() {
  for (const m of Array.from(el("doc").querySelectorAll("mark"))) m.replaceWith(document.createTextNode(m.textContent || ""));
  el("doc").normalize();                 // join the text back into one piece, so the next search sees it whole
}

/** Wrap each match of q in the text under root in a <mark>. @param {Node} root @param {string} q */
function mark(root, q) {
  const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const hits = /** @type {Text[]} */ ([]);
  for (let t = walk.nextNode(); t; t = walk.nextNode()) if ((t.textContent || "").toLowerCase().includes(q)) hits.push(/** @type {Text} */ (t));
  for (const t of hits) {
    const s = t.textContent || "", lower = s.toLowerCase(), frag = document.createDocumentFragment();
    let at = 0;
    for (let i = lower.indexOf(q); i >= 0; i = lower.indexOf(q, at)) {
      frag.append(s.slice(at, i));
      const m = document.createElement("mark");
      m.textContent = s.slice(i, i + q.length);
      frag.append(m);
      at = i + q.length;
    }
    frag.append(s.slice(at));
    t.replaceWith(frag);
  }
}

/** Show only the words (rows) and sections that contain q. @param {string} raw */
function find(raw) {
  const q = raw.trim().toLowerCase();
  unmark();
  let rows = 0;
  for (const sec of sections) {
    let shown = 0;
    for (const part of sec.parts) {
      const trs = Array.from(part.querySelectorAll("tbody tr"));
      if (trs.length) {
        let left = 0;
        for (const tr of trs) {
          const ok = !q || (tr.textContent || "").toLowerCase().includes(q);
          /** @type {HTMLElement} */ (tr).hidden = !ok;
          if (ok) { left++; if (q) mark(tr, q); }
        }
        part.hidden = !left; shown += left; rows += left;
      } else {                           // a paragraph (Status words): shown whole if it has the word
        const ok = !q || (part.textContent || "").toLowerCase().includes(q);
        part.hidden = !ok;
        if (ok) { shown++; if (q) mark(part, q); }
      }
    }
    sec.head.hidden = !shown;
  }
  el("count").textContent = !q ? "" : rows ? `${rows} word${rows === 1 ? "" : "s"}` : "No word has that; try a shorter part of it";
  for (const a of Array.from(el("toc").querySelectorAll("a"))) {
    const head = sections.find(s => "#" + s.head.id === a.getAttribute("href"))?.head;
    /** @type {HTMLElement} */ (a).hidden = !!head?.hidden;
  }
}

el("q").addEventListener("input", e => find(/** @type {HTMLInputElement} */ (e.target).value));
draw();

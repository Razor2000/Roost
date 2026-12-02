// @ts-check
// The Site map page (sitemap.html): every tab, page and dialog of the Control Room, and where the
// docs are, drawn from Product/Site-Map.md so it's written once.
//
// How it works:
//   1. Fetch the doc and turn its Markdown into HTML (js/markdown.js).
//   2. Its diagram (a fenced "mermaid" block, which GitHub draws) is replaced here by a map drawn
//      from the app itself: index.html's tab bar, read with the browser's HTML parser (DOMParser),
//      so a tab added to the app shows here at once, in its group.
//   3. Every tab name, in the map and in the doc's tables ("(`map`)"), is a link to that tab. In
//      the app, the link asks the app to open the tab (a message to the page around this one:
//      window.postMessage); on its own, it opens index.html#<tab>.
//   4. Other links are worked out from the doc's own folder and open in a new tab.
// DOMParser: https://developer.mozilla.org/docs/Web/API/DOMParser ;
// postMessage: https://developer.mozilla.org/docs/Web/API/Window/postMessage
"use strict";
import { toHTML, esc } from "./js/markdown.js";

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
const DOC = new URL("../../Product/Site-Map.md", location.href);
const inApp = window.top !== window;
/** The app's tab names (data-tab in index.html), filled in by readTabs. @type {Set<string>} */
const TABS = new Set();

/** A link to one of the app's tabs. @param {string} tab @param {string} text */
const tabLink = (tab, text) => `<a class="tablink" href="index.html#${esc(tab)}" data-tab="${esc(tab)}">${text}</a>`;

/** index.html's two bars (proposal 0047): the project's, beside the logo (the Roost and the
 *  project's pages), and a robot's (its project page and its pages), each tab with its title.
 *  @returns {Promise<{name: string, about: string, tabs: {tab: string, label: string, title: string, onlyOpen: boolean}[]}[]>} */
async function readTabs() {
  const html = await (await fetch("index.html")).text();
  const doc = new DOMParser().parseFromString(html, "text/html");
  const groups = /** @type {{name: string, about: string, tabs: {tab: string, label: string, title: string, onlyOpen: boolean}[]}[]} */ ([]);
  for (const [id, name, about] of [["projLinks", "The project", "Beside the logo: the Roost (⌂) and the project's own pages"],
    ["pcLinks", "On the right", "This PC and the server, beside How does this work"],
    ["tabs", "Under a robot", "A robot's project page (its name), and its pages, opened from its box in the Roost"]]) {
    const bar = doc.getElementById(id), g = { name, about, tabs: /** @type {any[]} */ ([]) };
    for (const node of Array.from(bar ? bar.querySelectorAll("button[data-tab]") : [])) {
      const n = /** @type {HTMLElement} */ (node), tab = n.dataset.tab || "";
      TABS.add(tab);
      g.tabs.push({ tab, label: tab === "home" ? "The Roost" : tab === "robot" ? "The robot's name" : (n.textContent || "").trim(), title: n.title,
        onlyOpen: n.classList.contains("onlyopen") });     // Film: shown only while open (Model is always shown)
    }
    groups.push(g);
  }
  return groups;
}

/** The map of the tabs, in their groups. @param {Awaited<ReturnType<typeof readTabs>>} groups */
const tabMap = groups => `<div class="tabmap">` + groups.map(g => `<div class="grp"><h4>${esc(g.name)}</h4>
  <div class="muted">${esc(g.about)}</div><div class="tabs">` +
  g.tabs.map(t => t.onlyOpen
    ? `<span class="shut" title="${esc(t.title)}">${esc(t.label)} (when open)</span>`
    : tabLink(t.tab, esc(t.label)).replace("<a ", `<a title="${esc(t.title || "#" + t.tab)}" `)).join("") +
  `</div></div>`).join("") + `</div>
  <p class="muted">Each group as the app's tab bar has it. Click a tab to open it.</p>`;

/** A link in the doc: worked out from the doc's folder; a page outside opens in a new tab.
 *  @param {string} href @param {string} text */
function docLink(href, text) {
  if (href.startsWith("#")) return `<a href="${esc(href)}">${text}</a>`;
  const url = new URL(href, DOC);
  return `<a href="${esc(String(url))}" target="_blank" rel="noopener">${text}</a>`;
}

async function draw() {
  let groups = /** @type {Awaited<ReturnType<typeof readTabs>>} */ ([]), md;
  try { [groups, md] = await Promise.all([readTabs(), fetch(DOC).then(r => { if (!r.ok) throw new Error(r.status + " " + r.statusText); return r.text(); })]); }
  catch (e) { el("doc").innerHTML = `<p class="bad">Couldn't read the site map: ${esc(/** @type {Error} */ (e).message)}</p>`; return; }
  const { html, headings } = toHTML(md, {
    link: docLink,
    fence: lang => lang === "mermaid" ? tabMap(groups) : null,
  });
  // a tab's name in the doc, "(`map`)", becomes a link to it
  el("doc").innerHTML = html
    .replace(/\(<code>([a-z]+)<\/code>\)/g, (m, t) => TABS.has(t) ? `(${tabLink(t, `<code>${t}</code>`)})` : m)
    .replace(/<table>/g, `<div class="wrap"><table>`).replace(/<\/table>/g, "</table></div>");
  el("toc").innerHTML = headings.filter(h => h.level === 2 || h.level === 3)
    .map(h => `<a href="#${h.id}">${esc(h.text)}</a>`).join("");
  el("doc").querySelector("h1")?.after(el("toc"));     // the sections' links under the title, as on the other pages
}

// A tab link: in the app, ask it to open the tab (tabs.js listens); on its own, follow the link.
document.addEventListener("click", e => {
  const a = /** @type {HTMLElement | null} */ (e.target instanceof Element ? e.target.closest("a[data-tab]") : null);
  if (!a || !inApp) return;
  e.preventDefault();
  window.parent.postMessage({ openTab: a.dataset.tab }, location.origin);
});

draw();

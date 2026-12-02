// @ts-check
// The Mission page (mission.html): what the project is for, drawn from Mission/README.md so the
// mission is written once.
//
// How it works:
//   1. Fetch the doc and turn its Markdown into HTML (js/markdown.js, as the Glossary does).
//   2. Its links are worked out from the doc's own folder and open in a new tab.
//   3. A link to one of the app's tabs (data-tab) opens that tab: in the app by asking the page
//      around it (window.postMessage), on its own by opening the app there.
// postMessage: https://developer.mozilla.org/docs/Web/API/Window/postMessage
"use strict";
import { toHTML, esc } from "./js/markdown.js";

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
const DOC = new URL("../../Mission/README.md", location.href);
const inApp = window.top !== window;

/** A link in the doc: worked out from the doc's folder; a page outside opens in a new tab.
 *  @param {string} href @param {string} text */
function docLink(href, text) {
  if (href.startsWith("#")) return `<a href="${esc(href)}">${text}</a>`;
  return `<a href="${esc(String(new URL(href, DOC)))}" target="_blank" rel="noopener">${text}</a>`;
}

document.addEventListener("click", e => {
  const a = /** @type {HTMLElement} */ (e.target).closest("a[data-tab]");
  if (!a || !inApp) return;
  e.preventDefault();
  window.parent.postMessage({ openTab: /** @type {HTMLElement} */ (a).dataset.tab }, location.origin);
});

async function draw() {
  let md;
  try { md = await fetch(DOC).then(r => { if (!r.ok) throw new Error(r.status + " " + r.statusText); return r.text(); }); }
  catch (e) { el("doc").innerHTML = `<p class="bad">Couldn't read the mission: ${esc(/** @type {Error} */ (e).message)}</p>`; return; }
  const { html } = toHTML(md, { link: docLink });
  el("doc").innerHTML = html.replace(/<table>/g, `<div class="wrap"><table>`).replace(/<\/table>/g, "</table></div>");
}
draw();

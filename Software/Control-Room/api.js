// @ts-check
// The API page (api.html): draws openapi.json, the description of every route serve.py answers,
// as a reference you can read, and lets you try the routes that only read (GET).
//
// How it works:
//   1. Fetch the description: from serve.py (/api/openapi.json) if it's running, else the file
//      itself (openapi.json beside this page), so a hosted copy can still show the reference.
//   2. Group the routes by their tag, and draw each one: its method and path, what it's for, its
//      parameters, what it takes and what it replies. "$ref" pointers (to shared parts in
//      "components") are followed, so each route shows its parts in full.
//   3. A GET route has a small form: fill in its parameters, press Send, and see the reply. POST
//      routes change things (the queue, the project's files), so they're described but not sent from
//      here: the pages that own them ask first where they need to (Coding-Standards.md, "Ask before
//      what can't be undone").
// OpenAPI, the format: https://spec.openapis.org/oas/v3.1.0 (and https://learn.openapis.org/ to start).
"use strict";
import { onPress } from "./js/util.js";

/** @param {string} id */
const el = id => /** @type {HTMLElement} */ (document.getElementById(id));
/** Text made safe to put in HTML. @param {unknown} s */
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);
/** Text with `code` spans and line breaks, as the descriptions are written. @param {string} s */
const prose = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").split("\n\n").map(p => `<p>${p}</p>`).join("");

/** The description, once read. @type {any} */
let spec = null;
/** Is serve.py here (so the GET routes can be tried)? */
let live = false;

/** Follow a "$ref" ("#/components/schemas/Error") to what it points at; anything else as it is.
 *  @param {any} x @returns {any} */
function deref(x) {
  while (x && typeof x === "object" && typeof x.$ref === "string") {
    x = x.$ref.slice(2).split("/").reduce((/** @type {any} */ n, /** @type {string} */ k) => n && n[k], spec);
  }
  return x;
}

/** A schema in a few words: its type, the choices, the default, an example. @param {any} s */
function typeText(s) {
  s = deref(s) || {};
  if (s.allOf) return s.allOf.map(typeText).join(" + ");
  let t = Array.isArray(s.type) ? s.type.join(" or ") : s.type || "any";
  if (s.type === "array" && s.items) t = `list of ${typeText(s.items)}`;
  if (s.enum) t += `: ${s.enum.join(" | ")}`;
  if (s.default !== undefined) t += ` (default ${s.default})`;
  if (s.examples) t += `, e.g. ${s.examples.map((/** @type {any} */ e) => typeof e === "string" ? e : JSON.stringify(e)).join(", ")}`;
  return t;
}

/** An object schema's fields, one line each (one level: enough to read what comes back). @param {any} s */
function fields(s) {
  s = deref(s) || {};
  const all = s.allOf ? s.allOf.map(deref) : [s];
  const rows = all.flatMap((/** @type {any} */ x) => Object.entries(x.properties || {}));
  if (!rows.length) return s.description ? `<p class="muted">${esc(s.description)}</p>` : "";
  return `<div class="wrap"><table class="params"><tbody>${rows.map(([k, v]) => {
    const d = deref(v);
    return `<tr><td><code>${esc(k)}</code></td><td>${esc(typeText(d))}</td><td class="muted">${esc(d.description || "")}</td></tr>`;
  }).join("")}</tbody></table></div>`;
}

/** One route, drawn. @param {string} path @param {string} method @param {any} op */
function routeHTML(path, method, op) {
  const params = (op.parameters || []).map(deref);
  const id = (method + path).replace(/[^\w]+/g, "_");
  let h = `<details class="route" id="${id}"><summary><span class="method ${method}">${method.toUpperCase()}</span>
    <span class="path">${esc(path)}</span><span class="muted">${esc(op.summary || "")}</span></summary><div class="body">`;
  if (op.description) h += prose(op.description);
  if (params.length) {
    h += `<h3>Parameters</h3><div class="wrap"><table class="params"><thead><tr><th>Name</th><th>In</th><th>Type</th><th>What</th></tr></thead><tbody>` +
      params.map((/** @type {any} */ p) => `<tr><td><code>${esc(p.name)}</code>${p.required ? " <b>required</b>" : ""}</td><td>${esc(p.in)}</td>` +
        `<td>${esc(typeText(p.schema))}</td><td class="muted">${esc(p.description || "")}</td></tr>`).join("") + "</tbody></table></div>";
  }
  const rb = deref(op.requestBody);
  if (rb) {
    const [type, media] = Object.entries(rb.content || {})[0] || ["", {}];
    h += `<h3>Request body</h3><p class="muted">${esc(type)}${rb.description ? ": " + esc(rb.description) : ""}</p>` + (media.schema ? fields(media.schema) : "");
  }
  h += "<h3>Replies</h3>" + Object.entries(op.responses || {}).map(([code, r]) => {
    const res = deref(r), [type, media] = Object.entries(res.content || {})[0] || ["", {}];
    return `<p><b>${esc(code)}</b> ${esc(res.description || "")}${type ? ` <span class="muted">(${esc(type)})</span>` : ""}</p>` + (media && media.schema ? fields(media.schema) : "");
  }).join("");
  // How a page calls it: the same fetch() the Control Room's own code uses
  const example = params.filter((/** @type {any} */ p) => p.in === "query" && (p.required || p.schema?.examples))
    .map((/** @type {any} */ p) => `${p.name}=${encodeURIComponent(String((p.schema?.examples || [""])[0]))}`).join("&");
  const url = path + (example ? "?" + example : "");
  h += `<h3>From JavaScript</h3><pre>${esc(method === "get"
    ? `const reply = await (await fetch("${url}")).json();`
    : `const r = await fetch("${url}", { method: "POST"${rb ? ", body: ..." : ""} });`)}</pre>`;
  if (method === "get") {
    h += `<h3>Try it</h3><div class="try" data-path="${esc(path)}">` + params.filter((/** @type {any} */ p) => p.in === "query").map((/** @type {any} */ p) => {
      const s = deref(p.schema) || {}, start = s.examples ? s.examples[0] : s.default ?? "";
      return s.enum
        ? `<label>${esc(p.name)}<select data-name="${esc(p.name)}">${(p.required ? [] : [""]).concat(s.enum).map((/** @type {string} */ v) => `<option ${v === start ? "selected" : ""}>${esc(v)}</option>`).join("")}</select></label>`
        : `<label>${esc(p.name)}<input data-name="${esc(p.name)}" value="${esc(start)}"></label>`;
    }).join("") + `<button class="primary" ${live ? "" : "disabled"} title="${live ? "Send this request to serve.py" : "Needs serve.py on this PC"}">Send</button>` +
      `<span class="muted">${live ? "" : "Needs serve.py on this PC (this copy has no API)."}</span></div>` +
      `<div class="status" role="status"></div><pre hidden></pre>`;
  } else {
    h += `<p class="note">Not sent from here: it changes things (the queue or the project's files). The page that owns it does it, asking first where it can't be undone.</p>`;
  }
  return h + "</div></details>";
}

/** Send a GET from its form, and show the reply (long replies are cut, to keep the page fast).
 *  @param {HTMLElement} form */
async function tryIt(form) {
  const q = new URLSearchParams();
  form.querySelectorAll("[data-name]").forEach(f => {
    const v = /** @type {HTMLInputElement} */ (f).value.trim();
    if (v) q.set(/** @type {HTMLElement} */ (f).dataset.name || "", v);
  });
  const url = form.dataset.path + (q.size ? "?" + q : "");
  const status = /** @type {HTMLElement} */ (form.nextElementSibling), out = /** @type {HTMLElement} */ (status.nextElementSibling);
  status.className = "status"; status.textContent = `Asking ${url}…`;
  const t0 = performance.now();
  try {
    const r = await fetch(url, { cache: "no-store" });
    const text = await r.text();
    let shown = text;
    try { shown = JSON.stringify(JSON.parse(text), null, 2); } catch (e) {}
    const max = 20000;
    out.textContent = shown.length > max ? shown.slice(0, max) + `\n… (${(shown.length / 1000).toFixed(0)} kB in all: cut here)` : shown;
    out.hidden = false;
    status.className = r.ok ? "status" : "status bad";
    status.textContent = `${r.status} ${r.statusText} · ${(text.length / 1000).toFixed(1)} kB · ${Math.round(performance.now() - t0)} ms · GET ${url}`;
  } catch (e) {
    status.className = "status bad"; status.textContent = "No answer: is serve.py still running?";
  }
}

async function main() {
  // 1. The description: from serve.py if it's here, else the file
  try { const r = await fetch("/api/openapi.json", { cache: "no-store" }); if (r.ok) { spec = await r.json(); live = true; } } catch (e) {}
  if (!spec) {
    try { spec = await (await fetch("openapi.json")).json(); }
    catch (e) { el("intro").innerHTML = `<p class="status bad">Couldn't read openapi.json.</p>`; return; }
  }
  el("intro").innerHTML = `<p class="muted">${esc(spec.info.title)}, version ${esc(spec.info.version)}: ${esc(spec.info.summary)}</p>` + prose(spec.info.description) +
    `<p class="muted">${live ? "serve.py is running: the GET routes can be tried below." : "serve.py isn't running here: the reference only."}` +
    ` The raw description: <a href="openapi.json" target="_blank" rel="noopener">openapi.json</a>.</p>`;
  // 2. Each tag's routes, in the description's order
  const groups = spec.tags.map((/** @type {any} */ t) => ({ ...t, routes: /** @type {[string, string, any][]} */ ([]) }));
  for (const [path, ops] of Object.entries(spec.paths)) {
    for (const [method, op] of Object.entries(/** @type {Record<string, any>} */ (ops))) {
      (groups.find((/** @type {any} */ g) => g.name === op.tags[0]) || groups[0]).routes.push([path, method, op]);
    }
  }
  el("toc").innerHTML = groups.map((/** @type {any} */ g) => `<a href="#tag_${esc(g.name)}">${esc(g.name)} (${g.routes.length})</a>`).join("");
  el("routes").innerHTML = groups.map((/** @type {any} */ g) => `<h2 class="group" id="tag_${esc(g.name)}">${esc(g.name)}</h2><p class="muted">${esc(g.description)}</p>` +
    g.routes.map((/** @type {[string, string, any]} */ [p, m, op]) => routeHTML(p, m, op)).join("")).join("");
  // 3. The Send buttons: busy until the reply is in (a second press can't send a second request)
  document.querySelectorAll(".try").forEach(form => onPress(form.querySelector("button"), () => tryIt(/** @type {HTMLElement} */ (form))));
}
main();

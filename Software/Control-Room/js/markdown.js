// @ts-check
// A small Markdown reader: turns the project's docs into HTML for a page to show (the Site map tab
// draws Product/Site-Map.md with it, so the map is written once, in the doc).
//
// It knows only what the project's docs use: headings, paragraphs, tables, lists, fenced code,
// and inside a line `code`, **bold**, *italic* and [links](address). Everything else is shown as
// text. Text is escaped first, so a doc can never put HTML of its own into the page.
// Read more: the Markdown syntax (https://commonmark.org/help/) and GitHub's tables
// (https://docs.github.com/en/get-started/writing-on-github).
// Plain ES module with no browser parts, so Node.js tests it too (../test_sitemap.mjs).

/** Escape text for HTML. @param {string} s */
export const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

/**
 * One line's inline Markdown to HTML. Code spans are cut out first (nothing inside them is
 * Markdown), then bold, italic and links are found in what's left.
 * @param {string} text
 * @param {(href: string, text: string) => string} link  makes a link's HTML (the page decides where it goes)
 */
export function inline(text, link) {
  const codes = /** @type {string[]} */ ([]);
  // a code span becomes a placeholder (\u0000 and its number) so the rules below can't touch it
  let s = text.replace(/`([^`]+)`/g, (_, c) => `\u0000${codes.push(c) - 1}\u0000`);
  s = esc(s)
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*\w])\*([^*\s][^*]*)\*(?!\*)/g, "$1<i>$2</i>")
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, href) => link(href.replace(/&amp;/g, "&"), t));
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${esc(codes[Number(i)])}</code>`);
}

/** A table row's cells: "| a | b |" -> ["a", "b"]. @param {string} line */
const cells = line => line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());

/**
 * A whole Markdown text to HTML.
 * @param {string} md
 * @param {{link?: (href: string, text: string) => string, fence?: (lang: string, code: string) => string | null}} [opts]
 *   link: how to write a link (default: a plain <a>); fence: a page's own drawing for a fenced
 *   block of that language (e.g. "mermaid"), or null to show it as code
 * @returns {{html: string, headings: {level: number, text: string, id: string}[]}}
 */
export function toHTML(md, opts = {}) {
  const link = opts.link || ((href, t) => `<a href="${esc(href)}">${t}</a>`);
  const lines = md.replace(/\r\n?/g, "\n").split("\n");
  const out = /** @type {string[]} */ ([]), headings = /** @type {{level: number, text: string, id: string}[]} */ ([]);
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }
    // ```lang ... ```: fenced code (or the page's own drawing of it)
    const fence = line.match(/^```(\w*)/);
    if (fence) {
      const code = [];
      for (i++; i < lines.length && !lines[i].startsWith("```"); i++) code.push(lines[i]);
      i++;
      const own = opts.fence ? opts.fence(fence[1], code.join("\n")) : null;
      out.push(own ?? `<pre><code>${esc(code.join("\n"))}</code></pre>`);
      continue;
    }
    // # Heading: an id from its words, so the page can link to it
    const h = line.match(/^(#{1,6})\s+(.*)$/);
    if (h) {
      const text = h[2].trim(), id = text.toLowerCase().replace(/[^\w]+/g, "-").replace(/^-|-$/g, "");
      headings.push({ level: h[1].length, text, id });
      out.push(`<h${h[1].length} id="${id}">${inline(text, link)}</h${h[1].length}>`);
      i++; continue;
    }
    // | a | b |, then |---|---|: a table
    if (line.trim().startsWith("|") && i + 1 < lines.length && /^\s*\|?\s*:?-{3,}/.test(lines[i + 1])) {
      const head = cells(line);
      const rows = [];
      for (i += 2; i < lines.length && lines[i].trim().startsWith("|"); i++) rows.push(cells(lines[i]));
      out.push("<table><thead><tr>" + head.map(c => `<th>${inline(c, link)}</th>`).join("") + "</tr></thead><tbody>" +
        rows.map(r => "<tr>" + r.map(c => `<td>${inline(c, link)}</td>`).join("") + "</tr>").join("") + "</tbody></table>");
      continue;
    }
    // - item, or 1. item (with indented lines carrying on the item)
    const li = line.match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
    if (li) {
      const ordered = /\d/.test(li[2]), items = [];
      while (i < lines.length) {
        const m = lines[i].match(/^\s*([-*]|\d+\.)\s+(.*)$/);
        if (m) { items.push(m[2]); i++; }
        else if (lines[i].startsWith("  ") && lines[i].trim() && items.length) { items[items.length - 1] += " " + lines[i].trim(); i++; }
        else break;
      }
      const tag = ordered ? "ol" : "ul";
      out.push(`<${tag}>` + items.map(t => `<li>${inline(t, link)}</li>`).join("") + `</${tag}>`);
      continue;
    }
    // anything else: a paragraph, up to the next blank line or block
    const para = [];
    while (i < lines.length && lines[i].trim() && !/^(#{1,6}\s|```|\s*\||\s*([-*]|\d+\.)\s)/.test(lines[i])) para.push(lines[i++].trim());
    if (!para.length) para.push(lines[i++].trim());     // a line no rule above took: shown as text
    out.push(`<p>${inline(para.join(" "), link)}</p>`);
  }
  return { html: out.join("\n"), headings };
}

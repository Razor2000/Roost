// @ts-check
// JSON with comments ("JSONC"), for the browser: the JavaScript twin of Software/jsonc.py.
//
// Plain JSON has no comments. The project's hand-edited JSON files (robot profiles, arenas,
// stages, moves) may carry `//` and `/* */` comments so they can explain themselves; these
// helpers remove the comments and hand the rest to the browser's own JSON.parse.
//
// How it works: walk the text one character at a time, remembering whether we're inside a
// string. Inside a string `//` is ordinary text ("https://..."); outside one it starts a comment.
// Comments become spaces, so the line and column in a parse error still point at the right place.
// The rules (which files may have comments): Development/Coding-Standards.md section 6, Decision 0029.

/** The text with every comment replaced by spaces (newlines kept).
 *  @param {string} text @returns {string} */
export function stripComments(text) {
  let out = "", i = 0, inString = false;
  const n = text.length;
  while (i < n) {
    const c = text[i];
    if (inString) {
      out += c;
      if (c === "\\" && i + 1 < n) { out += text[i + 1]; i += 2; continue; }   // \" doesn't end the string
      if (c === '"') inString = false;
      i++;
    } else if (c === '"') {
      inString = true; out += c; i++;
    } else if (text.startsWith("//", i)) {               // a line comment: to the end of the line
      let end = text.indexOf("\n", i);
      if (end === -1) end = n;
      out += " ".repeat(end - i); i = end;
    } else if (text.startsWith("/*", i)) {               // a block comment: to */, keeping its newlines
      const end = text.indexOf("*/", i + 2);
      if (end === -1) throw new SyntaxError("a /* comment is never closed with */");
      out += text.slice(i, end + 2).replace(/[^\n]/g, " "); i = end + 2;
    } else {
      out += c; i++;
    }
  }
  return out;
}

/** Like JSON.parse, but comments are allowed. @param {string} text @returns {any} */
export const parseJsonc = text => JSON.parse(stripComments(text));

/** True if the text has a comment in it (an edited file is then saved as typed, to keep them).
 *  @param {string} text */
export const hasComments = text => stripComments(text) !== text;

/** Fetch a JSON file that may have comments, like `(await fetch(url)).json()`.
 *  @param {string} url @param {RequestInit} [init] @returns {Promise<any>} */
export async function fetchJsonc(url, init) {
  const r = await fetch(url, init);
  if (!r.ok) throw new Error(`${url}: ${r.status} ${r.statusText}`);
  return parseJsonc(await r.text());
}

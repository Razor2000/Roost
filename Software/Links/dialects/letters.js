// @ts-check
// The letters dialect, the page's side (proposals 0041 and 0080): one letter out, report lines back up to
// "D" (or, for the header letter, the "S <sensor>" line). The spec is letters.md beside this file (version
// 1: a robot whose "?" answer gives no version). Moved here from the Control Room's js/link.js exchange()
// (step A2d); its other half is letters.py, the PC's.
//
//   const out = await exchange(transport, "W", { header: "?", timeoutMs: 8000, onLine: line => feed(line) });
//   out.ok, out.lines, out.why          // finished?  the lines read  why not ("" if it finished)
//
// onRaw(line) is called first for every line read (to log it); then a wrong program on the header stops it;
// then onLine(line) (feed the map), and returning text from onLine stops the exchange there, with that reason
// (the Control Room: a sensor its mapping code doesn't know, or Disconnect pressed meanwhile).

export const NAME = "letters";
export const LABEL = "Letters: one letter in, report lines out, D when done";
export const VERSION = 1;
export const HEADER = "?";            // the RoboNova's; each robot's is in its profile ("commands": "header")

/** Does this line end the exchange? "D", or the "S" line when the letter was the header.
 *  @param {string} line @param {string} letter @param {string} [header] */
export const isEnd = (line, letter, header = HEADER) => line === "D" || (letter === header && line.startsWith("S "));

/** Why mapping can't go on, if the header was answered by another program (an "I ..." line); else "".
 *  @param {string} line @param {string} letter @param {string} [header] */
export function wrongProgram(line, letter, header = HEADER) {
  if (letter !== header || !line.startsWith("I ")) return "";
  return `the robot answered "${line}": it's running another program, not Mapping-Robot.bas` +
    (line.startsWith("I PROBE") ? " (this one is Get-It-Working.bas: use the Probe tab)" : "");
}

/** The sensor model an "S" or "S2" line names, else null. @param {string} line */
export function sensorOf(line) {
  const m = /^S2? (\S+)$/.exec(line);
  return m ? m[1] : null;
}

/** Send one letter and read its lines up to the end (isEnd).
 *  @param {{send: (d: string) => Promise<void>, readLine: (ms: number) => Promise<string | null>}} transport
 *  @param {string} letter
 *  @param {{header?: string, timeoutMs?: number, onLine?: (line: string) => string | void, onRaw?: (line: string) => void}} [opts]
 *  @returns {Promise<{ok: boolean, lines: string[], why: string, timedOut?: boolean}>} */
export async function exchange(transport, letter, opts = {}) {
  const header = opts.header || HEADER, timeoutMs = opts.timeoutMs || 8000;
  await transport.send(letter);
  /** @type {string[]} */ const lines = [];
  while (true) {
    const line = await transport.readLine(timeoutMs);
    if (line === null) return { ok: false, lines, why: `no reply to '${letter}' within ${timeoutMs / 1000} s`, timedOut: true };
    if (opts.onRaw) opts.onRaw(line);
    const why = wrongProgram(line, letter, header);
    if (why) return { ok: false, lines: [...lines, line], why };
    const stop = opts.onLine ? opts.onLine(line) : "";
    lines.push(line);
    if (stop) return { ok: false, lines, why: stop };
    if (isEnd(line, letter, header)) return { ok: true, lines, why: "" };
  }
}

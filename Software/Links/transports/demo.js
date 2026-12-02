// @ts-check
// The demo transport, the browser's side (proposals 0041 and 0080): the Control Room's demo robot, which is
// Software/Links/transports/sim.py (the simulated robot, speaking Mapping-Robot.bas's letters) running in
// the page's Python. Moved here from the Control Room's js/link.js (step A2c). The page passes in its
// Python session (app.py's Session: start_demo and demo_send); this only moves the letters and the lines.
// The contract every transport keeps is in Software/Links/README.md.
//
//   const t = new Transport();
//   await t.open({ session, seed: 1, onBytes: (bytes, "in" | "out") => {} });   // the session has the variant's fit (app.py)
//   await t.send("W");
//   await t.readLine(2000);            // its next line, or null when it has said everything
//   await t.close();                   // closing twice is fine

export const NAME = "demo";
export const LABEL = "The demo robot (no hardware)";
export const available = () => true;

export class Transport {
  /** @param {{session: any, seed?: number, onBytes?: (bytes: Uint8Array, dir: string) => void}} settings */
  async open(settings) {
    this.session = settings.session;
    this.onBytes = settings.onBytes || (() => {});
    this.session.start_demo(settings.seed || 1);
    /** @type {string[]} */ this.lines = [];
    this.closed = false;
  }
  /** @param {string | Uint8Array} data */
  async send(data) {
    if (this.closed) throw new Error("the demo robot's link is closed");
    const letter = typeof data === "string" ? data : new TextDecoder().decode(data);
    this.onBytes(new TextEncoder().encode(letter), "out");
    const reply = this.session.demo_send(letter);
    if (reply) this.onBytes(new TextEncoder().encode(reply.replace(/\n/g, "\r\n") + "\r\n"), "in");
    this.lines.push(...reply.split("\n").filter(Boolean));
  }
  /** @param {number} [timeoutMs] @returns {Promise<string | null>} */
  async readLine(timeoutMs) {
    if (this.closed) throw new Error("the demo robot's link is closed");
    await new Promise(r => setTimeout(r, 25));        // a moment, as a real link would take
    return this.lines.length ? /** @type {string} */ (this.lines.shift()) : null;
  }
  async close() { this.closed = true; }
}

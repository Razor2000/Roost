// @ts-check
// The serial transport, the browser's side (proposals 0041 and 0080): Web Serial, so a COM port or a
// Bluetooth module paired as one, in Chrome or Edge. Moved here from the Control Room's js/link.js (step
// A2c). The page chooses the port (Web Serial asks the person, in the browser) and passes it in; this only
// moves bytes. The contract every transport keeps is in Software/Links/README.md.
//
//   const t = new Transport();
//   await t.open({ port, baudRate: 4800, onBytes: (bytes, "in" | "out") => {} });   // onBytes: the raw log
//   await t.send("W");                 // text or bytes
//   await t.readLine(2000);            // a line without its ending, or null after 2 s; throws once it's lost
//   await t.close();                   // closing twice is fine

export const NAME = "serial";
export const LABEL = "Serial (Web Serial: a COM port, or a Bluetooth module paired as one)";
/** Can this browser use it? (Chrome and Edge on a PC; not Firefox or Safari) */
export const available = () => typeof navigator !== "undefined" && "serial" in navigator;

export class Transport {
  /** @param {{port: any, baudRate?: number, onBytes?: (bytes: Uint8Array, dir: string) => void}} settings */
  async open(settings) {
    this.port = settings.port;
    this.onBytes = settings.onBytes || (() => {});
    await this.port.open({ baudRate: settings.baudRate || 4800 });
    this.writer = this.port.writable.getWriter();
    this.buf = ""; /** @type {(() => void)[]} */ this.waiters = []; /** @type {string[]} */ this.lines = [];
    /** @type {any} */ this.lost = null;
    this.reading = this.readLoop();
  }
  async readLoop() {
    const reader = this.port.readable.getReader(); this.reader = reader;
    const dec = new TextDecoder();
    try {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        this.onBytes(value, "in");
        this.buf += dec.decode(value, { stream: true });
        let i;
        while ((i = this.buf.indexOf("\n")) >= 0) {
          const line = this.buf.slice(0, i).trim(); this.buf = this.buf.slice(i + 1);
          if (line) { this.lines.push(line); this.waiters.splice(0).forEach(w => w()); }
        }
      }
      if (!this.lost) this.lost = new Error("the port closed");
    } catch (e) { this.lost = e; }
    this.waiters.splice(0).forEach(w => w());          // anyone waiting hears it's lost at once
  }
  /** @param {string | Uint8Array} data */
  async send(data) {
    if (this.lost) throw new Error("the serial link is lost: " + (this.lost.message || this.lost));
    const b = typeof data === "string" ? new TextEncoder().encode(data) : data;
    this.onBytes(b, "out");
    await this.writer.write(b);
  }
  /** @param {number} timeoutMs @returns {Promise<string | null>} */
  async readLine(timeoutMs) {
    if (this.lines.length) return /** @type {string} */ (this.lines.shift());
    if (this.lost) throw new Error("the serial link is lost: " + (this.lost.message || this.lost));
    await new Promise(ok => { const t = setTimeout(() => ok(null), timeoutMs); this.waiters.push(() => { clearTimeout(t); ok(null); }); });
    if (this.lines.length) return /** @type {string} */ (this.lines.shift());
    if (this.lost) throw new Error("the serial link is lost: " + (this.lost.message || this.lost));
    return null;
  }
  async close() {
    if (!this.lost) this.lost = new Error("closed");
    try { this.reader && await this.reader.cancel(); } catch (e) {}
    try { this.writer && this.writer.releaseLock(); } catch (e) {}
    try { this.port && await this.port.close(); } catch (e) {}
    this.reader = null; this.writer = null; this.port = null;
  }
}

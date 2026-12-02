// @ts-check
// The Robot Control Room: the probe sends and reads through the app's own link (proposal 0055, step 1), so there is
// one port for the robot, not two. Inside the app, the probe (Robot-Probe/probe.html, in a frame) asks to use the link,
// sends bytes and gets every byte the robot sends back, until it lets go:
//
//   probe -> app   {probeLink: {open: "<controller>"}}   use the link for this controller's commands (probe, ssc32, maestro)
//                  {probeSend: [bytes]}                  send these bytes to the robot
//                  {probeLink: "close"}                  done with it
//   app -> probe   {probeLink: {ok: true} | {ok: false, why}}
//                  {probeReply: [bytes]}                 what the robot sent
//
// These are things that happen, not choices, so they sit beside js/bridge.js, not in it (js/state.js, rule 5).
// THE STOP: while the probe has the link, the app's ALL OFF (and Esc) sends that controller's own all-off bytes
// (Software/Links/commands.py, through serve.py's /api/command) straight down the link: it doesn't wait for the
// frame, and never sends the mapping program's stop letter to a program that would read it as something else.
// Opened on its own, the probe keeps its own drivers and Connect.
//
// No browser parts: the link, the frame and serve.py are passed in, so test_probelink.mjs runs it in Node.

/** @typedef {{send: (bytes: Uint8Array) => Promise<void>, why: () => string, post: (msg: any) => void,
 *   allOffBytes: (controller: string) => Promise<Uint8Array>, log?: (s: string, cls?: string) => void}} Parts */

/** The probe's use of the link.
 * @param {Parts} parts send: write to the robot; why: "" when the link can carry the probe now, else why not;
 *   post: a message to the probe's frame; allOffBytes: a controller's all-off command */
export function probeLink(parts) {
  /** The controller the probe is using the link for, or "" when it isn't. */
  let controller = "";
  return {
    /** Is the probe using the link? */
    get attached() { return controller !== ""; },
    get controller() { return controller; },
    /** A message from the probe's frame (already checked to be from it). @param {any} data */
    async onMessage(data) {
      if (!data) return;
      const l = data.probeLink;
      if (l === "close") { controller = ""; return; }
      if (l && typeof l === "object" && typeof l.open === "string") {
        const why = parts.why();
        if (why) { controller = ""; parts.post({ probeLink: { ok: false, why } }); return; }
        controller = l.open;
        parts.post({ probeLink: { ok: true } });
        return;
      }
      if (Array.isArray(data.probeSend) && controller) await parts.send(Uint8Array.from(data.probeSend));
    },
    /** Bytes the robot sent: the probe's, while it has the link. @param {Uint8Array} bytes @returns {boolean} whether they went to it */
    onBytes(bytes) {
      if (!controller) return false;
      parts.post({ probeReply: [...bytes] });
      return true;
    },
    /** ALL OFF while the probe has the link: its controller's all-off, straight down the link. @returns {Promise<boolean>} whether it was sent */
    async allOff() {
      if (!controller) return false;
      try { await parts.send(await parts.allOffBytes(controller)); return true; }
      catch (e) { if (parts.log) parts.log("ALL OFF couldn't be sent to the probe's controller: " + /** @type {Error} */ (e).message, "err"); return false; }
      finally { parts.post({ probeAllOff: true }); }      // the probe shows it, and stops anything it had queued
    },
    /** The link closed: the probe has nothing to send on. */
    drop() { if (controller) parts.post({ probeLink: { ok: false, why: "the link closed" } }); controller = ""; },
  };
}

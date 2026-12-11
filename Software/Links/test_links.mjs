// The browser transports' contract (proposal 0041, Software/Links/README.md), in Node: open, send,
// readLine, a timeout, closing twice, and a lost link reported, not waited on. The serial one runs against
// a pretend port whose bytes come straight back (a loopback); the demo one against a pretend Python session.
//
//   node Software/Links/test_links.mjs
import * as serial from "./transports/serial.js";
import * as demo from "./transports/demo.js";
import * as letters from "./dialects/letters.js";
import { readFileSync } from "node:fs";
import { DRIVE_WORDS, driveText } from "../Control-Room/js/driving.js";

let pass = 0, fail = 0;
const check = (name, ok, detail = "") => { console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  (" + detail + ")" : ""}`); ok ? pass++ : fail++; };

/** A Web Serial port that sends back whatever is written to it; `lose()` breaks it. */
function loopback() {
  let ctl;
  const port = {
    readable: new ReadableStream({ start(c) { ctl = c; } }),
    writable: new WritableStream({ write(chunk) { ctl.enqueue(chunk); } }),
    opened: 0, closed: 0,
    async open() { this.opened++; },
    async close() { this.closed++; },
    lose() { ctl.error(new Error("the device was unplugged")); },
  };
  return port;
}

// serial
{
  const port = loopback(), seen = [];
  const t = new serial.Transport();
  await t.open({ port, baudRate: 4800, onBytes: (b, dir) => seen.push(dir) });
  await t.send("M W\nD\n");
  const a = await t.readLine(500), b = await t.readLine(500);
  check("serial: what's sent comes back a line at a time, without its ending", a === "M W" && b === "D", `${a}, ${b}`);
  check("serial: the raw log hears both ways", seen.includes("out") && seen.includes("in"));
  const t0 = Date.now(), none = await t.readLine(120);
  check("serial: nothing to read gives null after the timeout", none === null && Date.now() - t0 >= 100);
  await t.close(); await t.close();
  check("serial: closing twice is fine", true);
  check("serial: its name, and whether Node has Web Serial (it hasn't)", serial.NAME === "serial" && serial.available() === false);
}
{
  const port = loopback();
  const t = new serial.Transport();
  await t.open({ port });
  const waiting = t.readLine(5000).then(() => "returned", e => "lost: " + e.message);
  port.lose();
  const t0 = Date.now(), got = await waiting;
  check("serial: a lost link is reported at once to whoever is waiting, not after the timeout",
        got.startsWith("lost") && Date.now() - t0 < 1000, got);
  let sent = "";
  try { await t.send("W"); sent = "sent"; } catch (e) { sent = "refused"; }
  check("serial: ...and sending on it is refused", sent === "refused");
  await t.close();
}

// demo
{
  const asked = [];
  const session = { start_demo: seed => asked.push(`start ${seed}`), demo_send: l => (asked.push(l), `M ${l}\nA 0 112\nD`) };
  const t = new demo.Transport();
  await t.open({ session });
  await t.send("W");
  const lines = [await t.readLine(100), await t.readLine(100), await t.readLine(100), await t.readLine(100)];
  check("demo: the session's demo robot started, the letter sent, its lines read in order, then null",
        asked.join("|") === "start 1|W" && lines.map(String).join("|") === "M W|A 0 112|D|null", lines.map(String).join("|"));
  await t.close(); await t.close();
  let after = "";
  try { await t.readLine(10); after = "read"; } catch (e) { after = "refused"; }
  check("demo: closing twice is fine, and a closed link refuses to read", after === "refused");
}

// letters (the dialect, step A2d), over the demo transport with a scripted session
{
  const replies = { "?": "S EZ1", W: "M W\nA 0 112\nT 100\nD", P: "I PROBE MR-C3024 1", X: "M X" };
  const session = { start_demo() {}, demo_send: l => replies[l] || "" };
  const t = new demo.Transport();
  await t.open({ session });
  const raw = [], fed = [];
  const opts = { onRaw: l => raw.push(l), onLine: l => { fed.push(l); } };
  const head = await letters.exchange(t, "?", opts), move = await letters.exchange(t, "W", opts);
  check("letters: the header ends at its S line, a move at D, each line logged then fed",
        head.ok && head.lines.join("|") === "S EZ1" && move.ok && move.lines.join("|") === "M W|A 0 112|T 100|D"
        && raw.join("|") === fed.join("|") && fed.length === 5);
  const wrong = await letters.exchange(t, "P", { header: "P" });
  check("letters: another program on the header stops it and says which", !wrong.ok && wrong.why.includes("Get-It-Working.bas"));
  const quiet = await letters.exchange(t, "X", { timeoutMs: 20 });
  check("letters: no D in time: not ok, timedOut, the lines so far", !quiet.ok && quiet.timedOut === true && quiet.lines.join("|") === "M X");
  const stopped = await letters.exchange(t, "W", { onLine: l => (l.startsWith("A ") ? "stop here" : "") });
  check("letters: onLine can stop it with its reason", !stopped.ok && stopped.why === "stop here" && stopped.lines.length === 2);
  check("letters: sensorOf and isEnd", letters.sensorOf("S2 GP2Y0A41") === "GP2Y0A41" && letters.sensorOf("D") === null
        && letters.isEnd("D", "W") && letters.isEnd("S EZ1", "?") && !letters.isEnd("S EZ1", "W"));
  await t.close();
}

// how each dialect is driven, in Control's words (proposal 0109, section B): every way links.json names has words
{
  const ways = JSON.parse(readFileSync(new URL("./links.json", import.meta.url), "utf-8")).dialects;
  const said = Object.entries(ways).filter(([, d]) => d.py).map(([n, d]) => [n, driveText(d)]);
  check("every dialect's way of driving has Control's words, and says when ALL OFF is heard",
        said.every(([, t]) => t && / ALL OFF is heard (between moves|between steps|at once)\.$/.test(t)), JSON.stringify(said));
  check("...the letters stored moves heard between moves; the probe targets between steps",
        driveText(ways.letters).startsWith("Stored moves:") && driveText(ways.letters).endsWith("heard between moves.")
        && driveText(ways.probe).startsWith("Targets:") && driveText(ways.probe).endsWith("heard between steps."));
  check("...a streamed one says its rate and what it does when the stream goes quiet; a dialect that says none has no words",
        driveText({ drives: "streamed", stop: "at once", rate_hz: 50, quiet: "holds, then goes limp" }).includes("(50 a second; if the stream goes quiet it holds, then goes limp)")
        && driveText({ spec: "x.md" }) === "" && Object.keys(DRIVE_WORDS).join() === "stored,targets,streamed");
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);

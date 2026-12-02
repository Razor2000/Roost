// Tests js/probelink.js (proposal 0055, step 1): the probe sending and reading through the app's one link, and the
// app's ALL OFF reaching the probe's controller while the probe has the link.
//     node Software/Control-Room/test_probelink.mjs
import { probeLink } from "./js/probelink.js";

let passed = 0, failed = 0;
/** @param {string} name @param {any} ok @param {string} [detail] */
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  (" + detail + ")" : ""}`);
}

/** A fake link and frame. @param {string} [why] */
function rig(why = "") {
  const sent = /** @type {number[][]} */ ([]), posted = /** @type {any[]} */ ([]);
  const pl = probeLink({
    send: async b => { sent.push([...b]); },
    why: () => why,
    post: m => posted.push(m),
    allOffBytes: async c => Uint8Array.from(c === "probe" ? [0x5a, 0x00] : [0xff]),
  });
  return { pl, sent, posted };
}

{
  const { pl, sent, posted } = rig();
  check("not attached at first", !pl.attached);
  await pl.onMessage({ probeSend: [1, 2] });
  check("nothing sent before the probe asks for the link", sent.length === 0);
  await pl.onMessage({ probeLink: { open: "probe" } });
  check("attached for its controller", pl.attached && pl.controller === "probe");
  check("told it may use the link", posted.some(m => m.probeLink && m.probeLink.ok === true));
  await pl.onMessage({ probeSend: [63, 13] });
  check("its bytes go down the link", JSON.stringify(sent) === "[[63,13]]", JSON.stringify(sent));
  check("the robot's bytes go to it", pl.onBytes(Uint8Array.from([73, 10])) && posted.some(m => m.probeReply && m.probeReply.join() === "73,10"));
  check("ALL OFF sends its controller's all-off down the link", await pl.allOff() && sent[sent.length - 1].join() === "90,0");
  check("and the probe is told", posted.some(m => m.probeAllOff === true));
  await pl.onMessage({ probeLink: "close" });
  check("let go", !pl.attached);
  check("the robot's bytes no longer go to it", !pl.onBytes(Uint8Array.from([1])));
  check("ALL OFF then sends nothing for the probe (the app's own stop does)", !(await pl.allOff()));
}
{
  const { pl, posted } = rig("Connect first (Real), in the side column");
  await pl.onMessage({ probeLink: { open: "ssc32" } });
  check("refused while the link can't carry it, with why", !pl.attached && posted.some(m => m.probeLink && m.probeLink.ok === false && /Connect first/.test(m.probeLink.why)));
}
{
  const { pl, posted } = rig();
  await pl.onMessage({ probeLink: { open: "maestro" } });
  pl.drop();
  check("the link closing lets go and tells it", !pl.attached && posted.some(m => m.probeLink && m.probeLink.why === "the link closed"));
}
{
  const posted = /** @type {any[]} */ ([]);
  const pl = probeLink({ send: async () => { throw new Error("port gone"); }, why: () => "", post: m => posted.push(m),
    allOffBytes: async () => Uint8Array.from([1]), log: () => {} });
  await pl.onMessage({ probeLink: { open: "probe" } });
  check("an ALL OFF that can't be sent says so, and the probe is still told", !(await pl.allOff()) && posted.some(m => m.probeAllOff));
}

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

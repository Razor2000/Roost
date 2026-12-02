// Tests js/stagetodo.js (proposal 0106): the stage's to-do in Control, its rows, the stop's waiting, the records.
//     node Software/Control-Room/test_stagetodo.mjs
import { rows, currentStage, hasControlRows, partOf, linkRecord, recordText, stamp } from "./js/stagetodo.js";

let passed = 0, failed = 0;
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "  (" + detail + ")"}`);
}

const talks = { key: "talks", n: "8", name: "Talks to the Control Room", actions: [
  { do: "upload", say: "The live probe onto it", page: "program" },
  { do: "stop", say: "Lay it down; try ALL OFF", page: "control" },
  { do: "probe", say: "Every joint and sensor answers", page: "control:probe" },
  { do: "readings", say: "Readings; the link over five minutes", page: "control:drive" },
  { do: "move", say: "Drive for a minute", page: "control:drive" },
  { do: "film", page: "film" }] };
const summary = { now: "talks", steps: [{ key: "bringup", actions: [] }, talks] };

check("the current stage is the summary's now", currentStage(summary) === talks);
check("...none when every stage is robot-tested, or no summary", currentStage({ now: null, steps: [talks] }) === null && currentStage(null) === null);
const r = rows(talks);
check("one row per action, in order, with its words (or the kind's own)", r.map(x => x.do).join() === "upload,stop,probe,readings,move,film"
  && r[5].say === "Film it");
check("Control rows open their part here, the stop and the link test are done in the list, others link away",
  r.map(x => x.here).join() === ",this,probe,this,drive,", r.map(x => x.here).join());
check("the rows after the stop wait until it's recorded as working; the ones before don't", !r[0].waits && !r[1].waits && r.slice(2).every(x => x.waits));
const ok = rows({ ...talks, stop: { date: "2026-12-03 14:02", how: "ALL OFF button", sent: "x", all_limp: true } }, new Set([0]));
check("...a stop with every servo limp: done, and nothing waits; a hand-ticked row is done", ok[1].done && ok.every(x => !x.waits) && ok[0].done && !ok[2].done);
const limp = rows({ ...talks, stop: { date: "2026-12-03 14:02", how: "ALL OFF button", sent: "x", all_limp: false } });
check("...a stop that didn't make every servo limp: not done, the rest still wait", !limp[1].done && limp[2].waits);
check("the link test's row is done once it has a record", rows({ ...talks, link: { sent: 1 } })[3].done);
check("a stage with Control rows says so; one without doesn't", hasControlRows(r) && !hasControlRows(rows({ actions: [{ do: "upload", page: "program" }] })));
check("partOf: control:probe is the probe, control is this list, others none", partOf("control:probe") === "probe" && partOf("control") === "this" && partOf("map") === "");

const rec = linkRecord([40, 42, null, 41, 230, 39, 45, null, 44, 43], { date: "2026-12-03 14:10", seconds: 300, link: "serial, 4800 baud", stoppedEarly: false });
check("the link test's record: sent, answered, dropouts, minutes", rec.sent === 10 && rec.answered === 8 && rec.dropouts === 2 && rec.minutes === 5);
check("...its round trips: median, 95 %, max", rec.round_trip_ms.median === 43 && rec.round_trip_ms.max === 230 && rec.round_trip_ms.p95 === 230, JSON.stringify(rec.round_trip_ms));
check("...stopped early only when it was", !("stopped_early" in rec) && linkRecord([1], { date: "x", seconds: 30, link: "l", stoppedEarly: true }).stopped_early === true);
check("...nothing answered: zeros, not NaN", JSON.stringify(linkRecord([null, null], { date: "x", seconds: 2, link: "l", stoppedEarly: false }).round_trip_ms) === '{"median":0,"p95":0,"max":0}');
check("records in words", recordText("stop", ok[1].recorded).includes("every servo went limp") && recordText("link", rec).includes("8 of 10 answered")
  && recordText("stop", limp[1].recorded).includes("NOT"));
check("the date and time as the records keep them", stamp(new Date(2026, 11, 3, 9, 5)) === "2026-12-03 09:05");

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

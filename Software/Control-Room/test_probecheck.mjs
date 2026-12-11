// Tests js/probecheck.js (proposal 0107): the probe's answers against the variant's drawing and add-ons, as the
// records of stage 2 over the link.
//     node Software/Control-Room/test_probecheck.mjs
import { NUDGE_BY, HOLD_JUMP, jointsOf, sensorsOf, servosRecord, sensorsRecord, nudgeWays, nudgeFollowed, holdAgrees, nudgeResults, nudgeRecord, probeSignoff, layoutExpect, layoutRecord, rampSteps, rampSagged, rampRecord, rampPower, rampBrownout, ZERO_TOLERANCE, zeroPlan, zeroRecord, zeroChanges, standPlan, standRecord, RANGE_STILL, RANGE_SHORT, rangePlan, rangeRecord } from "./js/probecheck.js";
import { rows, recordGood, recordText } from "./js/stagetodo.js";

let passed = 0, failed = 0;
function check(name, ok, detail = "") {
  if (ok) passed++; else failed++;
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "  (" + detail + ")"}`);
}

const body = { parts: { torso: { type: "body" }, "left knee": { type: "servo", channel: 2 }, "right knee": { type: "servo", channel: 20 },
  "head pan": { type: "servo" }, "chest sensor": { type: "sensor", port: 3 } } };
const D = "2026-12-03 14:02";

check("the drawing's joints, in order, with their channels (none: not plugged in)",
  JSON.stringify(jointsOf(body)) === '[{"name":"left knee","channel":2},{"name":"right knee","channel":20},{"name":"head pan","channel":null}]');
check("no drawing: no joints", jointsOf(null).length === 0);

// Find servos
const found = servosRecord(body, [{ ch: 2, pos: 140 }, { ch: 20, pos: 0 }, { ch: 7, pos: 99 }], D);
check("Find servos: the joints that answered, those that didn't (a 0 is no answer, and a joint on no channel), and channels with no joint",
  found.found.join() === "2" && found.missing.join() === "right knee,head pan" && found.extra.join() === "7", JSON.stringify(found));
const allFound = servosRecord({ parts: { a: { type: "servo", channel: 1 }, b: { type: "servo", channel: 0 } } }, [{ ch: 1, pos: 100 }, { ch: 0, pos: 90 }], D);
check("...every joint answering: nothing missing, the channels in order; that's a good record, the other isn't",
  allFound.found.join() === "0,1" && !allFound.missing.length && recordGood("servos", allFound) && !recordGood("servos", found));
check("...an extra channel alone doesn't spoil it", recordGood("servos", { ...allFound, extra: [9] }));

// Read the sensors
const addons = [{ name: "MaxSonar", port: 3, simulated: true }, { name: "Tilt sensor", port: 0 }, { name: "IR receiver", port: 7, input: true }, { name: "LCD", port: null }];
check("the sensors with a reading: the add-ons' with a port, an input left out", sensorsOf(addons, body).map(s => s.name).join() === "MaxSonar,Tilt sensor");
check("...on the demo robot only those the simulator models", sensorsOf(addons, body, true).map(s => s.name).join() === "MaxSonar");
check("...with no add-on list, the drawing's sensor parts", JSON.stringify(sensorsOf(null, body)) === '[{"name":"chest sensor","port":3}]');
const sens = sensorsRecord(sensorsOf(addons, body), [{ port: 3, raw: 61 }, { port: 0, raw: 255 }], D);
check("Read the sensors: each one's reading; 0, 255 or nothing is no answer", sens.read.length === 1 && sens.read[0].raw === 61 && sens.missing.join() === "Tilt sensor"
  && !recordGood("sensors", sens) && recordGood("sensors", sensorsRecord(sensorsOf(addons, body), [{ port: 3, raw: 61 }, { port: 0, raw: 130 }], D)));
check("...a variant with no sensors: nothing to read, nothing missing", recordGood("sensors", sensorsRecord([], [], D)));

// the nudge
check("the nudge is 5 each way", NUDGE_BY === 5);
check("the ways it's tried: up, then down, inside the controller's range; one with no room isn't tried", nudgeWays(100, 5, 10, 190).join() === "105,95"
  && nudgeWays(188, 5, 10, 190).join() === "190,183" && nudgeWays(10, 5, 10, 190).join() === "15" && nudgeWays(189, 5, 10, 190).join() === "184");
check("followed: the read-back went the way it was sent and came back", nudgeFollowed(100, 105, 104, 100) && nudgeFollowed(100, 95, 96, 102) && nudgeFollowed(100, 105, 102, 97));
check("...not followed: it stayed put (a grip against its hand), went the other way, didn't come back, or gave no reading",
  !nudgeFollowed(88, 93, 89, 88) && !nudgeFollowed(100, 105, 96, 100) && !nudgeFollowed(100, 105, 105, 105) && !nudgeFollowed(100, 105, null, 100) && !nudgeFollowed(100, 105, 105, null));
check("switched on: a reading within 8 of Find servos' agrees, further is a jump; nothing read before agrees",
  HOLD_JUMP === 8 && holdAgrees(178, 171) && !holdAgrees(178, 160) && holdAgrees(null, 100) && holdAgrees(undefined, 100));
const nud = nudgeRecord(body, [{ ch: 2, moved: true, confirmed: true }, { ch: 20, moved: false, confirmed: true }], 5, D);
check("the nudge's record: moved and said yes to; failed (the read-back didn't follow); unconfirmed (not reached, or no channel)",
  nud.moved.join() === "left knee" && nud.failed.join() === "right knee" && nud.unconfirmed.join() === "head pan" && nud.by === 5, JSON.stringify(nud));
check("...moved but said no to is unconfirmed: a plug on the wrong side", nudgeRecord(body, [{ ch: 2, moved: true, confirmed: false }], 5, D).unconfirmed.includes("left knee"));
const back = nudgeResults(body, nud);
check("...and back as results, for nudging only the rest: the moved and the failed, not the unconfirmed",
  JSON.stringify(back) === '[{"ch":2,"name":"left knee","moved":true,"confirmed":true},{"ch":20,"name":"right knee","moved":false,"confirmed":true}]' && nudgeResults(body, null).length === 0);
const two = { parts: { a: { type: "servo", channel: 1 }, b: { type: "servo", channel: 0 } } };
check("...good only when every joint moved and was confirmed", recordGood("nudge", nudgeRecord(two, [{ ch: 1, moved: true, confirmed: true }, { ch: 0, moved: true, confirmed: true }], 5, D))
  && !recordGood("nudge", nud));

// the start layout (stages.json "layouts"): where each joint should read, lying in it
const layout = { name: "T pose, on its front", say: "x", joints: { "shoulder roll": 90, "*": 0 }, unchecked: ["ankle pitch"], tolerance: 20, free: { knee: 1, "hip pitch": -1 } };
const nova = { parts: { torso: { type: "body" },
  "left knee": { type: "servo", channel: 2, joint_map: { model_deg_at_100: "85", direction: "-1" } },
  "left hip pitch": { type: "servo", channel: 3, joint_map: { model_deg_at_100: "23.5", direction: "1" } },
  "left shoulder roll": { type: "servo", channel: 7, joint_map: { model_deg_at_100: "90", direction: "1" } },
  "left ankle pitch": { type: "servo", channel: 1, joint_map: { model_deg_at_100: "47.5", direction: "1" } },
  "left elbow": { type: "servo", channel: 8 }, "head pan": { type: "servo", joint_map: { model_deg_at_100: "0", direction: "1" } } } };
const ex = layoutExpect(nova, layout), of = (/** @type {string} */ n) => ex.find(e => e.name === n);
check("where each joint should read: a straight knee 185, a straight hip 77 (76.5), an arm out to the side 100",
  of("left knee")?.expected === 185 && of("left hip pitch")?.expected === 77 && of("left shoulder roll")?.expected === 100, JSON.stringify(ex));
check("...a joint the layout doesn't hold to it is there, unchecked; one with no mapping, or on no channel, isn't",
  of("left ankle pitch")?.checked === false && of("left knee")?.checked === true && !of("left elbow") && !of("head pan"));
check("...the way it's free, in the servo's units: a knee bends (its servo goes down), a hip goes back; the rest both ways",
  of("left knee")?.free === -1 && of("left hip pitch")?.free === -1 && of("left shoulder roll")?.free === 0);
check("...no layout, or no drawing: nothing expected", layoutExpect(nova, null).length === 0 && layoutExpect(null, layout).length === 0);
const folded = layoutRecord(nova, layout, [{ ch: 2, pos: 30 }, { ch: 3, pos: 131 }, { ch: 7, pos: 36 }, { ch: 1, pos: 166 }], D);
check("folded up (the readings of 2026-12-02): the knee, the hip and the shoulder are off, in words; the ankle isn't held to it",
  folded.off.length === 3 && folded.off[0] === "left knee (reads 30, the layout 185)" && !folded.off.join().includes("ankle") && !recordGood("layout", folded), JSON.stringify(folded));
const laid = layoutRecord(nova, layout, [{ ch: 2, pos: 172 }, { ch: 3, pos: 90 }, { ch: 7, pos: 108 }, { ch: 1, pos: 166 }], D);
check("laid in it, within the tolerance: nothing off, a good record; a joint that didn't answer isn't the layout's to flag",
  laid.off.length === 0 && recordGood("layout", laid) && layoutRecord(nova, layout, [{ ch: 2, pos: 0 }], D).off.length === 0);
check("the nudge goes only the free way, where the layout gives one", nudgeWays(185, 5, 10, 190, -1).join() === "180" && nudgeWays(77, 5, 10, 190, 1).join() === "82");
check("the layout's record in words", recordText("layout", folded).includes("NOT IN IT (more than 20 out): left knee (reads 30, the layout 185)")
  && recordText("layout", laid).includes("every joint within 20 of it"));

// the power ramp (stages.json "ramps")
const rdef = { rock: 3, sag: 0.15, steps: [{ name: "Everything off", hold: [], still: true }, { name: "Left leg", hold: ["left knee", "left hip"] },
  { name: "Everything", hold: ["*"] }, { name: "Everything, held still", hold: [], still: true }] };
const rs = rampSteps(nova, rdef);
check("the ramp's steps for a drawing: each takes the joints its names start, a star the rest; none twice; one on no channel never",
  JSON.stringify(rs.map(s => s.channels)) === "[[],[2,3],[7,1,8],[]]" && rs[0].still && !rs[1].still && rs[3].still && rampSteps(null, rdef).length === 0 && rampSteps(nova, null).length === 0,
  JSON.stringify(rs));
const ran = { rock: 3, stopped: "", steps: [{ name: "Everything off", held: 0, still: true, volts: 6.1, amps: 0.1 }, { name: "Left leg", held: 2, still: false, volts: 6.0, amps: 0.9 },
  { name: "Everything", held: 5, still: false, volts: 5.7, amps: 2.4 }, { name: "Everything, held still", held: 5, still: true, volts: 5.9, amps: 0.6 }] };
check("a sag: the last step's volts more than the fraction below the first's", !rampSagged(ran.steps, 0.15) && rampSagged([{ volts: 6 }, { volts: 5.0 }], 0.15) && !rampSagged([{ volts: 6 }], 0.15));
const rr = rampRecord(ran, D);
check("the ramp's record is good run to its end; not when it stopped, or has no steps", recordGood("ramp", rr) && !recordGood("ramp", { ...rr, stopped: "the volts fell" }) && !recordGood("ramp", { ...rr, steps: [] }));
const hard = rampSteps(nova, { ...rdef, steps: [...rdef.steps.slice(0, 3), { name: "Harder", hold: [], rock: 5, times: 3 }] });
check("a step's own rock and times; the ramp's rock and once otherwise", hard[1].rock === 3 && hard[1].times === 1 && hard[3].rock === 5 && hard[3].times === 3, JSON.stringify(hard));
const rrAd = rampRecord({ rock: 3, stopped: "", steps: [{ ...ran.steps[0], rock: 3, times: 1, ad: [] }, { ...ran.steps[1], rock: 5, times: 3, ad: [{ port: 6, raw: 150 }] }] }, D);
check("the record keeps a step's own rock and times and its AD readings, and nothing for the ramp's own",
  !("rock" in rrAd.steps[0]) && !("times" in rrAd.steps[0]) && !("ad" in rrAd.steps[0]) && rrAd.steps[1].rock === 5 && rrAd.steps[1].times === 3 && rrAd.steps[1].ad[0].raw === 150, JSON.stringify(rrAd));
check("a brown-out: the rock refused (it forgot it was armed), or no reply and then its name again; not a link that's gone",
  rampBrownout("the robot refused to rock its held servos (not armed)", false) && rampBrownout("no reply (is Get-It-Working.bas running?)", true)
  && !rampBrownout("no reply (is Get-It-Working.bas running?)", false) && !rampBrownout("the port closed", true));
const pw = rampPower(rr);
check("the drawing's power from it: holding (its held-still step), the most, its step from 1, the volts then; none from one that stopped",
  !!pw && pw.hold_a === 0.6 && pw.max_a === 2.4 && pw.max_step === 3 && pw.volts_at_max === 5.7 && pw.steps.length === 4 && rampPower({ ...rr, stopped: "x" }) === null
  && rampPower({ ...rr, steps: rr.steps.slice(0, 3) }) === null);
check("the ramp in words: its steps, the most and where; why it stopped", recordText("ramp", rr).includes("4 steps, the most 2.4 A at 5.7 V (Everything, 5 held)")
  && recordText("ramp", { ...rr, stopped: "the volts fell to 5" }).includes("STOPPED: the volts fell to 5"));

// the zero pose (stage 4 over the link)
const zb = { parts: { torso: { type: "body" }, "left knee": { type: "servo", channel: 2, zero: 103 }, "right knee": { type: "servo", channel: 20, centre: 98 },
  "head pan": { type: "servo", channel: 11 }, "left elbow": { type: "servo" } } };
const zp = zeroPlan(zb, 100);
check("the zero pose with no layout or joint map: each joint on a channel at its zero, else its centre, else the controller's, not turned; its other side named; one on no channel left out",
  JSON.stringify(zp) === '[{"name":"left knee","channel":2,"value":103,"turn":0,"placed":true,"pair":"right knee"},{"name":"right knee","channel":20,"value":98,"turn":0,"placed":false,"pair":"left knee"},{"name":"head pan","channel":11,"value":100,"turn":0,"placed":false,"pair":""}]'
  && zeroPlan(null, 100).length === 0, JSON.stringify(zp));
const zt = zeroPlan(nova, 100, layout), zof = (/** @type {string} */ n) => zt.find(j => j.name === n);
check("...in the layout's T pose: a knee straight (185, its zero), a hip straight (77), an arm out to the side (its zero 10, turned 90 to 100); a zero already found is used",
  zof("left knee")?.value === 185 && zof("left knee")?.turn === 0 && zof("left hip pitch")?.value === 77 && zof("left shoulder roll")?.value === 100 && zof("left shoulder roll")?.turn === 90
  && zeroPlan({ parts: { "left shoulder roll": { ...nova.parts["left shoulder roll"], zero: 14 } } }, 100, layout)[0].value === 104, JSON.stringify(zt));
const sat = zeroPlan(nova, 100, { joints: { "hip pitch": 90, "knee": 90, "*": 0 } });
check("...a position check, sat in the air: a hip folded 90 (167, its zero 77 turned 90), a knee bent 90 (95: its servo goes down), an arm down (10, not turned)",
  sat.find(j => j.name === "left hip pitch")?.value === 167 && sat.find(j => j.name === "left hip pitch")?.turn === 90 && sat.find(j => j.name === "left knee")?.value === 95
  && sat.find(j => j.name === "left knee")?.turn === -90 && sat.find(j => j.name === "left shoulder roll")?.value === 10, JSON.stringify(sat));
const zr = zeroRecord([{ name: "left knee", sent: 103, read: 101 }, { name: "right knee", sent: 98, read: 98 }], D, "T pose, hanging free", [{ name: "Arms down", true: true }]);
const zno = zeroRecord([{ name: "left knee", sent: 103, read: 101 }], D, "T pose, hanging free", [{ name: "Arms down", true: true }, { name: "Arms forward", true: false }]);
check("...its position checks are kept with it: one that isn't true doesn't make the record bad (it may be the drawing's joint map), and is said in words; none run is said too",
  zr.checks.length === 1 && zr.checks[0].true === true && recordGood("zeropose", zno) && recordText("zeropose", zno).includes("POSITION CHECK NOT TRUE: Arms forward")
  && recordText("zeropose", zr).includes("; 1 position check true") && recordText("zeropose", zeroRecord([{ name: "left knee", sent: 103, read: 101 }], D)).includes("no position check run"));
check("...the zero a trimmed value stands for is it less the pose's turn: an arm trimmed to 103 out at 90 has its zero at 13",
  zeroRecord([{ name: "left shoulder roll", sent: 103, read: 102, turn: 90 }], D).joints[0].zero === 13 && zr.joints[0].zero === 103);
const zbad = zeroRecord([{ name: "left knee", sent: 103, read: 112 }, { name: "right knee", sent: 98, read: null }], D);
check("its record: good with every reading within 6 of where it was sent; one further out, or with no reading, is off, in words; none held isn't good",
  ZERO_TOLERANCE === 6 && recordGood("zeropose", zr) && zbad.off.join("; ") === "left knee (sent to 103, reads 112); right knee (sent to 98, reads nothing)"
  && !recordGood("zeropose", zbad) && !recordGood("zeropose", zeroRecord([], D)));
const zc = zeroChanges(zr, "current");
const zg = zeroRecord([{ name: "left grip", sent: 88, read: 88, placed: false }, { name: "left knee", sent: 184, read: 183, turn: 0, placed: true }], D);
check("...a joint only held where it lay (a grip: no zero, no joint map) has no zero, and none is written for it",
  zg.joints[0].zero === null && zg.joints[1].zero === 184 && zeroChanges(zg, "current").map(c => c.part).join() === "left knee" && recordGood("zeropose", zg));
check("the drawing's zeros from it: one change a joint, its own value, measured, by eye", zc.length === 2 && zc[0].part === "left knee" && zc[0].field === "zero" && zc[0].value === 103
  && zc[0].how === "measured" && zc[0].variants.join() === "current" && zc[0].source === "the zero pose over its link (T pose, hanging free), 2026-12-03" && zr.pose === "T pose, hanging free");
const stood = [0, 77, 140, 97, 0, 0, 0, 22, 80];              // a standing pose, a value a channel
const sp0 = standPlan(nova, stood);
check("the standing test's pose: each joint's standing value, not shifted while it has no zero (and not ready); one with no angle in the drawing only held where it lies; one on no channel left out",
  !sp0.ready && sp0.joints.find(j => j.name === "left knee")?.value === 140 && sp0.joints.find(j => j.name === "left shoulder roll")?.value === 22
  && sp0.joints.find(j => j.name === "left elbow")?.placed === false && sp0.joints.find(j => j.name === "head pan") === undefined, JSON.stringify(sp0));
const zeroed = { parts: Object.fromEntries(Object.entries(nova.parts).map(([n, p]) => [n, n === "left knee" ? { ...p, zero: 181 } : p.joint_map ? { ...p, zero: Math.round(100 - +p.joint_map.model_deg_at_100 / +p.joint_map.direction) } : p])) };
const sp1 = standPlan(zeroed, stood);
check("...with its zeros found: ready, and a knee whose zero was found 4 below the drawing's stands 4 lower (136); the others as they were",
  sp1.ready && sp1.joints.find(j => j.name === "left knee")?.value === 136 && sp1.joints.find(j => j.name === "left hip pitch")?.value === 97 + (77 - 76.5 > 0 ? 1 : 0), JSON.stringify(sp1));
const sr = standRecord({ stood: true, joints: [{ name: "left knee", sent: 136, read: 137 }] }, D);
check("the standing test's record: good when it stood true with every reading near; not when it leant, or a joint read far out",
  recordGood("stand", sr) && !recordGood("stand", standRecord({ stood: false, joints: [{ name: "left knee", sent: 136, read: 137 }] }, D))
  && !recordGood("stand", standRecord({ stood: true, joints: [{ name: "left knee", sent: 136, read: 150 }] }, D))
  && recordText("stand", sr).includes("it stood true, 1 joint in its standing pose"));
check("the zero pose in words", recordText("zeropose", zr).includes("T pose, hanging free: 2 joints held at their zeros, each reading within 6 of it") && recordText("zeropose", zbad).includes("READING MORE THAN 6 OUT: left knee"));

// the range check (stage 4, before the zero pose): each joint moved by hand end to end, servos off, read at each
const rbody = { parts: { "left knee": { type: "servo", channel: 2, range_deg: [-45, 45] }, "right knee": { type: "servo", channel: 20 }, "head pan": { type: "servo" } } };
check("the range check's joints: every one on a channel, with the drawing's range_deg if it has one",
  JSON.stringify(rangePlan(rbody)) === '[{"name":"left knee","channel":2,"deg":[-45,45]},{"name":"right knee","channel":20,"deg":null}]' && rangePlan(null).length === 0);
const rg = rangeRecord([{ name: "left knee", channel: 2, a: 140, b: 52, deg: [-45, 45] }, { name: "right knee", channel: 20, a: 60, b: 150, deg: null }], D);
check("its record: each joint's two ends, lowest first, in the controller's units; nothing off or narrow when each moved its drawing's range",
  JSON.stringify(rg.joints) === '[{"name":"left knee","channel":2,"min":52,"max":140},{"name":"right knee","channel":20,"min":60,"max":150}]'
  && rg.off.length === 0 && rg.narrow.length === 0 && recordGood("range", rg) && RANGE_STILL === 3 && RANGE_SHORT === 15, JSON.stringify(rg));
const rbad = rangeRecord([{ name: "left knee", channel: 2, a: 100, b: 102 }, { name: "right knee", channel: 20, a: 0, b: 120 }, { name: "head pan", channel: 1, a: null, b: null }], D);
check("...a joint that didn't move (its ends within 3), or read nothing at an end, is off, in words, and the record isn't good; none read isn't good",
  rbad.off.join("; ") === "left knee (both ends read 100 to 102: it didn't move); right knee (read only one end); head pan (read nothing)"
  && rbad.joints[1].min === 120 && rbad.joints[2].min === null && !recordGood("range", rbad) && !recordGood("range", rangeRecord([], D)), JSON.stringify(rbad));
const rnar = rangeRecord([{ name: "left knee", channel: 2, a: 70, b: 130, deg: [-45, 45] }, { name: "right knee", channel: 20, a: 10, b: 120, deg: null }], D);
check("...one short of the drawing's range by more than 15, or reaching the controller's limit, is narrow, in words: kept, never what makes it bad",
  rnar.narrow[0] === "left knee: 60 units, the drawing says 90°" && rnar.narrow[1].includes("reached the controller's limit") && rnar.off.length === 0
  && recordGood("range", rnar) && rangeRecord([{ name: "k", channel: 2, a: 60, b: 136, deg: [-45, 45] }], D).narrow.length === 0, JSON.stringify(rnar));
check("the range check in words", recordText("range", rg) === `${D}: 2 joints moved by hand end to end and read at each`
  && recordText("range", rbad).includes("NOT READ AT BOTH ENDS: left knee") && recordText("range", rnar).includes("short of the drawing: left knee: 60 units"));

// in the stage's list, and in words
const language = { key: "language", n: "2", name: "Native program control", actions: [
  { do: "upload", page: "program" }, { do: "stop", page: "control" }, { do: "servos", page: "control:probe" }, { do: "nudge", page: "control:probe" },
  { do: "sensors", page: "control:probe" }, { do: "measure", step: "size", page: "model" }, { do: "film", page: "film" }] };
const r0 = rows(language);
check("stage 2's rows: the probe's open the Probe part, each with its record; the measure row carries its step",
  r0.map(x => x.here).join() === ",this,probe,probe,probe,," && r0.map(x => x.record).join() === ",stop,servos,nudge,sensors,," && r0[5].step === "size");
check("...they wait for the stop", !r0[1].waits && r0.slice(2).every(x => x.waits));
const stop = { date: D, how: "ALL OFF", sent: "x", all_limp: true };
const r1 = rows({ ...language, stop, servos: allFound, nudge: nud, sensors: sens });
check("...a good record is done, a bad one isn't", r1[1].done && r1[2].done && !r1[3].done && !r1[4].done && r1.every(x => !x.waits));
check("the records in words say what answered and what didn't", recordText("servos", found).includes("NO ANSWER from right knee, head pan") && recordText("servos", found).includes("ch 7")
  && recordText("servos", allFound).includes("every one in the drawing") && recordText("nudge", nud).includes("DIDN'T MOVE: right knee")
  && recordText("sensors", sens).includes("MaxSonar 61") && recordText("sensors", sens).includes("NOTHING from Tilt sensor"));
check("the sign-off's words carry the date alone", probeSignoff("2026-12-03 14:02") === "probe: every channel answered and moved, 2026-12-03");

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

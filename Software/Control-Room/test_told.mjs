// Tests for js/told.js (proposal 0054): what the robot is told, as a pose for the Model tab. A move
// letter becomes its library move's frames; a letter that isn't a move, or has no keyframes, is not
// shown and says why; the probe's servo messages become told and read values in their driver's units;
// values become each part's angle in the body drawing. Checked on the test RoboNova's profile, move
// library and body drawing (Software/Testbots/test_nova/: the RoboNova's, frozen; proposal 0099).
// Run: node Software/Control-Room/test_told.mjs (check_all.py does).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { ROBOBASIC, perDegOf, partsByChannel, toDegrees, poseOf, framePoses, heardLetter, heardProbe, jointGroups } from "./js/told.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
let passed = 0, failed = 0;
function check(name, ok, detail) {
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok || !detail ? "" : "\n   " + detail}`);
  ok ? passed++ : failed++;
}
const jsonc = f => JSON.parse(fs.readFileSync(path.join(REPO, f), "utf8").split("\n").filter(l => !l.trim().startsWith("//")).join("\n"));
const rn = "Software/Testbots/test_nova/", rb = jsonc(rn + "robot.json");
const body = jsonc(rn + rb.paths.body), library = jsonc(rn + rb.paths.library).moves, profile = jsonc(rn + rb.paths.profile);

check("units per degree: roboBASIC's 10-190 is 1, an SSC-32's 600-2400 µs is 10",
  perDegOf({ min: 10, max: 190 }) === 1 && perDegOf({ min: 600, max: 2400 }) === 10);
const byCh = partsByChannel(body);
check("every servo in the RoboNova's drawing is on its channel", Object.keys(byCh).length === 16 && byCh[2] === "left knee", JSON.stringify(byCh));
check("a value at the centre is the joint's zero", toDegrees({}, 100, ROBOBASIC) === 0);
check("30 roboBASIC units past the centre is 30°", toDegrees({}, 130, ROBOBASIC) === 30);
check("a joint_map direction of -1 turns it round", toDegrees({ joint_map: { direction: "-1" } }, 130, ROBOBASIC) === -30);
check("a part's own centre is used when it has one", toDegrees({ centre: 110 }, 130, ROBOBASIC) === 20);
check("µs on an SSC-32: 1800 is 30° past 1500", toDegrees({}, 1800, { centre: 1500, perDeg: 10 }) === 30);
const p = poseOf(body, { 2: 130, 31: 100 }, ROBOBASIC);
check("channel values become the parts' angles; a channel on no part is left out",
  Object.keys(p).length === 1 && Math.abs(p["left knee"]) === 30, JSON.stringify(p));

// the move library: a move's frames, from the standard pose unless it starts anywhere
const bow = library.find(m => m.name === "bow_pose") || library.find(m => m.start !== "any" && m.frames.length > 1);
const poses = framePoses(bow, library);
check(`${bow.name}: one pose per frame`, poses.length === bow.frames.length);
const last = bow.frames[bow.frames.length - 1].servos;
check(`${bow.name}: the last pose is its last frame wherever that frame sets a servo`,
  last.every((v, c) => v === null || poses[poses.length - 1][c] === v));
const std = library.find(m => m.name === "standard_pose").frames[0].servos;
const unset = std.findIndex((v, c) => v !== null && bow.frames.every(f => f.servos[c] === null || f.servos[c] === undefined));
check(`${bow.name}: a servo its frames never set keeps the standard pose's value`, unset < 0 || poses[0][unset] === std[unset]);
check("each pose is its own copy (a later frame doesn't change an earlier one)", poses.length < 2 || poses[0] !== poses[1]);

// letters on the link, with the RoboNova's profile
const moves = { moves: profile.moves, commands: profile.commands };
const [name, mv] = Object.entries(profile.moves).find(([n, m]) => m.code && library.some(x => (x.name === n || (x.aliases || []).includes(n)) && x.frames.length));
let h = heardLetter(mv.code, moves, library);
check(`the letter ${mv.code} is ${name}, with its frames`, h.move === name && h.poses && h.poses.length > 0 && h.seconds > 0 && !h.why, JSON.stringify(h).slice(0, 200));
h = heardLetter(mv.code, moves, null);
check("a robot with no move library: the move named, not shown, saying why", h.move === name && !h.poses && /no move library/.test(h.why));
const header = (profile.commands || {}).header;
if (header) {
  h = heardLetter(header, moves, library);
  check(`the header letter ${header} is a command, not a move`, !h.poses && /not a move/.test(h.why));
}
h = heardLetter("\u0001", moves, library);
check("an unknown letter is not shown, saying why", !h.poses && /not a move/.test(h.why));

// the probe's messages
h = heardProbe({ probe: "told", channel: 2, value: 120, centre: 100, perDeg: 1 }, byCh);
check("the probe setting a servo: told, with the part's name", h.told && h.told[2] === 120 && /left knee/.test(h.line) && !h.read);
h = heardProbe({ probe: "read", channel: 2, value: 118, centre: 100, perDeg: 1 }, byCh);
check("the probe reading one: read", h.read && h.read[2] === 118 && !h.told);
h = heardProbe({ probe: "told", channel: 0, value: 1800, centre: 1500, perDeg: 10 }, {});
check("an SSC-32's µs keep their units", h.units.centre === 1500 && h.units.perDeg === 10 && h.told[0] === 1800);
h = heardProbe({ probe: "off" }, byCh);
check("ALL OFF switches off every channel on the drawing", h.off.length === 16 && /ALL OFF/.test(h.line));
h = heardProbe({ probe: "off", channel: 2 }, byCh);
check("one servo off", h.off.length === 1 && h.off[0] === 2);

// The Move library's frames, grouped by limb from the drawing (nothing typed for a humanoid's channels)
const groups = jointGroups(body, 24), flat = groups.flatMap(([, c]) => c);
check("the frames' groups: a chain of joints each, then the rest, every channel once",
  groups.length === 5 && groups[4][0] === "Other channels" && flat.length === 24 && new Set(flat).size === 24, JSON.stringify(groups));
const leg = groups.find(([, c]) => c.includes(2));
check("a leg is one group, named by its first and last joint", !!leg && leg[1].length === 5 && /^Left hip roll to left ankle roll$/.test(leg[0]), JSON.stringify(leg));
check("with no drawing, one group of every channel", JSON.stringify(jointGroups(null, 3)) === JSON.stringify([["Channels", [0, 1, 2]]]));

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);

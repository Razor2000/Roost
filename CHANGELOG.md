# Changelog

What changed, newest first. One entry per day of work (or per release, once there are
tags), grouped as **Added**, **Changed**, **Fixed** and **Removed**. Why things changed is in
`Development/Decisions/`; what's next is in `NEXT-STEPS.md`.

Add to the top entry as part of every change (`Development/README.md`, definition of done).

## 2026-12-11

- **Proposal 0109 B1: how each dialect drives**: every dialect says how its robot is driven (`DRIVES`: stored moves, targets or streamed) and when ALL OFF is heard (`STOP`), in its `.py` and so in `links.json`, checked by `make_links.problems()`. The letters are stored moves heard between moves; the probe and G-code targets heard between steps (no immediate stop is sent to G-code yet); the SSC-32 and the Maestro targets heard at once. Control says it under the link once connected (`js/driving.js`). New glossary words: how it's driven, stored moves, targets, streamed, move player. PC-tested.
- **Proposal 0109 A1: one list a stage, the link proved at stage 2** (Decision 0058): stage 2's list gains the five-minute link test straight after *Try ALL OFF*, before anything moves, and its `link` record is stage 2's; the second to-do list for a robot that doesn't talk back (`actions_without`) is gone from stages 2, 3, 4, 15 and 16, and no stage needs Talks back any more. A variant with no link is held at stage 2 (`"held_without"` in `stages.json`, `robots.needs_link()`), counted, saying which add-ons would give it one, instead of greyed at stage 8, Map, Find and ROS 2; the project page's *Turn off for now* is gone. Status change, as the maintainer chose: the RoboNova Current's stage 2 (robot-tested 2026-12-03) is not started until its link test is run on the robot. 0080's group F (the beeps and the LCD) parked. PC-tested.
- **The RoboNova's back get-up stands again** (its proposal 0098; the maintainer's go-ahead): since the model got a grip on each hand (2026-12-04) the front get-up after the roll swung the arms under the chest and tipped it onto its back again; the roll now ends with the arms out to the sides and swung forward there. Simulated: Stock, Current and gyros-head stand 8 of 8 across the estimates; the two tumbles stand too. Library and 6 programs made again (recompile before downloading); the move check queued. Simulated only.
- **Proposal 0119 F1 and G3: one roboBASIC maker, and the arms' joints in their drawings**: `Software/Programming/robobasic/regenerate.py` does what the RoboNova's and the RoboZak's `regenerate_all.py` both did (which programs each variant holds, writing them, the plain Get-It-Working.bas), each keeping only its own; every program byte for byte the same. An arm's joint limits are `"limit_deg"` on its drawing's parts, its G-code letters, units, gripper command and feed in `robot.json` `"controller"` `"gcode"` (Decision 0057), read by the arm engine, its physics and its checks; the Moveo and the Thor have drawings (lengths guessed). Every move's G-code and the arm physics' verdicts the same. PC-tested.
- **Proposal 0119 D1 and D2: the MR-C3024's file, and the sensor curves in `sensors.json`** (the maintainer's go-ahead): `Software/Controllers/mr-c3024.json` holds the board's numbers, its baud, the probe's letters and every step limit (how far a walk, nudge, rock or move goes in one command), read by `Software/controllers.py`, the Get-It-Working maker (`probe.py`) and the probe dialect; a robot names its board in `robot.json` `"controller"` `"board"`. Each distance sensor's raw-to-cm curve and no-reading count are its `"raw_cm"` in `sensors.json`, read by `protocol.py` and the simulated link (its EZ1 special case gone). Every Get-It-Working program byte for byte the same, every curve the same number for every raw count. The hosted copy's file list now unloads each robot's imports, so it lists a file read at import for every robot. PC-tested.
- **Proposal 0109 accepted** (the maintainer: "Accept 0109 with those answers"), with [Decision 0058](Development/Decisions/0058-a-link-from-stage-2.md), a link from stage 2: its work written (A1 one list a stage and the link test in stage 2, B1 how each dialect drives, C1 stage 8 the driving test); the RoboNova's 0076 and 0077 parked.
- **Proposal 0109's questions answered** (the maintainer asked for them): a link assumed from stage 2; the RoboNova's Stock held at stage 2 (the maintainer's to confirm); the no-link work parked, not deleted; a changed link redoes stages 2 and 8; the three names kept, stage 8 *Driven from the Control Room* with its key `talks`; the mid-move stop tried three times on one step forward; stages 5 to 7 from Control later.
- **Proposal 0119 C1, so 0119 is done:** the add-on words in `Software/Addons/types.json` (13 types, 14 gives words, each saying whether it senses, whether mapping uses it, how a program reads it, how a greyed stage says it and which drawn joint gives it; the two signs), read by `addons.py`, `robots.py`, the roboBASIC maker and, through `js/addonwords.js`, the Add an add-on page and the project page; checked by `check_all.py`. 293 results the same before and after. `maker_files.py` now sees files read as a module is imported, so the hosted copy's maker gets `types.json`. PC-tested.
- **Proposal 0119's question 2 answered** (the maintainer asked for it to be answered): two lists, each said once: the add-on types and gives words in `Software/Addons/types.json` (part C), proposal 0114's sensor families with the sensor models in `sensors.json`, each naming its type. Part C is ready.
- **Proposal 0119 E1: the examples' gait and engine limits in their `robot.json`** (the maintainer's go-ahead): the humanoids' `"gait"` and `"get_up"`, the spiders' `"gait"`, the quadcopters' `"flight_limits"` and the cars' `"roll_damping"` and `"drive_slip"` (in `"physics"`), with a humanoid's sole and an arm's gripper tip on their drawings; the move designers and the physics read them, each keeping its numbers as defaults, and Add a robot copies them. Every example's block model, move library and 84 physics checks the same; their physics results scheduled again (press Start). PC-tested.
- **Proposal 0119's question 5 answered** (the maintainer asked for it to be answered): the examples' gait and engine limits go in a section each of their `robot.json` (the car's in its `"physics"`), a part's own numbers (foot size, the arm's tip) on that part in its drawing. Part E is ready.
- **Proposal 0119 B1: the stage rules in `stages.json`**: what redoes each stage when an add-on changes (`"redo_when"`), the big-change rule, which stages a robot made from another keeps (`"carries"`), which shared checks hold each stage up (`"blocked_by"`) and Sim readiness's other steps (`"sim_readiness"`) are written in `Software/stages.json`, read by `addons.py`, `checks.py`, `robots.py` and the project page, and checked by `robots.stage_rule_problems()`. Every variant's redo list, notes and statuses the same. PC-tested.
- **Proposal 0119's question 4 answered** (the maintainer asked for it to be answered): `"redo_when"` goes only on the stages an add-on change redoes today; a stage without it is never redone by one. Part B is ready.
- **Proposal 0119's question 3 answered** (the maintainer): one controller file per board; what depends on the firmware a board runs (an arm's G-code axis letters and units) stays in that robot's `robot.json` `"controller"`.
- **Proposal 0119 G1 and G2: a car's and a quadcopter's numbers in their drawings, and the Baja King drawn** (Decision 0057): a wheel's size, a drive motor's speed and torque, a steering servo's speed and gain, a motor's spin and its type's thrust curve are parts' keys in `body.json` (`body.py` checks them), read by `drive.py`, `flight.py` and `block_urdf.py`; the example car's `"drive"` and the example quadcopter's `"thrust"` moved into their drawings. Both engines' numbers and both block models the same before and after. A new car scales its wheels with its size. The Tamiya Baja King has a body drawing (the example car's scaled to it: every length a guess until measured). PC-tested.
- **Decision 0057: every kind keeps its joints in `body.json`** (the maintainer, answering proposal 0119's question 1): arms, cars and quadcopters move their joints, wheels and motors out of their `robot.json` blocks into their body drawing, and the real Moveo, Thor and Baja King get one; how a controller addresses a joint goes with the controller (part D). Planned as 0119's part G.
- **Proposal 0119 part A: the kinds of robot in one file** (accepted by the maintainer, "start 119"): `Software/kinds.json` holds each kind's folder, what its size is, how its moves are measured and what it can't map without, its physics engine, test robot, gamepad policy and 3D figure; `Software/kinds.py` reads it for `addrobot.py`, `roost.py`, `measure.py`, `physics_ready.py`, `testbots.py` and `cells.py`, and the Control Room's `js/kinds.js` for the Add a robot page, the gamepad and the 3D arena, their own tables gone. A kind not in the file is now an error, never quietly treated as a humanoid or a walker. Nothing it makes changed. PC-tested.
- **Proposal 0119, rules in config, not code** (Discussing; the maintainer asked for it): the rest of `Development/Config-vs-Code-Report.md` as one plan: a file of kinds, the stage rules in `stages.json`, one list of add-on words, a file for each controller, the examples' gait in their `robot.json`, one shared roboBASIC maker; one joint model left as the maintainer's question.
- **Fixed: the RoboNova's move library builds again, its standing pose level without the dart launcher** (the maintainer): `build_library.py` had stopped since the model was made with the grip on the right hand (2026-12-04): the launcher's extra 41 g on that hand had helped the left turn, whose 24 mm step back no longer reached; it's 23 mm now (`design_moves.py` `TURN_BACK_MM`; the turns to retune as a pair on the robot). The standing pose, solved again, is level (`robot.json` `standard_pose`: the hip and ankle rolls 100/100, not 101/99, which had leaned it against the launcher); the library made again (65 moves' leg frames 1 to 8 units, none of the owner's moves; no move newly invalid; `jump` marginal to OK; the arms-forward moves 2 to 3 mm less margin, 29 mm or more) and every program from it. No move was robot-tested. Simulated (balance check); the physics results to run again (queued). Every changed program needs recompiling before it's downloaded.
- **Changed: the RoboNova's numbers out of code, into its files** (the first step of `Development/Config-vs-Code-Report.md`, the maintainer): each robot's servo directions are its `robot.json` `"programming"` `"dirs"` (the RoboNova's and the RoboZak's), no longer typed in their makers or a RoboNova default in the shared `probe.py`; an add-on names its channels (`"channel_names"`) and those never moved with the others (`"never_grouped"`), so the dart trigger (ch 16, hazard G1) and the SwivelHips' hip-yaw channels are read from their add-ons by `make_probe.py`, `build_library.py` and `switch_program.py`; the Move library groups a move's channels by limb from the variant's body drawing, not the RoboNova's channel numbers. Both robots' `Get-It-Working.bas` byte for byte the same. PC-tested.
- **Fixed:** the mapping tests' robot with no physics model (`Software/Mapping/out/test_nomodel/`, `testbots.nomodel()`) is made again from scratch when the test hexapod it's copied from has changed, not reused: a copy left by another branch, in the other variant format, failed `test_batch.py` and `test_freshness.py` after a switch.
- **A folder for every variant, and statuses worked out from information** (proposals 0115 and 0117, accepted by the maintainer the same day; Decision 0056): every robot's `variants.json` split into `Variants/<Folder>/variant.json`, what's about all of them in `robot.json` `"variants"` (`Development/split_variants.py`, run once: every variant's notes, stages and add-ons the same before and after); each variant says which physical robot it is (`"unit"`) and holds its own files (the RoboNova's Current its `body.json` and `compiled.json`); another robot's robot-tested and records are never carried. The RoboNova's Stock is now the second RoboNova (RoboNova-1B), its first robot's history moved onto Current (RoboNova proposal 0118). A stage's status is worked out from the information it collects (`stages.json` `"information"`, the Model tab's Sim readiness reading it) and its records: no done buttons; the statuses typed by hand became run records (`Development/statuses_to_records.py`: every status the same before and after). PC-tested. Every saved simulation result shows out of date once (their fingerprints name the new files): press Start.
- **The Probe's debug log, the range check on the drawing, and any view drawn big** (the maintainer): the power ramp and the range check keep every log line with more than the screen shows (each command's bytes, how long each reply took, what each step held and read) and save it when they end, however they end, to the robot's `Media/Probe/Logs/<date>/` (serve.py `/api/probe-log`, kept out of git). The live view: any of the drawing's views drawn big (Front, Side, From above, or a click on a small one: the view from above was there, but too small to read), zoom from 1 to 8 times (+, −, Fit, the wheel, drag to move). The range check shows each joint in a view it swings across, and each end read as a dashed line on the drawing; nothing can be moved or held while it runs. Proposal 0117 gains: every stage's status worked out from its information and records, no done buttons. PC-tested, tried on Sim.

## 2026-12-10

- **Stage 3's power ramp does more, a range check before the zero, and proposal 0117** (the maintainer: the RoboNova may have power problems): the humanoid's ramp adds the right leg and a last step rocking everything 5 units three times over (a step's own `rock` and `times` in `stages.json`); a controller that resets part-way (a brown-out) stops the ramp and is recorded at its step; the AD ports are read at each step; stage 3 says to set the bench supply's limit above what it draws. Stage 4 starts with the Probe's **Range check**: servos off, each joint moved by hand to both ends and read, recorded with any joint not read at both ends or short of the drawing's range (nothing powered). PC-tested, tried on Sim; nothing to recompile. Proposal 0117 (Discussing): the 18 stages, each one's check and the information it collects, and a variant inheriting information, never stage statuses; proposal 0115 reworked on it.
**Added**
- **The Probe's Move about 3 to 4 times quicker** (the maintainer, from the zero pose's film): each step takes a servo 3 units, not 1, and each command 21 units, not 5, so far fewer steps and round trips; still only while Move is held (let go: it stops within one command). `Get-It-Working.bas` needs recompiling.
- **The filmed checks from the Probe** (proposal 0116, built; PC-tested): on Current and gyros-head, the zero-point check, the speed test and the simple calibration are kept in `Get-It-Working.bas` (version 7: `& <n>`, a pause `P <k>` that `N <k>` or a remote key ends, Z stops it there) and run from the Probe's *Filmed checks*, each from its template's lines between `'@CHECK_BEGIN` and `'@CHECK_END`, so a change reaches Stock's standalone programs too; Current and gyros-head no longer have those three programs (`for_variants`' new `no_link` list).
- **Proposal 0116** (accepted by the maintainer the same day; its protocol settled): the short checks (zero point, speed test, simple calibration) inside `Get-It-Working.bas`, started from the Probe's row of checks, so they need no download of their own; their standalone programs kept for Stock only; the battery check waits for 0107's power ramp.

**Changed**
- **The RoboNova's checks are quicker, and a speed test measures SPEED** (from the zero-point film of 2026-12-10, where the robot moved about 4 to 6 times slower than the timing model expects): `mv_cal_zero` at SPEED 6, holding 1 s (it was SPEED 3 and 6 s, before the program's own hold); `Zero-Check.bas` and `Calibration-Simple.bas` hold about 4 s, not 10; their `SPEED` lines before library moves (which set their own) are gone; new `Speed-Test.bas` (stage 5, on its back) swings both arms at SPEED 3, 6, 10 and 15 with the new `mv_cal_arm_swing`, the one move that takes its caller's SPEED (`Mission/Checks.md`, "Stage 5: the speed test").

**Fixed**
- **The full calibration's speed steps (59-61)** ran all three bows at SPEED 8, because `mv_bow_pose` sets its own; they now use `mv_cal_arm_swing` at SPEED 3, 8 and 15.

## 2026-12-09

**Fixed**
- **The RoboNova's on-robot volt meter** (`Humanoid/RoboNova1/Addons/Battery-LiFePO4/`): the meter bought (item 13b) has two wires, red and black, so lead 6's drawing is now its own; lead 5's 5-wire drawing is marked as item 10's, the volt/amp meter not bought.

## 2026-12-07

**Added**
- **A guide for new people** (`Product/Guide.md`): the Roost, robots, variants and add-ons; the 18 stages and what each needs; what the hosted copy and a copy on a PC can do (and the two gaps: no real robot from the hosted copy, no page to make an add-on); adding a robot or an add-on and sending it back. Linked from the README, `CONTRIBUTING.md`, `Product/README.md` and the Roost's Variants and add-ons card (in place of proposal 0048).
- **Proposal 0113 accepted and mostly done** (the maintainer, 2026-12-07): the RoboNova's finished proposals out (0094, 0036); stage numbers brought to today's by name, the old sensor stages and `builds.json` gone from its docs; the shared READMEs' frozen status lines replaced by today's status (the Control Room's first day kept at its end); each real robot's README opening with a line to it on the hosted copy, the robot table and the guide. Then (the maintainer: "bring them up to date") the RoboNova's `Mission/` pages: the arc in the four phases, the variants as they are, the add-ons ranked by group with which variant has each part, the obstacle course on today's stages, the results linked instead of copied, the old variant names gone; and its README's phase table to the 18 stages. Proposal 0113 done.
- **Proposals 0112 and 0113** (Discussing): the hosted copy doing everything for the robots and add-ons it has (Real over Web Serial, changes kept in the browser and downloaded, checks and fit in the page, Add a robot to the end, an Add an add-on page), and the robots' documents brought up to date.
- **The new media, and one setting for videos** (the maintainer, 2026-12-07): 720p, H.264, no sound (`Media/README.md`, "Videos"; `Development/Coding-Standards.md`); the RoboNova's power-test and zero-point films (133, 66 and 112 MB made 9, 5 and 6 MB) and the zero-point and Sharp photos in `Humanoid/RoboNova1/Media/2026-12-0*/`, their references pointed there; the originals with sound in `Media/Private/2026-12/`.

- **Proposal 0112 accepted** (the maintainer, 2026-12-07: Real after a one-time tick, one set of changes until Forget, the add-on page on the PC first, Python only when it's used) **and its first step built: the Add an add-on page** (`addaddon.html`, `Software/addaddon.py`, `serve.py` `/api/addaddon`): a new add-on for a robot, started from one already in the Roost, changed in a form with the whole file beside it, checked as it's typed, written by **Create**; linked from the variant dialog's *＋ A new add-on…*. The guide's step 5 uses it.
- **Proposal 0114** (Discussing): real add-ons made from ideal ones: each category an ideal add-on with an ideal model per family (for the demo robots), a part's numbers (its range, beam, noise) in `sensors.json`, and a robot's add-on made from its category, saying only what's real.
- **Proposal 0115** (Discussing): a folder for every variant, Stock included, each with its own files and the rest inherited up its `from` line; a second robot of the same kind as a variant (the second RoboNova is Stock until its first sensor makes it RoboNova-1B); stages marked as each robot's own not carried between robots.

**Removed**
- **40 finished proposals taken out** of `Development/Proposals/` (the 26 done, 0062 to 0074 parked, 0045 declined): the planning history, kept in git; every link to them made plain text, their rows out of the proposals' table.

## 2026-12-02

**Added**
- **The RoboNova's long-range Sharp IR add-on** (2026-12-06, the maintainer's own part, identified from `Humanoid/RoboNova1/Media/2026-12-06/sharp-sensors-1.jpg`): `Humanoid/RoboNova1/Addons/IR-Distance-Long-Range/`, a Sharp GP2Y0A02YK0F (20-150 cm) on one AD port (a `pin` setting, default AD6), simulated with the scanning head's existing `sharp-gp2y0a02` model, with a wiring drawing: red and black cross over between the sensor's JST plug and the AD port's. PC-tested; the identification is from the photo until the sticker on its back is read.
- **The RoboNova's stored zero points recorded** (2026-12-06, from the maintainer's photo and film of roboBASIC's Set Zero Point window after Write Settings): the 16 values it shows, before and as written, in `Humanoid/RoboNova1/Mission/Checks.md` (stage 4), by where each box is on the screen. The screen's right side is the robot's left (the maintainer), so the record has them by channel too; eight channels have no box in that window.
- **The zero write test is in the RoboNova's `Get-It-Working.bas`** (2026-12-06, the maintainer's numbers; PC-tested, not compiled or downloaded yet): `robot.json`'s `"zero_test"` has the left arm group's zeros, 100, 104, 104 for ch 6 to 8 from the photo and 100 for ch 9 to 11, which the window doesn't show (agreed by the maintainer: the test leaves those three at 100 whatever they held).
- **The Probe draws a humanoid from its drawing too** (2026-12-04, the maintainer: "draw the humanoid from its drawing like the others"; proposal [0111](Development/Proposals/0111-the-live-view-from-the-drawing-and-where-an-add-on-sits.md), step 2b; PC-tested, seen in the preview on the RoboNova and the RoboZak): front view with every joint's channel, the side and the view from above small on the right. Each joint is posed from its zero as its joint map says, for every kind. The hand-drawn humanoid stays only for the Probe opened on its own.
- **Every body drawing has a view from the side and one from above** (2026-12-04, the maintainer: "add the side view and top down to all kinds drawings"; proposal [0111](Development/Proposals/0111-the-live-view-from-the-drawing-and-where-an-add-on-sits.md), step 2a; PC-tested, seen in the preview): a drawing may have a third view (`body.py`), and all 11 drawings have every part placed on each (a humanoid's: front, side, above; an arm's: side, above; a car's, spider's and quadcopter's: above, side), on five new outlines (`outlines.js`). An add-on's part is placed on each by its mount (`mounts.json`). The Probe's live view shows the other views small beside the main one; the drawing's editor switches between all of them. **The new spots are first placements by rule, not measured** (the RoboNova's included): drag them in the drawing's editor where they're wrong.
- **The Probe's live view is drawn from the robot's own drawing** (2026-12-04, the maintainer: "yes write it and do the first change discussed"; proposal [0111](Development/Proposals/0111-the-live-view-from-the-drawing-and-where-an-add-on-sits.md), part A step 1; PC-tested, seen in the preview on the Spider and the demo arm, car and quadcopter): inside the Control Room, the Probe is sent the variant's body drawing and draws every part where it is, on what it hangs from, so a robot with more legs or joints than its kind's example shows them. A joint turning across the view swings what hangs from it; one turning toward or away is a dial with a needle; a motor has an arc for its speed; sensors show their AD port and reading. A humanoid keeps its front-and-side picture (its drawings have no side view yet) and names any joint its drawing has beyond it. The proposal's part B (an add-on's place set in its fitting details, Off the robot the default) is written, Discussing.
- **The RoboZak's Get-It-Working program** (2026-12-03): `Humanoid/RoboZak/Programs/stock/Get-It-Working.bas`, made by its own `regenerate_all.py` with its servo directions from its CDs; the maker moved from the RoboNova's `make_probe.py` to the shared `Software/Programming/robobasic/probe.py` (the RoboNova's program byte for byte the same); the RoboZak's `robot.json` gains its programming section. PC-tested, not yet compiled.
- **The RoboZak's Bluetooth** (2026-12-03): the RoboNova's Bluetooth module moved over in place of its voice board, a RoboZak add-on of its own (`Humanoid/RoboZak/Addons/Bluetooth/`) on Stock; its stock variant now talks back over a serial link.
- **Proposal 0109** (written 2026-12-03, Discussing): the link from stage 2 for every robot, and how a robot is driven. A link assumed from stage 2 (a variant with none held there; the second to-do lists and the no-link programs parked), the link test moved into stage 2, each dialect saying how its robot is driven (stored moves, targets, streamed), and stage 8 kept as the driving test with the stop timed in mid-move.
- **The power ramp, over the link** (proposal 0107, B2): stage 3 for a robot that talks back is done lying in its start layout from the Probe's **Power ramp**: more of it held at each step and rocked a little, the meter's volts and amps typed in, stopped on a sag, at Stop, ALL OFF or Esc; its record writes the drawing's power and the stage marks itself. Each kind's steps are in `Software/stages.json` (`"ramps"`). A robot that can't talk back keeps the native power program. PC-tested, tried on Sim.
- **The power ramp has a Close button** at every step and while it's working (everything off, nothing recorded). **Fixed:** the Probe's servo list no longer shows the last connection's readings as this one's (on Sim, a joint was marked off the layout from the real robot's last reading).
- **A standing test ends stage 4** (the maintainer, 2026-12-03): once the zeros are saved, the Probe's zero panel offers it: the robot's standing pose worked out from the new zeros, lifted while it moves there, set on its feet with hands close, and the person says whether it stands true; recorded. PC-tested, tried on Sim.
- **The seated zero pose sits on a thick book, feet over its edge** (the maintainer, 2026-12-03: the ankle is in the middle of the foot, so flat on a table the heels lift the legs; checked against the URDF's foot).
- **The RoboNova's URDF made again with a grip on each hand** (the maintainer, 2026-12-04: "urdf only has a left grip - but both are installed", then "yes rebuild the urdf"; the model's own checks pass, seen in the preview): until now the URDF was the robot as found, its right hand the dart launcher (off since 2026-11-29). `robot.json`'s `"export_defines"` now sets the block model's right hand to a grip, so the URDF has `R_thumb` on `R_grip` (ch 15) in place of `R_dart` on `R_dart_aim`; `joint_map.csv`'s row and `body-current.json`'s follow. `"model_includes"` takes `{"addon", "settings"}` to say the model has a grip on **each** hand (`weights.py`, `robots.py`), so Current weighs exactly the model and Stock has both grips taken off. `generate_urdf.py` reads the joint table with the export's settings. The right grip's servo is taken to sit as the left one's does (42 mm from the elbow: not measured; `RoboNova.scad`). The four dart meshes went to the Recycle Bin. **Stale now, for the maintainer to rerun:** the RoboNova's move checks in the physics and the arena tables that rest on them. The dart launcher add-on names a link the model no longer has: fitting it again wants the URDF made with it.
- **The 3D model leaves out an add-on the variant doesn't fit** (the maintainer, 2026-12-04: "the dart is off, but it still shows on the urdf"; tried in the Control Room's preview): the RoboNova's URDF is the robot as found, dart launcher and all, and the physics already dropped the launcher's link for a variant without it (`weights.absent`); the 3D viewer now does too. `/api/robot` says which links a variant hasn't (`absent_links`), the Model tab names its variant to the viewer, and the viewer's own variant picker follows.
- **The RoboNova's other add-ons on its drawing and in the Probe's live view** (the maintainer, 2026-12-04; tried in the preview with the RoboNova's own wiring and pretend readings): `body-current.json` now places the tilt sensor (AD0), the LED pair (AD1), the light sensor (AD2), the IR receiver (AD7) and the Bluetooth module, at default spots: each one's place, and the way it points, is a guess to correct in the ✎ Robot dialog. The live view draws every sensor its variant's drawing places (not only the chest and head ones) and its other placed add-ons, each with a mark in the key; `/api/robot` gives each sensor's spot and `drawn_addons`. `wiring.json` made again. The Probe's sensors table says where each one is drawn ("drawn on its chest, high, its right side; points forward") in place of saying nothing.
- **The Probe's live view of a humanoid shows its placed sensors** (the maintainer, 2026-12-04; tried on the demo robot and on the not-connected drawing with a pretend reading): a sensor the body drawing places (the RoboNova's chest MaxSonar) is a square with its AD port in the front view and, in the side view, a beam ahead of it. On a real robot the number and the beam are its last real reading, and there's neither until *Read the sensors*; before, a real robot's drawing showed no sensors at all. Add-ons the drawing doesn't place are still listed under the view.
- **R restarts the Control Room's server** (the maintainer, 2026-12-04; PC-tested with pretend key presses, not yet pressed in its window): in the window `Start-Control-Room.bat` opens (`watch.py`), R restarts `serve.py` now and Q stops it, as Ctrl+C does; on macOS and Linux the letter then Enter. R also starts it again after it has stopped on an error.
- **The Probe's live view of a humanoid shows its joints** (the maintainer, 2026-12-04; tried on the demo robot): each joint is a disc with its channel beside it, blue while its servo holds and ringed when it's the one selected, on plain limbs; a small view from its right side sits in the top right corner, for the joints that swing forward and back (shoulder, hip and ankle pitch, the knee), which the front view could only show as a shorter limb. An arm swung forward now looks shorter from the front too. The key lists the new marks. A robot's own wiring shows every joint it names: the RoboZak's hip yaws (a sixth disc at the top of each leg) and its pincers.
- **The zero write test, a quick test** (proposal 0110, step 4a2; the maintainer, 2026-12-04; PC-tested, tried on the demo robot): does a zero written to the controller (roboBASIC's `ZERO`) shift where its servos go? `Get-It-Working.bas` (version 6) writes the left elbow's stored zero +10, measures where `SERVO` and `MOVE` then put it, and writes the zeros back, from three buttons in the Probe's Zero pose with a table of results. It isn't in the program until `robot.json`'s `"zero_test"` has the six zeros the controller holds now (`"now"`): a `ZERO` line rewrites its whole group. To be replaced by the full write of a robot's zeros.
- **Stored moves in `Get-It-Working.bas`, run from the Probe** (proposal 0110, step 4a; the maintainer, 2026-12-04: "Yes, in Get-It-Working"): the program (version 5) keeps the RoboNova's standing pose, walks, turns and side-steps (`robot.json` `"stored_moves"`), and `# <n>` runs one to its end: refused unless armed and every servo those moves drive is held. The Probe's standing view offers them once it has stood true. A stored move isn't stopped by ALL OFF or the remote, only by its switch. To compile and download again. PC-tested, tried on Sim.
- **Proposal 0110, Calibrate after the link** (Discussing; the maintainer asked for the calibration step to be updated, 2026-12-04): stage 5 for a robot that talks back in three parts (held: zeros still true and the joint map corrected from the position checks; on its feet: walks and turns; its sensors over the link), dropping the routine's opening steps that repeat stages 2 and 4. Accepted the same day, with where part B's moves run still open (proposed: in `Get-It-Working.bas`). Nothing built.
- **The standing test has its own button after Save** (the maintainer, 2026-12-04: he couldn't find it; it was a second card on the Zero pose's opening screen, greyed until the zeros were in the drawing, which the demo robot's never are): once the zeros are saved, **Go to the standing test** sends it, still held and only while Move is held, to its standing pose from the zeros as nudged; it's the panel's sixth step. Run by itself later, it's still on the opening screen. **Fixed:** the Probe ignored the Control Room's newer plan while the panel was open, so the opening screen's standing test stayed greyed after a save; it's now taken up when the panel closes. PC-tested, tried on Sim.
- **The T pose is the only zero pose, moved to only while Move is held, with position checks after** (the maintainer, 2026-12-04, from his film of the RoboNova sat against a box: its legs don't lie flat and nothing sets how hip, knee and ankle share a bend): *Sat, legs out* and reading zeros with the servos off are taken out. The Probe's Zero pose is steps along its top: read lying down, servos off; switched on where it lies; lifted, it moves only while the Move button is held down; every servo in one table, left beside right, each with − and + (1 unit, or 5) that move it as pressed; then the position checks (`Software/stages.json` `"zero_checks"`: arms down, arms forward, sat in the air), their answers kept in the record, each check with its picture (`Software/Control-Room/Robot-Probe/poses/`); save. PC-tested, tried on Sim.
- **Zero poses to pick from, with pictures** (the maintainer, 2026-12-03): each kind's poses are in `Software/stages.json` (`"zero_poses"`), shown in the Probe with a drawing of each. The humanoid's first is **Sat, legs out**: servos off, set against a table, a box and a book; every joint is read, then confirmed by switching each on where it read; hands free, nothing to hold. The T pose, hanging free, stays as the second. PC-tested, tried on Sim.
- **The zero pose is the T pose, hanging free** (the maintainer, 2026-12-03): each joint goes to where its drawing puts its kind's start layout's pose, not to the controller's centre, so a limb can be judged straight and level by eye; its zero is worked out from where it's trimmed to; a grip, with no angle in the drawing, is held where it lies. Proposal 0108 (Discussing): a camera overlay to trim against, and the joints' places measured from photos.
- **Zero, over the link** (proposal 0107, C1): stage 4 for a robot that talks back is done from the Probe's **Zero pose**: every servo switched on where it lies, then, the robot held by the person, all sent slowly to their zeros and read back, each beside its other side; a joint that looks off is trimmed a unit at a time, and Save writes the values as the drawing's zeros. Nothing to download. A robot that can't talk back keeps the native zero check. PC-tested, tried on Sim.
- **The power ramp can be run again after stage 3 is done:** its button stays in the Probe, and a new run replaces stage 3's record and the drawing's power (on the robot, 2026-12-03, there was no button once the stage had marked itself).
- **The power ramp says plainly to type the peak** (the most amps and lowest volts while it rocks): on the robot, 2026-12-03, the settled reading was typed instead.
- **The joints' lengths are asked for at stage 4, after the zeros,** not at stage 2 (the maintainer, 2026-12-03): stage 2 finishes on the probe's records and the drawing's sign-off.
- **Fixed:** Esc now stops the robot from the Probe while the typing is in a box.
- **The nudge in one command** (`Get-It-Working.bas` version 4, `P`; proposal 0107, A4c): on the robot (2026-12-03) a joint's nudge took 7 to 14 s, because each command waits about 2 s to be read and a nudge was four of them (hold, out, back, off). The robot now does all four for one command and answers with what it read at the start, out and back. The page uses it when the program has it. PC-tested; needs compiling and downloading.
- **Fixed:** with no variant picked in the Control Room (the robot's main one showing), stage 2's last row didn't sign off the drawing or mark the stage ("no variant called ''"), and the findings were saved as `robot-findings.json`: both now use the main variant's id (found on the robot, 2026-12-03).
- **The nudge, in the servos' list** (proposal 0107, A4b; after the second run on the robot): one way and back, the
  other way only if the first is blocked (a grip against its hand); the question in the joint's own row; a Nudge on
  each row and **Nudge the rest** for those with no pass yet; each button says what it did; a servo whose reading
  has jumped since Find servos is switched off, not moved; each joint's numbers saved with the findings. The start
  layout's words: feet over the table's edge. PC-tested, tried on Sim.
- **A start layout** (the maintainer, 2026-12-02; proposal 0107, A4a): each kind of robot has a layout it's laid in by hand, servos off, before the stages done lying down: the humanoid's is a T pose on its front, legs straight and a little apart (`Software/stages.json` `"layouts"`). Find servos' readings are held to it (within 20 units of where each joint's drawing puts that angle; the ankles and grips aren't), recorded as a new row of stage 2; on Real the nudge is refused until it's good; and a joint that's free one way only, lying there, is nudged that way and back. Control and the Probe show its words; the demo robot lies in it. PC-tested and tried on Sim; the first run on the robot (folded up, arms by its sides) is why.
- **`Get-It-Working.bas`, in place of `Probe.bas`** (proposal 0107, B1; the maintainer's name for it): one program for the stages done over the link, lying down. The probe's commands as before, and, new: a slow move of one servo (`W`, a unit at a time at a pace set by `V`; the nudge uses it), and, only once armed (`Y` and two bytes that aren't text), moves of every *held* servo together: a rock up and down (`U`, the power ramp's load) and to targets (`Q`, `M`, the zero pose). A servo that hasn't answered with a position is never moved, ch 16 never with the others (hazard G1), Z or the remote's Power key stops a slow move part-way, and the Bluetooth module's own lines can't start one (RoboNova proposal 0097). The dialect is still `probe` (version 2: `Software/Links/dialects/probe.py`); `commands.py` and `/api/command` take `walk`. The RoboNova's variants, notes and docs name the new program; `Probe.bas` is gone from its `Programs/`. PC-tested (`test_probe.py`: 27 checks in the roboBASIC interpreter); not yet compiled or run on the robot.
- **Stage 2 by the probe** (proposal 0107, accepted by the maintainer 2026-12-02; Decision 0054; part A): for a variant that talks back, Native program control is done in Control over its link. Its list is *Try ALL OFF*, then the probe's *Find servos*, the new *Nudge each joint* (5 units each way and back, the read-back checked, one key press a joint for *that's the one*; refused on Real until the stop is recorded) and *Read the sensors*, then the guessed lengths (the Measure dialog, saved at once). Each is compared with the variant's drawing and add-ons (`js/probecheck.js`), recorded in the stage's notes (`servos`, `nudge`, `sensors`) and shown in its row; the findings are saved to the robot's `Media/Probe/` (`/api/probe-findings`). With every row recorded the drawing is signed off and the stage marks itself robot-tested, on Real only (`/api/stage-done`, which checks the records again). Stage 8 keeps the link test and Drive; a variant that doesn't talk back keeps the show-me film. PC-tested, and tried on Sim; not yet on the robot.
- **Proposal 0107** (written 2026-12-02): get it working over the link. From the maintainer's films of 2026-12-02: for a robot that talks back the probe becomes stage 2 and a power ramp, lying down, stage 3, with one program for both.
- **Proposals 0105 and 0106 accepted and built** (the maintainer, 2026-12-02): the variant's sensors from its add-ons in the probe and Control's side column, a drawn sensor held to its add-on's pin; the stage's to-do above Control's work area, *Try ALL OFF* recorded (every servo limp) and a five-minute link test recorded, in the variant's stage notes (`POST /api/stage-record`) on Real and shown on the project page, kept on the page only on Sim. PC-tested on Sim. Left in 0105: `wiring.json` made from the drawing, the examples' sensors linked to add-ons.
- **Proposal 0106** (Discussing): the stage in Control, its to-do where the work is, the stop and the link tested and recorded; 0105 also gives the side column's Readings by sensor name.
- **The probe's live view: Robot or Camera,** chosen above it and remembered: Robot draws the demo robot, or on Real (and before connecting) the robot as the probe last told it; Camera shows a webcam or a phone's stream and its controls. PC-tested on Sim.
- **Proposal 0105** (Discussing): the probe lists the variant's sensors from its add-ons (raised by the maintainer: the RoboNova's probe shows one sensor of its five).
- **The hosted copy on GitHub Pages** (proposal 0030): `.github/workflows/pages.yml` publishes the repository from `main`, with the simulation player's data made there; Pages switched on at https://razor2000.github.io/Roost/. PC-tested under the site's prefix; the first publish is on the next merge to `main`.
- **On GitHub, public** (proposal 0030): the repository made again and `main` pushed; CI passed on Windows, macOS and Linux the first time; `main` takes changes only by a pull request with the three checks passing (squash merges, no force-push or deletion); secret scanning, push protection, Dependabot alerts and private vulnerability reporting on; the logo's link (`REPO_URL`), the issue forms' link and their `idea` and `safety` labels; the social preview. The maintainer asked to review every pull request (`.github/CODEOWNERS`; `CONTRIBUTING.md` says how a change gets in).
- **The first commit** (proposal 0003, Done): phase 0's structure in place, everything the allow-list keeps committed at once; then press Start once (the queue holds every out-of-date result).
- **Nothing shared is the RoboNova's** (the maintainer, 2026-12-02): proposal 0104 accepted and done (the roboBASIC reader, writer, check, switch and keywords in `Software/Programming/robobasic/`, set up with each robot; the RoboNova's scripts thin; its programs byte for byte the same; `test_robobasic.py` on a made-up robot); the default robot is `roost.json`'s `"default"` (`robots.default_name()`, `profiles.default()`, the Control Room's first robot, the URDF viewer and the player), never typed in code; each robot lists its generated files in its `robot.json` (`"generated"`, read by the AI guard and checked); `check_all.py` makes and checks every robot's programs; the physics engine takes a robot's feet from its `robot.json` only; the maker takes the link's speed from its port or add-on; `/3d/` and `/battery/` gone from `serve.py`; `programs.py --regenerate`. The demo robots' move checks and arena tables queued again (the physics engine's code changed).
- **Decisions 0051 and 0052 accepted** by the maintainer (a robot's programs in `Programs/<variant>/`; one Python program maker).
- **A variant's programs made by the Control Room** (proposal 0096, Decision 0052): the Program tab's *Make it for this variant* (and a stage's *Upload* step) makes a program for the chosen variant now, checks it (roboBASIC's check, the RoboNova's dart rule, a note for each channel the variant hasn't) and writes it to `Programs/<variant>/`; saving a variant remakes its programs; the hosted copy makes them in the page by Pyodide from `maker-files.json` (`Software/Programming/maker_files.py`); the RoboNova's program makers are function calls (`gen_bas.make`, `make_routines.make`, `make_probe.text`, `regenerate_all.make_program`); `check_all.py` fails a made program that fails its check and checks the hosted copy's file list. PC-tested.
- **Decision 0052** (Proposed), and proposal 0096 changed at the maintainer's word: one Python program maker, run in the page by Pyodide on the hosted copy, not ported to JavaScript.
- **roboBASIC programs made for a variant** (proposal 0080, steps E1, E2, E4 to E6): `Software/Programming/robobasic/` (`maker.py`, its say_/hear_ routine files, `test_maker.py`): a template says what it means and the maker writes how, for the variant's ports (a live link, beeps with provisional pitches, the LCD) and add-ons (`read_distance`, `read_tilt`, `read_light`); each robot's `commands.json` (the RoboNova's), checked on its Checks tab; `sensors.json` `"robobasic"` and the add-on `"program"` section; a template's `' Needs:` line; the Program tab shows what the variant's programs answer by, hear and read. PC-tested; no robot's templates use it yet. The project page's How it talks card is now **What it can do** (step E7): how it answers, what it senses, what it can be told by, which programs it runs.

**Changed**
- **CI runs on Windows and Linux, not macOS** (the maintainer, 2026-12-07; Decision [0055](Development/Decisions/0055-no-macos-in-ci.md)): GitHub's macOS machines stalled until the 15-minute limit three times, blocking pull requests whose other checks passed. `checks.yml` drops `macos-latest`, main's required checks are Windows and Linux, and `Development/Platforms.md` and `CONTRIBUTING.md` say so.
- **On its front, not its back** (the maintainer, 2026-12-02): the RoboNova's on/off switch is on its back, so for the stages done over the link it lies on its front. The stages' lists say *with its switch in reach*; the RoboNova's notes say its front. `Power-Test.bas`, written for its back, isn't safe face down: its guide and header now say its stop is the bench supply's output (bench supply only).
- **The camera page records sound unless it's switched off** (`Robot-Camera/camera.html`): the films of 2026-12-02 had none, so the beeps that announce each step were lost. The microphone is taken as it is (no noise or echo clean-up, which would take beeps for noise), the format names a sound codec (MP4 with AAC in Chrome), the choice is remembered, and the REC mark and the status line say *+ sound* or *NO SOUND* while it records. PC-tested (a recording made in the page played back with sound); not yet tried with the robot's beeps.
- **The RoboNova's power test lies down** (the maintainer, 2026-12-02): on the robot that day the standing version stood leaning back, folded into its bow until its body was level, and fell forward (filmed; its step log and the film disagree, and the recordings have no sound). `Power-Test.bas` now runs with the robot on its back throughout, ten steps and no get-ups (`Power-Test.template.bas`, made again for each variant; `Mission/Power-Test.md`, the filming session's steps, `test_robot_program.py`). It measures holding and moving, not carrying its weight: that waits for the zero check. PC-tested; not yet compiled or run on the robot.
- **The RoboNova's `Zero-Check`, `Power-Test` and `Probe` compiled** in roboBASIC (the maintainer, 2026-12-02), recorded in `Humanoid/RoboNova1/Software/roboBasic/compiled.json`; not yet run on the robot.
- **The proposals' statuses and ticks brought up to date** (each checked against the code, the live site or `freshness.py`): 0030 (the hosted copy is live) and 0048 (no result out of date) Done; 0060, 0093, 0095 and 0096 Done in the table too; 0041, 0078, 0080 and 0087 In progress, not Accepted; 0080's E4 to E6, 0091's step 3 and 0078's results step ticked; 0105's and 0106's table rows given their missing columns.
- **The RoboNova's probe comes second** (the maintainer, 2026-12-02): proposal 0008, try the probe, moved up to follow 0004 in its list, ahead of the filming (0005 to 0007): the built software waiting on the robot hangs on the probe's first real run.
- **`NEXT-STEPS.md` lists open work only** (the maintainer, 2026-12-02): done lines and their dates taken out (the changelog has them); what's built and waits to be tried on the robot, and what waits on the maintainer's word, each in one list. **Proposals 0062 to 0074 Parked** (the simulations to help with building robots), each to come back when a step on a real robot meets its problem. **Generalise later:** built for the robot first, moved into `Software/` when a second real robot needs it (`CLAUDE.md`). A file past about 1,000 lines is split when next changed (`Development/Coding-Standards.md`).
- **The real robot first, and proposals only for features** (the maintainer, 2026-12-02): `NEXT-STEPS.md` opens with "Now", the RoboNova's steps on the robot ahead of new shared work; a small change needs no proposal, just its pull request and this line ([Decision 0053](Development/Decisions/0053-proposals-only-for-features.md), `CLAUDE.md`, the proposals page, whose stale "until it's on GitHub" note is gone). The example car's saved physics results committed from the maintainer's Start after PR #4.
- **Proposal 0105 done** (steps 5 to 7): each robot's `wiring.json` is made from its drawing (`Software/body.py --wiring`, checked exactly; listed as generated in its `robot.json`), and the ✎ Robot dialog's and the probe's save go into the drawing; the four example robots' Stock drawings lose the sensors their Stock never had (the maintainer's choice: the simulator already ran them without), the example car's Ok keeping its scanner's; the hosted copy lists the variant's sensors too (`maker-files.json` "sensors", the page's Python); a variant with none says *No sensors*. The RoboNova's channel 16 note moved from its wiring file into its drawing. PC-tested.
- **Control, ready for the real robot:** connecting on Real no longer starts a mapping session (a sensor check and a scan, which can move it) until the variant's stage 8, Talks to the Control Room, is robot-tested; the top bar stays in view, so ALL OFF is always on screen; the probe's frame is as tall as its page (one scrollbar). PC-tested on Sim. The Hazard Log's M5 says both (the maintainer's OK).
- **A robot's programs one folder deep, by variant** (proposal 0060, Decision 0051 Proposed): what you download is in `Programs/<variant>/` (the RoboNova's `stock/`, `current/`, `gyros-head/`; `Probe.bas` and `Mapping-Robot.bas` only where it talks back; the Baja King's sketch in `Programs/stock/car_driver/`), made by `regenerate_all.py` (`robot.json` `"programming"`: `programs`, `sources`, `for_variants`); the Program tab and `/api/programs` by variant, the compile record by variant; a new robot gets `Programs/stock/`. The RoboNova's folder flattened: `Simulation/`, `robonova1.json` and `wiring.json` at the top, the probe's scripts into `Software/roboBasic/` with the Windows fix, the servo decoding into the ESP32 add-on, the chair into `3D-Models/`. Every path naming them changed; the RoboNova's move checks and arena tables queued again (their fingerprints name the paths). PC-tested.
- **The Hazard Log for the new stages** (proposals 0093 and 0095, the maintainer's OK): G1 names Launches things, M5 stage 8's first moves from the Control Room, M6 the link's dropouts recorded there. 0093 and 0095 Done.

**Fixed**
- **`Get-It-Working.bas` no longer takes 10 s over a nudge** (on the robot, 2026-12-02; protocol version 3): it looked for the PC's stop on the link at every unit of a slow move, and each look took about 2 s (ERX waits that long for a byte). No command reads the link part-way now: each is short instead (a walk at most 20 units, a rock 5 each way, a move 5 units and asked again), the PC's ALL OFF is obeyed when the one under way ends, and the remote's Power key still stops one part-way. A walk on a servo that's already held starts from where it was last sent, not from a fresh reading. To compile and download again. PC-tested (`test_probe.py`, 29 checks).
- **The nudge waits for the slow move** (on the robot, 2026-12-02: *no reply* though the joints moved): `Get-It-Working.bas` answers a slow move only when it's over, and the controller takes longer over each unit than the 8 s the probe gave the whole move. The probe now gives it 60 s, takes the position from the move's own answer (three fewer commands a joint) and logs how long each move took to answer. PC-tested; the robot's timings will say whether the program's loop needs changing.
- **The RoboNova's `test_robot_program.py`** read its move library and profile from where they were before the folder move; it now takes both from `robot.json`. A scan of every path the code builds found no other wrong ones.
- **The probe inside the Control Room follows the link** (proposal 0055): its own Connect and Disconnect worked apart from the side column's; now they're hidden there and the probe connects and disconnects with the app's link (Sim: its demo robot; Real: through the link), ALL OFF kept. Opened on its own, it keeps its own Connect. PC-tested on Sim.
- **The simulation player's balance view** stopped with "D is not defined" (`sim-player.html`): its title read a name only the course views have.
- **The RoboNova's simulation player data** failed on Start: its export script still read the profile from `Software/Mapping/` in the robot's folder; it now takes it from `robot.json` (`paths.profile`). Queued again for Start.

## 2026-12-01

**Added**
- **18 stages: Talks to the Control Room and Launches things** (proposals 0093 and 0095): stage 8 tests the link (the probe over it, readings, round trip and dropouts, ALL OFF, Drive), and stages 1 to 7 are done by native programs; Handles things split from Launches things; a stage a variant hasn't what it needs for (`"needs"`: Talks back, a grip, a launcher) is greyed, left out of its count and never where it is now (`robots.py` `can`/`counted`, the project page, the Home tab through `GET /api/greyed`, the README's robot table); the dart launcher gives `launches` (the library's `dart` needs renamed by a script on its text); a link redoes stage 8 alone; the RoboNova's Probe.bas moved to stage 8. PC-tested. Decision 0050 accepted by the maintainer.
- **Each robot's checks, in the Control Room** (proposal 0099, steps 4 to 7; Decision 0050, accepted by the maintainer 2026-12-01): `Software/checks.py` (shared checks by what a robot has, its own module, robot.json `paths.checks`, and its own code's tests, `"tests"`; the record in `out/checks/` with since when and what changed; what each failure holds back; slow ones only queued, a `check` kind on the Experiments queue); a **Checks** tab under each robot, a summary under the stages on its project page, a ✗ mark on its Roost box (`/api/checks`, `/api/checks/all`, `/api/checks/queue`; the fast ones run again when a file in its folder changes or the app saves). The RoboNova's checks (programs strict, the dart rules, Owner-Safe-Start, the simulator on gyros-head, its sketches listed) and every robot's results up to date, variants, drawings and library moved out of `check_all.py`; the seven tests that still read real robots now run on the test robots (the test RoboNova got a few programs), the Thor's Asgard G-code is its own test; the eight JavaScript tests that read robots' files now read the test robots (step 9); `check_all.py`'s tests read no robot the app can change (the generated-file checks, `test_ai_guard.py`'s pattern check among them, still read the robots to compare files). Proposal 0099 Done.
- **The test robots** (proposal 0099, steps 1 to 3): `Software/Testbots/`, one frozen robot per kind and the test RoboNova with its own frozen files; the engine tests run on them only (`check_all.py` sets `ROOST_TESTS_ONLY`, and `robots.py` then lists no real robot), so a change made in the app can't make the check fail. Seven tests of particular robots wait for step 5 (the robots' checks).
- **The RoboZak's sensors corrected** (the maintainer): the accelerometer is two-axis, on AD5 and AD6; the light sensors are in the soles (and the chest), not the thighs; the controller chip's v2.5 is a factory label, its firmware probably 2.7x; the gyro on a shoulder, the voice board on ETX/ERX and the radio receiver on PWM2 (both on the MR-C3024's top-left header: the receiver now on Stock); the receiver's details from Robot Store (HK)'s listing (10 g, 25 mA, the Zebra 4FM's codes as 9600-baud serial); the IR sensor on the head.
- **The RoboZak's photos** (`Humanoid/RoboZak/Media/`): 13 photos of it opened up, published without their GPS location, camera data and hidden HDR image (pixels unchanged); the originals kept in its `Private/`.
- **The RoboZak's sensors** (`Humanoid/RoboZak/Addons/`): seven add-ons of its own found in photos of it opened up, placed on the ports its CDs' programs use; Stock now has the gyro, accelerometer, IR proximity sensor, the Remocon's IR sensor and the voice board (the radio receiver and light sensors not yet). The example's placeholder chest sensor taken out of its drawing; its wiring, model, moves and `fits.json` made again.
- **Published, then taken down:** the first commit was made and pushed to a public GitHub repository (proposals 0003, 0030), then at the maintainer's word made private and `main` taken back to no commits: phase 0's structure comes first. CI's first run failed before any check (`astral-sh/setup-uv@v10` doesn't exist); the workflow now names `v10.4.1`.
- **Proposal 0104, roboBASIC a shared language** (Discussing): its tools from the RoboNova's folder into `Software/Programming/robobasic/`, for the RoboNova and the RoboZak. Proposal 0103 and Decision 0049 now give the RoboNova a reference role (its maker's moves imported locally to check its model, never used by its programs).
- **Proposal 0103, importing a robot's maker's moves, with Decision 0049** (Discussing; Proposed): the RoboZak's CD moves as its starting library, imported on the PC only, each checked like any move; narrows 0027. The RoboZak's CDs cleared of 87 MB of installers and menu pages (to the Recycle Bin), their index updated.
- **Proposal 0102, a robot's own standing pose** (Discussing): `robot.json` may give the pose the robot really stands in, with its source; the basic moves stand in it and fit the legs' offsets to it. The RoboZak's CD pose first.
- **A gamepad on Drive** (proposal 0100, steps 3, 4 and 6): a USB pad drives the robot on Control's Drive part (`js/paddrive.js`: ALL OFF's button at once, a held direction again only after the robot's answer, nothing once the pad or page is gone, armed only once seen to press its directions and ALL OFF; humanoids and the demo robots); the Gamepad… dialog (`js/paddialog.js`) saves a move per direction and button in the robot's `gamepad.json` (`/api/gamepad`); Hazard Log M5 and new M11. PC-tested under Sim; the real pad and the robot are the maintainer's.
- **The gamepad test in the app** (proposal 0100, steps 1, 2 and 5): `js/gamepad.js` reads and draws a pad (shared with the Drive part to come), `gamepads.json` names known pads' buttons (the Picade Player X's to be given), a Gamepad tab beside Machine and *Test a gamepad ›* on Control's Drive part; `test_gamepad.mjs`. The pad driving a robot (step 3) waits for the maintainer's OK. PC-tested.
- **The RoboZak** (`Humanoid/RoboZak/`): Hitec's 20-servo humanoid with swivel hips, made by `Software/addrobot.py` from the 18-servo example humanoid; on the MR-C3024 with the RoboNova's HSR-8498HB servos, a pincer on each arm (the probe finds their channels); its model and moves made again; every other number a guess and every stage not started; its partwork issue moved into its `Third-Party/`, and its 15 CDs indexed there (the programs give the pincers ch 9 and 15, now in its drawing and wiring, and the shoulder rolls 30 = arms down, now in its joint map; model and moves made again); `fits.json` made again.
- **The variant dialog** (proposal 0087, built as 0080's D2 and D3): `js/variantdialog.js` in place of the table of ticks: the budget bar and what it would redo as you go, a settings form per fitted add-on, ✕ and Swap for…, the add-ons to add by type with a search (greyed with why when they won't fit), Save off while anything is over. Stock's add-ons can change too (0052's rule changed), with a warning naming what goes out of date; Save queues those reruns (Start is the maintainer's). PC-tested.
- **How it talks, on the pages** (proposal 0080, D1, D4, D5): `GET /api/variant/fit` (a variant's fit, or its add-ons as they would be); the Variants page's Budget column; the project page's How it talks card (its ports drawn with a key, the answer, the sign picked); Control's link column naming the live ports; the Program tab naming the build it needs. D2's variant dialog drawn in the proposal for the maintainer's OK. PC-tested.
- **Control: one page to connect, probe and drive** (proposal 0055, steps 1 to 7): Connect, Probe and Direct control become one page, the link, what the robot runs, its readings and the last 5 lines in down the left, Probe | Drive | Terminal on the right, opening on the part that fits the program and offering to switch (never by itself); only the part shown takes keys. The probe sends through the app's one link on Real (`js/probelink.js`), so ALL OFF and Esc reach its controller too (Hazard Log M5). The 3D model moved to the Model tab; the old addresses still open Control on their part. PC-tested; not yet tried with the robot.
- **One place for the Control Room's choices** (proposal 0075, Done; Decision 0048): `js/state.js` holds the robot, its variant and summary, Sim or Real, the connection, the Map page's arena, stage, run and look-around and the open tab (`get`, `set`, `on`; what's remembered listed once); `js/bridge.js` sends the pages in iframes their choices (the probe its wiring). The hidden robot and link pickers, `chosen`, `setRobot`, fake `change` events and the `robotchange`, `variantchange`, `linkchange` and `tabopen` events are gone; `test_state.mjs` fails if they come back. Nothing the person sees changed. PC-tested in the browser pane.
- **Proposal 0100, a gamepad on Direct control** (Discussing): a USB pad (the Picade Player X first) driving the robot through the Control Room's link, one button always ALL OFF, a held direction sent again only after the robot's reply. A **gamepad test page** with it (`Software/Control-Room/gamepad-test.html`, not linked yet): any USB pad shown live, its stick, buttons and axes, sending nothing; the proposal puts it in the app, checked before a pad drives. Also 0099's missing row in the proposals' table.
- **The RoboNova's basic sensors, one add-on each** (proposal 0094, Done; PC-tested): the as-found bundle split into `lcd-backpack` (new `on_robot` setting: held off the robot, as now, it weighs nothing but still draws its current), `tilt-sensor`, the new `led-pair` (simulated as a short-range IR ray, `Software/sensors.json`, guessed) and `light-sensor` (a new gives word, `light`), and `maxsonar-ez1`, each on a pin its `pin` setting chooses. The add-on format gains `pins_from` and `off_robot_when` (`Software/addons.py`). Current and gyros-head fit them (gyros-head's tilt sensor on AD5); the bundle stays, marked split. The model weighs the four sensors, not the LCD: the torso 580 g to 560 g, the URDF made again; Current's torso 20 g lighter. The LED pair and light sensor on the left shoulder (the maintainer), whose mounts now hold 2 on a humanoid (`mounts.json`); `robot.json` places both shoulders. `fits.json` made again; `test_weights.py`'s Stock and Gyros-head numbers follow. The physics draws the LCD backpack's box only when it's on the robot. The demo robot runs a variant on the sensors its mapping program reads and names the rest (the LED pair: `sim.py` `readable()`, the Control Room's `not_read`), in place of refusing it. The RoboNova's reruns were already queued.
- **An arm in the physics** (proposal 0085, Done; PC-tested): `Software/Simulation/physics/arm_physics.py`, its base clamped to a desk, its servos' torque, its moves as the arm engine has them (a new `pick_place` carrying 0, 50 and 100 g) and a verdict (holds, carries, OVER TORQUE, HITS THE DESK, DROPS IT) on the move check, scheduled; `test_arm_physics.py`. `block_urdf.py`: an arm drawn from the side stands upright at zero. The example arm: 700 g, a 6 V supply; the position add-on gets a place on an arm (its base).
- **A wheeled robot in the physics** (proposal 0084, Done; PC-tested): `Software/Simulation/physics/drive.py`, a car's wheels on their own joints (`block_urdf.py`: a wheel a cylinder on a continuous joint), its drive through a differential and its steering servo, turning in the bicycle-model sum's circle (within 5 %), with `test_drive.py`. The example car is now the desktop car (22 cm, 400 g, 2S, wheels 13 cm apart). Its drives (`drives.json`: steps of speed and steering) and their verdict against its mapper's profile (its circle, its stopping distance: the profile's new `stop_m`, 0.17 m) on the move check; scheduled for Stock, OK and Good.
- **Drops** (proposal 0084): an arena's edges a robot falls off, which no sensor sees and the explorer keeps a car its stopping distance from (`rnmap/sim.py`, `explorer.py`, `profile.py`; `test_drops.py`); the table top's edges are now drops, drawn dashed red in the arena editor.
- **A flying robot in the physics** (proposal 0083, Done; PC-tested): `Software/Simulation/physics/flight.py`, each drawn motor a thrust with its twist, a hover sheet (thrust to weight, hover throttle or "can't lift off", amps, minutes) and a simple flight controller (height, place, tilt, heading), with `test_flight.py`. The example quadcopter is now the desktop micro quad (75 mm, 35 g, 1S): its thrust, battery, mounts and a block URDF (`block_urdf.py`: a body with nothing turning is one link round every part). Its flights (`flights.json`: targets the controller follows) and their verdict (flies, can't lift off, LEAVES THE BOX, TIPS, LANDS OFF, NO HEADROOM) on the move check, a column per variant with each one's hover sheet; scheduled for Stock, OK and Good.

**Changed**
- **Hazard Log G1 reworded** (the maintainer, 2026-12-01): the dart rules are now the RoboNova's checks in the Control Room (its Checks tab, a ✗ on the Roost), no longer in `check_all.py` or CI (proposal 0099).
- **`THIRD-PARTY.md`'s public copies checked again:** cassinis.it named for CD1's English half (manuals, roboBASIC v2.5, the templates); roboBASIC v2.72 has no public copy found (RoboSavvy's 2011 thread found none), its second copy on the RoboZak's CD noted. Proposal 0103 links the cassinis.it templates for the RoboNova's reference import (linked, never copied), with an open question on importing from that download.
- **The browser pane's Control Room on 8771** (`.claude/launch.json`): its server no longer shares port 8770 with the maintainer's own Control Room, and fails to start rather than moving to a port its start command doesn't use (`"autoPort": false`).
- **Proposal 0100's open questions answered** (still Discussing): the pad's button choices in the robot's folder, a pad lost while held stops sending only, the stick turns and the shoulder buttons step sideways, humanoids and the demo robots first, a known pads file, the test page beside Machine; **The work** written (seven steps).
- **Proposal 0054 (Model tab, Sim readiness):** everything on the PC is done and is now in `Product/Features.md`; the proposal stays In progress for the robot check (the maintainer's).
- **The structure before the first commit** (the maintainer): proposals 0060 (programs one folder deep, `Programs/<variant>/`), 0093 and 0095 (18 stages, numbered once), 0096 (every variant's native programs made by the Control Room and kept in git, the maker in JavaScript too) and 0099 (tests on test robots, one per kind; each robot's checks in the Control Room) accepted with their open questions answered, and put in `NEXT-STEPS.md` phase 0 ahead of 0003, with 0080's group E routines. The proposals' table brought up to date (0091 Done).
- **Proposal 0055's open questions answered** (Accepted by the maintainer the same day): Control offers to switch parts (never by itself), only the part shown takes keys, the side column shows the last 5 lines in, the 3D model goes to the Model tab; brought up to date with 0041, 0075, 0054, 0080's D5 and 0100, and **The work** written (eight steps).
- **Proposal 0075's open questions answered** (still Discussing): the pages in iframes get one bridge in it, files changed on disk stay events, the robot's summary goes in the state, a decision record when it's accepted; its problem recounted against today's code and **The work** written (six steps).
- **Ready for phase 5:** proposals 0061 (its RoboNova steps handed to 0076 and 0077), 0086 (the example humanoids' move check run on Start) and 0090 (the hooks) marked Done; 0048 waits only on the queue now running. `NEXT-STEPS.md` says so. Also 0061's missing row in the proposals' table.
- **Proposal 0101** (*Discussing*): why the RoboNova's Current heads home with the floor half mapped: its frontiers lie in obstacles' safety zones, where the explorer never plans while exploring, and with no compass it misses home anyway. Squeezing through the zones while it knows under 90 % of the area, and Map and Find needing a heading: a compass, a lidar, a scanning head or a gyro, not an IMU alone (the maintainer's idea): simulated in scratch, arena E, Current with a compass 0 to 18 of 30 done, the OK car 19 to 29, the OK spider 8 to 21, none worse.
- **The physics supplies a run's own variation too** (proposal 0089, the maintainer): each arena run draws how much its walks and turns differ from the measured ones, and its veer, from the move check's 10 varied runs, not the profile's guesses (the RoboNova's turns: 14-17 %, guessed 25 %); the battery's sag stays the profile's. The move check now gives medians and a robust spread, so one odd run doesn't swamp a move. Every move check and arena table to make again (queued).
- **The RoboNova walks straighter and turns further** (proposal 0098): its walk waits 300 ms on each standing foot (the drift halved to 0.8 cm and 0.8 degrees a call, the quick first weight shift having jerked it left), its turns scuff 24 mm forward and 24/18 back (13-15 degrees, was 8-11); simulated, 10 varied runs each, all up. Only those four moves changed in the rebuilt library; its move check and arena tables queued. Also: a table's record of what it was made from drops what no row uses any more, and an arena table waiting on a move check says so.
- **The RoboNova's move library rebuilt on the measured model** (proposal 0098, the maintainer's go-ahead): its two get-ups found again (the front get-up's arms 15 degrees forward for the lean back, the back roll's arm push at SPEED 11), 44 of 82 moves changed by the measured sizes, statuses and notes kept; the balance report and all 8 programs made again (`Calibration.bas` too). A walker's measured moves now go out of date with the library moves they ran (`cells.checks_hash`). Its move check and the arena tables queued. Found with it: the Robot Camera's step finder fails its test at exactly the model's speed on the new timelines (it takes a hand pressing the remote for a part's first move); left as it was, its own piece of work.
- **Proposal 0089** (Accepted by the maintainer): brought up to date after 0082 to 0085; the maintainer's answers written in (each profile move's `"physics"` field, 10 seeded runs for the spread, what each kind must keep); its steps written; **Decision 0047** (physics before the arena). Its step 1 done: each mapper profile move's `"physics"` field (`rnmap/profile.py`, `test_profile_physics.py`): the walkers' library moves, the example car's commands as drive steps and the quadcopter's as flight targets (agreed by the maintainer). Its step 2 done: `Software/Simulation/physics/measure.py` measures each mapper move 10 times with the estimates varied (passes in 9 of 10), saved by the move check (`results.json` `"measured"`); `test_measure.py`. The maintainer: the RoboNova keeps the rule (its get-ups fail, so no arena runs until one passes); the arena's spread never below the profile's. Its step 3 done: `Software/Mapping/physics_ready.py` (which moves a run may use, refused or left out with why), tested on a small test robot (`test_robot/`, `test_physics_ready.py`). Its step 4 done: every arena run asks it (only the moves that passed, the measured numbers, a refused run skipped with why), scheduling refuses or queues the move check first (a what if's too, measured on its add-ons' weights), the tables follow the physics they used and say so; the arena tests run on a test RoboNova (`test_nova/`, `testbots.py`). Step 5 done, and 0089 with it: + New greys what can't run (with why) and offers + Move check, the Move library shows each move's measured numbers.
- **Proposal 0099** (*Discussing*): the developers' check (`check_all.py`) only on frozen test robots, one or more per kind, never on a robot the Control Room can change; what's tested on each robot today becomes its checks in the Control Room, per variant: passed or failed, since when and after which change, and what each failure holds back (stages, the moves mapping leaves out, stale tables, programs). Five open questions.
- **Proposal 0098** (*Discussing*, the RoboNova): why its get-ups fail in the physics on every variant (simulated): the front one was tuned leaning on the dart launcher's contact, which Stock and Current don't have; the back roll stops balanced on the torso's flat top; the 27 Nov measured sizes tipped Stock over the edge. Not servo strength, speed, friction or mass. Two changes to `design_moves.py` (the arms 15° forward for the lean back, the roll at SPEED 11) make both stand on Stock and Current in 29-30 of 30 varied runs (gyros-head's roll 20 of 30); how to bring them in is the maintainer's choice.
- **The RoboNova's paper add-on manuals, photographed** (by the maintainer; out of git, in its `Third-Party/Addons/`): the grip, tilt sensor, MaxSonar EZ1 (Hitec's sheet and the data sheet), Bluetooth module and gamepad, and the Futaba capacitor's leaflet. Their READMEs gain what's new: the tilt sensor is one axis on one AD port, with its wire colours and reading range; Hitec's MaxSonar sheet (any AD port, wires, the washers); the Futaba capacitor rated 16 V, for 4.8 V or 7.4 V receiver supplies. `THIRD-PARTY.md` lists them. The Bluetooth README says where Hitec's guide takes the module's power: the 5 V and GND pins of the top header beside ERX/ETX, not a servo channel (on this robot it's on a servo channel: to measure). The tilt sensor add-on corrected from its sheet: one AD port, 5 g, 1 mA (was two ports, 6 g, 5 mA; no variant fits it yet, so no results change).
- **Proposal 0094** (*Discussing*, the RoboNova): its five open questions answered by the maintainer: the tilt sensor on AD0 only (one axis); the 2009 LCD held off the robot, so `lcd-backpack` with an `on_robot` setting (`false` now) in place of a new `lcd-2009`; the LED pair simulated as a short-range IR sensor; each add-on's own weight counts (`test_weights.py` changes with it); the Bluetooth module on Current. Its **The work** written (7 steps: pins from a setting and "off the robot" in the shared add-on format, the LCD's and sensors' add-ons, the LED pair's sensor model, Current and gyros-head refitted, the rule and records), and the four questions it raised answered by the maintainer (`"pins_from"`, `"off_robot_when"`, the model weighing the four sensors only, a `light` gives word); every question answered, six steps Settled.

**Fixed**
- **The AI guard's test on a fresh clone:** the RoboNova's player data is kept out of git, so its generated-files pattern is marked `"local": true` (`Development/generated.json`) and may match nothing; the test now checks a local pattern's files really are out of git.
- **An arena table's refused rows no longer keep it out of date** (`Software/Mapping/freshness.py` `still_refused`): a variant the arena run refuses (proposal 0089) keeps a row saying why, and that row went stale whenever its robot's physics results changed, though running it again would only be refused again, so the check never passed. Now it's up to date while its variant is still refused, and stale once it could run. `test_freshness.py`.
- **`serve.py` refuses a port already in use** (the maintainer, 2026-12-01): on Windows Python's server could share a port another program was listening on, so two Control Rooms both answered on 8770; it now asks for the port to itself (`SO_EXCLUSIVEADDRUSE`), says what to do and exits. A restart by `watch.py` straight after requests still works. `test_serve.py`.
- **Choosing another robot, or another variant of it, disconnects first** (the maintainer, 2026-12-01): the link was carried over; now it's let go at once and closed (the probe's use of it too), and what the last robot said is cleared: the terminal, the counters, what it runs, the readings and any warning (`js/link.js`).
- **A robot added while the Control Room was open** now opens from the Roost: `openRobot` (`js/main.js`) reads the robot list again before giving up (it was read once, at page load, so the new box did nothing).
- **A turn the physics measured counts as one on the spot again** (`rnmap/explorer.py`): measured turns drift a centimetre, so the explorer had found none for the RoboNova (no turn to recover with after a bump, no look sweeps); one moving under a quarter of the robot's radius now counts. Current mapped 77 % of arena E instead of 58 %. Every arena table made again (queued).
- **The Robot Camera's step finder at any speed** (PC-tested): `breakdown.js` tries the robot's speed at 1x, 1.15x and 1.3x the model's and keeps the best fit, and won't take a movement for a part's first move sooner than the part's beeps and the earlier part's end allow (a hand pressing the remote). It finds every step again on the rebuilt move library's timelines at the model's speed (it had put 54 of 80 pretend runs 4-9 s out), and from 1x to 1.6x on the old and new timelines alike, every step within 2 s (a held pose ending a session, the advanced calibration's step 63, is now placed the usual 4 s pause after the part before, `keyPause`, not 3 s); `test_breakdown.js` 17 of 17.
- **The queue runs an arena experiment's move check first** when it reaches one whose move check hasn't run (proposal 0089; the first Start had run the old arena experiments ahead of the move checks, every run skipped); rerunning a table marks a refused variant's rows with why and queues the rest; + Everything offers only variants the physics check doesn't refuse; an out-of-date table names whose physics results changed.
- **The Experiments tab's physics results, before a robot's first move check** say so in general words by the robot's name, and what comes next (its move check queued: ▶ Start; or + Move check), in place of "no physics results for Arm/Example-Arm yet: schedule a move check".
- **A variant's ✎ dialog on the Variants page** (`js/project.js`): it failed when the page was opened directly, reading the project page's robot rather than the one it was given. Found while browser-checking proposal 0094: Current's add-ons are listed, and ticked in its dialog with the LCD's `on_robot` false.

## 2026-11-30

**Added**
- **The RoboNova's Bluetooth module read** (`Humanoid/RoboNova1/Addons/Bluetooth/README.md`): mode 3, authentication off, 4800 baud, firmware ESD100 v1.1.1, whose `AT+BTKEY` answers ERROR; factory-reset after Windows refused 1234 and 0000, and set back to mode 3 and 4800 baud (`AT+UARTCONFIG,4800,N,1,1`); Windows then paired with 1234 and text went both ways (PC-tested); the module's CONNECT/DISCONNECT messages to the robot noted.
- **Proposal 0097** (*Discussing*, the RoboNova): the module's CONNECT / DISCONNECT lines read by its programs, never as commands; CONNECT confirms the link at start-up, DISCONNECT stops and stands it.

## 2026-11-29

**Added**
- **Proposals 0093 to 0096** (*Discussing*): 0093, Handles things and Launches things, the last stage of Use it advanced split in two, each greyed for a variant without the add-on it needs and a stage that can't be done not counted; 0094, the RoboNova's basic sensors one add-on each; 0095, Talks to the Control Room, the link a stage of its own after Matches its simulation; 0096, a variant's native programs made by the Control Room.
- **One part, one add-on** (`Software/Addons/README.md`, the maintainer): add-ons as individual as they can be.
- **The spider's moves** (proposal 0082, done): `hexapod_moves.py`, the shared gait maker (each foot placed by solving its leg against the model, a stance centred on the centre of mass), the example spider's library (stand, sit, the tripod walk and turn, the wave walk), each frame's margin 19 mm or more; in the physics the walks go 53 mm of 60 and the turns 22° of 24; its move check scheduled. The recordings' support-polygon picture passed to 0072.
- **0082 to 0085 accepted, and the spider on the physics** (proposal 0082 steps 1-3): the four demo robots' proposals brought up to date and accepted with the maintainer's answers; the example spider's model (its block URDF from its drawing, a ball under each foot), joint map and `robot.json` sections, standing in its pose; the support polygon (`support.py`); `physics.py` by kind (its root link, the floor's friction, what counts as up). **Changed:** on a drawing seen from above pitch lifts the part; the hexapod outline and both spiders' drawings mirrored to match the car's and quadcopter's.
- **A drawing for every variant, and the side view** (proposal 0049, built with the suggested answers): add-ons say the parts they bring (`"parts"`); a variant with no drawing of its own gets one composed from its parent and those parts (`body.drawing()`, `GET /api/body`): the RoboNova's Gyros-head and the demo robots' Ok and Good now show their parts; a full copy that drifts from its parent fails the check; the demo humanoids have a side view (`humanoid-side`), which places the model's parts forward and back, with a loose above-or-below check and the editor's Front / Side switch.
- **The side view, and a drawing for every variant, designed** (proposal 0049, *Discussing*): what a side view adds (forward places in the model, pitch swinging, a loose check), every variant's drawing composed from its parent and its add-ons' parts, a drift check for full copies; five questions for the maintainer. Found: 9 of 11 variants with add-ons fall back to stock's drawing.
- **Mirror, a photo, and a robot's own drawing changed** (proposal 0049, part 4): Mirror a limb to the other side; a photo of the robot to draw over, written into its folder at Create; the editor for a robot already here (the ✎ dialog's *Change its drawing…*), saved whole after a review, checked with its wiring and joint map (`POST /api/body?whole=1`, `body.robot_problems`). **Fixed:** a new robot's drawing written one part to a line (`body.dumps`), so the Measure dialog can save into it; a robot made from another with no variant named starts from that robot's main variant's drawing.
- **The Add a robot page's drawing editor** (proposal 0049, part 3): step 2 changes the drawing it starts with: pick, drag, rename, channel, axis and which way, range, length, + Add, Take off; sent with the lengths not typed scaled to its size (`js/bodyedit.js`). **Fixed:** `addrobot.scale_body` scales an `offset_mm` too.
- **The Add a robot page** (proposal 0049, its first two parts, the design agreed with the suggested answers): `addrobot.html`, five steps from a kind's example (or a robot here, by a body change), each change checked by the new `POST /api/addrobot?check=1` (`addrobot.plan()`, nothing written), **Create** writing the folder; opened from the Roost's ＋ box and a project page's *＋ New robot from this one*; the drawing's editor comes next.
- **The Add a robot page, designed** (proposal 0049, *Discussing*): its own page from the Roost's ＋ box, the five steps with what each shows and sets, the checks as it's filled in, the hosted copy's answers.json, five parts to build in order, and five questions for the maintainer.
- **The drawing's URDF with a model's meshes, and the match test** (proposal 0049, the URDF step's first part): a part on the body may say exactly where it is (`offset_mm`), a joint's axis may be signed (`-pitch`); `block_urdf.py` puts a 3D model's meshes on the drawing's links by servo channel and `match()` says how far a drawing is from its model. The RoboNova's drawings gained their hips' and shoulders' offsets and the model's signs on seven joints: every joint now within 0.5 mm of the model, all but the elbows turning its way (checked at stage 2's sign-off; until then its URDF stays the model's). Every robot's drawing makes a URDF MuJoCo loads (`test_block_urdf.py`).
- **Sim readiness lists what isn't simulated** (proposal 0091 step 6, which finishes 0091; its step 5's move of the player's export into `Software/` handed to 0046): a new step, *Its sensors simulated*, ✔ when the simulator models every sensing add-on the variant fits, else ░ naming each (the RoboNova's Current: its as-found electronics); `js/readiness.js` takes the variant's fit from `fits.json`. Browser-checked on the Model tab.
- **The readers by variant, and `builds.json` goes** (proposal 0091 step 4c): the physics, its results and cells, the freshness check, `batch.py`, `serve.py`, the Control Room's Move library, Experiments and model viewer, `addrobot.py`, `make_timeline.py` and `check_all.py` work by variant (`--variant`, the move library's `"variants"` from `weights.py`), not by build; the three `builds.json` and each variant's `"build"` are gone (Decision 0014 replaced by 0046); the physics results are stale once and queued. Checked in the browser: the Move library's variant filter leaves Stock 76 moves, Current 70, Gyros-head 73; the Hazard Log's M8 now says variants, and the variant picker's tooltip no longer names builds.
- **What a move needs, with the move** (proposal 0091 step 4b): a library move's `"requires"` (add-on names) is now `"needs"`,
  what an add-on gives (`dart`, `hip_yaw`, or `{"gives": "grip", "mount": "hand_l"}`), written by `build_library.py` and
  `basic_moves.py` (the RoboNova's `library/moves.json` had only `requires` renamed; the example humanoids' libraries were made again). `weights.py`
  `validity(robot, variant, move)` gives `{"valid", "why", "warn"}` as `build_library.py` worked it out for a build;
  `dart-launcher` gives `dart`, `swivelhips` `hip_yaw` (two new gives words). An add-on's `fits.needs` can name a gives
  word: `addons.fit` refuses the low ToF without an add-on giving `onboard` (the ESP32 head); a port kind (`display`)
  stays a port need. `test_weights.py` and `test_builds.py`
  check it against the old builds. `builds.json` stays until step 4c.
- **A variant's weights from its add-ons** (proposal 0091 step 4a, nothing reads it yet): `Software/Simulation/physics/weights.py`
  (`weights(robot, variant)`, `absent(robot, variant)`) and `test_weights.py`: the RoboNova's Stock and Current and the
  example humanoids' stock, ok and good weigh what their builds did, to the gram and the point (Stock 5 g lighter: it has no
  Bluetooth module). `robot.json` gains `"model_includes"` (the RoboNova's model weighs its left grip, dart launcher,
  as-found electronics, IR receiver and Bluetooth module) and `"mounts_at"` (each mount's link and point; checked by `robots.py`); an add-on's
  `at` may be `{"above_mount": [x, y, z]}` (the generic LiDAR's 2 cm over the head); add-ons gain `own_link`, `presses` and
  `recentred_by_moves` (the Hitec grip's `at` goes: each hand's weight sits at its mount, so Gyros-head's right grip is on
  the right forearm).

**Changed**
- **The RoboNova's Current, as it is now** (the maintainer, 2026-11-29): the dart launcher (with its Sharp sensor) and the Bluetooth module off, a grip on each hand (left ch 9, right ch 15). `variants.json`, `body-current.json` (the right grip in place of the launcher's aim), `wiring.json`, the move library's per-variant fields (its moves kept as they were, not rebuilt) and the robot table follow; Current no longer talks back, so its Native program control is the show-me probe. The tests that took Current to be the 3D model itself now give its own weights (the model still carries the launcher).
- **The RoboNova's move library is kept as built on the 19 Nov model** (the maintainer): a rebuild on the measured model
  (27 Nov) designs 27 moves differently; `Humanoid/RoboNova1/Software/Simulation/moves/README.md` says why and how a rebuild would be done.
- **AI assistants work in batches** (`CLAUDE.md`): asked to go on with a proposal, an assistant does every ready step in one turn, stopping only where the maintainer is needed, and runs the check and the bookkeeping once per batch; the settled-step agent takes all the ready settled steps in one hand-off (in place of one at a time, from 0053), and `check_all.py --quiet` prints only failures and the summary (the guard's docs check uses it). The trade-off: fewer chances to redirect between steps, for far less re-reading per step. The guard now also counts a full check that fails (it saw only passing ones, so a failing check was asked for again; `.claude/settings.json`, `PostToolUseFailure`).
- **The low ToF is its own add-on** (proposal 0091 step 3d, the last old simulator key, 7low):
  `Humanoid/RoboNova1/Addons/Low-ToF/` (`low-tof`, a VL53L5CX on the low front mount, read by the ESP32 head) in place
  of the ESP32 head's `low_tof` setting; an add-on's `max_m` setting cuts its part's range (`rnmap/fit.py`: the low
  one maps to 1.5 m, as the key did). `test_fit.py` checks all 18 old keys. No variant fits it yet; that it needs the
  ESP32 head waits for step 4.
- **The demo robot by variant, checked in the browser** (proposal 0091 step 3c): the Simulated sensors menu, a sonar
  variant (`S EZ1`), the turning head, an IR one and the ✎ dialog worked; a LiDAR variant is refused, saying why. Fixed
  in passing: a variant the demo can't speak has an empty value in the menu (was its whole sentence), the demo robot's
  two refusals no longer nest brackets (`transports/sim.py`), and the Experiments page says variants, not stages.
- **The throne fits the Prusa's bed** (`Humanoid/RoboNova1/Chair/Chair.scad`, the maintainer's request: 250 x 210 x
  220 mm): the side fins are 14 mm (were 16), so the seat and backrest are 201 mm wide (were 205); the backrest's STL
  lies with its length along the bed's 250 mm side (233.6 x 201 x 20.9; the base is 201 x 195.4 x 140.3). The file
  now has the bed's size and stops with an error if either part outgrows it. STLs and the dimensions render made again.

**Fixed**
- **The throne's charging-slot bezel** stops at the seat top: it hung 5.5 mm below the backrest's tongues, into the seat.

**Added**
- **A warning when a session's context gets large** (proposal 0090, the maintainer's request): the AI guard
  (`Development/ai_guard.py`) reads the last reply's token counts from the transcript when a message is sent and at
  the end of a turn, and the first time 400k, 600k or 800k tokens is passed it tells the maintainer and the assistant,
  so the session can be wrapped up and a new one started. Again after a compaction; `ROOST_CONTEXT_WARN` changes the
  marks. PC-tested (`test_ai_guard.py`, and this session's own transcript piped through the hook).

## 2026-11-28

**Removed**
- **The simulator's keys** (proposal 0091, step 3c; Decision 0046): `STAGES`, `stages.py`, `sim-stages.json` and each
  variant's `"sim"`; the Control Room's demo robot runs a variant's fit (from the generated `Software/Mapping/fits.json`,
  so the hosted copy too), a folderless profile its kind's demo robot's variants; "Your own stage" removed until a
  what-if form (phase 5); the player's data by variant (the main one and the next).

**Added**
- **Runs and experiments by variant** (proposal 0091, step 3b): a run is a robot's variant (its fit), or a "what if"
  an experiment names by its add-ons; runs are cached by fit, one table row per variant; old queued specs read as the
  variants their keys stand for; every saved table out of date until the reruns (queued) run. The RoboNova's as-found
  MaxSonar is simulated, so Current is a front-sonar run.
- **The simulator takes a variant's fit** (proposal 0091, step 3a): `SimRobot` runs from a fit as well as an old key;
  each key's add-ons, as a fit, map exactly as the key does (`test_fit.py`); scan times come from the parts
  (`sensors.json` `read_s`, a pan servo's 0.3 s a stop).
- **A variant's fit, from its add-ons** (`Software/Mapping/rnmap/fit.py`, proposal 0091, step 2): each sensor's model,
  direction and height (its mount's share of the robot's height, a set height winning), the heading sensor, the
  position fix and the robot's move set; the old simulator keys give the same fits (`test_fit.py`, 7low excepted until
  step 3). Add-ons' height settings lost their defaults, so the mount decides unless one is set (the MaxSonar's was
  0.25 m, 8 cm above where it's simulated).
- **The sensor models in one shared file** (`Software/sensors.json`, proposal 0091, step 1): each part's beam, range and
  noise, keyed by the part, with the heading sensors and position fixes; the simulator's kits are built from it (the
  same numbers); an add-on's `"simulate"` names its part (or one chosen by a setting), checked by `addons.py`, and
  `check_all.py` names the five sensing add-ons with no model yet.
- **Mounts on every add-on and drawn part** (proposals 0087 and 0080, step B3): where each add-on goes (the generic
  ones by kind, each robot's own), the examples' drawn sensors on theirs, `mounts_each` and mounts in `once` in the
  add-on format; the maintainer's picks: a car's scanner on the roof, the example car's front bumper holding 2, the RoboNova's
  compass on its back and one shoulder per gyro. Every variant fits.
- **The G-code dialect** (`Software/Links/dialects/gcode.py`, proposals 0041 and 0080, step A2b): an arm's move sent a
  line at a time, each after its `ok`; an error, an alarm or silence stops the move, naming the line. Tested in
  `test_links.py` on a fake arm.
- **The links folder** (`Software/Links/`, proposals 0041 and 0080, step A2a): its README (the transport and dialect
  contract); the letters dialect's spec (`dialects/letters.md`, version 1, moved from `rnmap/protocol.py`'s comment);
  Probe.bas, the SSC-32 and the Maestro as one dialect file each, found by `commands.py` (moved here from `Software/`) by
  looking in the folder; a generated `links.json` (`make_links.py`). The page's Python no longer loads `commands.py`.
  Tested in `test_links.py` and `test_commands.py`.
- **The add-on format's mounts, pins, provides and `many`, and `addons.fit()`** (`Software/addons.py`, proposal 0080 step A5,
  0087): an add-on says which places on the body it fills, which pins it takes, what ports or supply it gives the robot and
  whether it may be fitted twice; `fit()` says what a variant uses and has, with its problems (a port, channel, pin or mount
  short or taken twice) and the current over the supply as a warning. Not yet wired into the robot checks. Tested in `test_robots.py`.
- **The kinds of port and what they carry** (`Software/ports.py`, proposal 0080 step A3): the shared list of port kinds, what a
  port can carry (programs, commands, readings, status) and how the PC reaches it, and `problems()` for a controller's ports
  section. No robot's files use it yet. Tested in `test_ports.py`.
- **The places on each kind's body** (`Software/Addons/mounts.json`, proposals 0087 and 0080 step A4): a humanoid's head,
  chest, back, shoulders, hands, low front, inside and battery, and the car's, arm's, hexapod's and quadcopter's; a drawn part
  may name its `mount` (`Software/body.py`, checked against its kind's list and the robot's own). Tested in `test_body.py`.
- **An add-on can give a channel per item** (`channels_each`, `Software/addons.py`): the Hitec grip's left hand on ch 9,
  its right on 15, so a variant with a grip on each hand (gyros-head) counts both. Tested in `test_robots.py`.
- **RoboNova proposal 0092, it drives only the channels it has** (Discussing, the maintainer's request; 0078's RoboNova part):
  its library moves cut to each variant's channels (they reach eight beyond its body), its programs switching on one
  channel at a time (they power ch 5, 9, 10, 11, 15 and 23 on stock today), a check on both, SwivelHips as a robot of its own.
- **Every command built in one place** (`Software/commands.py`, proposal 0078): a jog, an off, all off, a question or a
  library move, for Probe.bas, an SSC-32 or a Maestro, only for the channels the variant has; `POST /api/command`
  gives the bytes (nothing sent or written), and the page loads it under Pyodide. Tested in `test_commands.py`.
- **`addrobot.py` makes a robot from another** (proposal 0078): the answer `"made_from"` takes that robot's variant's
  drawing, add-ons, size and weight, leaves stages 1 and 2 to carry over, and still takes the profile, moves and model
  from the kind's demo robot. Tested in `test_addrobot.py`.
- **A robot made from another** (proposal 0078): `robot.json` `"made_from"` names the robot and variant a body
  change started from; its add-ons are shared, its notes on stages 1 and 2 carried over (marked as that robot's), and
  the project page and the Roost show the link both ways. Checked by `check_all.py`, tested in `test_robots.py`, tried
  in the browser. Making one with `addrobot.py` is the next step.
- **Body channels from the body drawing** (proposal 0078's first step): the robot's own drawing is its body, a part a
  variant's drawing adds names its add-on (`"addon"`, checked by `check_all.py`); `robots.Robot.body_channels()`,
  `channels(variant)` and `moved_channels()`, which a variant's redo now uses (no redo changed). The RoboNova's
  Current drawing marks its grip, dart launcher and chest sensor. Tested in `test_body.py` and `test_robots.py`.
- **The AI assistant's guard** (proposal 0090, the hooks only): `.claude/settings.json` runs `Development/ai_guard.py`
  around every command and edit in Claude Code: it refuses `batch.py run`/`start`, a text-mode `sed -i` and an edit to a
  generated file (one list, `Development/generated.json`, naming each maker), warns about `Third-Party/`, `Private/` and
  `_Not-In-Repo/`, and at the end of a turn runs the docs check or asks for the full one. Tested in `test_ai_guard.py`;
  live from the next session.
- **Proposal 0078 accepted** (a body change makes a new robot; a variant only adds parts; every command only for the
  channels a variant has), with Decision 0045, partly reversing 0033; its steps written.
- **Proposal 0091, the simulation built from each variant's add-ons** (Discussing, the maintainer's request): each
  add-on says how it's simulated, and the mapping simulator's fit and the physics' weights are worked out from a
  variant's add-ons and settings, in place of the hand-picked simulator keys and each robot's `builds.json`.
- **Proposal 0090, rules the tools enforce, and more agents** (Discussing, the maintainer's request): hooks that
  refuse what `CLAUDE.md` forbids (`batch.py run` or `start`, `sed -i` without `-b`, editing a generated file) and
  run `check_all.py` at the end of a turn; three report-only agents (a proposal reviewer, a docs checker, a hazard
  second look); skills for a new proposal and a finished step.
- **Proposal 0089, physics before the arena** (Discussing, the maintainer's request): a hard rule that an arena
  simulation needs a physics model, and runs only on moves the physics check passed on the variant's build (a
  failing move left out, a failing get-up refuses the run), moved by the distances, turns and spreads the physics
  measured; `batch.py schedule` queues a missing move check ahead of the experiment. Until 0082 to 0084 land, only
  the humanoids would have arena simulations.
- **The RoboNova's IR receiver add-on** (`Humanoid/RoboNova1/Addons/IR-Receiver/`): the Remocon's IR sensor on AD7,
  taped on top of the head (manual pp. 52-53), its remote ID as a setting, with a wiring drawing.
  On Stock and Current (fitted as sold); Gyros, compass, turning head takes it off, as its Sharp IR needs AD7.
- **The example humanoids on the physics check** (proposal 0086, In progress): a **block URDF from the body drawing**
  (`Software/Simulation/urdf/block_urdf.py`: a box per link, a joint per servo, a foot a sole box; generated, checked
  by `check_all.py`), the **shared balance check** (`Software/Simulation/moves/balance.py`: the RoboNova's made general,
  box soles), the **basic move designer** (`Software/Simulation/moves/basic_moves.py`: stand, walk with the smallest step
  that walks, side-step, scuff turns, hip-yaw turns, two get-ups found by a search in the physics, standing on the
  stock and OK builds but not Good; all new), and each example's joint map, builds (a
  build per variant) and physics sections. `physics.py` runs a model with no meshes and reads its feet from
  `robot.json` (`physics.feet`). A humanoid made by Add a robot inherits all of it, made again for its size.
  Tested in `Software/Simulation/moves/test_basic_moves.py` and `Software/test_addrobot.py`.
- **Proposal 0087, what a variant has room for** (Discussing, the maintainer's request): what each add-on takes (ports,
  servo channels, places on the body, current) counted against what the robot and its add-ons give, so clashes are
  found without a list of what can't go together; a budget bar in the ✎ / ＋ New variant dialog; add-ons changed
  through a form made from their settings instead of typed JSON, the same add-on fitted twice, and swap. With a
  first draft of the mount lists for each kind, and one list of steps shared with 0080 (in 0080's **The work**),
  to be built together.
- **A second example humanoid, 18 servos** (`Humanoid/Example-Humanoid-18/`): the 16-servo example with a hip yaw
  servo at the top of each leg (ch 5 and 23), its own drawing, wiring, profile (it turns on the spot by hip yaw) and
  variants; every stage marked robot-tested, as a demo robot's (Decision 0035). An example of its own, not a variant:
  a new robot inherits everything from the example it's made from.
- **Add a robot can start from a chosen example** (`Software/addrobot.py` `"from"`, `demos(kind)`): a humanoid from
  either example; left out, the kind's first (the 16-servo one). And `"variant"`: which of the example's variants it's
  built as (stock if left out), which becomes its one variant, stock, with that variant's add-ons and drawing (Decision
  0040's note). Tested in `Software/test_addrobot.py`.
- **Proposal 0088, new moves designed in the Control Room** (Discussing, the maintainer's request): 0086's designer, balance
  check and physics searches from a Move designer page; the pose maker and gait wizard of 0051.
- **Proposal 0086, the example humanoids on the physics check** (Discussing, the maintainer's request): block URDFs,
  the RoboNova's numbers, a very basic move library written new for each (stand, walk, side-step, turn, get up), a shared balance check, all inherited by a humanoid made from them.
- **Proposals 0082 to 0085, the other demo robots on the physics check** (Discussing, the maintainer's request): the
  spider, the quadcopter, the car and the arm, each as a simple desktop build, with what the check would need from each.

**Changed**
- **Proposal 0091 accepted** (the simulation built from each variant's add-ons): a sensor's height from its mount, a
  setting overriding; it lands before 0089, which takes its word for a variant's build; its six steps written, step 1
  (the sensor models in `Software/sensors.json`) in phase 3.
- **A variant's add-ons checked by `fit()`, and how it talks worked out** (proposal 0080, step C1): `robots.py`'s
  `problems()` counts ports, spare servo sockets (from the channels, less the body's), mounts and pins for every
  variant; `talks()` says live, signs only (beeps or the LCD, with a variant's picked `"sign"`) or nothing, and
  Talks back follows it (every robot's answer unchanged: the RoboNova's Stock beeps, Current is live).
- **The RoboNova's ports written down** (proposal 0081, accepted; 0080's step B2): ERX/ETX empty until a link add-on,
  the LCD port, the buzzer and programming jack built in, AD0 to AD7 named (the IR receiver takes AD7); the Bluetooth
  module says serial at 4800 and the ESP32 head brings its USB and Wi-Fi. So Stock is Sim only in the Control Room
  (it has no link) and Current reaches the robot over serial.
- **The controller is a section** (`robot.json` `"controller": {name, about, channels, ports}` and `"power": {pack,
  supply_ma}`, proposals 0080 and 0087, step B1a): the demo robots get typical boards; the real robots' names split
  out and `variants.json`'s `"ports"` moved in (gone from `variants.json`); `robots.py` reads them (`controller()`,
  `controller_channels()`, `ports()`, `supply_ma()`) and `addrobot.py` copies them into a new robot. The real robots'
  channels come from their documents, each marked `"documented"` (the RoboNova's 0-23 from its manual, its typed
  spare-servo count dropped; step B1b); none has a supply figure yet, so their current isn't checked.
- **Real follows the variant's links; each program says its dialect** (proposal 0080, step A2e): a link add-on says
  `"pc"` and `"baud"`; `robots.py`'s `links()` gives a variant's live transports and the Control Room offers Real only
  when it has one the page can use (a robot whose ports don't say yet keeps Real and Sim); the Connection tab says how
  the PC reaches it. A program's `' Speaks:` line and a firmware build's `"speaks"` name its dialect (Mapping-Robot
  letters, Probe probe, the arms G-code), shown on the Program tab and by Identify.
- **One exchange for the letters** (`Software/Links/dialects/letters.py` and `letters.js`, proposals 0041 and 0080,
  step A2d): `run_robot.py` and the Control Room's `link.js` both send a letter and read its lines up to `D`
  through the letters dialect, instead of each having its own copy; the page's Python gets `letters.py` too.
- **The transports moved into `Software/Links/transports/`** (proposals 0041 and 0080, step A2c): serial and the simulated
  robot for the PC (from `run_robot.py`), serial and the demo robot for the page (from `link.js`), each keeping one contract,
  a lost link now reported at once; found by name through `Links/links.py`. Tested in `test_links.py` and the new
  `test_links.mjs`; the demo robot tried in the browser.
- **Proposals 0080, 0041 and 0087 accepted** (the maintainer), to be built together as phase 3: links in
  `Software/Links/` (with `commands.py`'s controllers as dialects), found through a generated `links.json`, letters v1
  with no version given, the G-code dialect queuing on `ok`; the `inside` mount counts kept as guesses.
- **An arm's G-code only for the channels its variant has** (proposal 0078): `arm_moves.gcode` leaves out a joint the
  variant hasn't got and the gripper's command without the gripper, saying so in a comment (`--variant` on its command
  line); each joint's channel from the arm's drawing. The car has nothing to filter yet. Tested in `test_arm_moves.py`.
- **The probe asks the server for every command's bytes** (proposal 0078): its Probe.bas, SSC-32 and Maestro drivers
  call `POST /api/command` (`Software/commands.py`) for the robot's variant, noting a channel it isn't known to have;
  about 26 ms a trip on the PC. Without a server (the hosted copy) the probe offers only the demo robot, as the
  Control Room's Real does, and builds no command itself: `commands.py` is the only place one is built.
- **Add-on type `body` split** (proposal 0078): `joints` (new joints: refused in a variant, they make a new robot, Decision 0045) and `stronger` (the same joints, better parts: a variant, still a big change); `robots.problems()` also refuses a variant whose add-on takes a body channel. The SwivelHips add-on is `joints`; the closed-loop steppers and the metal-gear steering are `stronger`; new generic `stronger.json`.
- **The example car's pan servo and the example arm's gripper are add-ons' parts** (proposal 0078, the maintainer's
  choice): the arm's grip add-on carried by every variant; the car's pan servo in its Ok variant's own drawing
  (`body-ok.json`, the scanner's), stock's front sensor fixed and still "nothing added"; a robot's own drawing may
  mark the parts of add-ons stock carries.
- **The RoboNova on the shared balance check** (proposal 0086): its `robot.json` `paths.balance_check` names
  `Software/Simulation/moves/balance.py`, which gives the same margins, centre of mass, tilt and verdicts as its own
  `check_moves.py` on every library pose (PC-tested); its move tools still use `check_moves.py`.
- **What's next, in eight phases** (`NEXT-STEPS.md`, the maintainer's request): the proposals for variants, add-ons, ports,
  programs and simulation put in order (0078 before the shared formats; 0080, 0041 and 0087 with 0091's sensor models
  pulled forward; 0091 and 0089 back to back so results are worked out again once; 0041 before 0025 and 0027); the
  RoboNova's 0076, 0077 and 0081 after the shared programs work.
- **Proposal 0080 covers what each variant's own program reads and can do** (section 3b, the maintainer's request): the
  reading code made from the add-ons in place of the templates' hand-typed ports and thresholds, a program offered only
  for a variant that has what it needs, builds by variant, and a *What it can do* card; steps E4 to E7.
- **Simulation results go out of date when a variant's add-ons change** (Decision 0044, the maintainer's request): each
  experiment and arena row, each build's physics cells and the player's data record the add-on lists of the variants
  they stand for (`variants.json#variants.<id>.addons`, a dotted section in `Software/fingerprint.py`), and the freshness
  check names whose add-ons changed. Every saved result is out of date once from the change. Tested in `test_freshness.py`.
- **Proposal 0049 (Add a robot) asks what the robot is first:** a product, a kit, a project or the person's own
  design (maker, model, link, kept as `robot.json`'s `"origin"`), so an AI agent can draft the add-ons made for it
  and search for more, each kept or dropped by the person. Its questions answered: drafts wait in `Addons/drafts.json`,
  Search for more runs only when asked, and a kept add-on with drafted numbers can go in a variant (Sim only, flagged).
  Its step is still Discussing.
- **The example humanoid is a 16-servo humanoid, built like the stock RoboNova-1:** 5 servos in each leg, 3 in each arm,
  on the RoboNova's channels; the two grips are gone from its stock drawing and wiring (the Good variant's generic grip
  add-on still gives it one), and the hip yaw moves and body from its profile (they're the 18-servo example's).
- **The example spider has 18 servos** (proposal 0082, the maintainer's answer): a hip, a knee and an ankle on each leg,
  channels 0-17; the hexapod outline (`outlines.js`) has a spot for each ankle.
- **Proposals 0082 to 0085** carry the maintainer's answers: an 18-servo spider, the micro quad, edge drops for every car,
  the arm clamped only.

**Fixed**
- **The guard asked for the full check again after a Markdown edit** that followed one (`Development/ai_guard.py`): it now
  asks for the full check only after the last change to anything but Markdown, and the docs check after a later
  Markdown one. Tested in `test_ai_guard.py`.
- **The simulation player and the model viewer named the wrong foot** for the example humanoids: a stance on
  `left_foot` showed as the right foot; now any of `L`, `L_foot` and `left_foot` reads as the left.

## 2026-11-27

**Added**
- **Proposals 0080 and 0081, the controller and how it talks** (Discussing, the maintainer's request): each controller's
  ports and what they carry, how a variant talks worked out from its add-ons (live, signs only, nothing), programs made
  once per answer, the Control Room listening for beeps, done together with 0041; the RoboNova's ports and programs in
  0081. The maintainer's answers to its questions are in both.

**Removed**
- **The Experiments tab's list of saved experiments and the name in + New** (proposal 0079): the list (▶ Run now, Schedule,
  Results, Edit or Copy per experiment), + New's Name and What it's for, *Save only*, and what wrote an experiment's file
  (`/api/batch/define`, `batch.define`, `batch.everything`, `batch.py everything`).
- **The old simulations, to be run again by variant** (proposal 0079, the maintainer's choice; in the Recycle Bin): the eight
  named experiments (`smoke` stays for the tests) and their tables in `Software/Mapping/results/`, and the RoboNova's physics
  results for its 10 builds. The docs that cited them say *not yet re-run*. The queue now holds + Everything by variant
  (4,320 runs) and a move check by variant (Stock and Current), waiting for Start.
- **The throne's dart launcher slot** (`Humanoid/RoboNova1/Chair/Chair.scad`, the maintainer's request): the throne is the
  RoboNova's standard start position, with a grip on each hand, so the slot through the seat and footrest and its walls are
  gone, with their renders; the preview and dimensions renders are made again. The block model's hands can now be set by
  the file using it (`$rn_left_hand`, `$rn_right_hand`; its own default, and so the URDF, unchanged).

**Changed**
- **Proposal 0079 is Done** (experiments without names, by variant): `Product/Features.md` (Scheduled experiments, the Move
  check, the results tables) and `Product/Site-Map.md` (the Experiments and Move library rows) say what was built.
- **Every simulation offered by variant** (proposal 0079, the maintainer's request): the physics results have a column per
  variant (on the build that stands for it) and the Move library a *Variant* picker in place of *Robot build*; the Map page's
  *Simulated sensors* menu and its stages dialog offer the chosen robot's variants (following the one chosen on its project
  page), and the results tables have a *Variant* column. `matrix.py` keeps only the cells of builds a variant stands for,
  its `results.md` has a column per variant (`--table` rewrites it from the results), and Up to date? expects only those builds.
  New `js/robotvariants.js`. PC-tested in the browser pane.
- **What the moves do is a result, not a test** (`Software/Simulation/physics/test_physics.py`, the maintainer's request,
  Decision 0015's note): standing, staying up and getting up from the front or back (`backward_standup`) left the
  software's checks; the Experiments tab's + Move check works them out for each variant. `test_physics.py` keeps the
  checks of the physics code (3).
- **The RoboNova's block model takes the measured sizes** (`3D-Models/RoboNova-Block-Model/RoboNova.scad`, `MEASURING.md`,
  the maintainer's request): the shoulder-roll axis 20 mm below the shoulder pitch (was an estimated 7), the grip servo
  42 mm below the elbow on the left and 62 mm on the right (was 65 both; `rn_grip_drop(side)`), the foot 100 mm long (the
  overall depth; was 105). The URDF and meshes are made again; the throne follows (hand pockets about 2 mm further back,
  base 2.5 mm shorter). The body drawings' shoulder pitch is now 143 mm (its pitch axis 20 mm above the roll axis).
  Simulated, `backward_standup` no longer gets up from the robot's back (`test_physics.py`, `test_batch.py` fail: the foot
  or the shoulder alone does it); the physics table is out of date until the queue runs.

**Fixed**
- **The Measure test** (`Software/Control-Room/test_serve.py`) expected current's drawing to have measured only its weight;
  it now checks the weight's source is replaced and the drawing's other measured values (its overall size, since today) kept.

**Changed**
- **Fewer variants, each one meant** (Decision 0043, replacing 0036): the demo robots have stock, ok (the old middle, now made
  from stock) and good, each kept variant's notes checked to come out the same; the Moveo, the Thor and the Baja King have stock
  only; the RoboNova has stock, current and **gyros-head** (two balance gyros, the compass, a turning head with the dart
  launcher's Sharp IR on it, a grip on each hand, the dart launcher off; tilt moved to AD5, light sensor off; simulator key 6x).
  Removed: simple and middle on the demo robots, simple, middle and good on the real ones, hips-gyros and esp32-lidar on the
  RoboNova (their notes no kept variant held are dropped; every add-on stays).

**Added**
- **Experiments with no name, and a table per arena** (`Software/Mapping/batch.py`, proposal 0079's first step):
  `batch.py schedule --arenas ... --robots ... --stages ...` queues just the options, shown by a summary of them; every full
  run (30 seeds or more) puts its rows into its arena's table, `results/arenas/<arena>.md` and `.json`. Only *Up to
  date?* reads those tables yet (`freshness.py`: an arena's table out of date row by row, and its rerun queues just
  those rows), and the experiments and their tables are unchanged. + Everything is every robot's every
  variant in every arena and mode, 30 runs each, as one queue item. The server takes
  them too: `POST /api/batch/schedule` with the options as its body, and + Everything now queues its options (it wrote an
  experiment file before). PC-tested (`test_batch.py`, `test_freshness.py`, `test_serve.py`).
- **The Experiments tab without names, and in pages** (`Software/Control-Room/experiments.html`, `experiments.js`, proposal
  0079): + New is only the options (no name, no what it's for; one Schedule button), and the queue shows their summary.
  The arena and physics results show a page at a time: 50 rows by default (25, 50, 100 or 200, kept), with page numbers,
  ‹ Prev and Next ›. The arena results read the arenas' tables first, the experiments' rows filling in until those have
  every combination. PC-tested in the browser pane. + New offers each robot's own variants (its `variants.json`), not the
  simulator's list of stages: a run is a robot with one of its variants (`batch.py schedule --variants robonova1/stock`).
  The move check is by variant too: each variant on the physics build that stands for it (a variant with no build yet is
  listed, not offered), and the physics results' columns are headed by variant.
- **The arenas' tables read everywhere else** (proposal 0079): the stages' strip and an arena's ✎ dialog
  (`js/editors.js`) and the simulation viewer's seed labels and match check (`sim-player.html`) read each arena's table first,
  the experiments' only where it has no row yet; an arena's dialog has its table's state and ↻ Rerun, and saving an arena
  or a robot offers to rerun the arena tables it puts out of date. PC-tested in the browser pane.
- **Proposal 0079** (Accepted today, its steps added): experiments without names. The Experiments tab's + New asks only for the options (no name,
  no what it's for; the queue names it by a summary of them), the list of saved experiments goes, and so do the saved experiments themselves
  (all but the tests' `smoke`; the results become one table per arena), and the arena results come in pages instead of
  *Show 100 more*.
- **Proposal 0078** (Discussing): a robot is its body and its moves. A change to the joints its moves drive makes a new robot,
  made from the old one (the RoboNova with SwivelHips, an 8-legged spider, a 2-wheeled car); a variant only adds parts; every
  command is built for the channels its variant has (no group `MOTOR G6B` powering ch 10 and 11, ch 10 out of the RoboNova's moves).
- **A compass mount for the RoboNova** (`Humanoid/RoboNova1/3D-Models/Compass-Mount/`, proposal 0058, accepted today and
  now in progress): a printed bridge on the back cover's top, held by the cover's own two PH/T 2×26 mm screws through
  counterbored feet, with a beam above the head (so it turns freely underneath) and a seat for the CMPS14 in the middle
  (two M2 screws, open at the front for its pins); one piece, printed with no supports (45° corbels and a flare under the seat). OpenSCAD, the STL and renders; the robot's sizes are estimates to
  measure first. Not printed. A cap on the head was drawn first and dropped the same day: the head's top isn't flat.
- **Wiring drawing for the RoboNova's compass** (`Humanoid/RoboNova1/Addons/Compass-CMPS03/wiring.svg`):
  the CMPS14 (here, not fitted) on the top-left header, SDA on PWM0 and SCL on PWM1 (ports 46 and 47 in
  `compass.bas`), 5 V and 0 V from the same header and two 4.7 kΩ pull-ups, with build and bench-test
  steps in its README. From the 2007 I2C drawing and the CMPS14 datasheet; not built yet.
- **Wiring drawings for replacing the RoboNova's Bluetooth module** (`Humanoid/RoboNova1/Addons/Bluetooth/`):
  `usb-serial-lead.svg` (a USB-TTL adapter on ERX/ETX, three wires) and `hc05-lead.svg` (an HC-05 with a
  1k/2k2 divider on its RXD), with build and set-up steps in its README. Estimates: not built yet.
  The adapter is drawn as the CH340G stick (its six pins and voltage jumper), and `hc05-setup.svg` shows
  setting the HC-05 to 4800 baud from that stick on the bench.
- **Wiring drawing for the RoboNova's two balance gyros** (`Humanoid/RoboNova1/Addons/Gyro/wiring.svg`):
  two GWS PG-03s (here, not fitted) on AD0 + AD4 and AD2 + AD6, with steps to fit them in its README,
  which also notes that gyro 3's AD6 is the voltage monitor's port too, still to settle. A second
  drawing, `mounting.svg`, shows from above which way each faces: gyro 1 forward on the left shoulder,
  gyro 3 turned 90° clockwise on the right (as theoddrobot's guide mounts them).

## 2026-11-26

**Changed**
- **Proposal 0075** (Discussing): one place for the Control Room's choices. A small shared state module (`js/state.js`: `get`, `set`, `on`) for the robot, variant, Sim or Real, the connection, the Map page's pickers and the open tab, in place of hidden pickers, fake `change` events and hand-made events; no framework and no build step (Decisions 0016, 0022).
- **The body drawing takes the new values proposal 0061's stages need** (`Software/body.py`): the whole robot's `size_mm` and `power` (the most it drew, from the power ramp), each joint's `zero`, and the probe's sign-off (`"measured": {"channels": ...}`), each checked by `problems()`. PC-tested.
- **Stage 2 can sign off the body drawing** (`Software/Control-Room/js/signoff.js`, the project page, `serve.py`, proposal 0061): every joint (it moved, the joint the drawing says, the way it says) and every sensor (it answered, on its port) ticked against the probe's answers or the show-me film, then written as the drawing's measured `"channels"` after a review and Accept. `test_signoff.mjs` (12, in `check_all.py`) and `test_serve.py` (77) cover it. PC-tested, and tried in the browser up to the review.
- **RoboNova proposals 0076 and 0077** (Discussing): the show-me probe, stage 2 for Stock, which doesn't talk back (each joint beeps its channel, then moves a little; filmed and ticked), and the power ramp, stage 3 (ten steps up to the most it can draw, waiting for a key first so a brown-out can't restart it). Proposal 0061 gains the sign-off checklist step, which nothing does yet.
- **The Measure dialog takes every value Get it working enters** (`Software/Control-Room/js/measure.js`, `serve.py`, proposal 0061): the overall size (height × width × depth), the weight, each joint's length, the power ramp's four figures and each joint's zero, in the stages' order on one page, from Model or a stage's *Measure…*. `/api/body` writes the whole robot's values on one line with their sources, and checks a zero against the servo's values. `test_measure.mjs` (31) and `test_serve.py` (72) cover it. PC-tested, and a review tried in the browser.
- **Every robot's notes follow the new stages** (each `variants.json`, proposal 0061): Switch on is power in and switched on, with its overall size and weight measured; the probe is now stage 2. The RoboNova's stage 1 is back to not started (the PC-tested was the probe's, now on Current's stage 2: `Probe.bas` over Bluetooth); Stock's stage 2 is the show-me probe, still to write; its Power note says the PC-tested is `Power-Test.bas` and the ramp is still to write. Its Mission README and README use the new names.
- **The project page has Talks back and each stage's done button** (`Software/Control-Room/js/project.js`, proposal 0061, Decision 0042): *Talks back: on / off* beside what's fitted, its mouse-over saying what it means for this robot and why, with *Turn off for now* (nothing saved); the to-do list that fits; Map, Find and Runs in ROS 2 greyed without it; each Get it working step ending with what it leaves in Sim readiness (each row's mark and why) and its done button, held until every row is met, then *Robot-tested?* with the date. *Measure…* opens the Measure dialog from the step. PC-tested, and checked in the browser.
- **Get it working's first stages reworked** (`Software/stages.json`, proposal 0061, Decision 0042): stage 1 is **Switch on** (power in, switched on, its overall size and weight entered, then its done button) and stage 2 **Native program control** (the probe moved here, made for its link, with the robot lying down). Stages 1 to 5 each say the Sim readiness they leave (`"leaves"`) and end on a done button (`"confirm"`, with a new `"measure"` action); stages 2 to 5 have a second to-do list for a robot that doesn't talk back (`"actions_without"`: the show-me probe, the power ramp on a timer, checks by eye and on film), picked by `Software/robots.py` from `talks_back()`; Map, Find and Runs in ROS 2 say they need Talks back; stage 7 matches on film alone without it. `test_leaves.mjs` (in `check_all.py`) catches a stage robot-tested with its Sim readiness unmet. The done button itself is still to build. PC-tested.
- **Sim readiness follows Get it working, and has its gate** (`Software/Control-Room/js/readiness.js`, proposal 0061, Decision 0042): new steps *Its overall size* (from 1 Switch on), *Its power* (3 Power) and *Its zeros* (4 Zero); *Zero and ranges* split, *Its ranges* now from 12 Finds its limits; Its weight from 1, the body drawing from 2, Its size from 2 and 5. `gate(body, leaves)` judges a stage's rows from the values the drawing records as measured or documented (said once, in `VALUES`). `test_readiness.mjs` covers both (42 checks). Nothing uses the gate yet: `stages.json`'s `"leaves"` and the done button come next. PC-tested.
- **Talks back, worked out** (proposal 0061): `robot.json`'s `"talks_back"` (off on the RoboNova, the Spider and the Baja King, whose ESP32 isn't built; on on the arms and the demo robots), the add-on impact key `"talks_back"` (the RoboNova's Bluetooth module, the generic link, the ESP32 head), and `Robot.talks_back(variant)` in `Software/robots.py`, returning on or off and why. PC-tested.
- **Proposals 0062 to 0074** (Discussing): simulations to help with building robots. Servo load and heat, brown-out and run time, sensor noise and faults, backlash and deadband, an arm's reach and payload, stepper missed steps, printed-part strength, falls and impacts, car handling, a quadcopter's thrust and hover time, hexapod gait stability, the link's latency and drop-outs, and timing on the controller.
- **Bring-up says to get the link up** before the probe (`Software/stages.json`): paired or plugged in, its port known. The RoboNova's note says how (Probe.bas by roboBASIC's cable, then the Bluetooth module paired, 4800 baud), and that Stock has no Bluetooth module, so it needs one fitted for its bring-up.
- **Proposal 0061** (In progress: accepted by the maintainer, 2026-11-26): Get it working reworked. Switch on, then Native program control (the probe lying down; a show-me probe of beeps and moves, filmed, for a robot that doesn't talk back), then Power (a ramp up to the most it can draw), then Zero and Calibrate, kept apart. Each stage has a to-do list and the Sim readiness it must leave (`"leaves"`). Its design is written, with Decision 0042 (a stage passes only when its Sim readiness does; Talks back, worked out from the controller and add-ons).
- **Proposal 0060** (Discussing): a robot's programs one folder deep, in `Programs/` at the top of its folder, and its folder as simple as it can be.
- **The RoboNova's Bluetooth notes say how to switch the module between the gamepad and a PC, and back**
  (`Humanoid/RoboNova1/Addons/Bluetooth/README.md`, from the Promi-ESD manual): its four modes, pairing
  from Windows 11, and changing the mode with PromiWIN when the PC can't connect.
- **Film this step says which step it's filming** (proposal 0047's project page, the maintainer's request): the camera page shows the robot, variant and stage at the top and puts them in the video's labels; a stage with no session (Bring-up) is free filming, no longer the session picked last time. **The Film tab stays** from Film this step until its × (which stops the camera), so Connect or Probe and back finds it as it was.
- **Bring-up uploads the probe's program first** (`Software/stages.json`): Upload (the RoboNova's note names `Probe.bas`, chosen in the Program tab), then the probe, then film; no Connect first, as the probe makes its own connection. A step's Upload now chooses its program in the Program tab. **The probe refuses a robot that isn't running `Probe.bas`**, saying what answered.
- **The Measure dialog is one page** (proposal 0059, the maintainer's request): every joint's length and
  the whole robot's weight at once, so they can all be checked, each row coloured by where its value
  came from (a guess to measure, measured, from a document; a key says which); a left and right pair
  ("left knee", "right knee") is one row taken as mirrors, one value written to both sides, unless
  **Sides differ** (the RoboNova's left grip and dart launcher aim are different parts, so apart). The
  button reads **Check measurements…** once nothing is a guess. Tests in `test_measure.mjs`.

**Added**
- **The Measure dialog** (proposal 0059, accepted by the maintainer as drafted): **Measure…** under
  Sim readiness's Its size and Its weight lists each value still a guess, says what to measure (from
  which shaft to which, ringed on the body drawing) and takes the value and how it was got (a ruler,
  calipers, a kitchen scale, or a document); old and new side by side, written into the body
  drawings only on **Accept** (`POST /api/body`, `serve.py`'s `save_body`: only the part's own line
  rewritten). A drawing can now hold the whole robot's weight (`"mass_g"` with its source,
  `Software/body.py`), which Its weight reads. A key under its drawing says what each mark is (the
  body, a servo turning across the view or toward you, one that grips, a sensor, the two ends to
  measure between, now green). PC-tested (`test_measure.mjs`, `test_serve.py`, `test_readiness.mjs`).
- **Documented, between guessed and ready, in Sim readiness** (proposal 0054, the maintainer's
  choice): a value from the maker's manual or a datasheet, not yet checked on the robot, marked ◐
  and naming its document; a body drawing's part says where a value came from in `"documented"`
  (beside `"measured"`; `Software/body.py`). Used by Its size, Its weight and Zero and ranges; a
  step only partly documented says which values are still a guess. PC-tested (`test_readiness.mjs`,
  `test_body.py`).

- **Every diagram has a key** (the maintainer's standard: `Development/Coding-Standards.md`,
  principle 7): the body drawing's key, `bodyKey` and `keyHTML` beside `drawBody`
  (`Robot-Probe/outlines.js`), under the figure on the Model tab and in the Measure dialog, listing
  only the marks it has (the body, a servo turning across the view or toward you, its needle, a
  grip, a sensor, told and read, past its range, the ends to measure between). PC-tested
  (`test_bodyview.mjs`).

- **A key on every diagram** (the standard above, applied everywhere): `Software/Control-Room/key.js`
  lays a key out the same on every page, each listing only the marks its drawing has. New keys: the
  Map tab's map (from `rnmap/png.py`, beside the colours it paints; the long heading that half-did
  it is gone), the Robot dialog's wiring drawing, the arena's plan and 3D view, the probe's demo
  robot, the camera's overlay, the Timeline's charts and cards, and the 3D robot model (its colours
  named in the RoboNova's `robot.json`, `urdf.colour_meanings`: brackets, servos, the chest). The
  simulation player's scenes paint fuller keys into the frame (the balance check, a run, all 30
  runs, the tour, the overview's arena). In the docs, every drawing has one: the voltage monitor
  lead, the course layout, the measuring diagram, the seven LiFePO4 harness drawings; the car's
  wiring and the spare-bracket drawings had keys missing marks, now complete (the exploded views
  and the steps from `make_exploded.py`). `check_all.py` has a new check, **Every diagram has a
  key**, for every SVG but a logo. PC-tested (`test_key.mjs`, `test_app.py`, `test_bodyview.mjs`).

**Fixed**
- **The LiFePO4 servo tester lead drawing** showed its XT30 male plug in the yellow the other
  drawings use for female: now blue, as male is everywhere else.
- **The RoboNova's body drawings' lengths** (`body.json`, `body-current.json`) were guesses (a 70 mm
  thigh, a 70 mm shin) though the manual's drawing (p.10) gives them and the block model had them
  (56 and 46 mm): now taken from it, each marked documented; the shoulder rolls' 7 mm and the grips'
  65 mm are still estimates.

## 2026-11-25

**Added**
- **How close counts as Matches its simulation** (stage 7; proposal 0054, Decision 0041, the
  maintainer's choice): the robot's run inside the range of 30 simulated runs of the same script
  (where it ended, heading, time), each joint within a few degrees of told, the range capped per
  kind; stage 7's test and its `"match"` in `Software/stages.json`.
- **The project page links to Sim readiness** (proposal 0054): a stage's open step says which
  Sim readiness steps come from it, with their marks, as a link opening Model with them ringed
  (`READINESS_STAGES` and `stepsFrom` in `js/readiness.js`, `openOnReadiness` in `js/model.js`).
  PC-tested (`test_readiness.mjs`).
- **Sim readiness on the Model tab** (proposal 0054): the steps that make a robot's simulations
  trustworthy, in order, each ready, a guess until its stage is robot-tested, missing, optional or
  not built yet, with why, each opening the page that does it (`js/readiness.js`,
  `test_readiness.mjs`; `openOnStep` in `js/project.js`). PC-tested. The next step of 0054, the
  project page linking here, is settled.
- **Servo tester lead** (lead 7 in `Humanoid/RoboNova1/Addons/Battery-LiFePO4/README.md`, with
  its drawing): XT30 male → servo plug, so the eTronix SerCon tester runs from the bench lead;
  6.0 V at most until its rating is confirmed. Not built. Its drawing corrected the same day:
  the first version showed red on an outer pin; + is the plug's middle pin.
- **Scanned manuals as page images and searchable text** (`Development/manual_pages.py`, the
  `manuals` dependency group, PyMuPDF, with Tesseract OCR): the RoboNova's three English manuals
  done, kept in its `Third-Party/` (`Humanoid/RoboNova1/CLAUDE.md` says where). PC-tested.
- **Extra joints from a spare bracket set** (`Humanoid/RoboNova1/Addons/Spare-Bracket-Joints/`,
  design draft, not built): seven joints from the maintainer's spare HR1B set, its spare
  front cover and more HSR-8498HB servos, ranked: head pan (the stock head already sits on a
  servo horn), hip yaw, waist yaw, wrist roll, head tilt, waist pitch and upper-arm twist,
  and why the knees, ankles and toes don't need one. The manual's parts list, the five ways
  the kit joins parts, which builds one set and the two spare channels (11, 17) allow,
  steps, the checks to make first and drawings of each. Linked from the add-ons index,
  Head-Pan-Tilt and SwivelHips; hazard M10 for the new joints. **Which servos each joint
  needs:** the kit's 12 HSR-8498HB versions decoded (case HB1/2/3, wire length, wire exit,
  sticker numbers) and a version picked for every new joint; hip yaw reuses the hip-roll
  servos as the yaw servos and puts two new HB2 servos in the roll joint. **Exploded views**
  of all seven builds (`make_exploded.py`, generated), drawn in three-quarter view (above and
  to the front-right, shaded) so plate thickness and which way each U opens show, each part tagged STAYS, REUSE AS IS,
  ALTER (cuts and holes in red) or NEW; the upper-arm twist's right arm corrected to channel 17
  (11 is the left arm's group).

**Changed**
- **AI assistants ask when downloading software would help** (`CLAUDE.md`, Working with the
  user): they say what, from where, how big and why, rather than doing without it or getting it
  unasked.

**Fixed**
- **LCD backpack: screw and clip fixings** (`Humanoid/RoboNova1/3D-Models/LCD-Backpack/`,
  designed, not printed): a `fixing` setting. Clips: a plate stays screwed to the back cover;
  the case hooks under its keepers at the top and snaps over its hooks at the bottom, off
  without tools. Screws: four lugs on the case. Both use the back cover's own two bottom screws
  (lengthened) and two new ones at its top. New STLs (the plate, the screw tray) and renders.
- **Two new RoboNova proposals, Discussing:** 0057, shoulder pods beside the head for the gyros
  and the Bluetooth module (the head pan takes the middle of the chest); 0058, a compass mount
  away from the servos, on top of the head or a mast behind it.
- **Spare-bracket joints checked against the manual's parts list and photos**
  (`Humanoid/RoboNova1/Addons/Spare-Bracket-Joints/`): each part now says what it looks like;
  head pan, hip yaw, wrist roll and head tilt get a table of every part, its alteration and its
  screws. Corrected: the top frame has no centre hole (two round holes, the horn between them,
  and the horn must no longer be screwed to it); the stock elbow is an HB2 with no pentagons,
  so the wrist needs a new HB1 elbow (6 servos for walking and mapping, not 5 or 6); the
  0009 + 0010 mount is made for an HB3's screws; plate-to-plate joins need M2 screws and nuts
  (the kit has none); either U works on a horn; page numbers. Drawings regenerated. The head
  pan now uses the top frame's existing front round hole (the head about 1 cm forward), with
  a centre hole as the fallback. Added how to take the head and top frame off (the manual's
  steps backwards), with 11 pictures cropped from manual pages 36-39 kept in the robot's
  `Third-Party/Addons/Spare-Bracket-Joints/Head-Removal/` (Hitec's, out of git).
  Hip yaw: a new step-by-step drawing (`swivel-hip-steps.svg`, from `make_exploded.py`) with
  every screw lettered and placed, a top-to-bottom outline of how the hip hangs together, and
  two fixes found doing it: the yaw servos lie left to right, reaching inward (a servo is
  longer than the pelvis is deep, about 36 mm), so the yaw axes move 3 mm out and the battery
  has to move; and the thigh's U needs an adapter plate (from the spare front frame's offcut)
  to reach both of the mount's lower flanges. The front view and exploded view corrected.
- **59 images and videos broken on 2026-11-19, restored**: a search-and-replace across every
  project file (Git Bash's `sed -i`, which rewrites in text mode) dropped each CR before LF in
  them. The RoboNova's 49 renders (Chair, block model, LCD backpack, voltmeter pod, add-ons), its
  8 photos in `Media/` and the previous owner's 2 videos came back byte for byte from the
  `_Not-In-Repo/_Backups/` zips (each checked to be the same file before the damage). The same
  sweep left six CRLF files LF-only (the `.bat` files, `make_voice.ps1`,
  `Mapping-Robot.template.bas`): CRLF again. `check_all.py` has a new check, "Images, videos and
  CRLF files intact" (also run with `--docs`), and `CLAUDE.md` says to filter a replace with
  `grep -lI` or use `sed -b`.

## 2026-11-24

**Added**
- **The Model tab moves as the robot is told** (proposal 0054): each letter the link sends, as its
  library move's frames, and each servo the probe sets; what the probe measures back drawn solid
  over the faint told pose; the told and read lines under it, saying what couldn't be shown and why;
  the 3D view posed by message (`js/told.js`, `test_told.mjs`; `linksent` in `js/link.js`, the
  probe's `{probe: ...}` messages, `urdf-viewer.html`'s `{pose}`). PC-tested on Sim.
- **The Model tab's simple robot view** (proposal 0054): Live draws the robot as well as it can be,
  labelled: its URDF in 3D, else its body drawing (`body.json`) as a stick figure whose in-plane
  joints swing and out-of-plane ones have dials, a joint told past its range ringed red, else its
  kind's outline (`posedBody` and `drawBody` in `Robot-Probe/outlines.js`, `js/model.js`;
  `test_bodyview.mjs`). *← Back to live* now stops the player. PC-tested.
- **Proposal 0056, a ROS 2 page under every robot** (Discussing): a ROS 2 tab after Model listing
  every file the robot needs for ROS 2 (from one shared list, `Software/ROS2/files.json`), how many
  exist, and each one's status (exists, out of date, can be made now, waits on a stage, yours, not
  needed), with its writer, its check and a button; the stages' ROS 2 steps would open it. 0050's
  page, brought down to the files.
- **The Model tab** (proposal 0054's second step): the Simulation tab is now **Model**, always shown
  under every robot (`#robot/<Kind>/<Name>/model`; `simulate` still opens it, as an address, in
  `openViewer` and in the `{viewer}` message). Live is the default, its model and Sim readiness saying
  "Coming: proposal 0054"; Playing is the simulation player under *Playing: <what>* with *← Back to
  live*. Site map, Glossary, Control Room README and How does this work updated.
- **Proposal 0055, one page to connect, probe and drive** (Discussing): Connect, Probe and Direct
  control as one page, Control: the link at the top (what the robot runs, asked on connecting), the
  work area showing Drive or Probe by the program on the robot, one terminal; the probe uses the
  app's link, so there's one connection. Three layouts drawn; the maintainer chose C (the link and readings in a
  side column, Probe, Drive and Terminal beside it).
- **Proposal 0054, a Model page under every robot** (Discussing; the Simulation tab becomes Model): always shown, the simple
  robot view from its body drawing until there's a URDF, the robot moved as it's told on its link,
  and its Sim readiness (the steps that get a new robot to good simulations, then on to ROS 2).
- `CLAUDE.md` says 16 stages (it still said 21).
- **Proposal 0054 Accepted** (the maintainer), its steps under The work, after 0049 in NEXT-STEPS;
  Decision 0041: the Model tab shows what the link says, told and read, and stage 7's test says
  when a simulation is good.
- **Proposal 0054's design** (its first step): the Model tab's address and two modes (Live, Playing),
  its layout, the simple robot view (a stick figure with dials, drawn by `outlines.js`), the told and
  read poses (`js/told.js`, the probe telling the app what it sends) and Sim readiness
  (`js/readiness.js`, measured once its stage is robot-tested); the Model tab is now a settled step.
- **The spider's folder** (`Hexapod/Spider/`), the first robot made by `Software/addrobot.py`: from the
  demo hexapod with nothing changed (every number a guess, stock only, every stage not started),
  then `"series": 3` and the series 3 plan typed back in (its placeholder README went to the
  Recycle Bin, as the script overwrites nothing). It isn't built yet. The script now describes a new
  robot's stock variant as itself, not as the demo robot (`test_addrobot.py` 50 of 50).
- **The script that adds a robot** (proposal 0049, its script step): `Software/addrobot.py` (`answers_problems`, `create`, a command line) writes a new robot's folder from its kind's demo robot as settled (robot.json, the profile and drawing scaled to its size, wiring from the drawing, stock variant only with every stage not started, READMEs), refusing before it writes anything; `Software/test_addrobot.py` works in a temporary folder. PC-tested.
- **What adding a robot writes, settled** (proposal 0049, its script step): the answers (only kind
  and name needed), where the folder goes and what's never overwritten, how the demo robot's numbers
  are scaled by size, and every file written. A new robot starts with its stock variant only
  (Decision 0040, partly replacing 0036). Writing `Software/addrobot.py` is now a settled step.
- **The RoboNova's body diagrams** (proposal 0049): `body.json` (stock: 16 servos) and `body-current.json` (adds the left grip, the dart launcher's aim on channel 15 and the chest sensor) on the humanoid outline, each part carrying its `joint_map.csv` row; `body.load(rb, variant)` (a variant's own `"body"` in `variants.json`) and `body.joint_map()`; *Body diagrams* checks each variant's drawing, and the main variant's against `wiring.json` and `joint_map.csv`.
- **Body diagrams** (proposal 0049, step 1; Decision 0039): `Software/body.py` reads a robot's
  `body.json` (`"paths": "body"`), each part with its type, channel or port, parent, axis, range,
  length and spot on the drawing; a `body.json` for each demo robot (the template its kind starts
  from), every value a guess and every range narrow; a new check, *Body diagrams* (every demo robot
  has one, each sound and giving its `wiring.json` exactly), and `Software/test_body.py`. PC-tested.
  Then 0049's other steps marked (proposal 0053): none settled yet; writing the RoboNova's drawing
  becomes settled once the clash on its channel 15 is settled (the right grip in `wiring.json`, the
  dart launcher's aim in `joint_map.csv`). Settled with the maintainer: channel 15 is the dart
  launcher's aim, and the RoboNova's `wiring.json` is fixed to say so (the current variant's; the
  trigger, channel 16, left out so the probe never jogs it); a drawing per variant, each a full copy
  (Decision 0039 corrected: it had said a small add-on goes on the stock drawing); the joint map's
  columns held as the CSV has them. Writing the RoboNova's drawings is now a settled step.
- **A newer proposal overrules an older one** where they disagree (`Development/Proposals/README.md`):
  it names what it changes, and the older one is updated to point to it.
- **Proposals 0049 and 0002, open questions answered** (still Discussing): a front view with a side
  view optional; a variant whose body changes gets its own drawing; one URDF per robot, starting as
  blocks and growing into the real model; URDF import later; 0002's typed-or-inherited question
  closed by 0049's table. Then **Accepted** by the maintainer, with Decision 0039 (a robot's body is
  one drawing, and its one URDF grows from it); 0049 is 16th under *On the PC* in `NEXT-STEPS.md`.
- **Proposal 0053** (Discussing): each step of a proposal's work marked settled or needs judgement,
  with the files it touches and its done-test, so settled steps can go to a cheaper AI model. Its
  open questions answered: `check_all.py` plus a step's own test; one step at a time first;
  existing proposals marked as each is worked on. Then **Accepted** by the maintainer; 16th under
  *On the PC* in `NEXT-STEPS.md`, just before 0049, which it's first tried on. Its first step
  built: **The work** in the proposal template, each step marked settled, needs judgement or the
  maintainer's, with *Touches:* and *Done when:*; the marks explained in `Development/Proposals/README.md`.
  Its second: the **settled-step agent** (`.claude/agents/settled-step.md`, on Claude Sonnet), which
  does one settled step alone and reports; `Development/README.md` ("AI assistants") is the one place
  naming its model, and `CLAUDE.md` says settled steps go to it. Then tried on one step (0049's
  RoboNova drawings: right at the first try); after its report called two failing checks "not mine"
  untested, its instructions say a failure is "not tested" unless the same check fails with every
  change reverted. And a rule for **sizing settled steps** (`Development/Proposals/README.md`), so
  each hand-over is worth its fixed cost: the judgement split off first, one bigger step over
  several small, a proposal's settled steps handed over together.
- **The Control Room's menus, tidied**: the top bar is ⌂ the Roost, **Mission** (a tab of its own now,
  `mission.html`, drawn from `Mission/README.md`; the Roost no longer shows its opening line), Timeline,
  Site map, Glossary, Experiments, with Machine and API on the right beside *? How does this work*.
  Under a robot, its name is its project page's tab (no ⌂ › trail), and Variants has no tab: it opens
  from the project page (*All variants ›*).
- **Managing variants and robots** (proposal 0052, Decision 0038): on a robot's project page, ✎ to
  change the variant (name, about, add-ons; stock's add-ons stay), **Take out** of the Roost, and
  *Take it out of the Roost* for the robot; a **Variants** page under each robot with the family tree
  (Open, ✎, ★ make main, ＋, Take out, Put back). Nothing is deleted: `roost.json` (`Software/roost.py`)
  lists what's out, its files kept. The Roost's ＋ box now lists robots taken out, folders with no
  `robot.json` yet and each kind. `serve.py`: `/api/variant?edit=`, `/api/variant/main`, `/api/roost`.
- **Arduino firmware from VS Code** (`Development/VS-Code.md`, "Arduino firmware"): tasks
  to set up arduino-cli's ESP32 boards and libraries, compile and upload the open sketch, and
  a serial monitor; each sketch's board in a `sketch.yaml` beside it. Not yet tried
  (arduino-cli isn't installed here).
- **Proposals 0049 and 0050** (Discussing): adding a robot in the Control Room by drawing it from
  its kind's demo robot (each part's channel, axis, range and parent, like the RoboNova manual's
  servo page), with what must be given and what's inherited; and the ROS 2 hand-over built from
  what earlier stages record, the stage split in two, with a ROS 2 page. Each now estimates how much is
  collected, easily entered, guided (0051), or still hard.
- **Proposal 0051** (Discussing): the hard parts of 0049 and 0050 made simple, a guided page for
  each that keeps the person doing it (jog and point, command tester, part card, pose maker and gait
  wizard, ROS set-up checklist, reading to topic, tune and compare, arm set-up), with an AI agent
  only as an optional shortcut; 0049's and 0050's estimates redone with a guided tier.
- **RoboNova voltage monitor build** (`Humanoid/RoboNova1/Addons/Voltage-Monitor/`): the manual's
  two 50 kΩ resistors from a servo channel's battery pin into AD6, plus a 100 nF capacitor, with
  the readings and how to check them against a multimeter. Not fitted yet; hazard P8 notes that
  the robot's battery warnings need it. With a drawing of the finished lead (`lead.svg`) and
  steps to make and meter it.

**Changed**
- **ROS 2 is two stages** (Decision 0037, from proposal 0050): 15 **Described in ROS 2** (its model
  and frames in RViz, generated, without the robot) and 16 **Runs in ROS 2** (driven through ROS on
  the robot); every robot's ROS 2 notes are now on 16, the demo robots marked on 15 too (0035).
  Stage counts in the docs and tests are 16.
- **Fewer variants per robot** (Decision 0036). The RoboNova: stock, **current** (as it is now),
  **hips-gyros** (SwivelHips, two gyros in place of the tilt and light sensors, the compass) and
  **esp32-lidar** (built on hips-gyros). Every other robot: stock, **simple**, **middle**, **good**.
  New: the gyro add-on (`Humanoid/RoboNova1/Addons/Gyro/addon.json`); the as-found electronics now
  lists its sensors, so a variant can leave some out, with the add-on format's new `once` (part of
  an impact counted once, however many items). Notes moved to the kept variant with those add-ons.
  Dropped, as no kept variant has the add-ons: the RoboNova's LiFePO4 power note, the scanning-head,
  UWB, low-sensor and ESP32 ToF map notes; the demos' two-sonars, position and joints variants.
- **Coding standards, documentation:** anything to wire or build gets a drawing of the
  finished part (an SVG with its own white background), not only the schematic.

**Fixed**
- **The Roost and the hosted project page agree with `robots.py` on a main variant made from
  another** (`Software/Control-Room/js/stages.js` `mainNotes`): it keeps how each stage is done
  from the variant it was made from, its status "not started" unless it has its own, as
  `robots.py` does for a big change (exact for one, and never more than `robots.py` says for a
  smaller one: the browser can't read the add-ons' rules). Seen when the RoboNova's main variant
  became `current`. The ✎ Stages dialog edits only the variant's own notes (`js/stagesedit.js`),
  so the filled-in ones are never saved. `test_robots.py` 42 of 42.
- **The RoboNova's AD6 is empty, not a voltage monitor** (checked on the robot). The previous owner's
  program had a battery check on AD6, but the divider was never fitted. Corrected in its as-found
  add-on (4 analogue inputs, not 5), `Docs/Previous-Owner-Robot.md`, `Mission/Stock-Robot.md` and the
  roboBASIC READMEs.
- **The RoboNova's Bluetooth lead** is now recorded as confirmed (ERX/ETX), with its power taken
  from a servo channel (`Addons/Bluetooth/README.md`).

## 2026-11-21

**Added**
- **The Roost and a page per robot** (proposal 0047, done; Decision 0034). Home is the Roost: every
  robot as a box (a small logo, where its main variant is now, how many variants), an empty box to
  add one, the demo robots in a row at the bottom. A box opens the robot's **project page**
  (`js/project.js`, from `serve.py`'s new `/api/robot`):
  - its variants, and **＋ New variant from this one**: its add-ons and their settings, checked
    first, which says what it would redo (`/api/variant`, `/api/robot/addons`);
  - the track, now ringed, the next steps;
  - each step's **actions** in order (now in `Software/stages.json`, filled from the variant's
    notes), each opening its page;
  - **▶ Sim**, **▶ Real**, **🎥 Film this step** (the camera page picks the stage's session), and
    its status behind a ✎.
  The robot's pages hang under it, their address carrying the robot (`#robot/Humanoid/RoboNova1/map`).

- **An example arm** (`Arm/Example-Arm/`): the arm's demo robot, so every kind of robot has one
  (proposal 0001). A 5-joint desktop arm with a gripper: its joints, limits and G-code in degrees
  (`robot.json` `"arm"`), the basic moves (checked by `Software/Arm/arm_moves.py`, which shows their
  G-code), a profile that's never mapped, the probe's wiring, and seven variants made from the generic
  add-ons. Copy it for a new arm.

**Changed**
- **The demo robots are marked robot-tested** ([Decision 0035](Development/Decisions/0035-demo-robots-marked-robot-tested.md)):
  every stage of every variant of the five demo robots, dated 2026-11-21 with a note that it's a demo, so they're
  ready to use straight away; the one exception to the status words (`CLAUDE.md`, the Glossary, Testing). The
  Roost's demo row says "ready to use".
- **The Roost's dot says what it means**: a legend above the boxes and hover text on each dot; PC-tested is
  violet (`--pc` in `shared.css`, the project page's stages too), no longer a second blue beside simulated's;
  and the dot shows the furthest any stage has got (`bestStatus` in `js/stages.js`), so a robot with a simulated
  stage after a PC-tested one shows simulated (tests in `test_home.mjs`).
- **Stage 15's outputs** (proposal 0032): what a robot has when it runs as a ROS 2 robot (the URDF
  with its frames, a description package, the bridge, a topic map, the TF tree, moves as actions,
  a stop, launch files, an RViz layout, slam_toolbox, Nav2 or MoveIt configs, tests, a rosbag and
  film, how to run it). The proposal now says stage 15, not 20.
- **The docs say variants, not sensor stages** (proposal 0048): the RoboNova's Mission pages
  (Addons, Mapping, Positioning, Checks, Strip-And-Rebuild, Stock-Robot, Obstacle-Course), its add-on
  READMEs, the Mapping, simulation and Control Room READMEs, the Hazard Log, Testing, the courses and
  filming pages and the code's comments name the variants (head, head-low, esp32-lidar, ...) and the
  15 stages; `builds.json`'s builds are named for their variants (keys unchanged), and the Timeline,
  the move library and the robot programs are regenerated from them.
- **The top bar** (proposal 0047): the project's pages (Experiments, Timeline, Machine, API, Site map,
  Glossary) and ⌂ sit beside the logo; a **Sim | Real** switch replaces the link, robot and stage
  pickers (never Real for a demo robot, a part not chosen yet, or the hosted copy). The arena and the
  demo robot's simulated sensors are chosen on the Map page only. The Film tab and Home's guided
  start are gone: filming starts from a step, and the robot from its box.
- **Variants built from add-ons** (proposal 0048, in progress; Decision 0033): every robot has
  variants in its `variants.json` (stock first, each other one made from another with some add-ons,
  each set up by its settings), with its own status on every stage; a new variant keeps the one it
  was made from's results where its add-ons don't change a stage, and a big change (a controller,
  body or power add-on, a channel its moves use, over 5% of its weight) starts every stage again.
  **Add-ons in one format** (`Software/addons.py`): the generic ones for the demo robots
  (`Software/Addons/`), and the real robots' real parts in their `Addons/<Folder>/addon.json` (the
  RoboNova's 15, the arms', the Baja King's), checked against each controller's ports.
  `check_all.py` and `Software/test_robots.py` check all of it.

**Changed**
- **15 stages, not 21** (proposal 0048): Get it working (1-7), Use it (8 Dance, 9 Route, 10 Map,
  11 Find), Use it advanced (12-14), Hand over (15 ROS 2). Better power, Feels its way, Better
  body, the four sensor stages and Thinks on board are variants now; Beyond is gone. The RoboNova's
  Zero is stage 4 and Calibrate 5 (its filmed sessions follow). The simulator's sensor fits are
  shown as variants by name (`head`, `head-low`, `esp32-lidar`: `sim-stages.json`), the results
  tables rewritten from the saved runs; the keys inside are unchanged. Each robot's
  `stage-notes.json` became its `variants.json` (`robot.json` `"paths"`: `"variants"`).
- **Proposals 0047 and 0048 Accepted** (the maintainer's), with **Decisions 0033** (variants built
  from configurable add-ons; 15 stages in four phases; partly reverses 0032, replaces 0014's builds
  and 0018's stage-letter variants) and **0034** (the Roost, then a page per robot; no robot, stage
  or arena picker in the top bar). Both are first in `NEXT-STEPS.md`'s On the PC; proposal 0045 is
  declined, replaced by 0047.
- **Proposals 0047 and 0048** (Discussing, the maintainer's rethink): **the Roost and a page per
  robot** (Home as nest boxes with an empty one to add a robot and the demo robots at the bottom;
  a project page per robot with where it is and its next steps, each step a list of actions with
  Sim and Real buttons and a link to film it; the project's links beside the logo; the arena only
  on the Map page; would replace 0045) (proposal 0047);
  and **variants built from configurable add-ons**, in one standard format with each add-on's
  impact, and the stages cut to Get it working, Use it (dance, route, map, find), Use it
  advanced and ROS 2, with the maintainer's answers to their open questions and drafts to check
  (what a new variant redoes, what's a big change, each stage's actions)
  (proposal 0048).

## 2026-11-20

**Added**
- **Proposals 0045 and 0046** (Discussing, the maintainer's): **robot and stage first, then a
  switch between real and simulated** (an example is always simulated), then what to do, with
  the arena only when mapping (proposal 0045, changing
  0037's guided start and the top bar); and **a simulation for every stage**, the RoboNova first,
  a labelled film where a live one isn't sensible yet
  (`Development/Proposals/0046-a-simulation-for-every-stage.md`).
- **Proposal 0044, one transmitter for hand and computer** for the Baja King (Discussing): a
  RadioMaster MT12 (EdgeTX, ELRS) in place of the RC4GS V3 and R6F, the Control Room on its USB
  port and a Lua script on the radio, a switch choosing who drives
  (`Car/Tamiya-Baja-King/Proposals/0044-one-transmitter-for-hand-and-computer.md`; linked from
  its `Control.md`).
- **A fourth group of phases, Use it advanced** (the maintainer's), between Use it and Hand over:
  a new phase, **Advanced moves** (moves beyond the library's basics: faster, longer or more
  dynamic, checked like Its moves), then Handles things, still every robot's last stage before
  Hand over (`Software/phases.json`, noted in Decision 0030). The RoboNova gains **stage 13,
  Advanced moves** (not started); Handles things becomes 14, the ESP32 head 15 (15L, 15low), ROS 2
  16 and Beyond 17, and the docs, the simulator's shown numbers and Home's path follow.
- **Two more phases, and every robot lined up on them** (the maintainer's): **Its language** in Get
  it working, second (roboBASIC, G-code, an Arduino sketch, a flight controller's set-up), and
  **Feels its way** in Use it, after Scripted. Every robot now has a stage for each phase that
  applies to it, Advanced moves included. The RoboNova's stages are 1-18 (2 roboBASIC, PC-tested;
  9 touch, no longer its own; then everything after moves up one: 16L, 12low, 13u, ...); the arms'
  are 1-15, the cars', quadcopter's, spider's and example humanoid's 1-17. Docs, filmed sessions,
  build names, the simulator's shown numbers and the tables follow.
- **Better power and Better body, and fewer differences between robots** (the maintainer's):
  **Better power** after Power (a monitor on the robot reading its voltage as it runs; a better
  pack where Power found a sag) and **Better body** in Use it, after Feels its way (more joints,
  stronger motors: the RoboNova's SwivelHips). Bring-up's wireless link and tilt move to Sees
  ahead; Knows its heading and Knows where it is now apply to arms (the tool's heading and
  position, from a wrist IMU and the camera), so every phase is for every robot; the RoboNova's
  simple and advanced calibrations are one stage (6), and its LiFePO4 and SwivelHips stage (11)
  passes Better power and Better body instead of being its own. Every robot has 19 stages, the
  RoboNova 18 (4 Better power, 5 zero-point check, 6 calibration; 7 on unchanged).
- **Matches its simulation and Finds its limits; every robot has stages 1-21** (the maintainer's):
  **Matches its simulation** ends Get it working (one script run in the simulation and on the
  robot, compared, before anything scripted), **Finds its limits** comes before Advanced moves
  (top speed, sharpest turn, furthest lean, heaviest load: the spec for the advanced moves), and
  Knows its heading now comes before Sees ahead. Every robot has one stage per phase, 1-21. The
  RoboNova gains stage 8 (its simulation), 11 (a heading sensor, the compass, before its front
  distance sensor at 12) and 16 (its limits); its scanning head is 14, position fixes 15, the
  ESP32 head 19 (19L, 19low), ROS 2 20. Its LiFePO4 pack joins Better power (4) and SwivelHips
  is Better body (11), before its compass (12) and front sensor (13), so the RoboNova's stages
  are in the phases' order like every other robot's; the simulator's key 5 shows as 13 and key 4
  (the stock body) as 13x.
- **21 stages shared by every robot, in four phases; each robot keeps its notes on them** (proposal
  0043, Done; Decision 0032, partly reversing
  0030). `Software/phases.json` is now `Software/stages.json` (the 21, numbered by their place, in the
  four phases Get it working, Use it, Use it advanced, Hand over); each robot's `stages.json` is now
  its `stage-notes.json` (how it does each stage, its build, status, date, note; robot.json
  `"paths"`: `"stage_notes"`); the simulator's `Software/Mapping/stages.json` is `sim-stages.json`.
  `robots.py`, the checks, Home's track (`js/stages.js`, by phase) and the ✎ dialog's Stages card
  (a row per shared stage) follow; no stage number shown anywhere changed. The old files went to
  the Recycle Bin. Docs, the simulator's shown numbers (14 for key 6) and the tables follow.

**Changed**
- **The stage picker and Home's "What has it got fitted?" offer all 21 stages** (the
  maintainer's), in their four phases, from Bring-up to Beyond, each by its name: the ones the demo
  robot can simulate can be picked (13, 14 and 15 today), the stage before its variants (13x,
  14low, ...); the rest are shown but off, each saying why (no sensing yet to map with, one the
  demo robot can't simulate, or not simulated yet). In the top bar and in Home's guided start alike
  (`Software/Control-Room/js/choices.js`), as proposal 0037 now says.
- **Home's guided start and the top bar's pickers are one set of choices**: the guide starts from
  what the pickers hold and follows them when they change, and the top bar's robot picker offers
  what the guide does: the real robots first, then the examples in their own group, which a real
  (serial) link turns off; an example chosen before gives way to the first real robot, and says so.

## 2026-11-19: the first commit

Roost (Robots On One Software Tree) as it stands when it first goes into git. Everything below
is PC-tested or simulated unless it says robot-tested.

**Added**
- **The Glossary tab** (Project group, `glossary.html`): `Development/Glossary.md` drawn as a page, as the
  Site map draws its doc, with a box to find a word (it keeps the rows that have it and marks them;
  `?q=` opens with one found). Listed in the Site map, Home's *Look back* and How does this work.
- **Home, three changes** (the maintainer's): the guide's robots follow the link (the demo robot can be
  any robot, examples too; a cable or Bluetooth link offers only the real robots); the robots section
  shows only the real robots, each with **Continue** (picks it and goes back to the tab you were working
  in) and **Edit its stages**; and a robot's **Stages** card in its ✎ dialog (`js/stagesedit.js`): a
  row per stage, saved through `serve.py` (`/api/save?kind=stages`), checked as `check_all.py` checks,
  with README.md's robot table written again. **An example humanoid** (`Humanoid/Example-Humanoid/`),
  with the RoboNova's numbers, beside the car, spider and quadcopter.
- **The Home tab** (proposal 0037, Done): the Control Room's first tab and, on its own
  (`home.html`), the hosted copy's front page. The mission, read from `Mission/README.md`; a
  **guided start** that sets the top bar's pickers a question at a time (the demo robot or a real
  one, which robot, which arena, what it has fitted: only the stages the demo robot can do) and opens
  the tab you need; **every robot's track**, the shared phases in its own order with its stages,
  where it is now and its next proposal (`js/phases.js`, checked against `robots.py`); and **where
  everything is**, in the order you use it (`home.json`). It opens by itself the first time; then the
  app opens on the last tab. **ℹ** in the top bar opens its guided start. Without `serve.py` it leaves
  out what needs it. The Timeline puts each robot-tested stage on the robot track, dated from the
  robot's stages file.
- **`check_all.py --docs`:** only the checks a Markdown-only change can break (links, file
  names), for edits to proposals, decisions and other docs (`Development/Testing.md`, `CLAUDE.md`).
- **Proposals and issues: features are talked about before the work starts.** `Development/Proposals/`
  (how a proposal goes from Discussing to Done, a template, and where bugs, ideas and safety worries
  go); the two "To decide" items of `NEXT-STEPS.md` are now proposals 0001 and 0002. GitHub issue
  forms (`.github/ISSUE_TEMPLATE/`: Bug, Idea, Safety) and a pull request checklist
  (`.github/pull_request_template.md`) from the definition of done. Proposal 0037 (Discussing): a
  home page for Roost, both a Control Room tab and the hosted copy's front page: the mission, a
  guided start (shown the first time, and from an ℹ button) that sets the link, robot, arena and
  stage, each robot's life and where it is now, `README.md`'s robot table generated from the same
  data; with Decision 0030 (Proposed): phases shared by every robot and named, stages each
  robot's own and numbered, amending 0025 (the RoboNova's stages become 1-16, with new stages
  Its moves at 6 and Handles things at 13, every robot's last before Hand over); fourteen agreed
  phases in three groups (Get it working, Use it, Hand over), the RoboNova's touch stage its own
  extra, every other robot's stages agreed from the phases, each one's status in the project's status words only; anything robot-specific a
  stage, not a phase; every robot and simulated example has a stages file, the source of its
  status and dates; variants don't count towards where a robot is now; a filmed session is one
  stage. Proposal 0001 (Discussing), its questions answered: a few robot files with one job
  each, `robot.json` the front door naming them all; saved results' freshness tracks only the
  `robot.json` sections they read; the probe's findings a file in the robot's folder; measured
  values written only when accepted; the simulated examples robot folders like the real ones.
  Proposal 0002: in the Control Room with a script beneath, starting from its kind's example.
  Proposal 0041 (Discussing): links as plug-ins, each transport
  (serial, Bluetooth LE, Wi-Fi) and dialect (letters, G-code) one file with a contract test.
- **Every next step is a proposal:** the items of `NEXT-STEPS.md` moved, as written, into proposals
  0003-0036 (grouped where they belong together; the maintainer's agreed tasks are *Accepted*, the two
  notes *Parked*); `NEXT-STEPS.md` now only puts the proposals in order. Links that pointed there for a
  topic point at its proposal; the note on where to start Claude sessions moved to `CLAUDE.md`.
- **Each robot's proposals are in its folder:** `Development/Proposals/` and `NEXT-STEPS.md` keep only
  the software's (shared engines, Control Room, project); the RoboNova's (0004-0020, 0033, 0036)
  moved to `Humanoid/RoboNova1/Proposals/`, the Baja King's (0026) to `Car/Tamiya-Baja-King/Proposals/`,
  each folder's `README.md` listing them in order. Two were split: 0023's RoboNova part is 0038, and
  0025's arm parts are 0039 (`Arm/Moveo/`) and 0040 (`Arm/Thor/`). Numbers are shared by every
  proposals folder and never change.
- **The Site map tab** (`Software/Control-Room/sitemap.html`, a Project tab and a page of its own):
  draws `Product/Site-Map.md`, with the tabs drawn from the app's own tab bar as links that open them
  (`js/markdown.js`, a small Markdown reader). `test_sitemap.mjs` checks the reader and that the doc and
  `index.html` list the same tabs.
- **Product docs** (`Product/`): `Features.md`, what Roost does by area with each feature's status,
  and `Site-Map.md`, every Control Room tab, page and dialog, how they link and their addresses,
  and where the docs are.
- **The Control Room's API, described** (`Software/Control-Room/openapi.json`, OpenAPI 3.1): every route
  `serve.py` answers, with its parameters, body and replies; served at `/api/openapi.json`. A new **API**
  tab (`api.html`) draws it, with *Try it* for the read-only routes. `serve.py`'s routes are now two
  tables (GET, POST), and `test_serve.py` checks they match the description both ways and that a live
  server answers as described. An unknown `/api/` route now gets 404 in JSON, and a wrong method 405.
  The simulation player's recordings save through `/api/player/save` (was `.../player/save`).
- **Code that teaches** (Decision 0029): a new principle in `Development/Coding-Standards.md`, with
  "Comments that teach" (every file and function explained; each clever part says how it works
  and links to read more). The existing code gets its comments a folder at a time (`NEXT-STEPS.md`).
- **Comments in hand-edited JSON** (`// like this`), read by `Software/jsonc.py` and its browser twin
  `Software/Control-Room/js/jsonc.js` (tested against each other, `Software/test_jsonc.py`). Every
  reader of those files uses them; `check_all.py` fails if a file a program writes has comments;
  the Control Room keeps comments when an edited profile or arena is saved or downloaded; VS Code
  opens `.json` as JSON with comments. First comments: the RoboNova's `robot.json`, `stages.json`,
  arena E.
- **Fingerprints ignore comments** (`Software/fingerprint.py`): a saved result is made from a file's
  code or data, not its comments, docstrings or layout, so commenting never makes simulations out
  of date. Every fingerprint changes once (the queued rerun covers it).
- **"? How does this work" on every Control Room page** (`Software/Control-Room/js/howto.js`): the
  clever things the page or tab does (Web Serial, Pyodide, the service worker, occupancy grids,
  frontiers, MuJoCo, MediaRecorder, the experiments queue, fingerprints...), each with links to the
  project's docs and the web's. In the top bar it explains the open tab; the camera, probe, model
  viewer, simulation player, Experiments, Timeline, Machine and Start pages have their own.
- **The Roost logo** (`Media/roost-logo.svg`): a robot bird on a perch, in the Control Room's
  colours; shown at the top of the README, and the Control Room's icon in place of its own
  `icon.svg` (removed). Also in the Control Room's top bar, hopping on hover and linking to
  the project on GitHub once `REPO_URL` (`js/util.js`) is set; and GitHub's social preview,
  `Media/roost-social-preview.png` (from its `.svg`). Each kind folder has a logo in the same
  style, `<Kind>/logo.svg` (a humanoid, an arm, a car, a hexapod, a drone), in its README's
  title.
- **The Control Room's Machine tab** (`Software/Control-Room/machine.html`, `machine.py`,
  `GET /api/machine`): this PC's cores, processor and memory use, NVIDIA graphics cards, and how
  fast the experiments run; also usable as a browser start page, and `index.html#<tab>` opens
  the app on any tab.
- **`Software/Control-Room/Start.html`**: a start page opened straight from disk that tells
  Windows, macOS and Linux apart, names the start file to double-click (with its path), and
  links to the Control Room once its server is running.
- **Windows, macOS and Linux** (`Development/Platforms.md`): the standard for code that runs on
  all three, setting up and running on each, and what runs where (roboBASIC is Windows-only).
  Run files: `Development/Setup.bat` and `setup.sh` set up a clone;
  `Software/Control-Room/Start-Control-Room.command` (macOS) and `start-control-room.sh` (Linux)
  beside the `.bat`. `check_all.py`'s new "Runs on Windows, macOS and Linux" check (file names,
  case, drive letters, shell run files) and a case check on links; CI runs on all three; the
  VS Code tasks pick `.venv/bin` off Windows. PC-tested on Windows; not yet run on macOS or Linux.
- **One repository for every home robot** (`README.md`, `Mission/`): shared engines in
  `Software/`, and a folder per robot, `<Kind>/<Name>/`, with a `robot.json` that tells the
  engines where its specifics are (`Software/robots.py`). Kind folders: `Humanoid/`, `Arm/`,
  `Car/`, `Hexapod/`, `Flying/`. Other people's files go in a robot's `Third-Party/`, the
  maintainer's unpublished ones in `Private/`; both stay out of git.
- **The RoboNova-1** (`Humanoid/RoboNova1/`, series 1): its mission and stages 1-14, getting it
  working, its add-ons, 3D models, URDF, a move library designed on the robot model and
  balance-checked, robot builds per stage, generated roboBASIC programs, a physics
  simulation (MuJoCo), and its mapping profile. `Calibration.bas` and an earlier
  `Power-Test.bas` ran on the robot (robot-tested 2026-11-12 and 2026-11-19, with the moves before the rebuilt
  library); the rebuilt moves aren't.
- **The arms** (`Arm/Moveo/`, `Arm/Thor/`, series 2): `robot.json`, profiles and basic moves
  checked against their joint limits (`Software/Arm/`); the Thor's GRBL firmware fork. Not
  run on the arms.
- **The Tamiya Baja King** (`Car/Tamiya-Baja-King/`): the design for an ESP32 on the car, its
  driver firmware and parts list. Not built.
- **Folders waiting for their robots:** `Hexapod/Spider/` (series 3) and `Flying/`.
- **The mapper** (`Software/Mapping/`): the `rnmap` core (mapper, explorer, arena simulator,
  scoring) for any robot described by a profile; arenas E, E+, A (Course 1) and the Table top;
  map, route and find modes; experiments scheduled into a queue and started by the
  maintainer, with results tables in `results/`.
- **The Robot Control Room** (`Software/Control-Room/`): drive a robot, map with it, its probe,
  filming, the simulation player, the move library, its programs, experiments and the
  timeline, in a browser on a PC or a phone; a demo robot to try it without one.
- **Programming** (`Software/Programming/`), **Simulation** (`Software/Simulation/`: physics,
  URDF generator and model viewer, player) and **Filming** (`Software/Filming/`) engines.
- **Development** (`Development/`): coding standards, testing, the glossary, decision records
  0001-0028, the hazard log, the timeline, and `check_all.py`, which runs every check (also in
  GitHub Actions).

**Changed**
- **`README.md`'s robot table is generated** (proposal 0037's third part) by
  `Development/make_robot_table.py`, from each robot's `robot.json` (its name, a new short
  `"summary"`, its series) and its stages file: where each robot is now, the examples last. The
  spider and the flying robots still to come are a typed line under it. `check_all.py` fails if
  the table is out of date.
- **Every doc uses the RoboNova's new stage numbers** (proposal 0037's second part): 6-14 are now
  7-16, the variants with them (10low is 11low, 12L is 14L), the grip in stage 13 and the LCD in
  stage 9's build; the builds keep their keys, with their names renumbered; the Mission README's
  table of tests has the two new stages (6, Its moves; 13, Handles things, its course test still to
  agree); the generated programs and the timeline remade. The simulator's keys (`--stage 6`, the
  experiments), the decision records and file names (`0018-compass-stage-10.md`) are unchanged.
  The Glossary gains **phase**, **session** and **step**; the camera page's *Stage* picker is
  *Session*.
- **Phases and stages** (proposal 0037's first part, Decision 0030): the phases every robot shares
  are in `Software/phases.json`; every robot folder, the examples too, has a `stages.json` named in its
  `robot.json` (the free-text `"status"` is gone), and `Software/robots.py` refuses a robot without one
  and works out where it is now and each phase's status. The RoboNova's stages are 1-16 in its folder
  (Its moves at 6, Handles things at 13); `Software/Mapping/stages.json` keeps only the simulator's
  keys, now shown as the new numbers (key 3 is stage 8, ..., key 7 is 14) with the phases each gives,
  and the results tables are rewritten from the saved runs. `check_all.py` checks every robot's stages.
- **The examples are robot folders** (proposal 0001's third step): `Car/Example-Car/`,
  `Hexapod/Example-Spider/` and `Flying/Example-Quadcopter/`, each with a `robot.json` (`"example": true`),
  its profile (same file names, so experiments and results keep their keys) and `wiring.json`.
  `Software/Mapping/robots/index.json` is now **generated** from the robot folders by
  `Software/Mapping/profiles.py` (`serve.py` writes it again after a save; `check_all.py` fails if it's
  out of date); a profile saved from the Control Room with no folder stays in `robots/`. The menu
  shows each profile's own name, so the arms and the Baja King lose the "(arm)", "(car)" the
  hand-made list had.
- **A robot is found and described from its folder** (proposal 0001's second step): the RoboNova's
  wiring, filming sessions and probe driver are named in its `robot.json` (`"paths"`: `wiring`,
  `sessions`, `sessions_built`; `"probe"`), not in `Software/Mapping/robots/index.json`, whose robot
  entries now only name the folder; profiles are found through `robot.json` (`profiles.py`,
  `serve.py`, the Control Room's new `js/robotlist.js`). `check_all.py` checks every path in every
  `robot.json` is there. Each file's job and writer: `Software/robots.py` and the RoboNova's README.
- **Saved results go out of date only when a `robot.json` section they read changes** (Decision 0031,
  proposal 0001's first step): the physics results fingerprint the robot's `standard_pose`, `servo`,
  `physics` and `electrics` (`cells.py`), the RoboNova's player data its `servo` and `standard_pose`
  (`bas_moves.py`), each saved as `robot.json#<section>` so the freshness check names it; tests fail
  if either reads a section it doesn't list. The physics' saved file names are now from the top of the
  repository (they were from the kind folder), and the player data is fingerprinted the same way the
  freshness check reads it (without comments), so it can show as up to date.
- **Proposals 0001 and 0037 accepted** (the maintainer, 2026-11-19), to be built in that order before the rest of `NEXT-STEPS.md`'s "On the PC": Decision 0030 (phases and stages) accepted, amending 0025; new Decision 0031 (saved results fingerprint only the `robot.json` sections they read); 0001's probe findings and Accept step split into proposal 0042, after the probe's first real run; the first commit (0003) holds the queue's Start until 0001's freshness change is in, so everything runs again once.
- **Buttons can't be pressed twice** (`Development/Coding-Standards.md`, Web pages): the Control
  Room's and the Experiments page's action buttons show a spinner and ignore presses until their
  work is done (`js/util.js` `onPress`); stop buttons always work. The Experiments page shows
  *Starting…* between pressing Start and the runner beginning (`serve.py` reports `starting`).
  PC-tested.

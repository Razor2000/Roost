# 0078: A robot is its body and its moves; every command only for the channels it has

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-11-28; Decision [0045](../Decisions/0045-a-body-change-makes-a-new-robot.md)) |
| **Opened** | 2026-11-27 |
| **Robots** | Any (the RoboNova first: SwivelHips, ch 10) |
| **Area** | The project (robots and variants), programming (the generated programs), the Control Room (live moves) |
| **Issue** | None yet |

## The problem

Two things, found while cutting the variants down (Decision 0043, 2026-11-27):

1. **A variant can be a different robot.** SwivelHips adds hip yaw on ch 5 and 23. Every walk and
   turn would use them, so the moves, their balance checks, the physics builds and the simulator
   all start again. Today that's a variant of the RoboNova, made from current with an add-on of
   type `body` (Decision 0033), so a variant can hold a whole new move set. The same goes for a
   spider going from 6 legs to 8, or a car going from 4 wheels to 1 or 2 (it then has to balance).
   Meanwhile a part that changes nothing the moves do (the Baja King's metal-gear steering, also
   type `body`) is treated as just as big a change.
2. **Commands reach channels that aren't there.** The RoboNova's library moves come from Hitec's,
   which set channels the stock robot hasn't got: of the 82 moves, 12 set ch 10 (to 100), and 13
   set ch 5 and 23. The programs switch servos on a group at a time: `MOTOR G6B` powers ch 6-11,
   so ch 10 and 11 are switched on with no servo on them. Because ch 10 is in `move_channels`
   (`variants.json`), the head's pan servo on it makes the gyros-head variant redo every stage,
   even though no move needs the head.

## The idea

**A robot is its body and its moves.** After Get it working, what a robot is to the software is a
set of moves for one body: these joints, driving these channels. So:

- **A change to the body the moves drive makes a new robot:** a joint the moves use added or
  removed (SwivelHips makes an 18-servo RoboNova, in its own folder `Humanoid/RoboNova1-SwivelHips/`),
  a different number of legs, a different wheel layout. The new robot is **made from** the old one: its `robot.json` names that robot, and shares
  its `Addons/`, documents and photos instead of copying them. Stages 1 and 2 (Switch on, Native
  program control) carry over, each note marked as from the old robot; Power, Zero, Calibrate and
  everything after start again, with its own moves, URDF, builds and simulator key. Its project
  page links back to the old robot's filmed sessions (`Mission/sessions.json`) rather than copying
  them: its own list starts empty and grows.
- **Everything else is a variant:** sensors, gyros, grips, a turning head, a battery, a radio,
  stronger parts. A variant may add channels, but only for its own add-ons' moves (open the grip,
  turn the head), never ones the shared moves need. It redoes what its add-ons affect
  (`Software/addons.py`), as now; the 5% weight rule and power changes still apply inside a robot.
- **The rule can be checked:** a robot's **body channels** are the ones its moves drive. What a
  channel is depends on the kind:
  - **A humanoid, a spider:** each servo of its limbs (the RoboNova's stock 16: ch 0-4, 6-8,
    12-14, 18-22). Grips are add-ons, not body (the RoboNova's ch 9 and 15), and so is a head.
  - **An arm:** each section of the arm (base, shoulder, elbow, each wrist joint: one G-code axis
    each). Its gripper is an add-on.
  - **A car:** left-right (steering) and forward-backward (drive) are separate channels.

  `check_all.py` refuses a variant whose add-on
  takes a body channel, or makes a move depend on a channel outside the body. Add-on type `body`
  splits in two: `joints` (new joints: a new robot, so not allowed in a variant) and `stronger`
  (the same joints, better parts: a variant).

**Every command only for the channels it has.** Whatever drives a robot (a generated program, the
probe, a live move from the Control Room, an arm's G-code, a car's commands) is built for the
variant it's sent to, from that variant's channels: its body channels plus its add-ons'
`channels`, which its body drawing already lists (`Software/body.py` wiring(), Decision 0039).

- **Switching on:** only those channels, one at a time (`MOTOR 0` ... `MOTOR 22`, `MOTOR 9` for a
  grip), never a whole group with a gap in it (`MOTOR G6B`). `GETMOTORSET` reads only those.
- **Moving:** a move's value for a channel the variant hasn't got is left blank, so that servo
  isn't driven (`gen_bas.py` already writes blanks for channels a move doesn't set). The library
  keeps the moves whole; what's sent is cut to the variant.
- **ch 10** comes out of the RoboNova's `move_channels`: its 12 moves' value for it (100, head
  centred) goes only to a variant that has a head, and the head is then an ordinary add-on for
  either RoboNova (stock body or SwivelHips), redoing Handles and Map, not every stage. The same
  for the grips: ch 9 and 15 come out too, and the 15 moves that set each go to those channels
  only on a variant with that grip.
- **The server builds every command; the page only carries bytes.** One Python module
  (`Software/commands.py`, say) turns "this move, this variant" or "jog this channel" into the
  bytes for that robot's controller. It serves `serve.py`'s API, and runs in the page under Pyodide
  for the hosted copy and the phone, where there's no server (the same code, as the mapper is
  today). The page keeps the link (Web Serial must be opened by the browser), sends what it's
  given, and passes the replies back. No JavaScript builds a command. What moves:
  - **The generated programs** (Python already): each generator takes a variant and writes only its
    channels; `/api/programs` gives a variant's program.
  - **The probe's drivers** (in `Robot-Probe/probe.html` today: MR-C3024, SSC-32, Maestro, the demo
    robot, each building its bytes in JavaScript) become Python drivers behind the same module. The
    probe is the one place that may reach a channel the robot isn't known to have (stage 2 is how
    channels are found), and it says so on the page.
  - **Live moves** (proposal 0028, not built): the server cuts the move to the variant and gives the
    frames as bytes.
  - **Unchanged:** the mapper's one-letter commands to Mapping-Robot.bas, and the stop letter. The
    moves are already in the program on the robot, so the cut happened when it was generated.
- **Safety:** a channel that isn't switched on is limp, so an unplanned servo can't move. The dart
  trigger (ch 16, hazard G1) is then only switched on in a variant that has the launcher, as well
  as only being moved by `dart_load` and `dart_fire`.

## Why it's worth it

- Variants stay small, and a variant's notes mean something: the same moves with a part added.
- A new body gets its own page, moves, model and history, instead of hiding inside a variant
  that redoes everything.
- No command drives a channel the robot hasn't got, so what the robot does matches what the
  simulator and the body drawing say it has (Switch on and Native program control, stages 1-2).

## What it would change

- **Shared or a robot's?** The rule, the check, the "made from" robot and the channel filter are
  shared (`Software/robots.py`, `Software/addons.py`, `Software/body.py`, `Software/addrobot.py`,
  the Control Room's live moves, proposal 0028). The RoboNova's part (its program templates,
  `gen_bas.py`, `make_routines.py`, `make_probe.py`, `variants.json`'s `move_channels`) and a
  SwivelHips RoboNova would be proposals in `Humanoid/RoboNova1/Proposals/`, linked from here.
- **Decisions:** partly reverses [0033](../Decisions/0033-variants-from-add-ons.md) (a body
  add-on in a variant); touches [0039](../Decisions/0039-one-body-drawing-one-growing-urdf.md)
  (a body drawing and its URDF are a robot's; a variant's drawing only adds its add-ons' parts),
  [0040](../Decisions/0040-a-new-robot-starts-with-stock.md) and
  [0043](../Decisions/0043-three-variants-for-a-demo-robot-stock-for-a-real-one.md). A decision
  record when accepted.
- **Proposals:** [0049](0049-a-new-robot-drawn-from-its-kind.md) (adding a robot from its kind:
  here, from another robot) and [0052](0052-variant-management.md) (the Variants page: a robot made
  from another shows on both robots' trees).
- **Pages:** the Roost and the project page show a robot made from another (a line, its link);
  `../../Product/Site-Map.md` if that becomes a page.
- **Safety:** fewer channels powered, so it lowers risk; `../Hazard-Log.md` G1 gets the line about
  ch 16 only switched on with the launcher. Switching each channel on alone may take longer at
  power-up: check the servos don't jump (`GETMOTORSET` first, as now).
- **Generated files:** every RoboNova program is regenerated (`regenerate_all.py`); the physics and
  simulation results go stale and are scheduled, not run (Decision 0019).

## How we'd know it works

- PC-tested: a check that no generated program switches on or moves a channel its variant hasn't
  got (as `check_all.py` checks the dart trigger now); `check_all.py` refusing a variant with a
  `joints` add-on; `robots.py` tests for a robot made from another (shared files found, the
  carried-over stages).
- Simulated: the moves cut to stock give the same frames on the 16 servos as before (the move
  library's own check), so the physics results don't change for stock.
- Robot-tested (the maintainer): the stock RoboNova switched on with the regenerated
  Owner-Safe-Start, with nothing on ch 10, 11 or 17 powered.

## Other ways

- **Keep body changes as variants** (today): one folder per physical robot, but a variant can be a
  whole new move set, and its notes say little.
- **A new robot copied, not made from:** simple, but the documents and add-ons drift apart.
- **Filter commands in the controller's firmware:** never reflash the MR-C3024's firmware
  (`Humanoid/RoboNova1/CLAUDE.md`), and the other robots have other controllers.

## Open questions

Answered by the maintainer on 2026-11-28 (under **Discussion**):

- **Where a robot's channels are listed:** its body drawing (`body.json`, Decision 0039), never a
  second list in `robot.json`; a variant's add-ons add theirs.
- **Jogging through the server:** built that way, then timed on the PC and on a phone under
  Pyodide; if a phone lags, the page keeps the variant's channel list and checks it there.

Still open: how a G-code program or the Baja King's ESP32 commands leave out a section or a
direction the variant hasn't got (an axis never named; a drive or steer output never set), worked
out in its step below.

## The work

In `NEXT-STEPS.md` phase 2, after the hooks (0090), before the shared formats (0080, 0087). Marked
now; the settled ones get their files and done-tests written when they're reached.

- [x] **The decision record:** [0045](../Decisions/0045-a-body-change-makes-a-new-robot.md),
  partly reversing 0033. Done 2026-11-28.
- [x] **Body channels from the body drawing:** `body.py` gives a robot's body channels (the joints
  its moves drive) and a variant's channels (those, plus its add-ons' `channels`); `robots.py` uses
  them in place of `move_channels`. *Needs judgement* (how the drawing marks a part that belongs to
  an add-on, the RoboNova's grips and head). Done 2026-11-28, PC-tested:
  - **The robot's own drawing is its body;** a part a variant's drawing adds names the add-on it comes
    with (a new part field, `"addon"`). `body.body_channels()`, `body.addon_channels()`;
    `body.variant_problems()` (in `check_all.py`): every added part names one of the variant's add-ons
    and takes no body channel, and the robot's own drawing names none. The RoboNova's Current marks
    its three: the left grip (hitec-grip, ch 9), the dart launcher's aim (dart-launcher, ch 15), the
    chest sensor (as-found-electronics).
  - **`robots.Robot`:** `body_channels()`, `channels(variant)` (the body's, its add-ons' `channels`,
    its drawing's add-on parts: Current 9, 15 and 16, gyros-head 10), and `moved_channels()`, the
    body's plus `move_channels` while the library still drives more (the RoboNova's ch 10, until its
    own step cuts it), which `redo()` now uses. No variant's redo changed (checked on every robot).
  - **Found on the way:** the Hitec grip add-on declares no channels (which hand, 9 or 15, is a
    setting, and an add-on can't yet give a channel per item: 0087's pins could), so gyros-head's two
    grips aren't in its channels yet (fixed 2026-11-28, the maintainer's choice: `channels_each` in the
    add-on format, a channel per item of its "per" list, the grip's left 9 and right 15; gyros-head's
    channels now have both); and the example car's sensor pan servo (ch 2) and the example
    arm's gripper (ch 5) are drawn in their robots' own drawings, so they count as body, though this
    proposal makes a scanner and a gripper add-ons. The maintainer, 2026-11-28: make them add-ons.
    Done: a robot's own drawing (stock's) may mark the parts of add-ons stock carries. The example
    arm's gripper is the grip add-on's, carried by stock, Ok and Good (stock "as it comes: five joints
    and a gripper"). The example car's stock stays "nothing added" (Decision 0043): its pan servo
    moved to its Ok variant's own drawing (`body-ok.json`, the scanner's, the front sensor on it),
    stock's front sensor is fixed, and `wiring.json` lost ch 2. Body channels: the car's steering and
    drive (0, 1), the arm's five joints (0-4). Still drawn in the examples' own drawings without an
    add-on: sensors (ports, not channels: the car's other three, the quadcopter's, the humanoids'
    chest sensor), for 0087's mounts.
- [x] **`body` add-ons split:** `joints` (new joints: refused in a variant, they make a new robot) and
  `stronger` (the same joints, better parts); `check_all.py` refuses a variant whose add-on takes a
  body channel. *Settled* (2026-11-28). The design:
  - `Software/addons.py`: in `TYPES`, `"body"` becomes `"joints"` and `"stronger"`; `BIG_TYPES` is
    `("controller", "joints", "stronger", "power")` (a stronger part still redoes every stage, as a
    body add-on did); the docstring's type list says so.
  - `Software/robots.py` `problems()`: for each variant, a `joints` add-on is a problem ("<variant>:
    <add-on id> adds joints, which makes a new robot made from this one, not a variant (Decision
    0045)"); and an add-on whose `impact` `channels` include one of `rb.body_channels()` is a problem
    ("<variant>: <add-on id> takes channel N, one of the body's (Decision 0045)").
  - The add-ons retyped: `Software/Addons/joints.json` to `joints` (its name "More joints (a body
    change: a new robot, Decision 0045)"); a new `Software/Addons/stronger.json`, type `stronger`,
    "Stronger joints: better servos or motors on the same joints", `part` generic, `settings`
    {"servos": {"default": 2, "min": 1, "max": 8}}, `impact` {"mass_g": 20, "power_ma": 300},
    its header comment as `joints.json`'s; `Humanoid/RoboNova1/Addons/SwivelHips/addon.json` to
    `joints`; `Arm/Moveo/Addons/Closed-Loop-Steppers/addon.json`,
    `Arm/Thor/Addons/Closed-Loop-Steppers/addon.json` and
    `Car/Tamiya-Baja-King/Addons/Metal-Gear-Steering/addon.json` to `stronger`.
  - `Software/Addons/README.md`'s table: `joints.json`'s row (type joints, "More joints: a new
    robot, never in a variant") and a row for `stronger.json` (type stronger).

  Touches: `Software/addons.py`, `Software/robots.py`, `Software/Addons/joints.json`,
  `Software/Addons/stronger.json` (new), `Software/Addons/README.md`, the four `addon.json` above,
  `Software/test_robots.py`. Done when: `check_all.py` passes (all but "Saved simulation results up to
  date", out of date before this step), and `test_robots.py` has these new checks, passing: a variant
  with a `joints` add-on is refused, naming Decision 0045; a variant whose add-on takes a body channel
  is refused; a `stronger` add-on is accepted and redoes every stage; no add-on anywhere (generic or a
  robot's own) has the type `body`.

  The second check the first draft of this step named, a move that needs a channel outside the body,
  moved to the RoboNova's part (below): its library still drives ch 10, which that step cuts.
  Done 2026-11-28 by the settled-step agent, checked against the done-test: the four new checks in
  `test_robots.py` pass (52 of 52), no add-on has the type `body`, the full check fails only on the
  results already queued. PC-tested.
- [x] **A robot made from another:** `robot.json` names it; shared `Addons/`, documents and photos
  found through it; stages 1 and 2 carried over, marked as from the old robot; the Roost and the
  project page show the link. *Needs judgement.* Done 2026-11-28, PC-tested:
  - **`robot.json` `"made_from"`:** `{"robot": "Humanoid/RoboNova1", "variant": "current"}` (the
    variant left out: that robot's main one). `robots.Robot.made_from()`, `ancestors()` (a loop stops
    at its first repeat), `made_into()`; `robots.made_from_problems()` in `check_all.py`: the shape,
    a robot that's there, of the same kind, a variant it has, not itself, no loop.
  - **Its add-ons are shared:** `addons()` gives the generic ones, then the real parts of every robot
    it was made from (farthest first), then its own; the nearer wins a shared id.
  - **Stages 1 and 2 carried over:** its first variant keeps that robot variant's notes on Switch on
    and Native program control where it has none of its own, marked `"from"` (the variant) and
    `"from_robot"`; every later stage starts again. (Not on the hosted copy, which reads only the
    main variant's own notes.)
  - **The pages:** the project page says "Made from <robot> (<variant>) by a body change" and lists
    the robots made from it, as links; a kept note says whose it is; the Roost's box says "made
    from". `/api/robot` gives `made_from` and `made_into`.
  - Tried in the browser on a made_from put into the Spider's `robot.json` for the check and then
    taken out again: both links and the Roost's line, no console errors. Tested in `test_robots.py`
    (a made-up SwivelHips RoboNova made from Current).
  - Documents and photos: found by following the link to the robot it was made from, not copied.
- [x] **`addrobot.py` can make one** (split from the step above, 2026-11-28): an answer naming the
  robot (and variant) to make it from; its drawing starts from that variant's, unscaled, its stock
  from that variant's add-ons, and its profile, moves and model from its kind's demo robot as now.
  *Needs judgement* (how the two are scaled together, and what of the old robot's own files a body
  change keeps). Done 2026-11-28, PC-tested: the answer `"made_from"` (`"Kind/Name"` or `{"robot",
  "variant"}`; the kind taken from it if left out). **Scaling:** the new robot's size defaults to that
  robot's (its profile's), so its drawing and weight are that robot's, scaled only if `size_m` differs,
  and the demo's profile, moves and model are scaled to it as before. **Kept:** that variant's drawing
  and add-ons (as the new stock's), and its weight; stages 1 and 2 have no note of their own, so they
  carry over; the demo's notes keep only how each later stage is done. **Not copied:** anything of
  that robot's own (its add-ons and documents are shared through `"made_from"`). Tested in
  `test_addrobot.py` (a robot made from the 16-servo example's Good; refused: a robot or variant
  that isn't there, another kind); tried as a plan (nothing written) for a SwivelHips RoboNova made
  from Current: its 20-part drawing, five add-ons and 1530 g. The Add a robot page doesn't ask for it
  yet.
- [x] **One module builds every command:** `Software/commands.py` (a move or a jog, for one variant,
  as the controller's bytes), behind `serve.py`'s API and under Pyodide for the hosted copy.
  *Needs judgement.* Done 2026-11-28, PC-tested:
  - **Pure:** it takes the controller's name and the variant's channels, never a robot's files, and
    never opens a port, so the same file runs behind the server and in the page (it's in Pyodide's
    `SHARED_FILES`: loaded, not yet called; the probe is the next step).
  - **Controllers:** Probe.bas on the MR-C3024 (`J`, `O`, `Z`, `?`, `L`, `G`, `H`, as `probe.html`
    sends them), the SSC-32 and the Maestro. A jog or an off for a channel the variant hasn't got is
    refused, except with `probe` (stage 2 finds the channels). **All off reaches every channel the
    controller has:** a channel switched off is limp, and a stop must reach whatever is there.
  - **Moves:** a library move cut to the variant's channels, blanks never sent, a frame that changes
    nothing dropped, played as Probe.bas jogs. Library moves are in roboBASIC units, so the SSC-32
    and the Maestro (microseconds) refuse them: no conversion yet.
  - **`POST /api/command`** (`serve.py`, in `openapi.json`): the variant's channels from
    `robots.Robot.channels`; the bytes, and a move's frames; refused with the reason. Nothing sent or
    written. Checked: `pushup` sets ch 10 in its frames, and sent to stock not one frame reaches it.
  - Tested in `test_commands.py` (11) and `test_serve.py` (4 more). G-code and a car's commands stay
    for their own step below.
- [x] **The probe's drivers in Python,** behind that module; jogging through the server, timed on
  the PC and on a phone (the maintainer, 2026-11-28). *Needs judgement.* Done 2026-11-28, PC-tested:
  - **Every call of the probe's three drivers** (Probe.bas, the SSC-32, the Maestro) asks
    `/api/command` for its bytes, with `probe: true` (any channel: stage 2 finds them); a channel the
    variant isn't known to have is said in the probe's log. The Control Room passes `folder` and
    `variant`; a probe with no robot named asks with none. `commands.ask` gained the SSC-32's `VER`
    and `QP` and the Maestro's position question, so no driver builds bytes of its own beside the
    server's. The demo robot sends no bytes and is unchanged.
  - **Timed on this PC:** 60 jogs through the server, a median of 26 ms, 90% within 29 ms, the
    slowest 34 ms (in the browser pane, 2026-11-28); `window.probeTimings` keeps each trip.
  - **Without serve.py** (the hosted copy: tried on a plain static server, whose POST isn't
    answered) the page builds the same bytes itself, as before, and says so once in the log.
  - Tried in the browser: the bytes, a refusal (a value out of range), the log line for ch 10 on
    stock, the fallback, and the Probe tab's demo robot still connecting.
- [ ] **Timed on a phone:** the same 60 jogs (`window.probeTimings`) on a phone; if it lags, the
  page keeps the variant's channel list and checks it there (the maintainer, 2026-11-28).
  *The maintainer's.*
- [x] **The hosted copy's bytes from the page's Python:** `commands.py` is already loaded under
  Pyodide; the probe (a page of its own in a frame) asks the Control Room for them instead of
  building them, and its fallback goes. *Needs judgement* (how the frame reaches the Control
  Room's Python). Done 2026-11-28 another way, the maintainer's choice: the hosted Control Room
  never reaches a robot (its Real is off there), so its probe only drives the demo robot, which
  sends no bytes; the fallback served only `probe.html` opened alone with no `serve.py`. That now
  follows the same rule: without `serve.py` only the demo robot is offered (the others greyed, the
  log saying to run Roost on the PC), and the page's 16 in-page builders are gone, so
  `commands.py` is the only place a command is built. Tried in the browser with `serve.py` (every
  driver offered, the bytes from it) and on a plain static server (only the demo, which connects).
- [x] **The arms' and the car's filter:** an axis never named in G-code, a drive or steer output
  never set, for a section or a direction the variant hasn't got. *Needs judgement.* Done
  2026-11-28, PC-tested:
  - **The arms:** `arm_moves.gcode` takes the variant's channels (`robots.Robot.channels`) and each
    joint's channel from the arm's own drawing (`joint_channels`: the part named as the joint with
    spaces, "base yaw" for base_yaw); a joint the variant hasn't got is never named, the gripper's
    command never sent without the gripper, and a comment says what was left out. `--variant` on its
    command line. An arm with no drawing yet (the Moveo, Thor) is sent every joint, and says so;
    `drawing_problems` checks an arm's drawing has every joint. The example arm's stock gets exactly
    the G-code it did. Tested in `test_arm_moves.py` (29).
  - **The car:** nothing to filter yet. The PC sends the mapper's letters, unchanged (as this
    proposal says), and the Baja King's firmware (`car_driver.ino`) drives only steering and
    throttle, its body, with one variant. When a car variant adds an output (a pan servo), its
    firmware sets it only on that variant: the firmware is generated per variant then, with 0080's
    programs (phase 6).
- [ ] **The RoboNova's part,** a proposal of its own in its folder: ch 9, 10 and 15 out of its
  `move_channels`, its programs switching on channel by channel, all regenerated; a SwivelHips
  RoboNova as a robot made from it. Written 2026-11-28:
  [0092](../../Humanoid/RoboNova1/Proposals/0092-only-the-channels-it-has.md) (Discussing; its moves
  reach eight channels outside the body, 5, 9, 10, 11, 15, 16, 17 and 23, and its programs switch on
  ch 5, 9, 10, 11, 15 and 23 on stock). Then `check_all.py` also refuses a move that needs a channel
  outside the body (moved here from the step splitting `body` add-ons). *Needs judgement* (writing
  it), then the maintainer's.
- [ ] **The Hazard Log:** G1's line about ch 16 only switched on with the launcher. *Never settled.*
- [x] **Results again:** the physics and simulation results that go stale are scheduled (Decision
  0019). *The maintainer's* Start. 2026-12-02: the queue ran to its end; `freshness.py` says none is out of date.
- [ ] **Done:** `Product/Features.md`, `Product/Site-Map.md` if a page changes, the changelog.

## Discussion

- 2026-11-27, the maintainer: the robots we have are really, once past Get it working, a set of
  moves, so any major change to that should be a new robot: SwivelHips (18 servos) is a different
  robot from the current 16, while a head could be an add-on for either; a 6-legged spider is
  different from an 8-legged one, and a 1- or 2-wheeled car from a 4-wheeled one. All commands to
  the robots should be dynamic, so they never switch on a channel that isn't being used.
- 2026-11-27, Claude: written from that, with the rule made checkable (body channels), ch 10 taken
  out of the RoboNova's `move_channels`, and type `body` split into `joints` and `stronger`.
- 2026-11-27, the maintainer: grips are add-ons. The SwivelHips robot gets a new folder,
  `Humanoid/RoboNova1-SwivelHips/`. For arms, the channels are the arm's sections; for cars,
  left-right is a different channel from forward-backward. (The text above now says so; those
  three open questions are closed.)
- 2026-11-27, the maintainer: the server should do all the work like this. (Now under The idea:
  one Python module builds every command, for `serve.py` and for Pyodide in the page; the probe's
  JavaScript drivers move into it.)
- 2026-11-27, the maintainer: link back to the old robot's sessions, and carry over stages 1-2.
  (Now under The idea; those two open questions are closed.)
- 2026-11-28, the maintainer: a robot's channels are listed in its body drawing; jogging through the
  server is measured once built (on the PC and a phone). Accepted.
- 2026-11-28, the maintainer: make the example car's sensor pan servo and the example arm's gripper
  add-ons. Done (The work, the first step).

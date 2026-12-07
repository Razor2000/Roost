# Move library, converter and tip-over check

**The dart launcher's moves:** `dart_load` and `dart_fire` move only its trigger (ch 16);
`dart_aim` aims it. No body move touches ch 16, and no routine, course or
mapping program may use the dart moves (`Development/Decisions/0012-dart-moves-and-naming.md`,
checked by `check_all.py`).

**Variants** (proposal 0091, replacing the robot builds of Decision 0014: the old list of builds is gone): each
move says what it needs (`"needs"`: what an add-on gives, as `"dart"` or a grip at `hand_l`) and which floor
contacts it uses (`"contacts"`), constants in `build_library.py` (`NEEDS`, `CONTACTS`). A variant's weight and
what it takes come from its add-ons (`../../../../Software/Simulation/physics/weights.py`: each add-on's
`impact`, with the model's own parts in `robot.json` `"model_includes"` and the places of the mounts in
`"mounts_at"`). `build_library.py` gives every move, for every variant of the robot (`../../variants.json`):
valid or not, why, warnings (a head servo put back to centre, lying on the LCD backpack), and the balance
check redone with that variant's weight, in the move's `"variants"`. The physics simulation runs every move on
every variant too (`../physics/`, `matrix.py`). An add-on with its own link in the model (`"own_link": true`: the
dart launcher, `R_dart`) has no shape there in a variant without it, as well as no weight.
`test_builds.py` checks it. To change what a variant can do, edit its add-ons (or a move's `NEEDS` or
`CONTACTS`), then make the library again with `build_library.py`.

**Status: first version, 2026-11-11; moves rebuilt 2026-11-19 (Decision 0027).** The
project's own moves are designed on the robot model (`design_moves.py`), the owner's own
2009 moves are read out of a roboBASIC program, and every pose is checked for tipping over,
using the robot model in `../urdf/`. The moves are kept in a **move library** that programs
are meant to use exclusively. Nothing here talks to the robot.

**Designed, not copied (`design_moves.py`, Decision 0027).** The library's first moves came
out of Hitec's template program and Matt Bauer's demo, which have no licence to share; they
were rebuilt under the same names, so the programs calling them didn't change. Each pose is
described by what the body should do (feet flat, an ankle under the hip, the weight over one
foot, an arm straight up); the angles are solved on the model and turned into servo numbers.
The standing pose (`robot.json` `standard_pose`) comes out of it too: knees bent 45°, feet
flat, the weight between them. The walks, turns and side steps go lower (knees 65°), where
the legs reach further. Every standing move was also run in the physics simulation on every
robot build while it was designed (it stays up); the get-ups and rolls are tuned there too.
None has run on the robot yet. The owner's 2009 program (`Owner-Safe-Start.bas`) keeps its
original routines, credited (`THIRD-PARTY.md`).

| File | What it does |
|---|---|
| [`library/moves.json`](library/moves.json) | **the move library**, the single source (its index: `library/README.md`) |
| `design_moves.py` | **the project's moves**, designed on the robot model: the standing pose, walks, turns, side steps, poses, kicks, get-ups, rolls, exercises |
| `library/source/` | the frozen 2009 program the owner's own moves are read from (`Owner-Safe-Start.bas` as of 2026-11-12) |
| [`library/README.md`](library/README.md) | index: every move with its keys, origin, end pose, check result, status |
| `build_library.py` | makes the library: `design_moves.py`'s moves, the owner's moves from the frozen source, the calibration, dart, SwivelHips and jump moves, the walk styles and dances (re-running keeps your status and notes) |
| `gen_bas.py` | library → `Humanoid/RoboNova1/Software/roboBasic/MoveLibrary.bas` (`mv_` subroutines), with a round-trip proof |
| `check_program.py` | checks a program uses only library moves, correctly joined |
| `switch_program.py` | switches a program over to the library: identical routines become `GOSUB mv_...` wrappers, and it proves the new program moves exactly like the old one |
| `bas_moves.py` | roboBASIC → servo keyframes (a small interpreter for the motion commands) |
| `joint_map.csv` | servo number → model joint angle, per channel, with where each value came from |
| `check_moves.py` | runs every routine, checks balance, writes `report.md`; also OpenSCAD playback |
| [`report.md`](report.md) | balance results for every routine in `Owner-Safe-Start.bas` |
| `out/` | generated: `moves.json` (every frame, every angle) and playback `.scad` files |

## The move library

**The rule:** a program moves the robot only by calling library moves (`GOSUB mv_<name>`).
New moves go into `library/moves.json` first, get checked, and only then reach a program.

**Rebuilt on the measured model (2026-12-01, the maintainer: "fix this move and update all").** `library/moves.json`
was made again by `build_library.py` on the model with the measured sizes (2026-11-27: the shoulder-roll axis 20 mm
below the pitch, the grip 42/62 mm below the elbow, a 100 mm foot), with the two get-ups found again for it (proposal
[0098](../../Proposals/0098-why-its-get-ups-fail.md): the arms 15 degrees forward for the front get-up's lean back,
the back roll's arm push at SPEED 11). 44 moves' frames changed, most by 1-7 servo units (`bendover`'s ankle, the
crouch 84/77/170 -> 82/78/172, the walks, dances and tumbles); every move's status, robot_tested and notes kept. The
programs were made again with it (`regenerate_all.py`): all 8 changed, `Calibration.bas` too (the moves it calls, by
1-3 units), so the one program run on the robot (2026-11-12) isn't the one in the folder any more. None of the changed
moves has been tried on the robot: try them held, on a towel, the dart launcher off (Hazard-Log M2, G2, M4, M5), the
faster back roll especially (it goes over the head: the neck and shoulders). Later the same day the walk was given a 300 ms settle on each standing foot and the turns longer scuffs (24 mm forward, 24 or 18 back), so it walks straighter and turns about 14 degrees (0098); only those four moves changed. Backups of the library and programs as
they were: in the session's scratchpad, not the repository.

**Workflow**

```
edit library/moves.json ──► check_moves.py (balance) ──► gen_bas.py ──► paste mv_ subroutines
                                                                         into the program
your program ──► check_program.py: only library moves? joined through the standard pose?
```

**What a move holds** (one frame per line in `moves.json`, like the MOVE lines):
- `servos`: the 24 roboBASIC values the frame moves to; `null` = this frame leaves that
  servo alone (blank field). Stored as servo numbers, not as angles, so they stay exact
  even if the joint mapping is corrected later (a designed move is made again from its
  description then). Angles for the simulator are worked out from them (`joint_map.csv`).
- `speed` (`null` = the caller's SPEED, as in the original), `highspeed`, `hold_ms` (DELAY).
- `start`: `any` if the first frame sets every servo, else `standard`; `end`: `standard`,
  `sit` or `own pose`. `check_program.py` warns when a move that starts from the standard
  pose follows one that doesn't end there.
- `floor`, `check` (balance result), `origin` (project, owner, walk style, dance, ...),
  `used_by` (programs or keys), `aliases`.
- **`status`**: `simulated` or `needs review` (from the balance check). Set `robot-tested`
  by hand once you've run it on the robot, with the date in `robot_tested`, and anything
  you noticed in `notes`. Rebuilding keeps these three; `auto_notes` is rewritten each time.

**Safety rules built in**
- **No library move touches the dart trigger (ch 16).** Loading and firing stay in the
  program (`MOVE G6C,,,,,160` / `100`), which knows whether the dart launcher is loaded. `dart_aim`'s
  trigger step was split off this way.
- Only the servos a MOVE set are written, so a move can't disturb anything else.
- `gen_bas.py` reads its own output back and stops if any `mv_` routine differs from the
  library by a single value, SPEED, HIGHSPEED or DELAY.

**What the library holds now** (counts and every move's status: `library/README.md`): the
project's designed moves (`design_moves.py`), the owner's own 2009 moves (`pushup`, `jump`,
`wave`, `grab`, ...), the calibration, dart, SwivelHips and jump moves, the walk styles and the
dances.

**Channels 5 and 23 are held at 100.** A stock robot has no servo there, but the factory
moves sent them 60 or 70. With SwivelHips (hip-yaw servos on 5 and 23) that would twist
both feet 30-40°, so the library sets them to 100 (feet straight ahead) wherever a move sets
them. No change on a stock robot.

**SwivelHips turns (`yaw_left`, `yaw_right`, on a variant with SwivelHips):** lean onto one leg (from
`foot_up`, which passes the balance check), lift the other foot, turn its toes out by 20, put
it down; lean onto it, lift the other foot, and bring the turned hip back to centre with its
foot planted, which turns the body. About 20° per move and 3.4 s; both are guesses until
measured. **Check the direction first:** with the probe, hold ch 5 and jog it up. If the toes
turn *in*, flip `YAW_OUT` in `build_library.py` and rebuild. The balance check can't model
yaw; it checks the leaning and lifting.

**`Owner-Safe-Start.bas` now uses the library** (2026-11-12, `switch_program.py`).
- 23 routines became `GOSUB mv_...` wrappers, and their 20 sub-steps went.
- 43 are kept as written, because switching them would lose something:
  - 27 call `standard_pose` partway through. Its fall guard ("don't stand up while lying
    down") would be lost inside a single library call.
  - 13 are shorter as written: loops, or `MOVE24` lines. The library writes those out in
    full, and the controller's memory is limited.
  - 3 hold program logic (a `DIM`, or an `IF` on a key).

  Every kept routine still moves exactly like its library move.
- **The proof:** the interpreter runs all 157 routines of the old and new programs and they
  move identically (channels 5 and 23 aside). The program stays about the same size (1,399
  MOVE lines against 1,383).

## Running it

Any Python 3.8+, standard library only. On this PC, the project's `.venv`:

```bash
.venv/Scripts/python.exe Simulation/moves/check_moves.py
```

| Option | Does |
|---|---|
| *(none)* | every routine in `Owner-Safe-Start.bas` → `report.md` + `out/moves.json` (about 10 s) |
| `--routine bow_pose` | one routine, frame by frame: line, SPEED, time, which foot is down, lean, margin |
| `--scad forward_walk` | writes `out/forward_walk.scad`: open it in OpenSCAD, View → Animate (FPS 12, Steps as printed at the top), or set `frame = N` for one pose |
| `--set DartFitted=0` | change a program setting before running (affects which branches run) |
| `--bas other.bas` | another program |

## The results (Owner-Safe-Start.bas, dart launcher fitted)

130 routines with moves: **4 tip over** in a held pose, 24 only between poses ("check"),
8 marginal, 72 OK, 22 go to the floor on purpose (tumbles, push-ups, get-ups: not judged).

- **The walks, turns, kicks, bow and sit are balanced.** `forward_walk` alternates right
  foot / both / left foot / both as a real gait should, never closer than 12 mm to the edge
  of the foot. The kicks (`left_shoot`, `right_shoot`) stand on one leg with 25-30 mm to spare in
  the held poses (7-12 mm at worst on the way between them).
- **Tip over in a held pose:** `wing_move` (-28 mm: a 46 deg forward lean on one leg),
  `arch_stretch` (-13), `bendover` (-9), `right_turn` (0). The forward-leaning ones depend
  most on the torso's centre of mass, which is a guess (see "Limits"), so treat these as
  "watch closely the first time", not as certain falls.
- **"check":** the attacks and `left/right_forward` dip furthest (-40 to -64 mm), but only
  between poses, where straight-line blending lifts a foot early. Worth watching, not
  assumed to fall.
- **The dart launcher shows:** right-side moves are a little worse than their left-side mirrors
  (`right_attack` -64 vs `left_attack` -54 mm), from the dart launcher's weight on the right hand.
- **Sit with the Dart:** in `sit_down_pose` the dart launcher reaches the floor, which agrees
  with the program only sitting (key 3) when the dart launcher is set as not fitted.
- Several labels have no `RETURN` and run straight on into the next routine (for example
  `leg_fwd_bck` → `peverse_thrust` → … → `peek_a_boo`); the report says so.

## How the servo numbers map to joints (`joint_map.csv`)

roboBASIC's 100 is the servo's centre, about 1 degree per unit. The same number on the
left and right gives the mirror move (the program's `DIR` lines do that), so one rule per
joint type covers both sides:

| Joint (channels) | Model angle | Evidence |
|---|---|---|
| Hip pitch (3, 21) | 23.5 + (value − 100) | bow (160) swings the thigh forward |
| Knee (2, 20) | 85 − (value − 100) | standard pose (145) = the manual p.66 photo, knee bent ~40; kicks' standing leg (180) straight; sit (23) folded |
| Ankle pitch (1, 19) | 47.5 + (value − 100) | keeps the feet flat in every standing pose; standard pose upright |
| Hip roll, ankle roll (4, 22 / 0, 18) | value − 100 | side steps and kicks lean onto the right foot |
| Shoulder pitch (6, 12) | value − 100 | push-ups and `dart_aim` swing the arms forward |
| Shoulder roll (7, 13) | 90 + (value − 100) | 100 = arms straight out (manual zero-setting picture), 30 = by the sides |
| Elbow (8, 14) | −(value − 100) | standard pose (80) brings the hands in to the hips |
| Grip (9), dart launcher aim (15) | value − 100 | **guesses**, not checked |

How it was worked out: one rule per joint had to make **every** standing pose keep the feet
flat with a sensible lean (standard, sit, bow, kicks), the standing leg in a kick straight,
and the lifted leg in a walk bent. The first guess, taking the manual's p.66 photo as the
all-100 pose, put the knee 42 deg backwards in the kicks; reading that photo as the standard
pose fixed all of them. **Check it on the robot:** in the standard pose the knees should be
bent about 40 deg, and with every servo at 100 (roboBASIC's zero-point "Read") the knees
about 85 deg with the arms straight out sideways.

## Limits

- **Static only.** No momentum: a fast move (SPEED 14-15, kicks, `fast_walk`) can fall even
  when marked OK, and a quick move through a "check" pose may get away with it.
- **Masses are estimates** (1,715 g total). The torso is modelled as solid boxes reaching
  60 mm in front of the hips and 30 mm behind, so its centre of mass is probably too far
  forward, which makes forward leans look worse. Weighing the robot and finding its balance
  point would fix this (`../../../../Software/Simulation/urdf/README.md`).
- **Front-to-back sizes** (foot length, foot position) are estimates until measured
  (`Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/MEASURING.md`); foot length directly sets the margins.
- **Timing is an estimate:** roboBASIC's manual gives SPEED 1-15 but no rate. Here 15 = the
  servo's top speed (300 deg/s), scaling down linearly.
- **Sensor readings and keys are unknown**, so conditions that use them count as false
  ("sensor value(s) assumed" in the report). Settings like `DartFitted` come from the
  program, or `--set`.
- Margins use the sole outlines of the model's feet; contact = within 3 mm of the floor.

## Next

1. Check the mapping on the robot (the two poses above), then re-run.
2. Weigh the robot and find its balance point; rebuild the URDF; re-run.
3. Physics: load the URDF in MuJoCo or Webots and replay `out/moves.json` there, with
   momentum. That would test the "check" and fast moves properly.

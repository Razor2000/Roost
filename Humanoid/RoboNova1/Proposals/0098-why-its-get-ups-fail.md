# 0098: Why the RoboNova's get-ups fail in the physics, and how to fix them

| | |
|---|---|
| **Status** | In progress (the maintainer, 2026-12-01: "fix this move and update all": the full rebuild; built, its move check queued) |
| **Opened** | 2026-12-01 |
| **Robots** | Humanoid/RoboNova1 (Stock and Current; gyros-head too) |
| **Area** | The RoboNova's move library (`Simulation/moves/`: `design_moves.py`, `build_library.py`) and its model (`3D-Models/RoboNova-Block-Model/`, the URDF made from it) |
| **Issue** | (none yet) |

## The problem

Under Decision 0047 (proposal 0089), an arena run uses only the moves the physics check passed,
and a get-up that fails refuses the run. Both of the RoboNova's get-ups (`forward_standup` from its
front, `backward_standup` from its back: its mapper profile's `get_up`) fail in the physics on every
variant ([`../Software/Simulation/physics/results.md`](../Simulation/physics/results.md)),
and the maintainer chose to keep the rule (2026-12-01). So the RoboNova has no arena runs until a
get-up passes. On 2026-11-14 `backward_standup` got up on every build
([`../../../Software/Simulation/physics/README.md`](../../../Software/Simulation/physics/README.md)).
This proposal says what changed, what makes each get-up fail, and the options to fix them. Nothing is
built yet: every number below is simulated (MuJoCo, `physics.py`, the move check's settings), from
temporary changes that weren't saved.

## What makes them fail (simulated, 2026-12-01)

Reproduced with `physics.py forward_standup --start front` and `backward_standup --start back`,
with no variant (the model as it is: a grip on the left hand, the dart launcher on the right) and
with `--variant stock` and `current`:

| | no variant (the model) | Stock | Current |
|---|---|---|---|
| `forward_standup` | **stands** | fails: on its front, body 59 mm up | fails: on its front, 59 mm |
| `backward_standup` | fails: up on its head, then back down on its back (32 mm) | rolls onto its front, then fails as the front one does (59 mm) | as the model |

### 1. The front get-up leans on the dart launcher

The front get-up was tuned on 2026-11-19 with the dart launcher on the right hand (`design_moves.py`,
the note above `FRONT_GETUP`: "narrower, the dart launcher on the right hand rolls it onto its
side"). In the physics the launcher's link touches the floor through the push-up and the knee
tuck (about 3-5 N of the robot's 17 N) and props the right side while it leans back over its feet.

- **Stock and Current have no launcher** (its link has no contact there: `weights.py`'s `absent`).
  In frame 5 (the lean back, arms to 60° forward) the body gets to about 58° from upright, then falls
  forward onto its forearms (82°) and back onto its front.
- **It's the launcher's contact, not its weight:** with Stock's or Current's weights but the
  launcher's link still touching the floor, the front get-up stands on both; with the model's own
  weights and the link not touching, it fails. Taking off the left grip's weight, the launcher's
  weight or Stock's torso changes, one at a time, changes nothing.
- **Current's right grip isn't in the model:** the model carries the launcher on the right, so
  Current's right hand is a forearm with the grip's weight added and nothing below it to touch the
  floor. (And Stock, which has no grip, still has the left grip's thumb touching the floor: a small
  model gap; taking it away changes nothing here.)

### 2. The back roll stops on its head

`backward_standup` rolls backwards over its head with the arms pushed down behind it (frame 3, arms
to -90° at SPEED 5). With no variant and on Current it gets up onto the top of its head, stays there
balanced (tilted 180°, only the torso touching, about 17 N), and the next frames lower it onto its
back again. Stock happens to tip over onto its front, then fails as above.

- The torso's collision shape (MuJoCo uses each mesh's convex hull) has a flat top about 37 mm deep
  where it stands. Moving the legs while it's up there (the hips from 60 to 190, the knees from 45 to
  185, at SPEED 6 or 15) shifts its centre of mass by about 25 mm and doesn't tip it: it stays inside
  that top.
- **More speed into the roll does it:** the arm push at SPEED 11 or 15 (instead of 5) carries it over
  its head onto its front on the model, Stock and Current; at SPEED 8 on Stock and Current only.

### 3. What changed since November

| When | What | Effect (simulated) |
|---|---|---|
| 2026-11-14 | the old library (Hitec's and the owner's moves) | `backward_standup` got up on every build |
| 2026-11-19 | the moves rebuilt (Decision 0027), the get-ups found by a search on that day's model, with the launcher on the right | both tuned to stand |
| 2026-11-27 | the measured model: the shoulder-roll axis 20 mm below the pitch (was 7), the grip 42 mm (left) and 62 mm (right) below the elbow (was 65), the foot 100 mm (was 105) | `backward_standup` stopped getting up (the changelog, that day) |
| 2026-11-29 | Current as it is now: the launcher off, a grip on each hand | Current lost the launcher's contact |

On a temporary copy of today's URDF with the old sizes put back, one at a time (never saved):

| Sizes on the model | the model: front / back | Stock: front / back | Current: front / back |
|---|---|---|---|
| measured (as now) | stands / fails | fails / fails | fails / fails |
| the old shoulder (7 mm) | fails / fails | fails / fails | fails / fails |
| the old grip (65 mm) | stands / fails | **stands / stands** | fails / fails |
| the old foot (105 mm) | stands / fails | **stands / stands** | fails / fails |
| all three old | stands / fails | **stands / stands** | fails / fails |

So on Stock a few millimetres decide it: a 5 mm longer foot, or the left grip's thumb 23 mm lower
(touching the floor sooner, as the launcher does on the right), each makes both get-ups stand. Current
fails whatever the sizes, because its right hand has nothing to lean on. The get-ups were never
robust: tuned on one model to just get up.

### What isn't the cause

Each tried on Stock and Current, the rest as they are (both get-ups fail in every case):

- **Servo strength:** 1.2, 1.5 and 2 times 0.98 N·m. No servo reaches its full torque in the failing
  front get-up anyway.
- **Loaded speed:** 1.0, 2.0 and 3.0 (now 1.5).
- **The floor's friction:** 0.5, 1.0 and 1.3 (now 0.8).
- **Every mass:** 0.9 and 1.1 times.
- **The start pose:** it's the move's first frame on the standing pose's other servos, as
  `physics.start_of` says; the robot settles there, lying flat, before the move starts.

It's the frames against the model's shape (where the hands touch, how far the body leans), not the
estimates.

## The idea

**Make both get-ups again on today's measured model, without the dart launcher, and check them as
the move check does** (Decision 0047: each passes in 9 of 10 runs with the masses ±10 %, the friction
±20 % and the servos' speed ±10 %), on every variant.

Two changes to `design_moves.py`'s settings found here (simulated, 30 runs each with those
estimates drawn, seeded; both get-ups' frames changed the same way, temporarily, never saved):

| Stands, of 30 runs (front / back) | Stock | Current | gyros-head |
|---|---|---|---|
| as built | 0 / 0 | 0 / 0 | 0 / 0 |
| arms 30° forward for the lean back, roll at SPEED 11 | 30 / 29 | 30 / 29 | 0 / 0 (single runs) |
| arms 15° forward, roll at SPEED 11 | 30 / 29 | 30 / 29 | 30 / **20** |
| arms 0° (straight down), roll at SPEED 11 | 30 / 29 | 30 / 29 | 30 / **20** |

(The model with no variant, which still carries the launcher and which no variant now has, stands
from its front 27-30 of 30 but never from its back: it doesn't matter for the arena.)

- **The front get-up:** the arms to 15° forward (not 60°) for the lean back (`FRONT_GETUP`
  `"arms_back": 15`), so the hands stay back under the shoulders and the body leans back over the
  feet instead of onto its forearms. At 30° Stock and Current stand but gyros-head, 41 g heavier on
  top of the head (its scanning head), still falls forward; 0° to 15° stand on all three.
- **The back roll:** the arms pushed down behind it at SPEED 11 (not 5) (`BACK_ROLL` `"speed"` for
  that frame), so it goes over its head instead of stopping on it. Stock and Current pass the move
  check's bar (29 of 30); gyros-head gets over in only 20 of 30, so it needs more (Open questions).

Both go in `design_moves.py` and the library is made again (`build_library.py`). That is the
rebuild the maintainer has held back (the moves README: "Don't rebuild yet", 2026-11-29), which
changes 27 other moves too. So the choice of how is the maintainer's (Open questions).

## Why it's worth it

The RoboNova's arena runs wait on it (Decision 0047), and the mapper needs a get-up it can trust
after a fall. A get-up found on the robot's measured shape, robust to the estimates, is also a better
start for trying it on the robot (held, on a mat).

## What it would change

- **The robot's, not shared:** `Humanoid/RoboNova1/Software/Simulation/moves/design_moves.py`
  (`FRONT_GETUP`, `BACK_ROLL`, and its note); the library (`library/moves.json`, generated) made again;
  its programs (`gen_bas.py`) follow. The physics table and the measured moves (the move check,
  scheduled, never run by hand: Decision 0019).
- **The model, maybe:** Current's right grip as a link that can touch the floor (it has the launcher's
  now), and Stock's left hand without the grip's thumb (Open questions).
- **Decisions:** 0027 (own moves), 0047 (physics before the arena), 0015 (what the moves do is a
  result, not a test). None reversed.
- **Safety:** a faster roll over the head is harder on the neck and shoulders: try it on the robot
  held, on a mat (`../../../Development/Hazard-Log.md`, M2 and M5).

## How we'd know it works

The move check (scheduled from the Experiments tab) shows `forward_standup` and `backward_standup`
as **stands** on Stock and Current, and `measure.py` passes the `get_up` move (9 of 10). Simulated
only, until it's tried on the robot held (proposal 0004).

## Other ways

- **Change the library's two get-ups only, by a script on its text** (as the moves README allows
  while the rebuild waits), leaving the other 27 moves as they are. Quicker, but the library and
  `design_moves.py` then disagree until the rebuild.
- **Search for new get-ups** (as on 2026-11-19, on today's model and on every variant, each judged by
  the 10 varied runs, not one run). Slower, but more robust than two hand-picked numbers.
- **Change the model, not the moves:** put the old foot or grip back. No: they were measured.
- **A rounder head in the model:** the torso's flat top holds it up on its head. The real head may be
  rounder (to measure on the robot), and a rounder top would make the roll easier; it changes nothing
  for the front get-up.
- **Mapping without a get-up:** the rule says no (the maintainer, 2026-12-01).

## Open questions

- **How:** the full rebuild (the 27 moves a rebuild changes and these two, then tried on the robot held), or the two get-ups
  only, by a script on the library's text?
- **Current's right grip in the model:** a thumb link on the right like the left's (the launcher's
  place, 62 mm below the elbow), so the physics sees the right hand Current has? It's a change to the
  block model and so to every variant's physics.
- **Stock's left hand:** take the grip's thumb out of Stock's contacts (as the launcher is), so Stock's
  left hand is the stock hand?
- **gyros-head's back roll** (20 of 30 with the changes above): search the roll further for it
  (the arm push, the knees), or accept that gyros-head gets up only from its front for now? It isn't
  in the physics table yet (`results.md` has Stock and Current); the as-built get-ups fail on it too.

## The work

The maintainer chose the full rebuild (2026-12-01: "we've now got to a place where running build library is a good
idea ... fix this move and update all"). The other open questions (Current's right grip and Stock's left thumb in the
model, gyros-head's back roll) are left for now.

- [x] **The two get-ups in `design_moves.py`:** `FRONT_GETUP` `arms_back` 15 (was 60), `BACK_ROLL` `push_speed` 11 for
  the arm push (was the roll's SPEED 5). Done 2026-12-01.
- [x] **The library made again** (`build_library.py`) on the measured model: 82 moves, 44 of them with changed frames
  (the get-ups and most of the walks, dances, tumbles and poses, by the measured sizes); every status, robot_tested
  and note kept. The balance report (`check_moves.py`) and the 8 programs (`regenerate_all.py`) made again with it:
  all 8 changed, `Calibration.bas` too (its moves by 1-3 units). Backups of the library and programs as they were,
  in the session's scratchpad. One unvaried physics run each: both get-ups stand on Stock, Current and gyros-head.
- [x] **The physics knows a rebuilt library:** a walker's measured mapper move keeps a fingerprint of the library
  moves it ran (`cells.checks_hash`), so a rebuild puts it out of date (`physics_ready.py`), and a partial move check
  measures again the mapper moves that ran one of its moves (`matrix.py`).
- [x] **Found with the rebuild: the Robot Camera's step finder** (`Software/Control-Room/Robot-Camera/breakdown.js`)
  fails its own test at exactly the model's speed on the new timelines (`sessions-built.json`, from the regenerated
  programs: moves 0.01 s longer): at 1x, 54 of 80 pretend runs (20 seeds, four sessions) put a step 4-9 s off, where
  the old timelines failed 2. It expects every movement 1.15x slower than the model and takes the 1 s hand pressing
  the remote for a part's first move. Four changes to how it costs a movement's length were tried: each mended 1x
  and broke 1.35x or 1.5x (the RoboNova's loaded speed) or a stopped robot; it was put back as it was. Its own piece
  of work. **Done 2026-12-01** (a session of its own): it finds every step from 1x to 1.6x the model's speed,
  `test_breakdown.js` 17 of 17.
- [x] **The move check and the arena tables** (the maintainer's Start, 2026-12-01): both get-ups **stand** on
  Stock, Current and gyros-head in the move check; `get_up`, measured 10 times with the estimates varied, passes on
  **Stock (10 of 10) and Current (9 of 10)**, so both are back in the arena; **gyros-head 6 of 10**, still refused
  (its back roll: the open question below). In the arena tables (12:52) Stock and Current ran: neither did its task
  in 30 runs (arena E: mapped 32 % and 54 %), on the physics' own numbers (its walk 6.5 cm, veering 1.5 cm and 2.3
  degrees left each time; its turns 8-10 degrees, not the profile's 15).
- [x] **Its walk's drift and its turns** (the maintainer, 2026-12-01: "fix the robonova's walk drift and turns"), found
  in the physics: the walk veered 1.6-2.3 degrees and 14 mm left each call, almost all of it in the quick first shift of
  weight onto the left foot and in putting the right foot down (not the stride: a mirror-image walk veered more); the
  scuff turns went 8 and 11 degrees, not the profile's 15. In `design_moves.py`: the walk waits 300 ms on each new
  standing foot (`WALK_SETTLE_MS`), the turns scuff 24 mm forward and 24 (left) or 18 (right) back (`TURN_MM`,
  `TURN_BACK_MM`: 24/24 the most a left turn's back foot reaches). Simulated, 10 runs each with the estimates varied,
  all up: the walk 7.0 cm, 0.7-0.8 cm and 0.8 degrees left a call (half the drift, and the mapper is given what's
  left); the back walk 5.2 cm, 0.3-0.5 degrees; the turns 13-15 degrees on Stock and Current (gyros-head 11). The
  library made again: only `forward_walk`, `backward_walk`, `left_turn` and `right_turn` changed; the programs too. The
  walk takes about 6 s a call (was 5). Its move check and the arena tables queued.
- [x] **The back get-up again, after the model's grips** (the maintainer, 2026-12-11: "Yes, fix it"): the move check
  had `backward_standup` failing on every variant since the model was made again with a grip on each hand
  (2026-12-04, in 2bb9d3e: found by running it at past commits). The roll still went over the head onto the front;
  the front get-up's first frame, swinging the arms from the sides under the chest to above the head, then levered
  the chest up and tipped it back onto its back (slower didn't help; the thumbs' contact wasn't it). So the roll ends
  with the arms out to the sides (`BACK_ROLL` `"arms_out"`: shoulder roll 90 degrees) and swung forward there: two
  frames. Simulated, 8 runs at the corners of the estimates (friction ±20 %, masses and servo speed ±10 %): Stock,
  Current and gyros-head stand 8 of 8. The library made again: only `backward_standup`, `back_tumbling` and
  `forward_tumbling` changed (the tumbles use the same roll; each now stands, where they ended on its back); 6
  programs (`Mapping-Robot.bas` on Current and gyros-head, `Routines.bas` on all three, `MoveLibrary.bas`), not
  `Get-It-Working.bas`. Their move check queued for the maintainer's Start.
- [ ] **Tried on the robot,** held, on a towel, the dart launcher off: the changed moves, the faster back roll
  especially (Hazard-Log M2, M5). The maintainer's.

## Discussion

- 2026-12-01, Claude (asked by the session working on proposal 0089): found the causes above and wrote
  this; nothing built, nothing saved but this proposal.
- 2026-12-01, the maintainer: run the rebuild now, fix the get-ups, update everything. Claude: built (above);
  `Calibration.bas` changed too (the README had said it wouldn't).

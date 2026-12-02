# 0089: Physics before the arena: no arena simulation without the physics check

| | |
|---|---|
| **Status** | Done (2026-12-01; accepted by the maintainer the same day, [Decision 0047](../Decisions/0047-physics-before-the-arena.md); PC-tested; the maintainer's Start makes every result again) |
| **Opened** | 2026-11-28 |
| **Robots** | Any robot that maps (every profile without `"maps": false`) |
| **Area** | Simulation: the mapping simulator (`Software/Mapping/`), the physics check (`Software/Simulation/physics/`), the Experiments tab |
| **Issue** | (none yet) |

## The problem

The mapping simulator and the physics simulation never meet. An arena run moves the robot by its
profile's numbers (how far each move goes, how much that varies), worked out by hand, and never
asks whether the move stays up. So a variant's 30-run table can be built on a move that falls in
the physics: the example humanoid's profile lists `jump_forward`, and in the physics every real jump falls
([Decision 0017](../Decisions/0017-heights.md)). A table like that says nothing. And stage 7
(Matches its simulation) compares the real robot against exactly those runs.

## The idea

**A hard rule: an arena simulation only runs on moves the physics check has passed, and moves them
by what the physics measured.** Three parts:

1. **No physics model, no arena simulation.** A robot that maps needs a physics model (its URDF,
   through `"paths"`, and a move check: a move library, flights, drives). A variant's physics is its
   own weights, worked out from its add-ons ([0091](0091-the-simulation-built-from-the-add-ons.md)).
   Without a model, its variants can't be put in an experiment.
2. **Only the moves that passed, on that variant.** The moves a run can use are the variant's
   profile `"moves"` list. **Each profile move says what the physics runs for it** (its `"physics"`
   field; the maintainer, 2026-12-01), since a mapper's move and a physics check aren't always one
   thing by one name:
   - **a walker's** (a humanoid, a spider) names its library move: `"walk_forward": {..., "physics":
     "forward_walk"}`, `"get_up": {..., "physics": "forward_standup"}`;
   - **a car's** is the drive step its command does (`{"speed_cm_s", "steer_deg", "s"}`, 0084's drive
     format), since a profile move is one command, not a drive;
   - **a quadcopter's** is the flight targets it does (0083's flight format, from where it is).

   A move passes with its kind's word for that variant in the robot's physics results (`results.json`,
   from `matrix.py`): **up** (a standing move) or **stands** (a get-up) for a walker, **drives** for a
   car, **flies** for a quadcopter; a pose (`standard_pose`) passes if the standing pose stays up. A
   move with no `"physics"` field has no check, so it's left out as a failing one is (a get-up with
   none refuses the run).
   - **A move that fails** (FALLS, or **-**: not valid for the build) **is left out of the run**:
     the mapper plans without it, and the table names every move left out. The RoboNova's
     `jump_forward` simply leaves its runs (the maintainer, 2026-11-28).
   - **Except a get-up:** if the variant's get-up fails, the run is **refused**, since a fall in it
     could never be recovered (the maintainer, 2026-11-28).
   - **If what's left can't drive the robot,** the run is refused, naming the role. What each kind
     must keep (the maintainer, 2026-12-01): **a walker** (a humanoid, a spider) forward and a turn
     each way; **a car** forward, backward and a turn each way (it can't turn on the spot, so it backs
     out of a bump); **a quadcopter** takeoff, land, forward and a turn each way.
   - **A move with no verdict, or an out-of-date one** (`freshness.py`), isn't left out: its move
     check is queued ahead of the experiment (below).
3. **The physics supplies the moves' numbers** (the maintainer, 2026-11-28). The move check also
   measures what each passing move really does on the build: how far it goes (`dx`, `dy`), how far
   it turns (`dth`), how long it takes (`time_s`), and how much that varies (`sx`, `sth`), over
   **10 seeded physics runs** (repeatable) with the physics' estimates varied: masses ±10 %,
   friction ±20 %, the servos' loaded speed, a car's motor torque or a quadcopter's thrust ±10 %
   (the maintainer, 2026-12-01). The arena run uses those, marked **simulated**, in place of the
   profile's hand guesses. A number measured on the robot (at Calibrate, stage 5) wins over both.
   The profile keeps its guesses only as a starting point, for a robot whose check hasn't run.

Where you see it:

- **The Experiments tab:** in **+ New**, a variant that can't run is greyed with the reason ("no
  physics model: proposal 0084", "`get_up` fails on s1_stock"); one that runs without some moves
  says which. It offers **+ Move check** for what's missing.
- **`batch.py schedule`** refuses a variant that can't run, with the same reason. When a move check
  is missing or out of date, it queues that move check *ahead of* the experiment, so one press of
  Start does both, in order. It still never starts the queue (Decision 0019).
- **When the queue runs**, each experiment works the rule out again before it runs (the move check
  ahead of it may have changed a verdict). If the run is refused, it's skipped with its reason.
- **The results tables** say, at the top of each, which physics results they used (the build, the
  date of its move check) and the moves left out. When the physics results change, the arena
  tables that used them go out of date with them (`freshness.py` follows the link).
- **The Move library** shows each move's measured numbers beside its verdict.

**What the rule means today** (2026-12-01). Every example that maps has a physics model: the
RoboNova and the two example humanoids (0086), the example spider
([0082](0082-the-example-spider-on-the-physics-check.md)), the example quadcopter
([0083](0083-the-example-quadcopter-on-the-physics-check.md)) and the example car
([0084](0084-the-example-car-on-the-physics-check.md)). **The one robot that maps with none is
`Hexapod/Spider`** (series 3's spider, to come): its arena tables are removed (they're generated, so
they're made again without it; the maintainer, 2026-11-28) until it has a model, which it can inherit
from the example spider. The Baja King and the arms don't map (`"maps": false`), so the rule doesn't
apply to them (the arm's physics is [0085](0085-the-example-arm-on-the-physics-check.md)).

**Each kind's passing verdict and its measured numbers** come from its own physics proposal: a car
"stays on its wheels" and its distance and turning circle are measured (0084), a spider's gait stays
inside its margin (0082), a quadcopter hovers and lands in its box (0083). This proposal only says
that the arena waits for whichever verdict the kind has, and takes the numbers measured with it.

## Why it's worth it

- Every arena result rests on moves that are at least physically plausible, moved by numbers the
  physics measured, not by hand. Physics results are still estimates (Decision 0015), so passing
  makes a move plausible, not proven. It never counts as robot-tested.
- Stage 7's comparison is against a simulation that the physics agrees with, so a mismatch on the
  robot points at the model's numbers, not at a move that could never have worked.
- It sets the order of the simulations for every robot, and for every robot made from an example:
  model, then move check, then arena. That's the order the stages take on the robot (Its moves
  before Matches its simulation, Route, Map and Find).
- It fits "examples are the base": a new robot inherits its example's model, so its first arena
  numbers come from physics on its own measurements, and Calibrate then replaces them with the
  robot's.

## What it would change

- **Shared or a robot's?** All shared: the rule lives in `Software/Mapping/` (a `physics_ready()`
  check that `batch.py`, the simulator's entry points and the Control Room all ask, giving the
  moves a run can use, the moves left out, and the reason when it can't run), reading each robot's
  paths through `Software/robots.py`. The measured numbers live with each robot's physics results
  (`"paths"`: `physics_results`), a generated file, never hand-edited. The profiles in each robot's
  folder keep their guesses as the fallback.
- **Files:**
  - `Software/Simulation/physics/matrix.py`: measure each passing move's numbers and spread, into
    the results.
  - `Software/Mapping/batch.py`: refuse, queue the move check first, work the rule out again when
    run.
  - `Software/Mapping/freshness.py`: an arena table goes out of date with its physics results.
  - The simulator's entry points (`run_sim.py`, the simulated runs of `run_robot.py`): the same
    check, the moves left out, and the measured numbers in place of the profile's.
  - The Experiments tab (greyed variants and their reasons) and the Move library (the measured
    numbers).
  - A small test robot for the tests (below).
  - `Software/Mapping/README.md`.
  - The generated tables in `Software/Mapping/results/`: their header line, and the tables of robots
    with no physics model leave.
  - Site-Map: no new page.
- **Decisions it touches** (read first): [0015](../Decisions/0015-physics-simulation.md) (the
  physics, and its results as results, not tests); [0019](../Decisions/0019-experiments-scheduler.md)
  (scheduled, never run directly); [0031](../Decisions/0031-freshness-by-section.md) (freshness by
  section); [0035](../Decisions/0035-demo-robots-marked-robot-tested.md) (the demo robots marked
  robot-tested: with this rule, a demo robot with no physics model has no arena simulation to be
  ready with until its physics lands). **A decision record** when accepted: this is a trade-off
  someone might reverse (arena runs for robots with no physics, given up for results that rest on
  it).
- **Other proposals:** it makes 0082, 0083 and 0084 the way the spider, the quadcopter and the car
  get their arena simulations back, so it moves them up the order. [0046](0046-a-simulation-for-every-stage.md)
  (a simulation for every stage) inherits the rule for Route, Map and Find. Calibrate's measured
  numbers (stage 5, [0061](0061-get-it-working-step-by-step.md)) replace the physics' ones.
- **Safety:** no hardware. Simulated only.

## How we'd know it works

PC-tested, on **a small test robot** with a physics model and saved physics results, so the tests
go through the real check and there's no way round it (the maintainer, 2026-11-28):

- `physics_ready()` refuses a robot with no physics model, and a variant whose get-up fails.
- It leaves out a move that FALLS and names it.
- It refuses a variant left with no move for a role the mapper needs.
- It passes one whose moves are all up or stands.
- The run uses the measured numbers, not the profile's.
- `batch.py schedule` queues a missing move check ahead of the experiment, and a queued experiment
  refused when run is skipped with its reason (in `test_batch.py`).
- The move check's measured distance for a known move lies within its spread of the move's design
  figure.

Simulated: after the next Start, the humanoids' tables carry the physics line and the moves left
out (`jump_forward`), and no table remains for a robot with no physics model.

## Other ways

- **A label, not a gate:** arena results marked "moves not physics-checked" and allowed to run.
  It keeps arena runs for every robot, but a table resting on a falling move would still exist and
  still be compared against at stage 7. Declined by the maintainer (2026-11-28) in favour of the
  hard rule, since physics is planned for every example (0082 to 0085).
- **Refuse any run with a failing move:** nothing changes without someone choosing it, but every
  RoboNova variant would be refused over `jump_forward` until its list changed. Declined
  (2026-11-28): the failing move is left out and the table says so; only a failing get-up refuses.
- **Keep the old tables, marked "before 0089":** declined (2026-11-28): no table is left outside
  the rule.
- **Physics numbers as their own proposal:** declined (2026-11-28): one proposal does both.
- **Doing nothing:** the two simulators keep disagreeing silently.

## Open questions

None left (the maintainer, 2026-12-01):

- ~~How many physics runs measure a move's spread, and over what ranges?~~ **10 seeded runs**: masses
  ±10 %, friction ±20 %, loaded speed, motor torque or thrust ±10 %.
- ~~Which roles the mapper can't do without, per kind?~~ **A walker:** forward and a turn each way;
  **a car:** forward, backward and a turn each way; **a quadcopter:** takeoff, land, forward and a
  turn each way.
- ~~How a profile move finds its physics check~~ (found 2026-12-01: only the RoboNova's names match):
  **its `"physics"` field** (above).

## The work

Written 2026-12-01, accepted the same day. In order; each
PC-tested, the move checks and experiments scheduled, never run (Decision 0019).

- [x] **1. Each profile move's `"physics"`.** `rnmap/profile.py` reads and checks the field (a name
  for a walker, a drive step for a car, flight targets for a quadcopter); every mapping robot's
  profile gets it (the RoboNova's and the example humanoid's moves named as their libraries', the
  example humanoid's `get_up` as `forward_standup`, the spider's `walk_forward` as `forward_walk`, the
  car's and quadcopter's commands written out). *Needs judgement:* each car and quadcopter command's
  speed, steering, height and time, guessed from its `dx`, `dth` and `time_s`, for the maintainer.
  **In progress 2026-12-01:** `rnmap/profile.py` reads and checks the field (`physics_problem()`,
  `Profile.physics()`); the walkers' written: the RoboNova's 11 moves by their own names (its
  `jump_forward` too, which fails in the physics, so the rule leaves it out), the example humanoids'
  (`get_up` as `forward_standup` and `backward_standup`, both to pass; `jump_forward` has no library move,
  so none), the example spider's (`walk_forward` as `forward_walk`...; its crab walks have no library move,
  so none); `Hexapod/Spider` none (no model). **Done 2026-12-01:** the car's and quadcopter's, agreed by
  the maintainer: the car's commands as drive steps (`forward` 25 cm/s for 0.6 s, `reverse` -17, a turn
  17 cm/s at full lock, a reversing turn -14, `stop` a 0.2 s brake), the quadcopter's as flight targets
  (`takeoff` to its 20 cm in 3 s, 25 cm forward, 20 back or sideways in 1.5 s, 30 degrees of yaw in 1 s,
  `hover` 1 s, `land` in 3 s; each from hovering where it is). `test_profile_physics.py` (9 checks).
- [x] **2. The move check measures the profile's moves:** `matrix.py` runs each profile move's check
  10 times, the estimates varied (seeded), and saves its verdict, `dx`, `dy`, `dth`, `time_s`, `sx`,
  `sth` with the results (`physics.py`, `drive.py`, `flight.py` each taking the varied estimates).
  *Needs judgement:* where a walker's single library move gives the mapper's numbers (its start pose,
  how many steps). **Done 2026-12-01, PC-tested:** the design agreed with the maintainer: a walker's move
  played once from standing in its standard pose (a get-up from lying down, both its library moves to
  pass), then the move check's settle, its body's change of place and heading; a car's drive step from
  standing still, **measured the moment its time is up** (the maintainer: not braked to a stop); a
  quadcopter's targets from hovering at its `flight_m` (takeoff from the desk), then 0.5 s; **it passes in
  9 of its 10 runs** (the maintainer). `Software/Simulation/physics/measure.py`; `physics.py` (a mass
  scale; a run's sideways move, turn and own time), `drive.py` and `flight.py` (`vary=`) take the drawn
  estimates; `matrix.py` saves `"measured"` (by mapper move and variant); `cells.py` fingerprints
  `measure.py` and the profile. `test_measure.py` (8 checks). **Found:** the example car's `forward` goes
  13.6 cm (the profile guessed 15); the quadcopter's moves have **no spread** (its simulated flight
  controller knows exactly where it is, and nothing disturbs it: 0071's wind would), so its arena runs would
  have no noise; **the RoboNova's get-ups both fail** on every variant (as its saved results already
  say), so step 3's rule would refuse every RoboNova arena run; its `jump_forward` stays up but goes 0 cm.
- [x] **3. `physics_ready()`** in `Software/Mapping/`: the moves a run can use, those left out and why,
  or the reason it's refused (no model; a get-up failing or missing; a role missing, per kind); its
  tests on a small test robot with a physics model and saved results, no way round it. *Settled*
  once steps 1 and 2 are: *Touches:* a new `Software/Mapping/physics_ready.py`, its test robot under
  `Software/Mapping/test_robot/`, `test_physics_ready.py`. *Done when:* its tests (the list under
  **How we'd know it works**) and `check_all.py` pass. **The rule kept for the RoboNova** (the maintainer,
  2026-12-01): its get-ups fail in the physics on every variant, so it has no arena runs until one passes
  (fixing them, or its model, is the RoboNova's own proposal: [0098](../../Humanoid/RoboNova1/Proposals/0098-why-its-get-ups-fail.md)).
  **Done 2026-12-01, PC-tested:** `Software/Mapping/physics_ready.py` (`check(rb, variant, moves)`), its test robot
  `Software/Mapping/test_robot/` (a walker with a one-box model, a library of names and saved results, never
  simulated) and `test_physics_ready.py` (14 checks: every case under **How we'd know it works** that this step
  covers, and the real robots as they are: `Hexapod/Spider` refused, no model; the others need their move check
  first, their results being out of date). A result's freshness is what it was made from against what the robot
  is made from now (`cells.made_from`), so no MuJoCo is needed.
- [x] **4. The simulator and the queue use it:** `run_sim.py` and `simrun.py` (the measured numbers in
  place of the profile's, **a spread never below the profile's** `sx` and `sth`: the physics can say a move
  varies more than guessed, never less, until 0071 adds wind and sensor noise; the maintainer, 2026-12-01,
  after the quadcopter's measured spread came out 0; the moves left out), `batch.py` (refuse; queue the move check ahead; work it
  out again when run, skipping with its reason), `freshness.py` (an arena table goes out of date with
  the physics results it used), the tables' header line; `test_batch.py`.
  **Done 2026-12-01, PC-tested:** `simrun.py` (`physics_of`, `profile_for`: the moves it passed, the measured
  numbers, a spread never below the profile's; a refused run skipped with why; `replay.py` the same, so a watched
  run matches its row), `batch.py` (a run's fingerprint includes the physics it used, so `freshness.py`'s arena
  tables go out of date with it; scheduling refuses a variant that can't run and queues a missing move check
  first; Everything leaves out robots with no physics model, and their rows leave the tables; each arena table's
  header says which physics results it used and the moves left out). **What ifs are measured too** (the
  maintainer, 2026-12-01): a what if's mapper moves on its add-ons' weights (`matrix.py --whatif`,
  `"measured_whatifs"`), its move check queued first. **The arena tests run on a test RoboNova** (the maintainer,
  2026-12-01): `Software/Mapping/test_nova/` and `testbots.py`, registered for a test only
  (`robots.TEST_ROBOTS`), the RoboNova's profile and model with its own physics results, every move passing;
  `test_batch.py` (70 checks, 9 new), `test_freshness.py`, `test_replay.py` and `test_serve.py`'s scheduling moved to
  it, the `smoke` experiment too. The quadcopter's replay check now checks it is refused (its move check hasn't run).
- [x] **5. Where you see it:** the Experiments tab (a variant greyed with its reason, the moves left
  out, + Move check for what's missing), the Move library (the measured numbers); `Software/Mapping/
  README.md`, Features, the changelog (the decision record is 0047, written when it was accepted). Then **press Start once**: every arena table and move check is made again.
  **Done 2026-12-01, PC-tested and browser-checked:** the server's options give each variant its physics state
  (`batch.variant_physics`: ready with the moves left out, its move check first, or refused with why); + New greys
  a refused one (the spider: no model), notes the rest, and offers + Move check for a robot that needs one (it
  opens the move check on that robot); the Move library shows what the physics measured each move doing as one of
  the mapper's moves (`matrix.py` records which library moves each ran, `"checks"`), on each variant. The docs:
  `Software/Mapping/README.md`, Features. **The maintainer's Start** is what's left: it runs every move check, then
  every arena table, under the rule.
## Discussion

- 2026-11-28, Claude: suggested first as a label, with the gate only at stage 7.
- 2026-11-28, the maintainer: a hard rule; physics is planned for the other examples (0082 to 0085).
  Written up as that.
- 2026-11-28, the maintainer, answering the open questions: a failing move is left out of the run
  (not the run refused); the tables of robots with no physics model are removed; the tests use a
  small test robot with a physics model, with no way round the check; the physics supplies the
  moves' numbers, in this proposal; and a failing get-up refuses the run.
- 2026-11-28: [0091](0091-the-simulation-built-from-the-add-ons.md) (Discussing) would replace each variant's
  `"build"` with the physics worked out from its add-ons; the moves checked here would then be by variant.
- 2026-11-28, the maintainer: 0091 (now Accepted) **lands first**, and this proposal takes its word for a
  variant's build (its own weights, worked out from its add-ons), not `builds.json`.
- 2026-12-01, Claude: brought up to date after 0082 to 0085 (every example that maps has a model now;
  only `Hexapod/Spider` loses its tables) and 0091 (a variant's weights from its add-ons). Found: the
  profiles' move names match the physics only for the RoboNova (the example humanoid's `get_up` and
  `jump_forward` have no library move; the spider's names differ; a car's and quadcopter's profile
  moves are single commands, the physics' whole drives and flights).
- 2026-12-01, the maintainer: each profile move says what the physics runs for it (`"physics"`); 10
  seeded runs, masses ±10 %, friction ±20 %, speed, torque or thrust ±10 %; what each kind must keep
  as above. Steps written under **The work**.
- 2026-12-01, the maintainer: **Accepted**. Decision 0047 written.
- 2026-12-01, Claude: steps 3 to 5 built; Done (the maintainer's Start left).
- 2026-12-01, Claude (asked why the RoboNova's Current never finishes): two findings about this proposal. **A bug, fixed:**
  a turn the physics measured drifts a centimetre, and the explorer counted only a turn with no movement at all as one
  on the spot, so the RoboNova had none (no recovery turn after a bump, no look sweeps); a turn moving under a quarter
  of the robot's radius now counts (`rnmap/explorer.py`), and Current mapped 77 % instead of 58 % in arena E (10 runs).
  **A gap, for the maintainer:** the physics replaces each move's numbers, but not the profile's run-level guesses
  (`walk_spread`, `turn_spread` 0.25 for the RoboNova, `sag`, `curve_deg`): each run still draws its turns up to 25 %
  long or short, the same way all run, while the physics measured them varying a few percent, floor included.
- 2026-12-01, the maintainer: **the physics supplies them too.** Built: `simrun.run_spreads()` works each run's own
  variation out from the 10 varied runs (their conditions are a run's: the masses, the floor, the servos' speed):
  `walk_spread` and `turn_spread` the walks' and turns' spread as a share, times sqrt(3) (the simulator draws its
  scale evenly within it), `curve_deg` the walks' heading spread; a spread of 0 (nothing in the physics varies it: the
  quadcopter's perfect flight controller) keeps the profile's guess, and `sag` (the battery running down) isn't in the
  physics. The move check's numbers are now medians with a robust spread (`measure.py`: one run that spun while
  staying up had made the example humanoid's right turn -3.6 degrees, spread 51). The RoboNova's turns now vary
  14-17 % run to run (guessed 25 %), the car's 3 % (10 %). Every move check and arena table made again.
- 2026-12-01, the maintainer's first Start under the rule: the arena experiments queued before 0089 ran ahead of the move checks, so every run was skipped ("its move check is needed first"). Fixed: the queue now runs an experiment's needed move check first (`batch.checks_ahead`); rerunning a table marks a refused variant's rows with why (nothing simulated) and queues the rest; "+ Everything" offers only variants the check doesn't refuse; freshness names whose physics results changed. The three arena tables queued again (9 variants of 4 robots each; 9 refused).

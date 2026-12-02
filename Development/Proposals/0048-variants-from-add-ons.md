# 0048: Variants built from add-ons, and fewer stages

| | |
|---|---|
| **Status** | Done 2026-12-02 (Decision [0033](../Decisions/0033-variants-from-add-ons.md)) |
| **Opened** | 2026-11-21 |
| **Robots** | Any (every robot and demo robot) |
| **Area** | The project: stages, add-ons, builds, variants, the simulator; the mission |
| **Issue** | (none yet) |

Goes with [0047](0047-the-roost-and-a-page-per-robot.md) (the Roost and a page per robot), which
shows what this one defines. Would partly reverse Decision
[0032](../Decisions/0032-shared-stages-in-phases.md) (21 stages in four phases) and replace
[0014](../Decisions/0014-robot-builds.md)'s builds and [0018](../Decisions/0018-low-sensors.md)'s
stage-letter variants: Decision [0033](../Decisions/0033-variants-from-add-ons.md).

## The problem

Half of the 21 stages are really **hardware**: Better power is a new pack, Better body is
SwivelHips, Knows its heading a compass, Sees ahead a distance sensor, Scans around a scanning
head, Knows where it is UWB or LiDAR, Handles things a grip, Thinks on board an ESP32. Each is
a stage, so a robot's track is mostly a shopping list in the RoboNova's order, and a robot fitted
differently has stages that don't fit it. Fitting something new changes the robot, and a changed
robot has to go through most of the same steps again (power, calibrate, its moves, matching its
simulation), which a stage can't show: it's done once. The same hardware is named three ways
(an add-on in `Addons/`, a build in `builds.json`, a variant letter such as 14s or 19L), and each
option is its own thing: one front sonar and two angled sonars are separate entries, not one
add-on set up two ways.

## The idea

**The mission simplifies:** get your robot working, use it for some basic things (then some
advanced ones), and hand it over to ROS 2. New hardware isn't a stage; it makes a **variant**, which goes through the stages
again where the hardware changes them.

### Stages: four phases

| Phase | Stages |
|---|---|
| **Get it working** | Bring-up, Its language, Power, Zero, Calibrate, Its moves, Matches its simulation (as today, less Better power) |
| **Use it** | One stage per **type of use**: **Dance** (moves only, no sensing), **Route** (a fixed course), **Map** (explore, map and go home), **Find** (only the finish known). The three last are today's modes (Decision 0013) |
| **Use it advanced** | Finds its limits, Advanced moves, Handles things (last, on a variant with a grip add-on) |
| **Hand over** | ROS 2 |

What a robot can do in Map and Find depends on its variant: with nothing added, it maps by
touch (today's Feels its way); with a distance sensor, by sight; with a position fix, it knows
where it is. So "how well does it map" is the same stage compared across variants, not a new
stage per sensor.

### Variants

- **Every robot has one or more variants**; the first is always its **stock** one (as bought, or
  as first built). How it is now, if different, is a variant made from stock (the RoboNova as
  found, with its 2009 add-ons). A variant is the robot plus **one or more add-ons**, each with its settings.
- **Each variant has its own status on each stage** (its stage notes, per variant). "Now" is a
  variant's first stage not robot-tested; the Roost shows the main variant's.
- **+ New variant from this one** (on the project page, 0047) copies the current variant's
  add-ons, then you add, remove or reconfigure them. The new variant **keeps** the stages its
  add-ons don't affect and starts again on those they do (each add-on's **redo** list, below), so
  "fit a compass" asks for Bring-up (it must answer in the probe), Power, Its moves and the uses
  that steer by it, but not Its language, Zero or Calibrate.
- **A big change redoes everything.** An add-on that alters a lot (a new controller, a body change
  such as SwivelHips or extra servos, a new power source) pushes the new variant to redo **every**
  stage: every move tested again to see if it's still valid, Power checked for enough, and so on.
  Smaller add-ons (a sensor, a display) redo only what their impact touches (below).
- **A variant remembers what it was made from** (`"from"`), so the project page can show a family
  tree (stock → sonar → sonar + compass) and what changed at each step.

### What a new variant redoes (a draft to check)

**Worked out from each add-on's impact**, so the rule is the same for every robot and an add-on
file only says what it changes. An add-on's `"redo"` overrides it where the rule is wrong for that
part.

| If the add-on's impact… | It redoes | Why |
|---|---|---|
| takes a port or channel (`ports`) | Bring-up | It has to answer in the probe |
| draws power (`power_ma`) | Power | Is there still enough, and does the voltage sag more |
| adds weight (`mass_g`) or blocks contacts (`blocks`) | Its moves, Matches its simulation; Finds its limits and Advanced moves if done | The balance check and the physics change, and so may which moves are valid |
| gives distance, scan, heading, position or touch (`gives`) | Route, Map, Find | What it steers and maps by has changed |
| gives grip | Handles things | |
| needs a new program on the robot to read it | Its language | The program that runs is a new one |

Zero and Calibrate are redone only by a big change (they're the joints, which smaller add-ons don't
touch). Dance is redone whenever Its moves is.

**What that gives each smaller type, by default:**

| Type | Example | Redoes |
|---|---|---|
| distance, scan | sonar, IR, ToF | Bring-up, Power, Its moves, Matches its simulation, Route, Map, Find |
| heading | compass | Bring-up, Power, Its moves, Matches its simulation, Route, Map, Find |
| position | UWB tag | Bring-up, Power, Its moves, Matches its simulation, Map, Find |
| touch | bump switch, foot switches | Bring-up, Its moves, Map, Find |
| display | LCD backpack | Bring-up, Power, Its moves, Matches its simulation, Dance |
| link | Bluetooth, Wi-Fi | Bring-up, Power; Its language if its programs now talk over it; Route, Map and Find if the Control Room now drives the robot over it (lag and dropouts change how runs go) |
| grip | grip, dart launcher | Bring-up, Power, Its moves, Matches its simulation, Finds its limits, Advanced moves, Handles things |

**A big change (redo all)** when any of these is true:

- its type is **controller**, **body** or **power** (an ESP32 head, SwivelHips, extra servos, a
  LiFePO4 pack);
- it **takes a channel a move already uses** (a head pan servo on a spare channel some moves
  re-centre);
- it **adds more than 5% of the robot's weight**, on its own or with the variant's other add-ons
  (the RoboNova is about 1.6 kg by its model's estimates, so 80 g: the dart launcher, 106 g, is a
  big change; one grip, 65 g, isn't, but both grips together are);
- its file says `"redo": "all"`.

**A stage to redo** starts at *not started* on the new variant, with its parent's status shown
beside it in grey ("robot-tested on stock, 2026-11-14"), so you can see what it was. What the PC
can redo by itself (the balance check, the physics, the simulated runs) is offered as one button
on the project page, scheduled like any experiment (Decision 0019); its result marks the stage
*simulated*, never robot-tested.

### Add-ons: one standard format, configurable

An add-on is one kind of hardware, **set up by its settings** rather than one add-on per
arrangement: a sonar add-on has a list of sensors, each with its direction, height and tilt, so
one front sonar, two at ±25° and four all round are the same add-on configured three ways.

Each add-on is a file (a draft to settle):

```jsonc
{
  "id": "sonar-maxsonar-ez1",
  "name": "MaxSonar-EZ1 ultrasonic distance sensor",
  "type": "distance",                 // distance, heading, position, touch, power, body, grip, controller, link, display
  "part": "MaxBotix MB1010",          // a real part (real robots); a demo add-on says "generic"
  "fits": {"kinds": ["humanoid", "car", "hexapod"], "needs": {"analog_in": 1, "volts": [2.5, 5.5]}},
  "settings": {                       // what can be configured, with limits and defaults
    "sensors": {"list": true, "min": 1, "max": 4, "each": {
      "direction_deg": {"default": 0, "min": -180, "max": 180},
      "height_m": {"default": 0.25},
      "tilt_deg": {"default": 0}}}
  },
  "impact": {                         // per add-on, or per sensor where it says "each"
    "mass_g": {"each": 4.3}, "at": {"link": "torso"},
    "power_ma": {"each": 2},
    "ports": {"analog_in": {"each": 1}},
    "blocks": [],                     // contacts it rules out (today's builds.json "blocks")
    "gives": ["distance"],            // what it lets the robot do: touch, distance, scan, heading, position, grip, onboard, wireless
    "redo": ["power", "calibrate", "moves", "simcheck"]   // or "all" (a controller, body or power add-on)
  },
  "simulate": {"sensor": "sonar", "range_m": [0.15, 6.45], "beam_deg": 30, "noise": 0.02}
}
```

- **The impact is what each add-on changes:** weight and where it sits (the balance check and the
  physics), power drawn (Power), ports and channels it takes (the controller's limits), contacts it
  blocks (which moves stay valid), what it gives (what Map and Find can use), which stages a variant
  with it must redo, and how the simulator models it. Today's `builds.json` add-on fields move here.
- **Shared and a robot's:** the format, and the **generic add-ons** the demo robots use ("a distance
  sensor", "a compass", "a position fix"), are in `Software/addons/`. **A real robot's add-ons are
  real parts it can actually take**, in its folder's `Addons/<Name>/addon.json` (beside today's notes
  and photos there), checked against its controller's ports, voltage and channels: the RoboNova's
  are the MaxSonar-EZ1, the CMPS03, the Sharp GP2Y0A41, the LiFePO4 pack, SwivelHips, the grips, the
  ESP32 head with its VL53L5CX and LiDAR, and so on.
- **A real robot may plan with a generic add-on** while its real part isn't chosen: it's marked
  *part not chosen*, the variant runs in Sim, and Real is off for it until a real part replaces it.
- **Controllers and bodies are add-ons too:** an ESP32 head (type controller), SwivelHips or extra
  servos (body), a LiFePO4 pack (power), a grip or the dart launcher (grip).

### The demo robots

Each demo robot (the example humanoid, car, spider, quadcopter) gets **a basic version of all of
this**: a stock variant and a few made from generic add-ons, covering what the simulator does today
(touch only, a distance sensor, a scanning sensor, a compass, a position fix, a LiDAR), and every
stage with its Sim (0046). They show the whole idea without owning a robot.

### What happens to today's

| Today | Becomes |
|---|---|
| Stages 1-3, 5-8 (Bring-up ... Matches its simulation) | Get it working, unchanged |
| 4 Better power | A power add-on (the LiFePO4 pack, a voltmeter pod) and its variant |
| 9 Scripted | Use it: Route (and Dance for moves alone) |
| 10 Feels its way | Use it: Map, on a variant with no sensor (touch) |
| 11 Better body | A body add-on (SwivelHips) and its variant |
| 12-15 Heading, Sees ahead, Scans around, Knows where it is | Add-ons (compass, sonar, IR scanner, UWB) and their variants, compared on Map and Find |
| 16 Finds its limits, 17 Advanced moves | Use it advanced, unchanged |
| 18 Handles things | Use it advanced, last, on a variant with a grip add-on (the grip, the dart launcher) |
| 19 Thinks on board | A controller add-on (the ESP32 head) and its variant |
| 20 ROS 2 | Hand over: ROS 2 |
| 21 Beyond | Goes (a new variant or a new use type is "beyond") |
| Builds (`builds.json`, `s1_stock` ... `s7_dart`) | Variants; the build keys stay inside saved physics results |
| Variant letters (14s, 15u, 19L, 14low) | Named variants (`sonar-front`, `uwb`, `lidar`, `low-sensors`) |
| Simulator keys (`"6"`, `"7L"`, Decision 0025) | Kept inside the code and saved results; each variant maps to one until the simulator reads add-ons directly |

## Why it's worth it

One track every robot can follow in fifteen stages, with the hardware choices where they belong:
on the robot, as variants anyone can create and compare. A sensor arrangement is a setting to try
(two sonars or four?), not a new stage or a new add-on. The demo robots show the whole thing. And
it matches how a robot really changes: fitting something new means checking it again.

## What it would change

- **Shared or a robot's?** Shared: `Software/stages.json` (four phases), `Software/addons/` (the
  format, its check, the generic add-ons), `Software/robots.py` (variants, their add-ons and their
  stage notes), the simulator and physics reading add-ons, the Control Room (0047). A robot's: its
  `variants.json` and per-variant stage notes, its `Addons/*/addon.json`, named in its `robot.json`.
- **Data moved, not lost:** `builds.json`'s add-ons and builds become add-on files and variants;
  every robot's stage notes are rewritten per variant from today's (a script, once, checked).
- **The mission's words:** `Mission/README.md`, the Glossary (stage, phase, variant, add-on,
  build), each robot's `Mission/`, `Product/Features.md`, and README.md's robot table.
- **Decisions to read first:** 0013 (route mode), 0014 (builds), 0017, 0018 (variants), 0025
  (simulator keys), 0030 and 0032 (phases and stages). A new decision record if accepted.
- **Saved results stay valid:** the simulator and build keys don't change (0025), so nothing goes
  stale just from this; experiments for new variants are scheduled, never run (Decision 0019).
- **Safety:** an add-on's impact names its power and moving parts; a new kind of add-on is
  reviewed against `Development/Hazard-Log.md`.

## The work

- [x] `Software/stages.json`: 15 stages in four phases (2026-11-21)
- [x] The add-on format and its rules (`Software/addons.py`), the generic add-ons (`Software/Addons/`)
- [x] Variants in `Software/robots.py`: each robot's `variants.json` (its `robot.json` `"paths"`:
      `"variants"`), stock first, notes per variant, what a new one keeps and redoes, the checks
- [x] Every robot's notes moved into variants (the old `stage-notes.json` files to the Recycle Bin);
      the real robots' add-ons as real parts (the RoboNova's 15, the arms' 7 each, the Baja King's 8),
      checked against their controllers' ports (the RoboNova's one UART: the ESP32 head and UWB
      variants drop the Bluetooth module)
- [x] The simulator's keys shown as variants' names (`sim-stages.json`), the results tables rewritten
      from the saved runs (`batch.py tables`), the filmed sessions' stage numbers (Zero 4, Calibrate 5)
- [x] Readers: `check_all.py`, README.md's robot table, the Timeline, `serve.py`'s save, Home, the
      ✎ Stages dialog, the top bar's stage picker (the sensor fits under Map, until 0047 replaces it)
- [x] Tests: `test_robots.py` (the rules), `test_serve.py`, `test_home.mjs`, `test_app.py`, `test_timeline.py`
- [x] The main docs: the Glossary, the mission, the RoboNova's README and stages, Features, `Software/README.md`
- [x] The rest of the docs that named the old stage numbers or sensor stages (the RoboNova's
      `Mission/` pages, its add-on READMEs, the Mapping and simulation READMEs, `Mission/Courses.md`,
      the Hazard Log, Testing, the code's comments), and `builds.json`'s build names, one per variant
      (2026-11-21)
- [x] Every result rerun: already in the queue (physics, the player, the eight experiments); the
      maintainer presses Start (pressed 2026-12-01: the physics done, the arenas' tables running;
      2026-12-02: the queue ran to its end, and `Software/Mapping/freshness.py` says none is out of date)
- [x] A new variant made from the Control Room (0047's project page: ＋ New variant from this one)

## How we'd know it works

- `check_all.py`: every add-on file matches the format; every real robot's add-on fits its
  controller (ports, channels, voltage); every variant's add-ons exist and their settings are in
  range; stage notes are per variant on real stages.
- `test_robots.py`: a new variant from another keeps the stages its add-ons don't redo; the build
  keys and simulator keys of today's builds and variants are found from the new variants.
- The tables from `batch.py` unchanged after the move (same keys, same numbers).

## Other ways

- **Keep the 21 stages and add variants beside them:** the sensor stages and the variants would
  say the same thing twice.
- **One add-on per arrangement** (front sonar, two sonars, ...): what's there today; the list
  grows with every arrangement and can't be explored.
- **Keep builds and variants separate:** two words for "this robot with this hardware".

## Open questions

- None left (2026-11-21).

## Discussion

- 2026-11-21, the maintainer: robots should have variants, and you should be able to make a new
  one from the current project; variants repeat many steps, so they shouldn't be steps
  themselves. The sensor phases become variants, and a single phase, Use it, has types: dance (just
  moves), route, map, find. The mission is getting your robot working, some basic functions and
  hand over to ROS 2. Variants are built from one or more add-ons, so add-ons need a standard
  format and an expected impact, and are configurable (a sonar add-on with more than one sensor in
  more than one direction, not an add-on per option). Demo robots get a basic version of all of
  it; real robots only real, possible hardware, controller and sensor options.
- 2026-11-21, the maintainer answered: keep a fourth phase, Use it advanced (Finds its limits,
  Advanced moves), with Handles things as its last stage; a change that alters a lot (a controller,
  extra hips) pushes the variant to redo every stage (every move tested again, power checked again),
  smaller ones redo less; a robot's first variant is always stock; a variant keeps what it was made
  from; a real robot may use a generic add-on while its part isn't chosen, marked, Sim only.
- 2026-11-21, the maintainer checked the drafts: redo worked out from each add-on's impact, as
  drafted; a big change at **5%** of the robot's weight (not 10%); a link also redoes Route, Map and
  Find when the Control Room drives the robot over it.
- 2026-11-21, the maintainer: Accepted, with 0047. Decision 0033.

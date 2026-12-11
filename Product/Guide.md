# Roost in one page: a guide for new people

**Roost** (Robots On One Software Tree) is one set of software for every home robot: a humanoid,
robot arms, a car, a spider, a quadcopter. You describe a robot once, and the same tools then
simulate it, drive it, map with it and hand it over to ROS 2. Each robot works through the same
18 stages, from switching it on to running in ROS 2.

This page covers the three things you need to know: **how it's organised** (the Roost, robots,
variants and add-ons), **the stages** every robot goes through, and **what you can do where**
(on the hosted site, or on your own PC, where you can add your own robots and add-ons and send
them back). Everything else is detail behind the links.

- **Try it now, nothing to install:** <https://razor2000.github.io/Roost/> (Chrome or Edge).
- **The code:** <https://github.com/Razor2000/Roost>.

## How it's organised

Four levels, each inside the one before:

| Level | What it is | Where it lives |
|---|---|---|
| **The Roost** | Everything: every robot, shown as a box on the home page. It also remembers which robot opens first and what's been taken out of view (nothing is ever deleted) | [`roost.json`](../roost.json) at the top |
| **A robot** | One real machine (or one demo robot), with a folder of its own. Robots are grouped by **kind**: `Humanoid/`, `Arm/`, `Car/`, `Hexapod/`, `Flying/`. The robot's name is its path, like `Humanoid/RoboNova1` | `<Kind>/<Name>/`, with a `robot.json` that tells the shared software where everything about it is: its controller and ports, its body drawing, its moves, its programs |
| **A variant** | The robot with a particular set of add-ons fitted. Every robot starts with **Stock** (as it was bought), and each other variant is made *from* another one by adding or removing add-ons. Each variant has its own progress through the stages | A folder each, in the robot's `Variants/` |
| **An add-on** | One piece of hardware a robot can be fitted with: a sensor, a gripper, a display, a better battery, a Bluetooth link, an on-board computer. It's described once, with its **settings** (four sonars or one, each pointing its own way) and its **impact** (weight, power, which ports and channels it takes, what it gives the robot: touch, distance, grip, ...) | **Generic** add-ons (any robot can plan with them) in [`Software/Addons/`](../Software/Addons/README.md); a real robot's **own** parts in its `Addons/<Part>/addon.json` |

```
Roost  (roost.json)
├─ Humanoid/                      a kind
│  ├─ RoboNova1/                  a robot: robot.json, body.json, Variants/, moves, programs
│  │  ├─ Variants/Stock/variant.json  its variants, a folder each: Stock → Current → Head → ...
│  │  └─ Addons/Gyro/addon.json   one of its own add-ons (a real part)
│  └─ Example-Humanoid/           a demo robot: the base a new humanoid is made from
├─ Arm/  Car/  Hexapod/  Flying/   the other kinds, each with its robots and a demo
└─ Software/                      the shared engines, the same for every robot
   └─ Addons/                     the generic add-ons
```

*Key: a name ending in `/` is a folder; the rest are files; the words after each are what it holds.*

**Demo robots are the base.** Each kind has at least one example robot (`Humanoid/Example-Humanoid/`,
`Car/Example-Car/`, ...) with sensible guesses for everything. A new robot starts as a copy of
its kind's demo, and the stages swap each guess for a measured number. The demo robots are also
what you drive on the hosted site, as they need no hardware.

**What a variant has to redo is worked out, not guessed.** A small change (a sensor) keeps the
stages it doesn't affect; a big change (a new controller, new joints, stronger servos, a change
to a channel its moves use, or add-ons over 5 % of the robot's weight) starts every stage again.

**A body change makes a new robot, not a variant.** Extra joints change every move, so a robot
with them is its own robot, made from the old one.

Each robot's folder also has two folders that never go into git: `Third-Party/` (other people's
manuals and downloads) and `Private/` (the owner's unpublished files). Each has a README saying
what belongs there.

The words used throughout (stage, arena, profile, port, mount, link) are in the
[Glossary](../Development/Glossary.md).

## The stages every robot goes through

18 stages in four phases ([`Software/stages.json`](../Software/stages.json) is the master list,
with each stage's test and its steps). Every stage ends in a **test** and is **filmed**, so the
films show what each change actually did. A stage's status uses three exact words:
*PC-tested*, *simulated*, and *robot-tested* (with a date). There is no button to mark a stage
done: its status is worked out from what it collects (the measured values and the records its
steps leave) and, for a stage that only runs something, the run record you add in its ✎
([Glossary](../Development/Glossary.md), Run record).

### Phase 1: Get it working

| # | Stage | What you do | Done when |
|---|---|---|---|
| 1 | **Switch on** | Power in (a charged pack or a bench supply), switch on, check nothing gets hot; measure its overall size and weight | It switches on, and its size and weight are measured |
| 2 | **Native program control** | Put the probe program on it, in its own language (roboBASIC, G-code, an Arduino sketch), and connect over its link. Try ALL OFF first, then test the link for five minutes with every servo off, before anything moves; then Control's probe finds each servo, nudges each joint a little and reads each sensor, filmed, and you sign off the drawing. A robot with no link is held here until it's given one (Decision 0058) | The link is measured, and every motor and sensor has answered and is the one the drawing says |
| 3 | **Power** | Run the power ramp: a little more load each step, filming the meter | The most it draws (and the voltage then) is recorded, and it warns before the battery is low |
| 4 | **Zero** | Put every joint at its zero (or home it); check left matches right; type in each joint's zero | Every joint's zero is recorded |
| 5 | **Calibrate** | Film its steps and turns, measure them, and correct its model | Its real movement matches its model |
| 6 | **Its moves** | Check every move in its library (balance, self-collision), then run each on the robot, filmed | Every move runs without a fall or a hit |
| 7 | **Matches its simulation** | Run one script in the simulator (30 times) and once on the robot | The robot's result lands inside the simulator's range |
| 8 | **Talks to the Control Room** | Drive it from the Control Room for a minute, over the link stage 2 proved | The Control Room drives it |

### Phase 2: Use it

| # | Stage | What you do | Done when |
|---|---|---|---|
| 9 | **Dance** | A routine of its moves, no sensing | Start to finish without a fall or a hit |
| 10 | **Route** | Follow a set route round an arena, point by point, and back | It gets round and home, by its moves alone |
| 11 | **Map** | Explore an arena it hasn't seen and map it | It maps the arena and gets home |
| 12 | **Find** | Only the finish is known | It finds its way there and back |

### Phase 3: Use it advanced

| # | Stage | What you do | Done when |
|---|---|---|---|
| 13 | **Finds its limits** | Carefully, a step at a time: top speed, sharpest turn, furthest lean, heaviest load, how far each joint really goes | Its limits are written down as its spec |
| 14 | **Advanced moves** | Faster, longer or more dynamic moves (kicks, runs, flips), within those limits | Each one runs without a fall or a hit |
| 15 | **Handles things** (only with a grip) | Grip, carry and place something light | No fall, no drop |
| 16 | **Launches things** (only with a launcher) | Aim and launch at a target, by hand only, set up as its [hazard](../Development/Hazard-Log.md) entry says | It hits the target |

### Phase 4: Hand over

| # | Stage | What you do | Done when |
|---|---|---|---|
| 17 | **Described in ROS 2** | Its ROS 2 description made from what the earlier stages recorded | Its model loads in RViz and its joints move from a recorded run |
| 18 | **Runs in ROS 2** | Drive it through ROS 2 | A move, the e-stop and a map (or a pick, for an arm) through ROS 2 |

Stages 17 and 18 have no page yet. Each robot's README shows where its main variant has got to,
and its project page in the Control Room shows each stage's steps as buttons.

## What you can do where

The app is the **Robot Control Room**, which runs in a browser. The same files run in two places.

| | **Hosted** ([razor2000.github.io/Roost](https://razor2000.github.io/Roost/)) | **On your PC** (a copy of the repository) |
|---|---|---|
| Browse every robot, its variants, stages, moves and add-ons | ✓ | ✓ |
| Drive a demo robot, and map, route and find with it in the simulator (the same Python as the PC, in the page) | ✓ | ✓ |
| The 3D model, the move library, the simulation player, the timeline | ✓ | ✓ |
| Make a variant's programs (roboBASIC) and download them | ✓ (made in the page) | ✓ (written into its folder) |
| Edit a profile or an arena | ✓ kept in the browser, or downloaded | ✓ saved into the project |
| Add a robot | Steps 1 to 4; step 5 gives an `answers.json` to run on a PC | ✓ the whole page: **Create** writes its folder |
| Make, change or remove variants; add a stage's run record | | ✓ |
| Add an add-on (a real part a robot can take) | | ✓ the Add an add-on page: **Create** writes its folder |
| A robot's checks (the Checks tab) | | ✓ |
| Connect to a **real robot** (USB or Bluetooth) | Not yet | ✓ (Chrome or Edge) |
| Run experiments (many simulated runs at once) | | ✓ |

**The aim** is that anyone can use the hosted site for everything with the robots and add-ons
already in the Roost, and run it on their own PC only to add new ones. Two gaps remain:

- **The hosted site can't connect to a real robot yet**, so a friend with a RoboNova would still
  have to run it on their PC to drive it.
- **Saving, the checks and the add-on page need the PC.** Variants, a stage's run record, the
  Checks tab and the Add an add-on page all write into, or read, a copy of the repository.

Closing both is proposal [0112](../Development/Proposals/0112-the-hosted-copy-does-everything.md).

## Add your own robot or add-on, and send it back

Anyone can add a robot or an add-on, on their own PC, and send it back to the project as a pull
request, so everyone gets it.

**1. Get a copy and set it up.** Fork <https://github.com/Razor2000/Roost> on GitHub and clone
your fork. Install [uv](https://docs.astral.sh/uv/), then double-click `Development\Setup.bat`
(Windows) or run `sh Development/setup.sh` (macOS, Linux). That makes the Python environment
and turns on the checks. Windows is the PC-tested system and Linux is checked on GitHub; macOS has
its scripts but hasn't been run or checked yet. [Platforms](../Development/Platforms.md) has the details for each system.

**2. Start the Control Room.** Double-click `Software/Control-Room/Start-Control-Room.bat`
(Windows; `.command` on macOS, `start-control-room.sh` on Linux) and open it in Chrome or Edge.
Run this way, it can save into your copy.

**3. Add a robot.** On the Roost (the home page), click the empty **＋ Add a robot** box. Pick its
kind and the demo robot or existing robot to start from, draw its body (over a photo if you like),
give each joint its channel, then **Create**: it writes the robot's folder, `<Kind>/<Name>/`.
(The same thing from the command line: `Software/addrobot.py`.) Then work through its stages from
its project page.

**4. Add a variant.** On the robot's project page, **＋ New variant**: pick the add-ons to fit,
set each one up, and the budget bar shows the ports, mounts and current it would use, and what it
would have to redo. Save writes it into its folder (`Variants/<Folder>/variant.json`).

**5. Add an add-on.** For a real part your robot has, open the **Add an add-on** page (the variant
dialog's *＋ A new add-on…*): pick the robot, start from the nearest add-on already in the Roost (a
generic one from [`Software/Addons/`](../Software/Addons/README.md), or another robot's), and change
its name, part, weight, power, ports and what it gives; the whole file is beside the form for the
rest, checked as you type. **Create** writes `Addons/<Folder>/addon.json` and a README into the
robot's folder: add to the README what it is, where it came from and how it's wired.
[`Software/addons.py`](../Software/addons.py) describes every field, and the RoboNova's
[own add-ons](../Humanoid/RoboNova1/Addons/README.md) are worked examples. It then appears in the
variant dialog. A generic add-on that any robot could use goes in
`Software/Addons/` instead.

**6. Check it.** Run the project's checks:

```
.venv/Scripts/python.exe Development/check_all.py --quiet
.venv/Scripts/python.exe Software/checks.py <Kind>/<Name>
```

The first checks the shared software; the second checks your robot (or open its **Checks** tab).

**7. Send it back.** Commit your robot's folder (and any new add-on) on a branch, push it to your
fork and open a pull request. The checks run on Windows and Linux (not macOS: Decision
[0055](../Development/Decisions/0055-no-macos-in-ci.md)), and the maintainer
reviews it and merges it. Once it's merged, it's on the hosted site for everyone. Leave other
people's manuals and downloads in `Third-Party/` and anything you'd rather not publish in
`Private/`: neither goes into git. Bigger changes to the shared software start as a
[proposal](../Development/Proposals/README.md) first ([Contributing](../CONTRIBUTING.md)).

## Safety

Every robot here moves, some of them quickly. Keep ALL OFF within reach (Esc in the Control
Room), lay a robot in its safe position or hold it for anything new, and check the polarity
before you connect power. Every known hazard, and what prevents it, is in the
[Hazard Log](../Development/Hazard-Log.md).

## Where next

| You want… | Read |
|---|---|
| Everything it can do, feature by feature | [Features](Features.md) |
| Every tab and page of the Control Room | [Site map](Site-Map.md) |
| The first robot, the RoboNova-1, from stock | [`Humanoid/RoboNova1/`](../Humanoid/RoboNova1/README.md) |
| The shared software, engine by engine | [`Software/`](../Software/README.md) |
| How to change the code | [Contributing](../CONTRIBUTING.md) |

# 0105: The probe lists the variant's sensors, from its add-ons

| | |
|---|---|
| **Status** | Done (accepted by the maintainer and built 2026-12-02, PC-tested; on the robot: the maintainer's) |
| **Opened** | 2026-12-02 |
| **Robots** | Any (the RoboNova first: its Current variant has five sensors on the AD header) |
| **Area** | Control Room: `Robot-Probe/probe.html`, `Robot-Probe/outlines.js`, `js/tabs.js`, `serve.py`; `Software/addons.py`, `Software/body.py`; each robot's `wiring.json` |
| **Issue** | (none yet) |

## The problem

The probe (Control, its *Probe* part) is where a robot's servos and sensors are found and checked
one by one. It lists every servo, but its sensors don't come from the robot:

- **On Sim** it lists the sensors the simulator models (the variant's fit, `rnmap/fit.py`, sent by
  `js/tabs.js` as `kit=`). The RoboNova's Current variant shows one: the MaxSonar, as "front sonar".
- **On Real** it lists the humanoid outline's two places for one, "head sensor" and "chest sensor"
  (`outlines.js`), whatever the robot has.

The variant's add-ons already say what it senses and where each one is plugged in. Worked out by
`addons.impact()` from each add-on's `pin` setting (its default where the variant gives none), the
RoboNova's Current variant has:

| Add-on | Gives | AD port |
|---|---|---|
| Hitec tilt sensor | tilt | AD0 |
| The LED pair (a homemade IR distance sensor) | distance | AD1 |
| Light sensor | light | AD2 |
| MaxSonar-EZ1 | distance | AD3 |
| Hitec IR sensor for the Remocon | (commands from the IR remote) | AD7 |

So four of its five sensors can't be found, read or checked on the probe, on Sim or on Real; the
robot's summary (`/api/robot`, its AD header's "used by") already names all five.

**And the ports are kept in three places.** A sensor's port is in the add-on's `pin` setting, in
the body drawing (`body-current.json`: `"chest sensor": {"addon": "maxsonar-ez1", "port": 3}`) and
in `wiring.json` (`"chest sensor": 3`), which `check_all.py` holds equal to the drawing. Today they
agree for the one sensor drawn; nothing holds the add-on's pin to the other two, and the other four
sensors are in neither file.

## The idea

**The probe's sensors are the variant's sensing add-ons, each on the port its settings give.** The
app sends them with the robot's wiring (`js/bridge.js`, as the probe already gets its servos):

```json
{"sensors": [
  {"addon": "tilt-sensor", "name": "Hitec tilt sensor", "port": 0, "gives": ["tilt"], "simulated": false,
   "read": {"fallen": {"below": 30, "above": 180}, "absent_above": 250}},
  {"addon": "maxsonar-ez1", "name": "MaxSonar-EZ1", "port": 3, "gives": ["distance"], "simulated": true, "at": "chest sensor"}
]}
```

- **On Real**, *Read the sensors* reads every AD port as now, and puts each reading against the
  sensor on it, by name, with what the add-on says it means where it says (the tilt sensor's
  `program` block: "on its front" below 30, "on its back" above 180, "nothing plugged in" above
  250). A port that reads but has no add-on on it is shown as such, which is how an unknown or
  undocumented sensor turns up.
- **On Sim**, the demo robot gives a reading for each sensor the simulator models (as now) and lists
  the others as **not simulated**, the fit's own word (`fit.py`'s `not_simulated`), never leaving
  them out.
- **On the drawing**, each sensor goes where its add-on's mount says (a sensor with a spot in the
  body drawing, such as the chest sensor, keeps it); one with no spot is listed beside the drawing
  rather than drawn somewhere made up.
- **One place for a sensor's port:** the add-on's `pin` setting in the variant. The body drawing's
  sensor parts name their add-on (as the chest sensor does) and take the port from it;
  `wiring.json` keeps the servos only (or is made from the drawing: open question 2).

Opened on its own (no robot chosen), the probe keeps the outline's sensors as now.

**The side column's Readings too.** Control's side column shows the mapping program's readings (raw
distance, battery, tilt), and nothing while the probe program runs. It shows the variant's sensors
by name instead, each with its last reading and what it means, from whichever program reports it
(added from proposal [0106](0106-the-stage-in-control-the-stop-and-the-link-tested.md)'s discussion).

## Why it's worth it

- Stage 8, *Talks to the Control Room* (`Software/stages.json`), asks on the probe that "every
  joint and sensor answers": a sensor that isn't listed can't, and is found wrong later, on the map
  or in a program.
- The tilt sensor is what the RoboNova's programs read to know it has fallen (`Owner-Safe-Start`,
  `Mapping-Robot`, with the add-on's thresholds): seeing its reading on the probe is the way to
  check those thresholds before a program trusts them.
- A sensor moved to another port is changed once, in the variant's settings, and the probe, the
  programs (`maker.py` reads the same pins) and the drawing all follow.

## What it would change

- `Software/addons.py` or `Software/robots.py`: a variant's sensors as above (the add-ons that give
  something sensed, with their pins, mounts, `program` read block and whether the simulator models
  them), for the summary or one route of its own.
- `serve.py` and the hosted copy: the list from the summary (`/api/robot`), and on the hosted copy
  the same from Python in the page (as the maker's files are).
- `js/wiring.js` and `js/bridge.js`: the sensors sent with the wiring; `js/tabs.js` stops sending
  `kit=`, `heading=` for the sensors (the demo still needs its stage for the servos it adds).
- `index.html` and `js/remote.js` (or `js/control.js`): the side column's Readings by sensor name.
- `Robot-Probe/probe.html`: the sensor rows, the readings by name and meaning, *not simulated* on
  the demo; `outlines.js`: a sensor placed by its add-on's mount.
- `Software/body.py` and `check_all.py`: a sensor part's port taken from (or checked against) its
  add-on's pin; each robot's `wiring.json` without sensors (the RoboNova's, the examples', the
  test robots' if they have them).
- Docs: the probe's README, the Control Room's README, `Product/Features.md`.

## How we'd know it works

- The RoboNova's Current variant on Sim: the probe lists all five sensors on AD0, 1, 2, 3 and 7,
  the MaxSonar with a reading, the other four *not simulated*.
- Its Stock variant: only the IR receiver, on AD7.
- A variant's sensor moved to another pin in its settings: the probe shows it on the new port, and
  the drawing and programs agree (a test in `test_robots.py` or the probe's own).
- A robot with no sensing add-ons: no sensors listed, and the outline's places aren't offered.
- On Real (the maintainer's): each sensor read on the RoboNova, the tilt sensor saying which way
  it's lying.

## Other ways

- **List the outline's places, and let each be set to an add-on by hand in the probe.** It's what
  the wiring does now; it keeps the ports in more than one place, and a sensor nobody sets stays
  missing.
- **List only what the simulator models, on Sim** (as now). It hides real parts from the one page
  meant to check them.

## Open questions

Answered by the maintainer on 2026-12-02 (1 to 3); 4 from the files the same day.

1. **Where a sensor without a spot goes on the drawing:** a list beside it (as proposed), or new
   spots on each outline for its mounts (`inside`, `head`, `chest`, `foot`...)? **Listed beside
   the drawing**, with its port and reading; never drawn somewhere made up.
2. **`wiring.json`:** keep it for the servos, or make it from the drawing (`body.wiring()`) and stop
   typing it at all? **Made from the drawing:** the servo channels said once, in the drawing.
3. **The IR receiver** is a sensor on an AD port, but what it gives is commands from the remote, not
   a reading: listed with the sensors (it uses a port), or apart, as an input? **With the sensors,
   marked as an input** (commands from the remote), its raw value shown.
4. **The other robots:** the examples' sensors come the same way; is there any robot whose
   sensors aren't add-ons yet (and so would vanish from the probe until they are)? **Yes, four:**
   the example car (four distance sensors), the example quadcopter (four distance sensors, a flow
   sensor and a camera) and both example humanoids (a chest sensor each) have sensors in their
   drawings that name no add-on. Each is linked to an add-on (a shared one, `Software/Addons/`)
   before the probe takes its sensors from them, or it would lose them. The RoboNova's one drawn
   sensor already names its add-on (`maxsonar-ez1`).

## The work

Accepted by the maintainer on 2026-12-02 ("add them in", with 0106), built on `fix/probe`.

- [x] **1. A variant's sensors, worked out:** (2026-12-02, PC-tested) `Software/robots.py` `Robot.sensors(variant)`: every fitted add-on
  with a pin, or that senses something (`SENSES`, moved here from `serve.py`), with its name, pin and AD port, what
  it gives, whether it's an input (gives nothing: the IR receiver), whether the simulator models it (its
  `simulate`), what its program block says a reading means, and its spot on the variant's drawing (a part naming
  it). In `serve.py`'s robot summary as `sensors`. A test in `Software/test_robots.py`. *Needs judgement.*
- [x] **2. The probe lists them:** (2026-12-02, PC-tested on Sim) the app sends them with the wiring (`js/wiring.js`); `js/tabs.js` stops
  sending the simulator's sensors (`kit`, `heading`) once it has them; `Robot-Probe/probe.html` lists each by
  name on its port (set in the variant's settings, not here), its reading with its meaning, *input* for one
  that gives commands, *not simulated* on the demo; a sensor with a spot is drawn there, the others listed
  beside the drawing. With no list (opened on its own, or the hosted copy's summary missing) the outline's
  sensors as now. *Needs judgement.*
- [x] **3. The side column's Readings by name:** (2026-12-02, PC-tested on Sim: a table under the readings) Control's side column lists the variant's sensors, each with
  the last reading the probe read on its port. *Needs judgement.*
- [x] **4. One place for a drawn sensor's port:** (2026-12-02: `sensor_port_problems`, every robot passes) `check_all.py` (`Software/robots.py` problems) holds a drawn
  sensor that names an add-on to that add-on's pin in the variant. *Settled.* Touches: `Software/robots.py`,
  `Software/test_robots.py`. Done when: a drawing whose sensor port differs from its add-on's pin is a problem,
  and every robot passes.
- [x] **5. `wiring.json` made from the drawing** (2026-12-02: `body.py --wiring`, checked exactly by `check_all.py`; the ✎ Robot
  dialog's and the probe's save go into the drawing (`serve.py` `_wiring_into_drawing`), the drawing editor's makes it again;
  listed as generated in each `robot.json`) (open question 2): a generator writing each robot's
  `wiring.json` from its drawing, servos only, `check_all.py` holding it up to date, the ✎ Robot dialog and the
  probe's own save following. *Needs judgement.*
- [x] **6. The examples' drawn sensors linked to add-ons** (2026-12-02: the maintainer chose *Stock has no sensors*: the
  sensors taken off the four examples' Stock drawings, as the simulator already ran them; the example car's Ok drawing
  keeps its scanner's sensor, now naming the scanner) (open question 4): the example car's, quadcopter's
  and both humanoids'. *Needs judgement* (which add-on each is), then the maintainer's look.
- [x] **7. The hosted copy too:** (2026-12-02: `maker-files.json`'s "sensors", proved by `maker_files.py --sandbox`; the
  page's Python works them out once it's ready) the same list worked out by the page's Python (as the program maker's files
  are, `maker_files.py`), so the probe and the side column show the variant's sensors without `serve.py`. Added
  2026-12-02 (the maintainer). *Needs judgement.*
- [x] **Done:** `Product/Features.md`, the probe's and the Control Room's READMEs, the robots' READMEs, the changelog
  (2026-12-02). An empty list now means no sensors: the probe says so, and never offers the outline's places.

## Discussion

- 2026-12-02: raised by the maintainer, looking at the RoboNova's probe: every servo listed, but
  one sensor (the front sonar), where its add-ons have five.
- 2026-12-02: the maintainer answered open questions 1 to 3 (above); 4 answered from the robots'
  drawings and wiring files.
- 2026-12-02: steps 5 to 7 built; step 6 by the maintainer's choice, *Stock has no sensors* (the examples' Stock drawings
  showed sensors their Stock variants never had: the simulator ran them without).
- 2026-12-02: accepted by the maintainer, with 0106, to build on `fix/probe` (pull request 3).
- 2026-12-02: the side column's Readings by name added (the maintainer, from the suggestions for
  Control that became 0106).

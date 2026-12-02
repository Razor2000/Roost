# 0094: The RoboNova's basic sensors, one add-on each

| | |
|---|---|
| **Status** | Done 2026-12-01 (accepted by the maintainer the same day; PC-tested) |
| **Opened** | 2026-11-29 |
| **Robots** | Humanoid/RoboNova1 (Current and gyros-head; Stock has none of them) |
| **Area** | Its add-ons (`Addons/`), `variants.json`, `robot.json`'s `model_includes`, `body-current.json`'s chest sensor; the shared rule in `Software/Addons/README.md` |
| **Issue** | (none yet) |

## The problem

The previous owner's LCD and four sensors are one add-on, **The LCD and sensors as found**
(`as-found-electronics`): the 2009 LCD, the tilt sensor (AD0), the LED pair (AD1, a homemade IR
distance sensor), the light sensor (AD2) and the MaxSonar (AD3). Which sensors are fitted is a
setting inside it (`sensors`), so:
- the Control Room shows one tag, *The LCD and sensors as found*, and never names the sensors or
  their ports;
- a sensor can't be taken off, moved to another port or swapped for another part the way any other
  add-on can;
- three of the five parts already have add-ons of their own (`tilt-sensor`, `maxsonar-ez1`, and the
  LCD's nearest, `lcd-backpack`), so the same part is described twice.

## The idea

**One add-on per part, each on the port it uses.** The bundle goes, and Current fits these in its place:

| Part | Add-on | Port | New or as now |
|---|---|---|---|
| The 2009 LCD (held off the robot, above it; not inside the torso, as the bundle says) | `lcd-backpack` | display | as now, with a new `on_robot` setting: `false` for Current (no weight on the robot, its current still from the robot's battery down the cable), `true` once it's fitted in the printed backpack (45 g, on the back) |
| Tilt sensor | `tilt-sensor` | AD0 | as now, with a pin setting; one axis wired, AD0 only |
| LED pair (homemade IR distance sensor) | `led-pair` (new) | AD1 | new; simulated as a short-range IR distance sensor (`Software/Addons/distance.json`, a short range, an estimate until measured) |
| Light sensor | `light-sensor` (new; `Addons/Light-Sensor/` has only a README) | AD2 | new |
| MaxSonar EZ1 (chest) | `maxsonar-ez1` | AD3 | as now, with a pin setting; the chest sensor on the drawing names it |

- **Each sensor names its pin** (`"pins"` with a setting for which AD port, defaulting to the one it
  was found on), so two sensors on one port are caught (proposal 0087's pin check). The IR receiver
  already works this way (AD7).
- **Each add-on's own weight counts**, not the bundle's 5 g and 9 mA a sensor: `tilt-sensor` 6 g and
  5 mA, `maxsonar-ez1` 4.3 g and 2 mA, the new LED pair and light sensor starting from the bundle's
  5 g and 9 mA, and the LCD no weight while it's off the robot (its current still counted). So
  Current's weight and current change a little, and `test_weights.py`'s expected numbers for it
  change with them. Each weight is still an estimate until it's weighed.
- **`robot.json`'s `model_includes`** lists the five in place of the bundle. gyros-head's `sensors`
  setting (tilt, LED pair, MaxSonar) becomes those three add-ons.
- **The bundle's folder stays** (Decision 0038: nothing deleted) with a line saying it was split, and
  `Docs/Previous-Owner-Robot.md` links the five.

## The rule, for every robot

**An add-on is one part, as individual as it can be:** one sensor, one display, one grip design.
Two parts are one add-on only when they can't be fitted apart (a sensor and the pan servo it rides
on, a launcher and its trigger servo). "Several of the same part" stays a list setting (two sonars,
angled; a grip on each hand). The rule goes in `Software/Addons/README.md` now, since it's how
add-ons are written, not a feature. This proposal is the RoboNova's catch-up to it.

## Why it's worth it

The Control Room shows each sensor and its port. Each sensor can be taken off, swapped or moved on
its own, and its stages redone for that sensor alone. The same part is written down once.

## What it would change

- New add-ons: `Addons/LED-Pair/` and an `addon.json` for `Addons/Light-Sensor/`. Each gets a
  README and, as everything wired does, an SVG of how it's wired.
- `lcd-backpack` (`Addons/LCD-Display/`) gets the `on_robot` setting (its weight and mount only when
  `true`), and its README the off-robot fitting.
- `tilt-sensor` and `maxsonar-ez1` get a pin setting.
- `Software/Addons/distance.json`: a short-range entry for the LED pair, if none fits.
- `variants.json` (Current, gyros-head), `robot.json` (`model_includes`), `body-current.json` (the
  chest sensor's `addon`), `Addons/As-Found-Electronics/` (marked split), `Addons/README.md`.
- Tests that name the bundle: `Software/test_robots.py`, `Software/test_body.py`,
  `Software/Mapping/test_fit.py`. The simulator's fits (`Software/Mapping/fits.json`, generated) are
  made again.
- **Safety:** none. Nothing on the robot changes, only how it's written down.

## How we'd know it works

PC-tested: `check_all.py` passes. Current's add-ons in the Control Room show the IR receiver, both
grips, the LCD (off the robot), four sensors and the Bluetooth module, each sensor with its port.
`test_weights.py` gives Current the sum of its add-ons' own weights, with no weight for the LCD.

## The work

Written 2026-12-01, while Discussing: nothing is built until the maintainer marks it Accepted. Every step
is PC-tested. Steps 1 and 2 change the shared add-on format, so they come first and in order (they
share files); steps 3 to 5 touch different files and can go together after them; step 6 joins them up
and stays with the assistant leading the work (it remakes the URDF, a generated file: never handed to
an agent); step 7 is the bookkeeping. Nothing here touches power, movement, the hazard log or a status word. The reruns it causes
are the maintainer's to start (Decision 0019).

- [x] **1. Pins from a setting** (the shared format). *Settled* (the word agreed 2026-12-01). Today an
  add-on's `"pins"` is a fixed list (the IR receiver's `["AD7"]`), but these sensors move: gyros-head has
  the tilt sensor on AD5, not AD0. `impact` `"pins_from": "pin"` takes the pin
  from the add-on's `pin` setting (`{"default": "AD0", "choices": ["AD0", ..., "AD7"]}`), or from each item's
  `pin` when `"per"` names a list (two MaxSonars, one pin each). `addons.impact()` fills `pins` from it,
  so the pin check that's there (`Software/ports.py`, proposal 0087) catches two on one port with no
  change. *Touches:* `Software/addons.py` (the format's notes, `impact()`, the file check),
  `Software/test_robots.py`. *Done when:* a test fits two add-ons whose settings put them on the same
  pin and the check names both; one moved by its setting passes.
- [x] **2. Off the robot** (the shared format). *Settled* (the word agreed 2026-12-01). The LCD is held
  above the robot, cabled to it: no weight, mount, `at`, `blocks` or `presses` on the robot, but its
  current and its port still count. `impact` `"off_robot_when": {"on_robot":
  false}`: when its settings match, `impact()` gives `mass_g` 0 and no mounts, blocks or presses, and
  keeps `power_ma`, `ports` and `gives`. *Touches:* `Software/addons.py`, `Simulation/physics/weights.py`
  (no weight, nothing pressed), `Software/test_robots.py`. *Done when:* a test fits an add-on both ways
  and only the on-robot one weighs anything or blocks a contact; its power is the same both ways.
- [x] **3. The LCD's add-on.** *Settled.* `lcd-backpack` gets
  `"on_robot": {"default": true, "about": "false: held off the robot, cabled to its display port"}` and
  step 2's key; its README a section on the off-robot fitting (the 2009 LCD held above the robot), with
  an SVG of how it's wired (the display port's three wires), as everything wired has. *Touches:*
  `Addons/LCD-Display/addon.json`, `Addons/LCD-Display/README.md`, a new SVG beside it. *Done when:*
  `check_all.py` passes and `addons.impact()` gives it 0 g with `on_robot` false.
- [x] **4. The sensors' add-ons.** *Settled.* `tilt-sensor` (default AD0)
  and `maxsonar-ez1` (each item's pin, default AD3) get the `pin` setting; new `led-pair`
  (`Addons/LED-Pair/`: 5 g, 9 mA, the bundle's guesses; one analog port, default AD1; gives distance;
  `simulate` the new `led-pair` model of step 5) and `light-sensor` (an `addon.json` for
  `Addons/Light-Sensor/`: 5 g, 9 mA; default AD2; gives a new word, `light`, added to the format's list
  of gives words in `Software/addons.py`; not simulated). Each new one gets its README and a wiring SVG (signal, 5 V,
  GND to its AD port). *Touches:* those four folders, and the gives words in `Software/addons.py` (after
  steps 1 and 2, which also change it). *Done when:* `check_all.py` passes and each add-on
  loads with its default pin.
- [x] **5. The LED pair's model.** *Settled.* `Software/sensors.json`: `"led-pair"`, a short-range IR
  ray, its numbers guessed from the Sharp GP2Y0A41's (4 to 30 cm) and marked as an estimate until it's
  measured. *Touches:* `Software/sensors.json`. *Done when:* `check_all.py` passes and the simulator
  builds a variant fitting `led-pair` with it.
- [x] **6. Current and gyros-head fit the five.** With the lead (it remakes the URDF). Current:
  `lcd-backpack` (`on_robot` false), `tilt-sensor`, `led-pair`, `light-sensor`, `maxsonar-ez1`, in place
  of the bundle; gyros-head: the tilt sensor on AD5, the LED pair and the MaxSonar, the LCD off the
  robot. `body-current.json`'s chest sensor names `maxsonar-ez1`. **The model weighs the four sensors
  only** (the maintainer, 2026-12-01): the torso's estimate in `robot.json` (580 g, "LCD, sensors" among
  what it holds) loses the LCD's 20 g, its mass note says so, and the URDF is made again
  (`Simulation/urdf/generate_urdf.py`; the URDF and meshes copied aside first). `model_includes`
  lists `tilt-sensor`, `led-pair`, `light-sensor` and `maxsonar-ez1` in place of the bundle. Current's
  weight then comes out as the sum of its add-ons' own (`test_weights.py`'s expected numbers changed to
  it, and the change said in the changelog). Then the tests that name the bundle (`Software/test_robots.py`,
  `Software/test_body.py`, `Software/Mapping/test_fit.py`) name the five, and `fits.json` is made again
  (`Software/Mapping/make_fits.py`). *Touches:* `variants.json`, `robot.json`, `body-current.json`, the
  tests above, `Simulation/physics/test_weights.py`, the URDF and meshes (generated),
  `Software/Mapping/fits.json` (generated). *Done when:* `check_all.py` passes but for the saved results (stale until Start); the
  Control Room lists Current's add-ons as "How we'd know it works" says.
- [x] **7. The rule and the records.** *Settled.* `Software/Addons/README.md` gets the rule (one part an
  add-on, as above). `Addons/As-Found-Electronics/` stays (Decision 0038) with a line saying it was split
  and into what; `Addons/README.md` and `Docs/Previous-Owner-Robot.md` link the five. The reruns
  scheduled (`batch.py schedule`, never run). *Touches:* those READMEs. *Done when:* `check_all.py
  --docs` passes.

**Built 2026-12-01, PC-tested.** Steps 1 to 5 and 7 by the settled-step agent, checked against each
done-test (default pins AD0 to AD3, the tilt sensor moved to AD5 by its setting; the LCD 0 g, 25 mA and its
port off the robot, 45 g on it; `test_robots.py` 150 of 150). Step 6: the torso 560 g, the URDF made again
(only the torso's mass and inertia changed; meshes kept), `model_includes` the four sensors, `fits.json` made
again. Found while doing it: the LED pair is simulated, so it needs a mount for its height. The maintainer
put the strip (LED pair and light sensor) on the **left shoulder**, and a humanoid's shoulders now hold **2**
each (`Software/Addons/mounts.json`), so gyros-head keeps its left gyro and the strip; `robot.json`'s
`mounts_at` gained both shoulders (estimates). Weights: Current's torso is 20 g lighter (the LCD off); Stock's
add-ons off weigh 0.7 g more than the old bundle (`test_weights.py`). Also found: the physics drew the LCD
backpack's box for any variant fitting it (now only on the robot, `physics.py`); Sim readiness now has every
sensing add-on of Current modelled; and the demo robot, whose mapping program reads only EZ1 and Sharp
sensors, refused Current and gyros-head for the LED pair: by the maintainer's choice it now runs a variant on
the sensors its program reads and names the rest (`Software/Links/transports/sim.py` `readable()`, the
Control Room's `not_read`). **Browser-checked 2026-12-01:** the RoboNova's Variants page lists Current's
add-ons (the grips, the LCD backpack, the tilt sensor, the LED pair, the light sensor, the MaxSonar and the
Bluetooth module, the IR receiver kept from Stock; 154.3 g of add-ons, the LCD weighing nothing), and its ✎
dialog ticks them with the LCD's `{"on_robot": false}`. Each sensor's port shows in its settings (default
pins as `{}`) and the variant's about line; a form showing the pin by name is 0080's settings form (group D,
not built). Found there: the ✎ dialog failed when the Variants page was opened directly (`js/project.js` read
the project page's robot, not the one passed in): fixed. The reruns were already queued (the RoboNova's arenas, physics and
player data), for the maintainer's Start.

## Open questions

None left: all nine answered by the maintainer on 2026-12-01 (in the Discussion).

## Discussion

- 2026-11-29: written at the maintainer's request (split the basic sensors into individual add-ons;
  add-ons as individual as possible).
- 2026-12-01: two open questions added (which weights win; the Bluetooth module back on Current).
- 2026-12-01, the maintainer's answers: **the tilt sensor** has one axis wired, on AD0 only. **The
  2009 LCD** isn't inside the torso: it's held off the robot, above it, so it's `lcd-backpack` with an
  `on_robot` setting, `false` now (no weight, its current still from the robot's battery), `true`
  once the designed backpack is fitted; no `lcd-2009`. **The LED pair** is simulated as a short-range
  IR distance sensor. **The add-ons' own weights win**, and `test_weights.py` changes with them.
  **The Bluetooth module** is on Current.
- 2026-12-01: the tilt sensor's sheet (photographed by the maintainer) confirms one axis on one AD
  port, 5 g, under 1 mA; `tilt-sensor`'s `addon.json` corrected to it (no variant fitted it, so no
  results changed). **The work** written (7 steps), at the maintainer's request; it raised four
  questions.
- 2026-12-01, the maintainer's answers to those: pins from a setting as `"pins_from": "pin"`; off the
  robot as `"off_robot_when": {"on_robot": false}`; the model weighs the four sensors only (the LCD's
  20 g out of the torso, the URDF made again), not `model_includes` with settings; the light sensor
  gives a new word, `light`. Steps 1 to 5 and 7 are now *Settled*; step 6 stays with the lead.
- 2026-12-01, the maintainer: accepted and started. While refitting, the LED pair's strip (with the light
  sensor) is on the left shoulder, and a humanoid's shoulder holds two things (gyros-head: a gyro and the strip).

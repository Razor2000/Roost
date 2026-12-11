# Add-ons: the generic ones

An **add-on** is a piece of hardware a robot can be fitted with, in one format
([`../addons.py`](../addons.py) says it all): what it is, the part, what it fits, its **settings**
(one add-on set up many ways: a distance sensor's list of sensors, each pointing its own way), and
its **impact**: weight and where it sits, power, the ports and channels it takes, the contacts it
rules out, what it gives (touch, distance, scan, heading, position, grip, ...: every type and gives word, and the
signs a variant shows its steps by, are in [`types.json`](types.json), proposal 0119), and how the simulator
models it. A robot's **variant** is the robot with some add-ons (a folder each in its `Variants/`); what a new
variant has to do again is worked out from their impact, and a big change (a controller, joints, stronger
or power add-on, a channel its moves use, or over 5% of its weight) starts every stage again
(proposal 0048, Decision 0033).

**One part, one add-on** (the maintainer, 2026-11-29): an add-on is as individual as it can be: one sensor,
one display, one grip design, each on the port it uses. Two parts are one add-on only when they can't be fitted
apart (a sensor on its pan servo, a launcher and its trigger). Several of the same part is a list setting (two
sonars, a grip on each hand), not several add-ons. A sensor names its port in a `pin` setting (`pins_from`), so
it can be moved and two on one port are caught; a part held off the robot has an `on_robot` setting
(`off_robot_when`): no weight or mount, its current still counted. The RoboNova's *LCD and sensors as found* was
split this way (its proposal 0094): the bundle's folder stays, marked split.

The add-ons here are **generic**: "a distance sensor", not a part number, with typical weights. The
demo robots are built from them, and a real robot may plan a variant with one before its part is
chosen (marked *part not chosen*, Sim only). **A real robot's own add-ons are real parts it can
take**, in its folder's `Addons/<Folder>/addon.json` (the RoboNova's:
[`../../Humanoid/RoboNova1/Addons/`](../../Humanoid/RoboNova1/Addons/README.md)).

| File | Add-on | Type | Gives |
|---|---|---|---|
| [`touch.json`](touch.json) | Bump switches, or feeling it through the motors | touch | touch |
| [`distance.json`](distance.json) | Distance sensors (sonar, IR, ToF), one or more, each pointing its own way | distance | distance |
| [`scanner.json`](scanner.json) | A distance sensor on a pan servo | scan | scan, distance |
| [`lidar.json`](lidar.json) | A LiDAR | scan | scan, distance |
| [`compass.json`](compass.json) | A compass or an IMU | heading | heading |
| [`position.json`](position.json) | A position fix from outside (UWB, beacons, a camera, GPS) | position | position |
| [`grip.json`](grip.json) | A gripper | grip | grip |
| [`display.json`](display.json) | A small display | display | display |
| [`link.json`](link.json) | Bluetooth or Wi-Fi (the Control Room drives over it) | link | wireless |
| [`battery.json`](battery.json) | A better battery pack | power | power |
| [`controller.json`](controller.json) | An on-board computer for its sensors | controller | onboard |
| [`joints.json`](joints.json) | More joints: a new robot, never in a variant | joints | |
| [`stronger.json`](stronger.json) | Stronger joints: better servos or motors on the same joints | stronger | |
| [`mounts.json`](mounts.json) | Not an add-on: the places on each kind's body that one part fills, and how many each holds (proposal 0087); read by `../body.py` | | |

Each add-on here says where it goes on each kind (`"mounts": {kind: {mount: count}}`, from 0087's
tables): a LiDAR on a humanoid's head, a car's roof, a hexapod's or a quadcopter's top. A kind it
isn't listed for takes no place (a position fix on an arm: the camera's over the desk, off the arm).
More joints and stronger joints take none. `mounts.json`'s `"heights"` say how high each mount sits,
as a share of the robot's height: a simulated sensor looks from there unless its add-on sets its own
height (proposal 0091). **Where its weight sits** (the physics, `../Simulation/physics/weights.py`): an add-on's own
`impact.at` (`{"link", "point"}`) if it has one, else its mount's place in the robot's `robot.json` `"mounts_at"`, with
`{"above_mount": [x, y, z]}` for only an offset above that point (the LiDAR's 2 cm over the head's); `own_link`,
`presses` and `recentred_by_moves` are the facts the move check reads (format: `../addons.py`). **Its channels by name**:
`channel_names` (`{"trigger": 16}`), so a robot's makers find one by name rather than typing its number, and
`never_grouped`, the channels never moved or rocked with the others whatever the variant (the dart launcher's trigger,
hazard G1): `addons.never_grouped()` of every add-on a robot has.
**The parts it brings to a drawing** (proposal 0049): `"parts"`, a list of parts as `body.json` has them but with no `parent` or `at` (a `name`, which may take an item's setting, `"{side} grip"`; a `type`; a joint's `axis`; a sensor's `points`, else its item's `direction_deg`; `"on"`: another of its parts it hangs from; `"when"`: only for items set so). Once, or once per item of its `per` list; joints take its channels in order, sensors their `port` or none (the probe finds it). A variant with no drawing of its own gets them composed onto the drawing it was made from, each at its mount's place (`mounts.json`'s `"drawn"`: the part it hangs from and its spot, front and side), by `../body.py` `drawing()`. Only add-ons on a servo channel or a sensor port the probe reads bring parts (the gyro, on the robot's balance, doesn't; nor a compass on I2C, a LiDAR on serial, a battery). **What a move needs is said by what an add-on gives**, never by its id (`weights.py`'s `validity`): the words are 
`touch, distance, scan, heading, position, tilt, grip, onboard, wireless, display, power, dart, hip_yaw` (a grip at a mount: 
`{"gives": "grip", "mount": "hand_l"}`). An add-on can need one too: a key of its `fits.needs` that is a gives word 
(the low ToF's `"onboard"`) must be given by another add-on of the variant; a key that is also a port kind
(`display`) is always a port need.

Checked by `Development/check_all.py` (the format, every variant's add-ons and settings) and tested
by [`../test_robots.py`](../test_robots.py). Status: PC-tested.

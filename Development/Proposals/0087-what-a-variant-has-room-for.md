# 0087: What a variant has room for, and its add-ons easy to change

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-11-28; built with 0080 and 0041: 0080's **The work**) |
| **Opened** | 2026-11-28 |
| **Robots** | Any (every robot and demo robot) |
| **Where** | On the PC |
| **Area** | Add-ons (`Software/addons.py`, `Software/Addons/`, each robot's `Addons/`); variants (`Software/robots.py`, each robot's `variants.json`); the Control Room's ✎ / ＋ New variant dialog (`js/project.js`), the Variants page, `serve.py`'s `/api/variant` |
| **Issue** | (none yet) |

Builds on [0048](0048-variants-from-add-ons.md) (variants from add-ons, their impact) and
[0052](0052-variant-management.md) (the ✎ dialog). Meets [0080](0080-the-controller-and-how-it-talks.md)
(the controller's ports, in its `robot.json`) and [0078](0078-a-robot-is-its-moves.md) (a body
change is a new robot; a variant only adds parts): see **What it would change**.

## The problem

When a variant is built, nothing checks properly that its add-ons **fit together**: that there are
enough servo channels, sensor inputs and serial ports for them, that two parts don't want the same
place on the body, and that the battery can feed them all. Writing down every pair that can't go
together would never be finished, and it would be wrong as soon as an add-on is added.

Some of this already exists. Each add-on says the ports it takes (`impact.ports`), each robot's
`variants.json` says how many it has (`"ports"`), and `robots.py` reports a variant whose add-ons
need more than that. But it has gaps:

1. **A port kind the robot doesn't list passes without a word** (`have is None` is skipped), so a
   typo, or a kind the robot hasn't got at all, is never caught.
2. **A servo channel can be taken twice.** An add-on's `channels` are only compared with the ones its
   moves use; two add-ons that both say channel 9 aren't caught.
3. **A new controller brings no ports.** The capacity is one number per robot, so a variant with an
   ESP32 or a Pi on board is checked against the old board's ports, and its new I²C and inputs aren't
   counted.
4. **Places on the body aren't counted.** A sonar and a LiDAR can't both sit on the head; nothing knows
   there is one head.
5. **Power has no limit.** `power_ma` is added up and never compared with what the battery gives.

And **changing a variant's add-ons is fiddly.** The ✎ dialog (0052) is a table of ticks, with each
add-on's settings typed as JSON (`{"sensors": [{"direction_deg": 30}]}`): easy to get wrong, with no
help on what each setting means or how far it can go. Nothing shows what's used and what's left
until **Check** fails. One add-on can be fitted only once (two separate grippers can't be). And
Stock, or a variant the move library or the simulator stands for, can't change its add-ons at all,
so trying one more part on means a new variant every time.

## The idea

### 1. Counting, not listing what can't go together

Every add-on says what it **takes**; the robot and its add-ons say what they **give**; a variant fits
when nothing is taken more than there is. Something only one part can have (the head, the chest
plate, the single serial port) is just a thing the robot has **one** of. No list of pairs: a new
add-on only has to say what it takes.

What's counted, each against its own budget:

| What | Taken by an add-on | Given by |
|---|---|---|
| **Ports** (analog_in, digital_in, i2c, uart, display, ...) | `impact.ports` (already) | the controller's ports, in its `robot.json` (0080's section, built together with this), plus any add-on that `provides` them |
| **Servo channels**, by number | `impact.channels` (already) | the controller's channels by number (the MR-C3024's 0 to 23), less the body's (`move_channels`); the free servo count is worked out from them, not typed |
| **Mounts** (places on the body) | `impact.mounts` (new) `{"head": 1}` | the robot's kind's shared list (`head`, `chest`, `back`, `hand_l`, `hand_r` for a humanoid), one of each unless its `robot.json` says otherwise, plus any of its own |
| **Current** (mA) | `impact.power_ma` (already) | the robot's `"power": {"supply_ma"}` (new, its stock pack's rating, apart from the controller); a power add-on's `provides.supply_ma` replaces it |

The new fields (the port format is 0080's, **The port format**, decided with the maintainer on
2026-11-28: a count per kind with optional pin names; built-in ports listed, never counted):

```jsonc
// an add-on (Software/addons.py says the format)
"impact": {
  "ports": {"analog_in": 1},                 // any free one of that kind
  "pins": ["AD3"],                           // new, optional: this pin (two on one pin are caught)
  "channels": [9],                           // already: the servo channels it takes
  "mounts": {"head": 1},                     // new: where it sits, from its kind's list
  "provides": {"ports": {"i2c": {"count": 2, "way": "both"}}}
                                             // new, a controller or a hub: its ports, written as a
                                             // controller's are (what each carries, how the PC reaches it)
                                             // (a battery: {"supply_ma": 4000}, in place of the robot's)
}

// a robot's robot.json
"controller": {                         // 0080's section
  "name": "Hitec MR-C3024",
  "channels": [0, 23],                  // new: its servo channels, first to last
  "ports": { ... }                      // 0080's: count, names, way, what each carries
},
"power": {"pack": "6 V NiMH", "supply_ma": 3000},   // new: the stock pack, not the board's
"mounts": {"backpack": 1}               // new, optional: places of its own beyond its kind's list,
                                        // or a count other than 1 ("hand_l": 0 on a robot without hands)
```

**The shared mount lists** are one file, `Software/Addons/mounts.json` (`{kind: [names]}`): a
humanoid's head, chest, back, hand_l, hand_r; a car's roof, bumper_front, bumper_rear; an arm's base
and wrist; and so on for each kind. The generic add-ons name mounts from it, and a robot made from an
example inherits it with everything else.

The rules (in `addons.py`, so the dialog and `check_all.py` use the same ones):

- **A port kind the controller hasn't got is "none"**, not "skip": "needs 1 can port; it has none".
- **Each servo channel once:** two add-ons on one channel, or one on a body channel, or one outside
  the controller's channels, is a problem naming them.
- **A controller's ports are added** (`provides`) before the add-ons that use them are counted, so a
  variant with the ESP32 head has the head's I²C.
- **Mounts:** "Sonar and LiDAR both want the head; it has 1". A mount the kind's list hasn't got,
  and the robot doesn't add, is a problem (a typo, or a place it hasn't got).
- **Current:** over the supply is a **warning**, not a problem (summed `power_ma` is a rough peak,
  not a steady draw; 0063 works out the real one): shown amber, the variant can still be saved.

There's no list of what can't go together, not even for rare clashes: counting comes first, and a
`"not_with"` field is added only when a real clash turns up that counting can't see (a compass beside a
motor, two IR sensors blinding each other).

### The mount lists, a first draft

Drafted 2026-11-28 from each kind's example drawing (`body.json`) and the real add-ons the RoboNova
and the Moveo have. **The rule for what's a mount:** a place on the outside that one part fills, so
two parts wanting it really can't both be there. Three things follow from it:

- **Small boards inside the body** (a Bluetooth module, a compass, a gyro, a tilt sensor) don't
  each get a mount: they share **`inside`**, a count of how many will fit (a guess, 2 or 3, until
  the robot says).
- **The battery has its own mount, `battery`, one of it**, which the stock pack fills already. A
  battery add-on is *in place of* the pack (it takes the place the pack leaves), so two battery
  add-ons clash, and one doesn't clash with the pack.
- **Something off the robot** (a camera over the workspace, beacons, the PC's radio) takes no mount.

Counts are 1 unless the table says otherwise. A count of more than 1 is for a place that holds a
few of the same thing side by side (a wrist with room for two small sensors).

**Humanoid** (seen from the front; the torso is the body):

| Mount | Count | Where | What goes there (the RoboNova's add-ons, then generic ones) |
|---|---|---|---|
| `head` | 1 | on top of the torso, where a head would be | the scanning head, the ESP32 sensor head; a LiDAR, a scanner |
| `chest` | 1 | the front of the torso | the MaxSonar, the IR distance sensor; a distance sensor, bump switches |
| `back` | 1 | the backpack | the LCD backpack, the LED voltmeter pod; a display, a controller board |
| `shoulder_l`, `shoulder_r` | 1 each | on top of each shoulder | the balance gyros |
| `hand_l`, `hand_r` | 1 each | the end of each forearm | the grip (one per hand: one add-on, both mounts), the dart launcher (right) |
| `low_front` | 1 | low on the front, the hips or shins | the low IR sensors (what the head looks over) |
| `inside` | 2 | inside the torso | Bluetooth, the compass, the tilt sensor, the as-found electronics |
| `battery` | 1 | the pack's place | the LiFePO4 pack |

**Car** (seen from above; the chassis is the body):

| Mount | Count | Where | What goes there |
|---|---|---|---|
| `roof` | 1 | on top, the highest point | a LiDAR, a scanner, a position tag or GPS |
| `bumper_front` | 1 | the front bumper | a gripper or pusher; a distance sensor or scanner there instead |
| `bumper_rear` | 1 | the rear bumper | a distance sensor, a tow hook |
| `side_l`, `side_r` | 1 each | each side | a side distance sensor |
| `deck` | 1 | the flat bed behind the cab | a controller board, a display |
| `underneath` | 1 | under the chassis | a line or flow sensor |
| `inside` | 2 | inside the body shell | a link, a compass |
| `battery` | 1 | the pack's place | a better pack |

**Arm** (seen from the side; the base is the body; fixed to a desk, run off mains, so no battery):

| Mount | Count | Where | What goes there |
|---|---|---|---|
| `tool` | 1 | the end of the arm | a gripper, or another tool in its place (a pen, a suction cup) |
| `wrist` | 3 | on the wrist, beside the tool | the Moveo's wrist IMU and wrist IR sensor; the gripper switch (3: the example arm's Ok fits a touch switch, a distance sensor and a compass there) |
| `base` | 2 | beside the base | a controller board, the power monitor, a display |
| `inside` | 1 | inside the base | a link |

**Hexapod** (seen from above; the body plate is the body):

| Mount | Count | Where | What goes there |
|---|---|---|---|
| `top` | 1 | the top plate, the highest point | a LiDAR, a scanner, a controller board |
| `front` | 1 | the front of the body | a gripper (mandibles), a distance sensor, a camera |
| `rear` | 1 | the back of the body | a distance sensor |
| `underneath` | 1 | under the body, between the legs | a line or flow sensor |
| `feet` | 6 | one at each foot | touch: a switch under each foot (`per` counts them) |
| `inside` | 2 | between the plates | a link, a compass, a display |
| `battery` | 1 | the pack's place | a better pack |

**Quadcopter** (seen from above; the frame is the body):

| Mount | Count | Where | What goes there |
|---|---|---|---|
| `top` | 1 | the top plate, above the stack | a LiDAR, a GPS mast |
| `underneath` | 2 | under the frame | a flow sensor (drawn), a gripper or payload hook, a camera gimbal |
| `front` | 2 | the front of the frame | a camera and a distance sensor (both drawn on the example) |
| `rear` | 1 | the back of the frame | a distance sensor |
| `side_l`, `side_r` | 1 each | each side | a side distance sensor |
| `stack` | 2 | the stack, with the flight controller | a companion computer, a telemetry radio |
| `battery` | 1 | the pack's place (strapped on top or below) | a bigger pack |

What the draft showed about the format:

- **A generic add-on's mount depends on the kind** (a LiDAR goes on a humanoid's head, a car's roof,
  a hexapod's top), so a generic add-on's `mounts` is by kind: `{"humanoid": {"head": 1}, "car":
  {"roof": 1}}`. A robot's own add-on names its mount directly.
- **One add-on can take several mounts** (the RoboNova's grip takes both hands), and `per` multiplies
  mounts like ports (a touch switch under each of six feet takes six of `feet`).
- **Parts already in the drawing take their places too** (the maintainer, 2026-11-28): a part in
  `body.json` gets an optional **`mount`** field (`"mount": "bumper_front"`), added to
  `Software/body.py`'s part keys and checked against its kind's list, and the check takes it off that
  mount's count by itself. The fact is written once, where the part is drawn, and the body drawing
  can show each mount and what's on it. Counts in `robot.json` stay only for a place the kind's list
  gets wrong for that robot.
- **Tried on the examples' variants as they are** (by hand, not by a program yet): the humanoids',
  the spider's and the quadcopter's Ok and Good fit (a scanner or LiDAR on the head or top, the
  compass inside, a controller on the back or in the stack, the grip on a hand, the front or
  underneath). The arm's fit with `wrist` at 3. The car's Good fits (a LiDAR on the roof, a gripper
  on the front bumper).
- **With the drawn parts counted** (the point above), three things don't fit yet and are fixed when
  it's built: the example car's Ok puts its scanner on the front bumper, where its drawing already
  has a distance sensor on a pan servo (the scanner goes on the roof, or takes the drawn one's place);
  the example quadcopter's drawing has a camera and a distance sensor both at the front, and its Good
  puts a gripper underneath beside the drawn flow sensor, so its `front` and `underneath` are 2 each;
  the example humanoids' drawn chest sensor fills `chest` (no variant of theirs adds one there).

### 2. What's left, shown while you choose

The ✎ / ＋ New variant dialog gets a **budget bar** at the top, worked out as you tick (from the same
rules, `GET /api/variant/fit`, a dry run of `/api/variant`):

```
Ports   servo 3/8   analog_in 2/8   uart 1/1 ●   i2c 0/4      Mounts  head 1/1 ●  chest 0/1
Current 820 / 3000 mA           Weight +95 g (6% — a big change: every stage again)
```

A full one is marked ●; one over is red, says which add-ons share it, and **Save** stays off until
it's fixed. An add-on that wouldn't fit any more (nothing left of what it takes) is greyed in the
list, its reason on hover ("needs the head: Sonar has it"), but can still be ticked to swap.

### 3. Changing a variant's add-ons, easily

The dialog's table becomes a list of **fitted add-ons** and a list to **add from**:

- **Add from a list, grouped by type** (touch, distance, scan, heading, ...), the robot's own parts
  first, a search box over them; **＋** fits one, with its defaults.
- **Each fitted add-on opens into a small form** made from its settings (`addons.py` already says
  each setting's default, min, max, choices and unit): a number box with its unit and range, a
  pick list for choices, and for a list setting (a distance sensor's sensors) a row per item with
  **＋ another** and **✕**. The JSON stays as a **Show the JSON** toggle, for anyone who wants it.
- **The same add-on more than once**, each with its own settings (two grippers, a sonar on each
  side), when its format allows it (a new `"many": true`; a list setting stays the usual way for
  "several of one sensor").
- **Remove** (✕) and **swap** (an add-on's **Swap for…** lists the ones of the same type that would
  fit in its place).
- **What it would redo** is shown under the budget bar as you go, not only on **Check**.
- **Stock and a variant the library or simulator stands for can change their add-ons too** (in place
  of 0052's rule that they keep them), with a **warning** at the top of the dialog naming what goes
  stale: its build in the move library (`build`), its simulator key's results (`sim`, the tables in
  `Software/Mapping/results/`), and, for Stock, every variant made from it that keeps its notes. On
  Save, those are marked out of date (`Software/Mapping/freshness.py`) and their experiments are
  **scheduled, not run** (Decision 0019): the dialog says to press Start. Their status words don't
  change by themselves; a robot-tested note stays robot-tested with its date, and says which add-ons
  it had then.

The Variants page shows each variant's budget in a small column (`uart 1/1, head 1/1`), so a full
one is seen at a glance.

## Why it's worth it

A variant that can't be built is caught when it's made, not on the bench. Adding a part stays one
file (what it takes), however many parts there are. And trying a sensor on a robot becomes a minute
in a dialog, not editing JSON, which helps every robot's **Use it** stages (each sensor is a variant)
and anyone with their own robot.

## What it would change

- **Shared or a robot's?** The rules, the format, the mount lists and the dialog are shared
  (`Software/addons.py`, `Software/robots.py`, `Software/Addons/mounts.json`, the Control Room). Each
  robot's numbers are its own: its controller's channels and ports and its `"power"` in its `robot.json`, any
  mounts of its own, and its add-ons' `mounts` and `provides`. The generic add-ons in
  `Software/Addons/` get mounts from the shared lists.
- **Built together with 0080, as one piece of work:** 0080 moves a controller's ports into its
  `robot.json`, with what each carries; this proposal counts them, so both land at once and the ports
  are written in one place from the start. `variants.json`'s `"ports"` goes (moved into each robot's
  controller section), and 0080's work gets this proposal's steps.
- **Overrules 0052 on one point:** 0052 keeps Stock's add-ons (and a build or sim variant's) fixed;
  here they can change, with a warning. 0052 has a dated line saying so; its rule stays until this is
  accepted.
- **With 0078:** a `body` add-on taking body channels makes a new robot, not a variant; the channel
  check here is what finds that.
- Files: `Software/addons.py` (format: `mounts`, `provides`, `many`, `not_with`; a `fit()` giving
  used, have and problems), `Software/Addons/mounts.json` (new), `Software/body.py` (a part's
  `mount`) and each robot's `body.json` (its drawn parts' mounts), `Software/robots.py` (its
  problems from `fit()`; the new file keys),
  `Software/Control-Room/js/project.js` (the dialog, perhaps its own `js/variantdialog.js`),
  `js/variants.js` (the column), `serve.py` and `openapi.json` (`/api/variant/fit`), every robot's
  `variants.json` and add-ons (their mounts and supply, guessed until measured), `Software/Addons/README.md`,
  `Product/Features.md`. No new page or tab (the dialog is 0052's).
- Decisions: 0033 (what a variant redoes) and 0038 (nothing deleted) are unchanged.
- **Safety:** no new hardware. The current warning helps the hazard log's power entries, but doesn't
  replace measuring.

## How we'd know it works

- `Software/test_robots.py`: a variant over a port, a channel taken twice, a port kind the robot
  hasn't got, two add-ons on one mount, a controller's `provides` making room, the current warning,
  an add-on fitted twice with `many`. Each gives the problem it should, and every robot's variants
  as they are still pass (or the ones that don't are listed and fixed).
- The Control Room's tests (`test_app.py`, a `.mjs` for the dialog): the budget bar counts as you
  tick, Save is off when over, the settings form round-trips the same JSON as typing it.
- PC-tested. Nothing on a robot.

## Other ways

- **A list of what can't go together:** what was asked to avoid; it grows with every pair of parts
  and is never complete.
- **Only the port check there is now:** catches the commonest case, misses mounts, channels and new
  controllers.
- **A full constraint solver** (one that suggests a set of add-ons that fits): more than is needed;
  counting with clear messages is enough for a person choosing.
- **Edit `variants.json` by hand with a JSON schema** for the editor's hints: helps in VS Code, not in
  the Control Room, and shows nothing about what's left.

## Open questions

Answered by the maintainer on 2026-11-28 (under **Discussion**); the text above says what was chosen.
Still open:

- **The mount lists' counts:** kept as drafted (the maintainer, 2026-11-28), marked as guesses in
  `mounts.json`: `inside` 2 on a humanoid, a car and a hexapod, 1 on an arm, the quadcopter's `stack`
  2; a robot's own count in its `robot.json` replaces them.

## The work

Built together with 0080, so the steps are one list, in
[0080's **The work**](0080-the-controller-and-how-it-talks.md#the-work-0080-and-0087-together-a-draft-2026-11-28),
each marked with the proposal it's from (this one's: A1, A4, A5, B1, B3, C1, D1 to D4, G1).

## Discussion

- 2026-11-28, the maintainer: when building a new variant there should be a check on how many servos,
  motors, sensors and other add-ons are attached or can be, without a full list of what's mutually
  exclusive; and the add-ons of a variant should be easy to edit.
- 2026-11-28, the maintainer, on the open questions:
  - **Mounts:** one shared list per kind (generic add-ons can name them; a robot can add its own).
  - **Current:** a warning only, not a problem.
  - **The supply:** a number for the robot (its stock pack); a battery add-on replaces it.
  - **Servo channels:** by number (the controller's channels less the body's), not a count.
  - **Stock and build or sim variants:** their add-ons can change, with a warning of what goes stale
    (overruling 0052's rule once accepted).
  - **`not_with`:** left out until a real clash turns up.
  - **With 0080:** built together, as one piece of work.
- 2026-11-28: the mount lists drafted for each kind (under **The idea**). The maintainer, on them:
  - **A drawn part's place:** a `mount` field on the part in `body.json`, taken off the count by
    itself (not a count lowered by hand in `robot.json`).
  - **The humanoid's `shoulder_l`, `shoulder_r` and `low_front`:** shared, in every humanoid's list
    (not the RoboNova's own).
- 2026-11-28, the maintainer, on the port format (0080's A1): a count per kind with optional pin
  names (an add-on may name its pin); channels in the controller; the supply apart, in the robot's
  `"power"`; built-in ports listed, not counted (the IR receiver is an add-on); `provides` written as a
  controller's ports are. The text above is changed to match.
- 2026-11-28: [0091](0091-the-simulation-built-from-the-add-ons.md) (Discussing) would take a sensor's height
  in the simulation from its mount here, once mounts are built.
- 2026-11-28, the maintainer: the `inside` counts kept as guesses until a robot says; Accepted, built with
  0080 and 0041 as phase 3.
- 2026-11-28, the maintainer (0080's step B3): a car's scanner on the roof; the example car's front bumper
  holds 2 (a gripper beside its drawn sensor); the RoboNova's compass on its back, away from the servos;
  one shoulder per balance gyro, by a side on each. Built the same day; the format gained `mounts_each`
  and mounts in `once`, since one add-on with a list can fill several places (the grip's hands) or one
  place whatever it lists (a bundle).

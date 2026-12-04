# 0111: The live view from the drawing, and where an add-on sits

| | |
|---|---|
| **Status** | Part A built 2026-12-04 on the maintainer's word (steps 1, 2a and 2b: the live view from the drawing for every kind, a side view and one from above in every drawing), PC-tested. Part B (where an add-on sits) is Discussing |
| **Opened** | 2026-12-04 |
| **Robots** | Any (the Spider and an arm gain most; the RoboNova's add-ons are the first to be placed) |
| **Area** | Control Room: the Probe's live view (`Software/Control-Room/Robot-Probe/probe.html`), a variant's add-ons and their fitting details (`Software/addons.py`, `Software/Addons/mounts.json`, `Software/body.py`) |
| **Issue** | (none yet) |

## The problem

Two questions from the maintainer, 2026-12-04, after the RoboNova's sensors were put on its live
view:

1. **"Is the live view dynamic: depending on which robot or variant, the drawing will change?
   (a spider with extra legs, an arm with extra joints.)"** It wasn't. The Probe drew one fixed
   picture for each kind of robot: a spider always had six legs of two joints, an arm always six
   joints. A variant with another joint, or another leg, was drawn without it. Only the humanoid
   followed its wiring a little (the RoboZak's hip yaws and pincers, added that day).
2. **"When I create or edit a variant, can I set the location an add-on is attached, in its
   fitting details, with off robot as the default for things that aren't known; in the future
   you shouldn't be able to attach an add-on without setting its location."** Today where an
   add-on sits is said in three places that don't have to agree: the mount its kind fills
   (`mounts.json`, the add-on's `"impact"`), the spot a part has on the variant's body drawing
   (`"at"`), and nothing at all for an add-on with neither. The RoboNova's tilt sensor, LED pair,
   light sensor, IR receiver and Bluetooth module were given spots by guess on 2026-12-04 because
   nothing had ever asked where they are.

## The idea

**A. The live view is drawn from the variant's body drawing.** The drawing already says
everything the picture needs: each part, what it hangs from, which way it turns and how far,
its channel or port, and where it is. The Model tab's Told view is drawn from it. The Probe's
live view becomes the same figure, in the Probe's own style:

1. Every part on a channel is a disc with its channel, blue while it holds, ringed when it's
   the one selected.
2. A joint turning across the view swings what hangs from it; one turning toward or away from
   you is a dial with its range and a needle; a motor has an arc for its speed.
3. Each sensor is a square where the drawing puts it, with its AD port and reading.
4. The key lists only the marks that robot's drawing has.

So a spider with eight legs, an arm with a seventh joint or a variant with a waist shows them,
with no code written for that robot. Opened on its own, with no robot from the Control Room,
the Probe keeps its kind's fixed picture.

**The humanoid was the exception until step 2b** (question 1, answered 2026-12-04: drawn from
its drawing like the others). What follows is how it stood before.

**The humanoid is the exception for now.** Its picture, drawn by hand, shows the front and a
side view. It follows its wiring, and names any joint its drawing has that the picture doesn't.
Every humanoid's drawing has a side view and a view from above since step 2a, so it can be
drawn from them like every other kind: which picture it keeps is question 1.

**B. Where an add-on sits is one of its fitting details.** When an add-on is fitted to a
variant, its fitting details gain **Where on the robot**:

1. The choices are the mounts its kind may fill on that robot (`mounts.json`: head, chest,
   back, a hand, ...), then **Off the robot**.
2. **Off the robot** is the default for an add-on whose place nobody has said. It is drawn
   nowhere, and listed under the live view as it is now ("Not on the drawing").
3. Choosing a mount puts its part on the variant's drawing at that mount's spot (the kind's
   outline has one for each), where it can then be dragged to the exact place in the drawing's
   editor. The mount and the spot can no longer disagree, because the spot starts from the
   mount.
4. **Later, a rule:** a variant can't be saved with an add-on fitted and no place chosen. Until
   then the checks warn. Off the robot stays a real choice after the rule too (a display on the
   bench, a remote in the hand): the rule is that it was chosen, not left.

## Why it's worth it

- A new robot's live view is right the day its drawing is, with nothing written for it. The
  Spider is next after the humanoids, and its legs aren't the example's.
- The live view and the Model tab stop being two pictures of the same robot that can differ.
- An add-on's place is asked once, where the person is already saying how it's fitted, and the
  weight, the simulated sensor's height and the drawing all read that one answer.

## What it would change

- `probe.html`: the live view (built for every kind but a humanoid, step 1).
- `js/wiring.js`: sends the Probe the variant's drawing (built).
- Each humanoid's body drawing: a second view, from the side (step 2).
- `addons.py`, `mounts.json`, the variant dialog's fitting details, `body.py`'s composed drawing,
  `robots.py`'s checks (part B).

## How we'd know it works

- A: the demo Spider with a fourth pair of legs added to its drawing shows eight legs in the
  live view, each joint moving when it's set; the key names only what's there. Same for an arm
  with one more joint.
- B: fitting the MaxSonar to a variant asks where; choosing *chest* draws it on the chest in
  the live view and the Model tab; an add-on left alone says Off the robot and is listed, not
  drawn; once the rule is on, saving a variant with a place left unset is refused, with the
  add-on named.

## Other ways

- **Keep a fixed picture for each kind and add cases** (as the RoboZak's hip yaws were). Each
  new robot would need code; this is what the question was about.
- **Show the Model tab's figure itself in the Probe** (the SVG). It has no channels, no held or
  selected marks and no readings, and the Probe's snapshot is taken from its canvas.
- **The 3D model as the live view.** Only robots with a URDF have one, and it can't be made for
  a robot whose sizes aren't measured yet, which is exactly when the Probe is used.
- **B: an exact spot only, no mount.** A spot says where it's drawn but not what it blocks (two
  add-ons on one chest); the mounts already answer that.

## Open questions

1. **The humanoid: its hand-drawn picture, or its drawing with a side view added?** **Answered**
   (the maintainer, 2026-12-04: "draw the humanoid from its drawing like the others"). Proposed:
   add the side view to the humanoids' drawings, draw the humanoid from it like every other
   kind, and drop the hand-drawn picture once the two look as clear. Until then both exist.
2. **A mount, or an exact spot, in the fitting details?** Proposed: the mount there (a short
   list a person can answer), the exact spot by dragging on the drawing afterwards.
3. **What does Off the robot mean for the rest?** Proposed: no weight on the model, no mount
   filled, no simulated sensor, still wired (its port is kept, since a part on the bench is
   still plugged in). The LCD's own `"on_robot"` setting would become this one.
4. **When does the rule start,** and for which robots? Proposed: a warning in the checks from
   the day part B is built; refused on save once every add-on of the real robots has a place
   (the RoboNova's five guessed spots checked against the robot first).
5. **An add-on with several parts** (a grip on each hand, the LED pair): one place each.
   Proposed: the fitting details ask once for each part, as the grips' *hands* setting does now.

## The work

- [x] **1. The live view from the drawing, every kind but a humanoid.** Done 2026-12-04,
  PC-tested (seen in the preview on the Spider inside the Control Room, and on the demo arm,
  car and quadcopter's drawings). `js/wiring.js` sends the Probe the variant's drawing
  (`/api/body`) when it's ready and when the robot, variant or summary changes; `probe.html`'s
  `drawFromBody` draws it and `keyFromBody` makes its key. A humanoid keeps its picture and
  names any joint its drawing has beyond it.
- [x] **2a. A side view and a view from above in every drawing.** Done 2026-12-04 (the
  maintainer: "add the side view and top down to all kinds drawings"), PC-tested. A drawing may
  have a third view (`body.py` `VIEWS`); the humanoids' are front, side, above, an arm's side,
  above, the others' above, side, on new outlines (`humanoid-above`, `arm-above`, `car-side`,
  `hexapod-side`, `quadcopter-side`). All 11 drawings have every part placed on each (the two
  RoboNova drawings gained their side view too); an add-on's part is placed on each by its
  mount (`mounts.json` `"side"`, `"above"`). The new spots are first placements by rule, not
  measured: a near and a far limb lie one over the other from the side, as the humanoids'
  already did, and a standing humanoid's limb joints lie close together from above. The Probe
  shows the other views small beside the main one (a humanoid: from above, under its side
  view); the drawing's editor switches between all of them; the Model tab draws each.
- [x] **2b. The humanoid from its drawing.** Done 2026-12-04 (the maintainer: "draw the
  humanoid from its drawing like the others"), PC-tested, seen in the preview on the RoboNova and
  the RoboZak. Its front view is the main one, with the side and the view from above small on
  the right. A joint is posed from its zero as its joint map says (the model's angle at 100 and
  which way it counts), so the RoboNova's standing pose shows as it stands, not as every joint
  at its centre. An add-on's part that is neither a joint nor a sensor is a violet square with
  its name. The hand-drawn picture stays only for the Probe opened on its own, with no drawing.
  What it had that the drawing's figure doesn't: a limb drawn shorter as it swings toward you,
  and a distance sensor's beam in the side view.
- [ ] **3. Part B's design settled** (questions 2 to 5). *The maintainer's.*
- [ ] **4. Where on the robot, in the fitting details,** with Off the robot the default; the
  drawing composed from it; the checks warn. *Needs judgement.*
- [ ] **5. The rule:** no save with a place unset. After the real robots' add-ons are placed.

## Discussion

- 2026-12-04, the maintainer: "yes write it and do the first change discussed". Taken as part
  A (the live view following the robot), the first of the two changes talked about; part B is
  written here and not built.
- Step 1 changes what the demo car, spider, quadcopter and arm look like in the Probe inside
  the Control Room: the old fixed pictures drew a car's wheels turning and a propeller's disc
  spinning; the drawing's figure shows the steering as a joint and each motor's speed as an
  arc. The fixed pictures are still what the Probe shows opened on its own.

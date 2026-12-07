# 0108: The camera at Zero, and the joints' places measured from photos

| | |
|---|---|
| **Status** | Discussing (written 2026-12-03 at the maintainer's request; not accepted, nothing built) |
| **Opened** | 2026-12-03 |
| **Robots** | Any with a body drawing (the RoboNova first: stage 4 is its next on the real robot) |
| **Area** | Control Room: the Probe (`Robot-Probe/probe.html`, its camera view), the Measure dialog (`js/measure.js`); the body drawing (`Software/body.py`: a joint's place) |
| **Issue** | (none yet) |

## The problem

Two things at stage 4, *Zero*, both found on the RoboNova on 2026-12-03:

- **Trimming by eye has nothing to be judged against.** The zero pose over the link (proposal
  [0107](0107-get-it-working-over-the-link.md), C1) hangs the robot in its T pose and lets each
  joint be trimmed a unit at a time. Whether a leg is straight or an arm level is then the
  person's eye alone, with the robot in their hands.
- **A new robot's drawing has the demo robot's joints, not its own.** A robot starts from an
  example (the demo humanoid), and stage 4 asks for "its joints' lengths". One length a joint
  can't say where the RoboNova's joints really are: its hips are wider apart, its shoulders sit
  differently, its knee isn't midway. A URDF would say it all, but a robot at stage 4 doesn't
  normally have one. Only a part on the body can carry an exact place today (`offset_mm`, which
  the RoboNova's hip rolls have, from the manual's drawing).

## The idea

One piece of work serves both: **the camera's picture with the drawing laid over it, to a known
scale.**

**1. The drawing over the camera, in the zero pose.** The Probe already has a camera view. At the
zero pose it draws the body drawing's skeleton in the pose (a line a limb, a dot a joint) over the
picture. The person drags and scales it to sit on the robot's body; each limb's line then shows
where straight and level are, and a joint is trimmed until its limb lies on its line. Nothing is
measured by the software here: it's a ruler for the eye.

**2. A scale.** A ruler (or anything of known length) in the picture: its two ends are clicked and
its length typed. From then on a distance in the picture is a distance in millimetres, for things
in the ruler's plane.

**3. The joints' places from a photo.** With the robot held true in its T pose and the scale set,
the person drags each of the drawing's joints onto its servo's axis in the picture (or clicks
them in turn, the drawing saying which is next). Each joint's place from its parent, across and
up, is written to the drawing in millimetres. A second photo from the side gives forward. A left
joint may be taken as its right one's mirror, as the Measure dialog does for lengths.

**4. The same, typed.** The Measure dialog's joint rows take three numbers (across, forward, up)
where they take one length now, for someone with callipers and no camera.

The result is a measured skeleton: the joint tree with each joint's real place. It's what a
URDF's joint origins are made from when one is wanted (stage 13), without needing one at stage 4.

## Why it's worth it

- The zeros are what every later stage stands on; a way to see "straight" makes them repeatable,
  and filmable.
- A robot made from an example becomes its own shape at the first point it can be measured truly
  (its joints at their zeros), with a photo and a ruler, not a CAD model.
- The camera, the overlay and the scale are built once and used twice.

## What it would change

- **Shared or a robot's?** All shared (`Software/`): nothing here is the RoboNova's alone.
- **The body drawing:** a joint's place from its parent, in millimetres, for any joint (today
  `offset_mm` is only a part on the body's; a joint further out has `length_mm`). Either
  `offset_mm` is allowed on every joint, its length then following from it, or the length stays
  and the place is added beside it. `body.py`'s checks, the simulator's use of lengths and the
  drawing's views would follow whichever is chosen.
- **Stage 4's list:** its "joints' lengths" row becomes "its joints' places", done from the photo
  or typed; the gate (`size`: documented) is met by either.
- **Earlier choices it touches:** proposal [0061](0061-get-it-working-step-by-step.md) (what each
  stage measures: lengths at stage 2, moved to stage 4 on 2026-12-03); Decision 0039 (each
  variant's drawing a full copy: a place measured on one variant is offered to the others with
  the same value, as lengths are).
- **Safety** (`../Hazard-Log.md`): none new; the robot is already held in its zero pose by 0107.

## How we'd know it works

- **PC-tested:** the scale (two points and a length give millimetres a pixel); a joint's place
  from its and its parent's points in the picture; the mirror; the drawing's checks with a place
  on any joint (`test_measure.mjs`, the body's tests).
- **On Sim:** the overlay over a still picture of the demo robot, dragged to fit, a joint's place
  read back the same as the drawing's.
- **Robot-tested** when the maintainer trims the RoboNova's zeros against the overlay and its
  joints' places are written from a photo, and a length checked with a ruler agrees.

## Other ways

- **The Control Room measures the angles itself,** from coloured markers on the joints. It would
  check the zeros without the eye, but needs markers stuck on, good light and a camera square to
  the robot. Later, on top of this.
- **A grid or a printed outline behind the robot,** no software. Cheap and it works for the zero
  pose; it measures nothing.
- **Import a URDF or the maker's CAD.** Exact where one exists; most robots at stage 4 have
  neither.
- **Leave it as lengths.** Nothing to build; the model keeps the demo robot's proportions.

## Open questions

For the maintainer:

- **Where a joint's place is kept:** `offset_mm` on every joint (one field, the length then
  worked out), or a place beside the length?
- **One photo or two:** is across-and-up from the front enough to begin with, forward left as the
  example's until a side photo is taken?
- **How it's held for the photo:** in the hands, as at Zero, or hung from a stand so both hands
  are free for the mouse? (A stand would also make the trimming easier.)
- **Lens error:** a phone or webcam close to a robot bends straight lines at the picture's edges.
  Is "keep the robot in the middle, the camera a metre or more away" enough, or does it need
  correcting?

## The work

Not started: for when it's accepted.

- [ ] **1. The overlay at the zero pose:** the drawing's skeleton in the pose over the Probe's
  camera view, dragged and scaled to fit. *Needs judgement.*
- [ ] **2. The scale:** two points and a length.
- [ ] **3. A joint's place in the drawing** (`body.py`, its checks, what reads lengths).
  *Needs judgement* (the open question above).
- [ ] **4. The joints' places from the picture,** and typed in the Measure dialog; stage 4's row.
- [ ] **5. On the robot:** the RoboNova's zeros trimmed against it, its joints' places measured.
  *The maintainer's.*
- [ ] **6. Done:** `Product/Features.md`, `Product/Site-Map.md`, the changelog.

## Discussion

- 2026-12-03, the maintainer: with every servo at 100 there's nothing to trim against; the
  RoboNova's own software worked to the T pose; a camera might be where the Control Room helps.
  The joints' lengths are hard to enter because the demo robot's drawing differs from the
  RoboNova in exact joint position: a way to enter something more exact, without the full URDF
  that wouldn't normally exist at this point. It must hang free at Zero, not lie on a table, to
  be sure everything is truly in line.

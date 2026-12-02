# Dart launcher (previous owner's mod, fitted to your robot)

A servo-operated, spring-loaded launcher for **rigid blue printed darts** (two are in the robot's
case: `Media/Private/003.mp4`), fitted to the **right arm in place of the gripper thumb**. Confirmed fitted on 2026-11-09; photographed the same day
(`Media\3919.jpg` to `3922.jpg`).

## What the photos show

The dart launcher is a **custom 3D-printed unit**. It has the grainy black finish and perforated holes of
SLS-printed nylon (Shapeways-style "black strong and flexible", which was popular around 2009).
It holds three things:

| Part | What it is | Evidence |
|---|---|---|
| **Barrel** | Perforated tube, about **95 mm long and 10 mm across** (measured against the tape in 3920, 2026-11-15; earlier notes said 15 mm and foam darts, which was wrong). Too narrow for foam darts: it takes the blue printed darts. | 3919, 3920 (tape measure) |
| **Darts** | Two **rigid blue printed darts** (not foam): a flat round head about 22 mm across with a thin dark pad on its face, a shaft about 8 mm thick stepping down to about 7 mm, a cross collar a little past the step, about 70 mm long overall. **All sizes estimated** from the video, scaled so the thin shaft fits the barrel: measure one (below). How it loads is a guess: thin end into the muzzle against the spring, up to the collar, head out. | `Media/Private/003.mp4` (best near the end), `002.mp4` |
| **Trigger servo** | A **Futaba S3115 micro servo** (28.5 × 13 × 33.8 mm), not a Hitec, with a Futaba white/red/black lead. Its horn sits beside the barrel, so it's almost certainly the catch that holds and releases the dart. | 3921 (label readable), 3922 |
| **Aiming sensor** | A **Sharp infrared distance sensor** (GP2D12 / GP2Y0A21 type, 44.5 mm wide, two lenses, white 3-pin JST plug) mounted on the dart launcher on the side away from the hand, looking along the barrel. Range about 10-80 cm. | 3920, 3921, 3922 (circuit board on the back) |

Also visible:
- A ⏻ power-symbol emblem moulded into the dart launcher body.
- A cross-hair cap on the far side of the pivot.

**How it mounts:** the grip servo's horn faces forward and the dart launcher sits on the **front of the right hand**. With the arm raised forward to aim, the dart launcher rides **on top of** the forearm. A printed U-bracket clamps onto the **Hitec grip servo's output horn** (the
round plate with three screws in 3920) and onto its idler on the other side (the cross-hair cap in
3922). It replaces the grip's thumb. The whole dart launcher therefore **pivots on the right grip
servo**.

## How it works (photos + the owner's program)

| Channel | Part | Code | What it does |
|---|---|---|---|
| **15** (G6C #4) | Right grip servo (HSR-8498HB inside the rubber grip shell) | `dart_aim` | Swings the whole dart launcher to aim it: 101 → 171 → 44 → 112 |
| **16** (G6C #5) | Futaba S3115 on the dart launcher | `dart_load` | Two positions only, **100 = "unloaded"** and **160 = "loaded"**. Each call switches to the other, so moving it from loaded fires the dart. |
| AD port not known | Sharp IR sensor on the dart launcher | none in the dart launcher code | The program reads only two distance sensors: AD3 "centre" (the chest MaxSonar) and AD1 "offset". The robot also has a homemade LED-pair distance sensor on the shoulder, so either it or this Sharp is AD1, and the other isn't read by this program. |

- **Remote key 3:** switches the dart launcher between loaded and unloaded.
- **Remote key 1:** raises the right arm, aims with ch 15, switches ch 16 (fires if loaded), then stands.
  In the owner's program it switches ch 16 either way, so pressing 1 with the dart launcher unloaded
  *loads* it. `..\..\Programs\current\Owner-Safe-Start.bas` fixes this: key 1 only fires when the dart launcher
  is loaded, and it locks out the handstand and tumbles so the dart launcher isn't landed on.
- **Other moves:** in the owner's program, 139 move lines (sit, punches, attacks, get-ups and
  more) set ch 16 to 100, so once the dart launcher is powered they would fire it. Those are factory
  values for a channel the stock robot doesn't use. `Owner-Safe-Start.bas` leaves ch 16 alone in
  all of them; only `dart_load` moves it.

**Firing:** the dart is **spring loaded** (confirmed). Ch 16's horn is very likely the catch: going by the program, 160 holds the spring cocked ("loaded") and 100 lets it go. To check which way is which safely, take the dart out and move only ch 16 slowly in roboBASIC's *Servo Motor Real-time control* window.

**Note on power:** the S3115 is a standard analogue servo rated 4.8-6 V, so it's fine on the
RoboNova's 6 V servo supply. It isn't an HMI servo, so roboBASIC can drive it but can't read its
position back.

**Safety:** the darts are **hard plastic**, not foam: **never** point it at a person or an animal,
and wear eye protection when testing it. Treat it as loaded until you've checked.

## The model (2026-11-15)

`Humanoid/RoboNova1/3D-Models/RoboNova-Block-Model/RoboNova.scad`: `rn_dart_launcher` (the barrel now 10 mm across,
7.5 mm bore) and a new `rn_dart` (the blue dart; `part = "dart"` draws it alone), drawn loaded
when `dart_loaded = true`. Renders: `robonova_blue_dart.png`, `robonova_dart_loaded.png`. The
model viewer (*Probe → Robot model*) has a **dart loaded** tick box.

**The simulations carry it empty** (the URDF's `R_dart` mesh has no dart in it), because a dart
goes in only to fire it, and loaded, its head hangs about **22 mm above the floor** with the arms
down (60 mm empty): in the physics it touched the floor when the robot leaned and propped it
up, which would make moves look safer than they are. Its weight is still counted (the
launcher's 106 g in its add-on file (`addon.json`) includes a dart, the worst case). With that weight the balance
check's results don't change (margins move by 1 mm at most). **Carry it empty; load it only
to fire.**

**To make it exact, measure one dart** (calipers): overall length; the head's diameter and
thickness; both shaft diameters and where the step is; the collar (across, thick, where); its
weight; and the barrel's inside diameter. Then set the `rn_dart_*` numbers in `RoboNova.scad`,
run `Software/Simulation/urdf/generate_urdf.py`, and check the dart slides in the barrel.

## Searched online (2026-11-09): no match found

There's no record of a commercial RoboNova dart launcher. Searches of RoboSavvy, Trossen, RobotShop
community, Make, Hackaday, and Hitec/Multiplex/Bauer Independents accessory listings found only:
- the grippers (Hitec #138080, Bauer RN-1 grippers, "Hand of Bob")
- dart launchers on other robots

The photos confirm it's a **one-off, home-designed print**.

## Side and channels

The dart launcher is on the **front of the right** hand. That matches the owner's program and Hitec's standard wiring: channels 15 and 16 are in the G6C group, the right arm, and `dart_aim` raises the right shoulder (ch 12).

The robot model (`3D-Models\RoboNova-Block-Model\RoboNova.scad`) shows it there. The throne
(`3D-Models\Chair\Chair.scad`), the robot's standard start position, has no room for it: the robot sits
with a grip on each hand, so the dart launcher comes off (back to the right grip) first.


## Warning: the factory program releases the dart launcher at start-up

`Software\roboBasic\Overall-Template-v272-fixed.bas` (and the original CD1 template) switch on all 24
servo channels, then `standard_pose` sends the right-arm group to `100, 30, 80, 100, 100, 100`.
That moves **ch 15** (the dart launcher's aim) to its centre and **ch 16** (the trigger catch) to **100,
the "unloaded" (released) position**. If the dart launcher is cocked when the robot is switched on, expect
it to **fire** during start-up, and to fire again whenever a move returns to the standing pose.
Unload it before running the factory program, or edit `standard_pose` to leave ch 16 alone (put
`,,` in its place: `MOVE G6C, 100,  30,  80, 100, , 100`).

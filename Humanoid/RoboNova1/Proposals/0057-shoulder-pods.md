# 0057: Shoulder pods: printed homes beside the head for the gyros and the Bluetooth module

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-25 |
| **Robots** | Humanoid/RoboNova1 |
| **Area** | The robot's add-ons and its 3D models; variants (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

## The problem

The head-pan joint (`../Addons/Spare-Bracket-Joints/`, build 1) puts a servo in the middle of
the chest under the head, where the Bluetooth module sits today (`../Media/002.jpg`). That
module needs a new home, and so do the two gyros planned for the gyros-head variant
(`../Addons/Gyro/`, about 26 × 27 × 11 mm and 10 g each). Today the shoulders carry the light
sensor and the LED-pair distance sensor on tape and Velcro (`../Media/3924.jpg`). Nothing up
there is fixed properly, and nothing has a place drawn for it.

## The idea

Two 3D-printed **shoulder pods**, one either side of the head, screwed to the top body frame
(HR1B-0007), so they come off with it:

- **Left pod:** gyro 1, and the light sensor in a window facing up.
- **Right pod:** gyro 3, and the Bluetooth module (27 × 27 × 14 mm) with its antenna kept out of
  the metal.
- **The LED-pair distance sensor** in the front of one pod, looking forward, or left where it is.
- Each pod a tray and a snap-on lid, the leads leaving through a notch at the back, down past the
  top frame's windows to the controller.
- An OpenSCAD design in `../3D-Models/Shoulder-Pods/`, every size a parameter, like the LCD
  backpack (`../3D-Models/LCD-Backpack/`).

**The room** (*estimates*, from the block model): the chest top is about 95 mm wide. A turning
head needs a circle about 50 mm across (its 35 mm square's corners swing about 25 mm from the
centre), which leaves a strip roughly 20-25 mm wide on each side, out to about 48 mm from the
centre. That's above the shoulder servos and inboard of the shoulder horns, where the arms swing.
A gyro (26-27 mm) needs the full strip, or overhangs it a little toward the shoulder.

## Why it's worth it

The gyros are for steadier walking (Its moves, stage 6, and on). The Bluetooth module carries the
Control Room's link (`../Addons/Bluetooth/`). The pods give the gyros the place Hitec and the
forum builds used (flat on the shoulders, rigid with the body), and free the middle of the chest
for the head pan, the first joint worth adding for mapping.

## What it would change

- **The robot's folder only:** `../3D-Models/Shoulder-Pods/` (design, STLs, renders, README),
  the pods as an add-on of their own (`../Addons/Shoulder-Pods/addon.json`, their weight and where they sit),
  and notes in `../Addons/Gyro/`, `../Addons/Bluetooth/` and the spare-bracket head pan.
- **No shared software.**
- **Safety:** no power or moving parts of their own, but they sit beside a turning head and above
  swinging arms. Check `../../../Development/Hazard-Log.md` (M10, pinch points and collisions).
- **Weight:** perhaps 40-50 g in all, at the top of the robot, on top of the head pan's 60 g. The
  balance checks see it once a variant has the add-on.

## How we'd know it works

- PC-tested: the design renders, its STLs are made, and the balance checks run with its weight
  (the move library shows each move's verdict with the pods).
- Robot-tested (the maintainer's): the pods fitted, the head turned by hand through its range
  with the servo off, the arms through hands-up, the handstand and the get-ups, with nothing
  touching. The gyros read steadily with the robot still, and the Bluetooth link works with the
  chest closed.

## Other ways

- **Everything in the chest, as now:** no room once the head-pan servo is in the middle.
- **On the back, with the LCD backpack:** fine for the Bluetooth module, but the gyros belong on
  the body's frame near the shoulders, and the back is the LCD's.
- **Tape and Velcro, as now:** works until a fall; nothing's in a known place for the model.

## Open questions

- The real room beside the head: measure the top frame, the head's turning circle and the front
  cover's shoulder humps (they rise about 6 mm above the top frame) on the robot.
- Fixing: through the top frame's existing small holes, or under the heads of its ten PH/T 2.6×4
  screws?
- Which gyros: the two GWS PG-03 assumed, the KRG-1 the manual's gyro commands name, or an HG-R01? Their size and
  how they must face (`../Addons/Gyro/`).
- Should the light sensor and the LED-pair sensor go in the pods, or are they retired once the
  head carries a better sensor?
- Does the Bluetooth module's antenna lead reach from a pod to where it works best?

## Discussion

- 2026-11-25, Claude: written at the maintainer's request, after the head pan's move into the
  middle of the chest. The LCD stays on its backpack (0015); the compass gets its own proposal
  (0058).
- 2026-11-27, Claude: the compass bridge (0058, `../3D-Models/Compass-Mount/`) now stands on
  the back cover's two raised corners, with its feet on the cover's top screws (about 39 mm
  either side of the head's axis) and its legs 7 mm inboard of them. That's the back end of each
  pod's strip. So the pods must stop short of the cover's corners, or carry the bridge's feet
  themselves. The maintainer asked whether pods and bridge should be one structure. A
  suggestion: keep them separate parts, drawn in one file so they fit together, since a fall
  that breaks one then doesn't take the other, and either can change alone. Still to settle
  when the room is measured.

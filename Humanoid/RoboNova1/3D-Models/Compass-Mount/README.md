# Compass mount

**Status (2026-11-27): designed, not printed.** A printed bridge that holds the CMPS14 compass
(`../../Addons/Compass-CMPS03/`) behind the head, away from the servos' motor magnets
(proposal [0058](../../Proposals/0058-compass-mount.md)).

It stands on the **back cover's top**, held by the cover's own two **PH/T 2×26 mm screws**
(manual p.49), which now go through the bridge's feet, then the cover, into the top plate's
back corners as before. Two legs rise just inboard of the screws, and a beam joins them **above
the head's top**, so the head turns freely underneath. The compass sits in the middle of the beam:
between the two shoulder servos and above the head-pan servo, as far from all three as the back
allows. The bridge is fixed to the body, so the heading needs no pan correction.

![The bridge on the back cover, behind the head](assembly.png)

*Orange: the bridge. Green: the CMPS14 board, with its six pins (gold) in their black holder.
Dark grey: the back cover's two raised corners, with the screw heads (light grey) in the feet.
Tan: the head, a 35 mm block from the block model, not its real shape. Not to scale with the
real robot: the robot's sizes are estimates.*

| File | What |
|---|---|
| `Compass-Mount.scad` | The design, every size a parameter (OpenSCAD Customizer) |
| `Compass-Mount-bridge.stl` | The bridge: 88 mm wide, the beam 38 mm above the feet, the board 53 mm above them (print standing on its feet, no supports) |

![The bridge as it prints](print-layout.png)

*Blue: the outside of the part. Orange: the inside faces of the seat and the screw holes.*

**One piece, no supports:** a 45° corbel under each end of the beam leaves 38 mm to bridge
between them, which PLA and PETG bridge cleanly with the part-cooling fan on. A 45° flare under
the seat carries it out from the 7 mm beam to its 28 mm depth, so every layer sits on the one
below. That's why the seat stands 10.7 mm above the beam's underside.

**The feet:** each has a 2.4 mm hole for the screw and a counterbore for its head, leaving
1.2 mm of plastic under it. So **the stock 26 mm screws still reach**, with 1.2 mm less thread
in the frame. If that feels loose, use 2×28 or 2×30 mm screws. Each leg stands 7 mm inboard of
its screw, so a screwdriver reaches the screw from straight above.

**The seat:** the board (18.5 × 24.5 mm, from the CMPS14 datasheet) sits on two 3 mm standoffs,
which leave room for the solder joints underneath. It's held by two **M2 × 6 mm screws** cut
into 1.8 mm pilot holes. Low walls go round three sides. The front is open for the pins: the
pin edge is the end the board's arrow points to, so it faces the robot's front. The lead's plugs
stand up from it.

**Weight:** about 6-8 g in PLA at 20% infill (an estimate: weigh it). That's within the estimate
already in the scanning head's (`../../Addons/Head-Pan-Tilt/addon.json`: head pan servo, IR sensor and
compass), so the move library doesn't change.

## Before printing: measure

The robot's sizes in the design are **estimates**: the screws' spacing comes from the manual's
photo, and the head's height from the block model. With the back cover on, using calipers or a
ruler, then set them in the Customizer and export the STL again (`part = "bridge"`):

- **`screw_sp`** (78 mm): the two top screws of the back cover, centre to centre.
- **`head_up`** (30 mm): the head's top above the cover's top at the screws. The beam sits
  `clear` (8 mm) above that: the corbels hang 10 mm below the beam near the legs, so the gap
  is bigger than the head alone needs. Turn the head by hand through its whole range: nothing on it may
  stand higher at any angle, such as the eyes or an ear.
- **The legs** stand at `screw_sp / 2 - leg_in` (32 mm) from the middle. They must be outside
  the head's turning circle with room to spare: measure from the head's turning axis to its
  furthest corner, seen from above. If that's more than about 28 mm, make `leg_in` smaller.
- **The feet:** the flat at each screw on the cover's top (`foot_w` × `foot_d`, 11 × 10 mm), and
  the screw head's diameter (`head_d` is 4.6 mm, a little more than the head).
- **The board:** check yours is 18.5 × 24.5 mm and the holes match (`hole_a`, `hole_b`).

## Fitting it

- **Print:** PETG or PLA, 0.2 mm layers, 3 walls, standing on its feet, **no supports**, with the
  part-cooling fan on full for the bridge. If the beam's underside sags, make `corbel` longer
  (a shorter bridge) and `clear` as much bigger.
- **The board:** pins forward, two M2 × 6 screws into the standoffs, snug, not tight. Use brass
  or nylon screws if you have them: steel ones are slightly magnetic, close to the
  magnetometer. Then the lead (`../../Addons/Compass-CMPS03/`, "Wiring the CMPS14").
- **On the robot:** take out the back cover's two top screws, set the bridge on the cover's
  top with the seat's open side toward the head, and put the screws back through the feet.
  Tighten gently: they cut into the frame. The board must be **level** with the robot standing:
  check it with a phone's level app on the seat.
- **The lead** runs down a leg and the back cover to the controller's top-left header. Tie it
  to a leg, clear of the head and the arms.
- **Safety:** the bridge is now the highest point of the robot's back, so a fall backwards lands
  on it. Print it in PLA (it snaps rather than bending the cover). Check it doesn't catch the
  arms as they swing up and back.
- **Test** (0058's "How we'd know it works"): with the servos on and holding, turn the robot
  through a full circle and log the bearing against a phone compass. Then do a walk on the spot
  and see how much the bearing moves.

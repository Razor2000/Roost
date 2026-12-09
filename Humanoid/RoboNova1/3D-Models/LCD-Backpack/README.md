# LCD backpack

**Status (2026-11-25): designed, not printed.** Screw and clip fixings added 2026-11-25. A removable case for the robot's 16×2 serial
LCD, on its back plate, screen facing out. Rebuild step 2 (the lcd variant) in
[`Humanoid/RoboNova1/Mission/Strip-And-Rebuild.md`](../../Mission/Strip-And-Rebuild.md).

![The backpack on a ghost of the back plate](assembly.png)

| File | What |
|---|---|
| `LCD-Backpack.scad` | The design, every size a parameter at the top (OpenSCAD Customizer) |
| `LCD-Backpack-tray.stl` | Part 1: the tray, for clips (print base down) |
| `LCD-Backpack-tray-screws.stl` | Part 1 instead, for screws: four lugs, no tongues or ledges |
| `LCD-Backpack-bezel.stl` | Part 2: the bezel with the window (print face down) |
| `LCD-Backpack-plate.stl` | Part 3, for clips only: the plate that stays screwed to the back cover |
| `assembly.png`, `assembly-screws.png`, `print-layout.png` | Renders: fitted with clips, fitted with screws, and laid out to print (clips) |

**Size:** 84.8 × 40.8 mm; 25.9 mm deep off the back plate (95 × 54 mm) with clips, 23.9 mm
with screws. About 45 g with the LCD, and 5 g more for the plate (estimates: weigh it).

## How it's fixed on

The design has a `fixing` setting (OpenSCAD Customizer): **clips** (the default), **screws**
or **strap**. Clips and screws both use the same **four screw points** on the robot's back
cover (HR1C-0002):

- **The bottom two are the cover's own screws:** two PH/M 2.6×4 through the bottom of the cover
  into the back frame (manual p.49). Swap them for **PH/M 2.6×6** (clips: through the plate) or
  **2.6×8** (screws: through a lug), so nothing new is drilled there.
- **The top two are new:** drill two 2 mm pilot holes in the cover, 4 mm below its top edge,
  in line with the bottom screws, for **PH/T 2.6×6** self-tapping screws. Keep clear of the
  controller behind it, and of the tilt sensor glued inside the cover (`Media/3925.jpg`).

**Clips (no tools once it's fitted):** the plate is screwed to those four points and stays on.
The case has two tongues on its top edge and two ledges on its bottom wall; the plate has two
keepers at the top and two springy hooks at the bottom.
1. **On:** tilt the case, slide its tongues up under the keepers, then press the bottom flat:
   the hooks flex out and snap over the ledges.
2. **Off:** pull the two hooks' finger tabs outward (down) and swing the bottom of the case
   out, then slide it down off the keepers.

The hooks hold the bottom in and the keepers the top; the case can't slide down because its
ledges sit against the hooks. Print the plate in **PETG** if you can: PLA hooks are stiffer and
may crack after many clicks (make `hook_t` 1.4 mm for PLA).

**Screws:** the case's four lugs go straight onto the four screw points. Steadier, but taking
it off means four screws.

**Strap:** neither, as before: a hook-and-loop strap or reclosable fastener pads (below).

![Fitted with screws](assembly-screws.png)

## Before printing: measure

The defaults are SparkFun's 16×2 serial LCD (SerLCD v2.5: 80 × 36 mm board, M2.5 holes
75 × 31 mm apart, metal bezel 71.5 × 24.5 mm) and the block model's back plate. With
calipers, check on yours: the board, the hole spacing, the metal bezel's size and height off
the board (`bezel_t`), and the depth of the serial board behind it (`back_depth`). **On the
back cover:** how far apart its two bottom screws are (`screw_dx`, 60 mm assumed) and how high
above its bottom edge (`screw_bot`, 4 mm assumed), and the cover's height (`plate_h`). Then set
them in the Customizer and export the STLs again (`part = "tray"`, `"bezel"` and, for clips,
`"plate"`; with `fixing = "screws"` for the screw tray).

![Both parts laid out to print](print-layout.png)

## Fitting it

- **Hardware:** 4 × M2.5 × 16 mm screws (through the bezel and the LCD board into the tray's
  standoffs; or 3.2 mm heat-set inserts in the standoffs). Then, to fix it on: 2 × PH/M 2.6×6
  (clips) or 2.6×8 (screws) for the cover's bottom screws, and 2 × PH/T 2.6×6 for the top; or
  a 20 mm hook-and-loop strap, or two strips of reclosable fastener (3M Dual Lock) in the
  base's recesses.
- **The strap** (if used) goes through the two slots in the base and round the torso, under the arms.
  **The lead** (3-wire) leaves through the notch at the bottom, down to the LCD port.
- **Contrast:** a small screwdriver through the hole in the base reaches the SerLCD's trimmer.
- **Print:** PETG or PLA, 0.2 mm layers, 3 walls, no supports.

## What it changes for the moves

The add-on `lcd-backpack` (`Addons/LCD-Display/addon.json`: what it blocks and presses) works it out for every
library move, in each variant that fits it (`Software/Simulation/physics/weights.py`). The Control Room's Move
library shows it per variant:

- **Not with the backpack on:** the four tumbles, which roll over it with their momentum.
- **Lying on its back, and getting up from it, are fine:** in the physics simulation
  (`Simulation/physics/`) `backward_standup` gets up on every variant (then called builds) with the
  backpack, pressing it against the floor with 8-11 N (about 1 kg). The move library shows
  those moves as valid with a warning. A sideways roll that wouldn't touch it at all was
  searched for (256 settings) and doesn't work on this robot.
- **Balance** (the balance check with the backpack's weight vs stock, the balance check with the extra weight): `left_turn`
  gets worse (marginal → dips outside the feet between poses), `walk_confident` gets
  marginal; `fast_arms2` and `rapid_armout` get better. Momentum isn't in the check.

## Instead of the LCD

The data the LCD shows (stage, battery, last command) also goes out over Bluetooth to the web
app, bigger and logged. The LCD's job is to be readable on camera without a PC.

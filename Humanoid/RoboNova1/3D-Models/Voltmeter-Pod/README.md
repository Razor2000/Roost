# Voltmeter pod

**Status (2026-11-14): designed, not printed.** A holder for the on-robot voltmeter that was
bought: the **0.28" two-wire LED voltmeter**, 2.5–30 V, about 23 × 15 × 10 mm
(`Humanoid/RoboNova1/Addons/Battery-LiFePO4/README.md`, item 13b). It shows the battery's volts live on the
robot; with the voltage tables in `Humanoid/RoboNova1/Software/roboBasic/README.md`, the volts tell you the
charge left.

![The pod with the meter in it](assembly.png)

| File | What |
|---|---|
| `Voltmeter-Pod.scad` | The design, every size a parameter (OpenSCAD Customizer) |
| `Voltmeter-Pod-pod.stl` | The pod: the meter slides in from behind, against a lip with a window (print face down) |
| `Voltmeter-Pod-cap.stl` | The cap: presses in behind the meter; a slot lets the wires out; a recess for a fastener pad on its back (print flat) |

**Size:** 26.8 × 18.8 mm face, 15.7 mm deep; about 8 g with the meter (an estimate).

![Both parts laid out to print](print-layout.png)

## Before printing: measure

Sellers' sizes vary by a millimetre or two. With calipers: the meter board's width and height
(`m_w`, `m_h`), the depth from the display's front to the back of the board with its solder
joints (`m_d`), and the digits' window (`win_w`, `win_h`, and `win_dx` if they aren't
centred). Then export the two STLs again (`part = "pod"`, then `"cap"`). The cap is a press
fit: if it's loose, a drop of glue; if it's tight, set `fit` to 0.4.

## Fitting it

- **Where:** on the side wall of the LCD backpack (41 × 24 mm, `../LCD-Backpack/`), so it
  comes off with it, or on the back cover. A reclosable fastener pad (3M Dual Lock) or
  double-sided foam tape on the cap's back.
- **Wiring:** its two wires go into the robot lead: **red to +, after the fuse**, black to −
  (the same as lead 6 in the battery add-on's README). It runs from the voltage it measures.
- **Storage:** it draws a few mA whenever it's connected, so unplug the pack when the robot is
  stored.
- **In the move library:** add-on `voltmeter-pod` (`Addons/Voltmeter-Pod/addon.json`),
  in every variant that fits it (its weight is too small to change any move's balance); its add-on file is `Addons/Voltmeter-Pod/addon.json`.

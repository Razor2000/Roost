# RoboNova-1 block model

`RoboNova.scad`: a servo-level OpenSCAD model of the robot. Every servo is drawn with its
controller channel number, plus this robot's gripper (ch 9) and dart launcher (ch 15 aim,
ch 16 trigger). Use it for checking fit (the throne in `..\Chair\` is built round it),
identifying servos, and as the base for a simulation model.

![The model](robonova_model.png)

Sizes come from the Hitec manual's scale drawing and photos (re-checked 2026-11-11). The
front-to-back sizes are still estimates: **[MEASURING.md](MEASURING.md)** lists what to
measure on the real robot, with a diagram, and what changed when the model was checked
against the manual.

## Posing it

Open it in OpenSCAD and press **F5**. The Customizer panel (Window → Customizer) has:

- **Pose, both sides together:** hip, knee, shoulder, roll, elbow, hip roll, ankle roll,
  grip, dart launcher aim, recline. The ankle pitch keeps the feet flat on its own.
- **`channel_override`:** move single channels on top of that, as `[[channel, degrees], ...]`.
  For example `[[21, 45], [20, 60]]` lifts the right thigh and bends the right knee.
- **Display:** x-ray armour, channel labels, highlight one channel.

Angles are degrees from the model's straight standing pose:

| Joint | Channels (L / R) | + direction |
|---|---|---|
| Hip pitch | 3 / 21 | thigh forward |
| Knee | 2 / 20 | shin back |
| Ankle pitch | 1 / 19 | toes up |
| Hip roll | 4 / 22 | leg out to the side |
| Ankle roll | 0 / 18 | foot tilts the same way as hip roll + (use −hip roll to keep the foot flat) |
| Shoulder pitch | 6 / 12 | arm forward |
| Shoulder roll | 7 / 13 | arm out to the side |
| Elbow | 8 / 14 | forearm in toward the body |
| Grip thumb | 9 (left) | opens |
| Dart launcher aim | 15 (right) | barrel swings outward |

These are the model's directions. How roboBASIC numbers map onto them (100 = centre;
the knee, for example, is bent 85 deg at 100) is in
`..\..\Simulation\moves\joint_map.csv`, which the move converter there uses to
pose this model from any routine in a `.bas` program.

From another file:

```openscad
use <RoboNova.scad>
robonova(hip, knee, shoulder, elbow, roll, recline);   // shared angles (what the throne uses)
a = rn_set(rn_pose(), [[21, 30]]);                      // 24 angles, one per channel
robonova_ch(a);
$rn_right_hand = "grip";   // fit other hands ("grip", "dart", "stock"): the throne sets a grip on each
```

## Exporting for simulation (URDF groundwork)

The model is a tree of 19 **links** (body parts) joined by 18 **joints** (one per servo
channel). Each link is drawn in its own frame, so it can be exported on its own:

1. Customizer → **Export for simulation** → `part` = a link name (e.g. `R_thigh`), and turn
   **labels** off. `bracket_part` = `"brackets"` draws only its gold pieces, `"body"` only the
   rest (the URDF generator exports both, so the viewer can colour brackets apart from servos;
   every `color()` goes through the `paint()` module for this).
2. **F6**, then **File → Export → STL**. Repeat for each link.
3. Tick **`joint_list`** and press F5: the console prints one CSV line per joint (name,
   channel, parent, child, position in mm, axis, limits) for a URDF generator.

Links: `torso`; per side `hip`, `thigh`, `shin`, `ankle`, `foot`, `shoulder`, `upper_arm`,
`forearm`; plus `L_thumb` and `R_dart` (with the blue dart in it when `dart_loaded`; the URDF
uses it empty; `part = "dart"` draws the dart alone). Every link frame sits on its joint's axis and is
parallel to the robot's frame (x right, y forward, z up). Joint limits are placeholders
(±90°, the servo's 180° from manual p.11) until the zero points are known.

You don't need to do this by hand: `..\..\Software\Simulation\urdf\generate_urdf.py` runs
OpenSCAD to export every link and read the joint table, then writes the URDF. Still to do:
the `.bas` move converter. See `..\..\Software\Simulation\README.md`.

## Images

`robonova_*.png` are renders of the model (front, back, side, close-ups of the hips, ankle,
grip and dart launcher). They were regenerated after the 2026-11-11 manual check.
`robonova_blue_dart.png` (the dart alone) and `robonova_dart_loaded.png` (the launcher with it in,
the barrel corrected to 10 mm) were added on 2026-11-15; the older close-ups still show the
15 mm barrel.

# Measuring the real robot

The model's sizes were re-checked against the Hitec manual on 2026-11-11 (see the table
below). The manual has a **scale back view** (p.10) but **no scale side view**, so
front-to-back sizes are still estimates. A ruler on the real robot settles them.

![Where to measure](measuring-diagram.svg)

**How:** stand the robot straight with the servos off and the arms hanging, on a flat table.
Measure between **shaft centres** (the screw in the middle of each horn) with a ruler or
calipers, to the nearest millimetre. Write the number in the "Yours" column, then put it in
the function named in `RoboNova.scad`.

## Checklist

| | Measure | Model function | Model now | Source of "model now" | Yours |
|---|---|---|---|---|---|
| A | Left to right hip-pitch shaft (leg centres) | `rn_hip_x()` = A ÷ 2 (set via `rn_leg_gap()`, `rn_leg_w()`) | 54 (27 each side) | drawing 54.4 | |
| B | Left to right shoulder-roll shaft | `rn_arm_x()` = B ÷ 2 | 144 (72) | drawing 143.6 | |
| C | Across both hips, over the horns | `rn_hip_block_w()` | 104 | drawing 104 | |
| D | Foot width | `rn_foot_w()` | 63 | drawing 64, photo 63 | |
| E | Gap between the knees | `rn_leg_gap()` | 7 | p.67 says ≈ 8; drawing 4.7 | |
| F | Outer edge to outer edge of both feet | `rn_foot_x_out()` = F ÷ 2 − A ÷ 2 − D ÷ 2 | 131 | drawing 131 | |
| G | Hip-roll shaft above the hip-pitch shaft | `rn_hip_roll_z()` | 40 | drawing 39.7 | |
| H | Hip-pitch to knee shaft (thigh) | `rn_thigh_len()` | 56 | drawing 56.4 | |
| J | Knee to ankle-pitch shaft (shin) | `rn_shin_len()` | 46 | drawing 46.4 | |
| K | Ankle-pitch shaft to the table | `rn_ankle_to_sole()` | 51.5 | drawing 51.3 | |
| L | Shoulder-pitch shaft above the hip-pitch shaft | `rn_shoulder_z()` and `rn_roll_drop()` | 123.5 (roll 103.5) | roll axis: drawing 103.6; pitch: 20 above it, measured | 20 (pitch to roll shaft, 2026-11-26) |
| M | Foot length | `rn_foot_l()` | 100 | the robot's overall depth, measured | 100 (overall depth, 2026-11-27) |
| N | Ankle shaft to the toe | `rn_foot_fwd()` = N − M ÷ 2 | 59.5 | **EST** | |
| P | Leg depth, front to back (at the knee bracket) | `rn_leg_front()`, `rn_leg_back()` = P ÷ 2 | 23 | servo 20 + plates, **EST** | |
| Q | Shoulder-roll shaft to elbow shaft | `rn_upper_arm_len()` − `rn_roll_drop()` | 46.5 | drawing 46.2-46.7 | |
| R | Elbow shaft to fingertip, gripper hand | `rn_grip_len()` | 100 | photos, **EST** | |
| R | Elbow shaft to grip-servo shaft | `rn_grip_drop(side)` | left 42, right 62 | measured | left 42, right 62 (2026-11-26) |
| | Chest depth behind the hip axis (back plate) | `rn_chest_back()` | 30 | p.66, **EST** | |
| | Chest front ahead of the hip axis | `rn_chest_front()` | 60 | p.66, **EST** | |

**P matters most:** with the robot seated, it sets how far the thigh sits above the seat
(`rn_seat_drop()`), and so the throne's seat height.

### Weigh (kitchen scale, grams)

| Part | Model / sim | Yours |
|---|---|---|
| Whole robot with battery and dart launcher | URDF masses | |
| Battery | | |
| Dart launcher with its micro servo | | |
| One blue dart | about 6 (estimate) | |

### The dart and the barrel (calipers, mm)

| What | Model | Yours |
|---|---|---|
| Dart: overall length | 70.5 (`rn_dart_total()`), **EST** | |
| Head: diameter / thickness (with its pad) | 22 / 6.5, **EST** | |
| Shaft by the head: diameter / length | 8.3 / 25, **EST** | |
| Thin shaft: diameter / length | 7 / 39, **EST** | |
| Cross collar: across / thick / how far past the step | 12.7 / 4 / 5, **EST** | |
| Barrel: outside / inside diameter / length | 10 / 7.5 / 95 (tape photo), **EST** | |
| One HSR-8498HB servo | 55 (manual p.11) | — |

## What changed when checked against the manual (2026-11-11)

| Value | Before | Now | Why |
|---|---|---|---|
| Leg pitch servos | lying flat, bodies running back | **standing upright**, sticker face forward | p.10 drawing, p.22 (thigh servos on the knee bracket), p.25 front photo, p.66 back photo |
| Leg depth / seat drop | 43 / 31.5 | 23 / 11.5 | follows from upright servos (20 mm deep) |
| Thigh | 50 | 56 | drawing: two 40 mm servos end to end |
| Shin | 37 | 46 | drawing |
| Ankle to sole | 60 | 51.5 | drawing |
| Ankle bracket cross plate | 27.5 below the ankle shaft | 17 | drawing |
| Leg centres (hip x) | 29 | 27 | drawing |
| Feet outward of the legs | 5 | 7 | drawing (68 mm c-c kept) |
| Hip block width | 108 | 104 | drawing |
| Arm position (roll shaft) | 87 | 72 | drawing: roll and elbow horns show in the back view |
| Shoulder-pitch shaft height | 105 | 110.5 | roll shaft at 103.6 (drawing) + 7 EST |
| Upper arm (pitch to elbow) | 47 | 53.5 | drawing (roll to elbow 46.5) |
| Forearm, stock hand | 84 | 88.5 | drawing |
| Arm width | 25 | 23 | drawing |
| Chest width / top | 98 / 120 | 95 / 117 | drawing |
| Waist width | 76 | 74 | drawing |
| Head top | 152 | 151 | drawing |
| Servo stall torque | (7.4 kg·cm in the simulation notes) | 10 kg·cm at 6 V | manual p.11 |

The drawing was measured at 10.2 px/mm on a 6300 px render of manual sheet 6. At that
scale the whole robot is 306 mm tall (Hitec's spec: 12 in, 305 mm), the foot 64 mm and the
chest 95 mm. Expect about ±1.5 mm from the drawing and ±5% if its scale is off.

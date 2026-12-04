# 0004: The library's moves on the robot, and why it fell

| | |
|---|---|
| **Status** | Accepted |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the robot") |
| **Robots** | Humanoid/RoboNova1 |
| **Where** | On the robot |
| **Area** | Moves and programs (`../../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (the rules are the shared ones:
`../../../Development/Proposals/README.md`, "How a proposal goes").

## The work

- [ ] **First, the library's moves: every one is new to the robot** (designed on the model,
  Decision 0027, with a standing pose at knees 45°). Compile `Zero-Check.bas` and check the
  standing pose with the robot held, then `Power-Test.bas` (on the spot: poses, bow, shoulder
  rolls, get-ups) with the robot on a towel, hand on the switch. The get-ups and rolls were tuned
  in the physics simulation only, and need a mat; the back get-up rolls over onto the front, so
  it can't be used with the dart launcher fitted.
- [ ] **Find out why the robot fell in the power test** (2026-11-19, with the earlier moves):
  during a walk, then backwards with its arms up, a pose the balance check passes with 50 mm to
  spare for the build as found, so the model and the robot disagree. The supply held 5.97-5.98 V,
  so it isn't a brown-out. Suspects, in order: the zero points (Getting-Started step 18); the
  2009 add-ons' weight, the dart launcher's above all (Part A strips them); the supply leads
  tugging; the surface. Run the calibration on the battery. `Power-Test.bas` no longer walks.
  Film the watt meter close up (`Humanoid/RoboNova1/Mission/Power-Test.md`).
- [ ] **Take the dart launcher off for these tests:** it hits the body when the robot sits
  (hazard G2), and no check catches that yet.
- `jump_forward` (key J) falls in every physics run: try it held, on a mat, if at all.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19: moved from `Development/Proposals/` into this robot's folder, which now holds its
  proposals (the shared list keeps only the software's). Its number stays.
- 2026-12-02: `Power-Test.bas` run on the robot by the maintainer, filmed (two takes from the camera page,
  the watt meter by phone). It stood leaning well back (the same way it fell on 2026-11-19), which points at
  the zero points again; in its bow (`bow_pose`: hip pitch to 175) its body went level, stayed there about
  20 s and it fell forward, though the balance check passes that pose with 48 mm to spare. The meter:
  about 1.2 A, later about 0.85 A, at 5.97-5.98 V, peak 25.7 W. The power test now lies down
  (`Mission/Power-Test.md`); `Zero-Check.bas`, held, comes before anything that stands.

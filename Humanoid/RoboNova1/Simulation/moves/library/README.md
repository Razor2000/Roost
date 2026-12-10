# Move library

Built from `design_moves.py, and the owner's moves from Simulation/moves/library/source/Owner-Safe-Start-2026-11-12.bas` by `build_library.py`; edit `moves.json`, then run `gen_bas.py`. How it works: `../../README.md`.

**Status:** *simulated* = passes the balance check; *needs review* = the check flagged it (see `../report.md`); *robot-tested* = run on the real robot (set it by hand in `moves.json`, with the date in `robot_tested`).

| Move | Keys / callers | From | Ends in | Floor | Dart trigger | Check | Status | Time |
|---|---|---|---|---|---|---|---|---|
| `standard_pose` | Calibration-Simple.bas, Calibration.bas, Mapping-Robot.bas, Power-Test.bas, Routines.bas, Zero-Check.bas | project | standard |  |  | OK +50 mm | simulated | 0.0 s |
| `bow_pose` | Calibration.bas, Power-Test.bas, Routines.bas | project | own pose |  |  | OK +48 mm | simulated | 1.5 s |
| `hans_up` | Calibration.bas, Power-Test.bas, Routines.bas | project | own pose |  |  | OK +48 mm | simulated | 2.6 s |
| `sit_down_pose` | Calibration-Simple.bas, Calibration.bas, Power-Test.bas, Routines.bas, Zero-Check.bas | project | own pose |  |  | OK +46 mm | simulated | 0.6 s |
| `sit_hans_up` | nothing (not called) | project | own pose |  |  | OK +44 mm | simulated | 1.8 s |
| `foot_up` | nothing (not called) | project | standard |  |  | OK +19 mm | simulated | 2.9 s |
| `body_move` | nothing (not called) | project | standard |  |  | OK +45 mm | simulated | 4.5 s |
| `wing_move` | nothing (not called) | project | standard |  |  | OK +49 mm | simulated | 2.5 s |
| `right_shoot` | nothing (not called) | project | standard |  |  | OK +19 mm | simulated | 1.1 s |
| `left_shoot` | nothing (not called) | project | standard |  |  | OK +20 mm | simulated | 1.1 s |
| `left_forward` | nothing (not called) | project | own pose |  |  | OK +42 mm | simulated | 1.4 s |
| `right_forward` | nothing (not called) | project | own pose |  |  | OK +38 mm | simulated | 1.4 s |
| `left_attack` | Routines.bas | project | own pose |  |  | OK +46 mm | simulated | 1.5 s |
| `right_attack` | Routines.bas | project | own pose |  |  | OK +46 mm | simulated | 1.5 s |
| `forward_punch` | Routines.bas | project | standard |  |  | OK +26 mm | simulated | 3.5 s |
| `forward_walk` | Calibration-Simple.bas, Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +13 mm | simulated | 4.3 s |
| `backward_walk` | Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +13 mm | simulated | 4.0 s |
| `fast_walk` | nothing (not called) | project | standard |  |  | OK +13 mm | simulated | 2.0 s |
| `left_shift` | Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +12 mm | simulated | 2.5 s |
| `right_shift` | Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +11 mm | simulated | 2.4 s |
| `left_turn` | Calibration-Simple.bas, Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +11 mm | needs review | 2.9 s |
| `right_turn` | Calibration-Simple.bas, Calibration.bas, Mapping-Robot.bas | project | standard |  |  | OK +11 mm | needs review | 2.8 s |
| `forward_standup` | Mapping-Robot.bas, Power-Test.bas | project | standard | yes |  | floor -14 mm | needs review | 8.6 s |
| `backward_standup` | Mapping-Robot.bas, Power-Test.bas | project | standard | yes |  | floor -14 mm | needs review | 14.7 s |
| `back_tumbling` | nothing (not called) | project | standard | yes |  | floor -35 mm | needs review | 18.3 s |
| `forward_tumbling` | Routines.bas | project | standard | yes |  | floor -14 mm | needs review | 18.3 s |
| `left_tumbling` | Routines.bas | project | standard | yes |  | floor -35 mm | needs review | 16.0 s |
| `righ_tumbling` | nothing (not called) | project | standard | yes |  | floor -35 mm | needs review | 16.0 s |
| `handstanding` | Routines.bas | project | standard | yes |  | floor -18 mm | needs review | 14.2 s |
| `arm_breathe` | nothing (not called) | project | standard |  |  | OK +50 mm | simulated | 16.5 s |
| `shoulder_shrug_fwd` | Power-Test.bas, Routines.bas | project | standard |  |  | OK +38 mm | simulated | 1.7 s |
| `shoulder_shrug_bck` | Power-Test.bas | project | standard |  |  | OK +39 mm | simulated | 1.6 s |
| `peek_a_boo` | nothing (not called) | project | standard |  |  | OK +29 mm | simulated | 6.1 s |
| `fast_arms` | nothing (not called) | project | standard |  |  | OK +26 mm | simulated | 3.0 s |
| `fast_arms1` | nothing (not called) | project | standard |  |  | OK +36 mm | simulated | 5.5 s |
| `fast_arms2` | nothing (not called) | project | standard |  |  | OK +50 mm | simulated | 2.7 s |
| `arm_circles` | nothing (not called) | project | standard |  |  | OK +33 mm | simulated | 3.3 s |
| `rapid_cong` | nothing (not called) | project | standard |  |  | OK +26 mm | simulated | 2.1 s |
| `rapid_armout` | nothing (not called) | project | standard |  |  | OK +50 mm | simulated | 4.0 s |
| `rapid_armfwd` | nothing (not called) | project | standard |  |  | OK +29 mm | simulated | 4.2 s |
| `combine_legsl` | nothing (not called) | project | standard |  |  | OK +12 mm | simulated | 2.8 s |
| `spread_legsr` | nothing (not called) | project | standard |  |  | OK +11 mm | simulated | 3.0 s |
| `hip_gyrationsl` | Routines.bas | project | standard |  |  | OK +42 mm | simulated | 3.2 s |
| `hip_gyrationsr` | nothing (not called) | project | standard |  |  | OK +42 mm | simulated | 3.2 s |
| `arch_stretch` | nothing (not called) | project | standard |  |  | OK +48 mm | simulated | 5.4 s |
| `bendover` | nothing (not called) | project | standard |  |  | OK +34 mm | simulated | 6.9 s |
| `leg_touch` | nothing (not called) | project | standard |  |  | OK +47 mm | simulated | 5.3 s |
| `leg_glide` | nothing (not called) | project | standard |  |  | OK +9 mm | simulated | 2.9 s |
| `crunches` | nothing (not called) | project | own pose | yes |  | floor -35 mm | needs review | 9.4 s |
| `lay_leglift` | nothing (not called) | project | own pose | yes |  | floor -35 mm | needs review | 11.0 s |
| `bridge_leglift` | nothing (not called) | project | own pose | yes |  | floor -47 mm | needs review | 13.1 s |
| `kneelingleglift` | nothing (not called) | project | own pose | yes |  | floor -6 mm | needs review | 13.6 s |
| `pushup` | nothing (not called) | owner | own pose | yes |  | floor -56 mm | simulated | 14.5 s |
| `begin_pushup` | nothing (not called) | owner | own pose | yes |  | floor -35 mm | simulated | 1.7 s |
| `jump` | nothing (not called) | owner | own pose |  |  | marginal +5 mm | simulated | 5.8 s |
| `grab` | nothing (not called) | owner | own pose |  |  | OK +26 mm | simulated | 10.1 s |
| `dart_aim` | k1 (1: aim and fire the dart launcher (bow if no launcher)) | owner | own pose |  |  | OK +34 mm | simulated | 7.3 s |
| `wave` | nothing (not called) | owner | own pose |  |  | OK +45 mm | simulated | 12.7 s |
| `smash` | nothing (not called) | owner | own pose |  |  | OK +26 mm | simulated | 1.6 s |
| `kungfu_routine` | nothing (not called) | owner | own pose |  |  | OK +24 mm | simulated | 16.1 s |
| `dart_load` | Owner-Safe-Start.bas keys 1 and 3 (its own dart_load routine) | dart launcher | own pose |  | moves it | OK +50 mm | simulated | 0.6 s |
| `dart_fire` | Owner-Safe-Start.bas keys 1 and 3 (its own dart_load routine) | dart launcher | own pose |  | moves it | OK +50 mm | simulated | 0.6 s |
| `cal_zero` | Calibration.bas | calibration | own pose |  |  | OK +36 mm | simulated | 1.6 s |
| `cal_arms_forward` | Calibration.bas | calibration | own pose |  |  | OK +27 mm | simulated | 1.5 s |
| `cal_wiggle_arms` | Calibration.bas | calibration | standard |  |  | OK +45 mm | simulated | 17.3 s |
| `cal_wiggle_legs` | Calibration.bas | calibration | standard |  |  | TIPS -9 mm | needs review | 21.7 s |
| `cal_arm_swing` | Speed-Test.bas, Calibration.bas | calibration | standard |  |  | OK +30 mm | simulated | 3.1 s |
| `yaw_left` | Mapping-Robot.bas (HAS_YAW = 1) | SwivelHips | own pose |  |  | OK +9 mm | simulated | 2.5 s |
| `yaw_right` | Mapping-Robot.bas (HAS_YAW = 1) | SwivelHips | standard |  |  | OK +9 mm | simulated | 2.5 s |
| `jump_forward` | Mapping-Robot.bas (J) | project | standard |  |  | OK +30 mm | needs review | 2.6 s |
| `walk_slow` | walk styles | walk style | standard |  |  | OK +13 mm | simulated | 6.5 s |
| `walk_fast` | walk styles | walk style | standard |  |  | OK +11 mm | simulated | 2.2 s |
| `walk_confident` | walk styles | walk style | standard |  |  | OK +14 mm | simulated | 3.1 s |
| `walk_cool` | walk styles | walk style | standard |  |  | OK +14 mm | simulated | 4.2 s |
| `walk_goose` | walk styles | walk style | standard |  |  | OK +13 mm | simulated | 3.6 s |
| `walk_hesitant` | walk styles | walk style | standard |  |  | OK +10 mm | simulated | 3.6 s |
| `walk_tired` | walk styles | walk style | standard |  |  | OK +12 mm | simulated | 4.5 s |
| `walk_sneaky` | walk styles | walk style | standard |  |  | OK +11 mm | simulated | 5.6 s |
| `dance_robot` | dances | dance | standard |  |  | OK +27 mm | simulated | 8.1 s |
| `dance_disco` | dances | dance | standard |  |  | OK +40 mm | simulated | 9.7 s |
| `dance_sway` | dances | dance | standard |  |  | OK +47 mm | simulated | 4.8 s |
| `dance_party` | dances | dance | standard |  |  | OK +26 mm | simulated | 23.0 s |
| `dance_victory` | dances | dance | standard |  |  | OK +47 mm | simulated | 6.6 s |

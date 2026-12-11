# Physics results: every move on each variant

Written by `matrix.py` (MuJoCo, `physics.py`), each variant on the weights its add-ons give (`weights.py`). **up** stays up; **FALLS** tips over; **stands** / **fails**: a get-up; **floor**: how a floor move ends; **-**: not valid for that variant (what the move needs, or what is in the way: the library's `variants`). Evidence, not proof: check on the robot, held.

| Variant | Stock | Current | Gyros, compass, turning head |
|---|---|---|---|
| *its id* | `stock` | `current` | `gyros-head` |
| `arch_stretch` | up | up | up |
| `arm_breathe` | up | up | up |
| `arm_circles` | up | up | up |
| `back_tumbling` | on its back | on its back | - |
| `backward_standup` | **fails** | **fails** | **fails** |
| `backward_walk` | up | up | up |
| `begin_pushup` | on its front | on its front | on its front |
| `bendover` | up | up | up |
| `body_move` | up | up | up |
| `bow_pose` | up | up | up |
| `bridge_leglift` | on its back | on its back | on its back |
| `cal_arms_forward` | up | up | up |
| `cal_wiggle_arms` | up | up | up |
| `cal_wiggle_legs` | **FALLS** | **FALLS** | **FALLS** |
| `cal_zero` | up | up | up |
| `combine_legsl` | up | up | up |
| `crunches` | on its back | on its back | on its back |
| `dance_disco` | up | up | up |
| `dance_party` | up | up | up |
| `dance_robot` | up | up | up |
| `dance_sway` | up | **FALLS** | **FALLS** |
| `dance_victory` | up | up | up |
| `dart_aim` | - | - | - |
| `dart_fire` | - | - | - |
| `dart_load` | - | - | - |
| `fast_arms` | up | up | up |
| `fast_arms1` | up | up | up |
| `fast_arms2` | up | up | up |
| `fast_walk` | up | up | up |
| `foot_up` | up | up | up |
| `forward_punch` | up | up | up |
| `forward_standup` | stands | stands | stands |
| `forward_tumbling` | on its back | on its back | - |
| `forward_walk` | up | up | up |
| `grab` | - | up | up |
| `handstanding` | standing | standing | standing |
| `hans_up` | up | up | up |
| `hip_gyrationsl` | up | up | up |
| `hip_gyrationsr` | up | up | up |
| `jump` | **FALLS** | **FALLS** | **FALLS** |
| `jump_forward` | up | up | up |
| `kneelingleglift` | on its side | on its side | on its side |
| `kungfu_routine` | up | up | up |
| `lay_leglift` | on its back | on its back | on its back |
| `left_attack` | up | up | up |
| `left_forward` | up | up | up |
| `left_shift` | up | up | up |
| `left_shoot` | up | up | up |
| `left_tumbling` | on its back | on its back | - |
| `left_turn` | up | up | up |
| `leg_glide` | up | up | up |
| `leg_touch` | up | up | up |
| `peek_a_boo` | up | up | up |
| `pushup` | standing | standing | standing |
| `rapid_armfwd` | up | up | up |
| `rapid_armout` | up | up | up |
| `rapid_cong` | up | up | up |
| `righ_tumbling` | on its back | on its back | - |
| `right_attack` | up | up | up |
| `right_forward` | up | up | up |
| `right_shift` | up | up | up |
| `right_shoot` | up | up | up |
| `right_turn` | up | up | **FALLS** |
| `shoulder_shrug_bck` | up | up | up |
| `shoulder_shrug_fwd` | up | up | up |
| `sit_down_pose` | up | up | up |
| `sit_hans_up` | up | up | up |
| `smash` | up | up | up |
| `spread_legsr` | up | up | up |
| `standard_pose` | up | up | up |
| `walk_confident` | up | up | up |
| `walk_cool` | up | up | up |
| `walk_fast` | up | up | up |
| `walk_goose` | up | up | up |
| `walk_hesitant` | up | up | up |
| `walk_slow` | up | up | up |
| `walk_sneaky` | up | up | up |
| `walk_tired` | up | up | up |
| `wave` | up | up | up |
| `wing_move` | up | up | up |
| `yaw_left` | - | - | - |
| `yaw_right` | - | - | - |

**Falls or failed get-ups per variant:** Stock 3, Current 4, Gyros, compass, turning head 5

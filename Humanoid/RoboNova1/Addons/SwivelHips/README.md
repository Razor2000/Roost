# SwivelHips kit (community, 2010)

Adds a **hip-turn joint** (yaw) to each leg, so the legs can rotate in and out. That gives
proper on-the-spot turns and more natural steps. It was designed by Walt Perko
("SolidWorksMagi") as a 2010 MakerBot contest entry. Free, under the designer's custom
licence (personal and commercial use allowed). Notes written 2026-11-10.

Source: [CGTrader, "SwivelHips Kit for the HiTecRCD RoboNova-1"](https://www.cgtrader.com/free-3d-print-models/hobby-diy/robotics/swivelhips-kit-for-the-hitecrcd-robonova-1-bipedal-robot)
(the CGTrader listing dates from 2014; the original was on Thingiverse, now removed). The
designer's demo: a YouTube video (`WgHBmt8g67w`) and an animated GIF on brainless.org.

## What the designer says it does (from the CGTrader page)

In summary:
- **The new joint:** it adds one degree of freedom per leg so the legs can **pronate and
  supinate**, rotating in and out about the vertical.
- **Height:** it keeps the robot **very nearly the original 30 cm**, so the centre of
  gravity stays low, which he gives as the reason it stays stable.
- **Size:** the robot ends up slightly wider and deeper, but side by side the two look about
  the same size.
- **Printing:** every part was designed for a CupCake MakerBot. The only bought item is "a
  rubber band".
- **The drive horn** was upgraded with **splines inside the bore**. He had no calipers small
  enough, so the splines are estimated by eye.
- **Never printed:** he didn't own a printer, so none of it was built or tested.
- **Aluminium versions** of the brackets were to go on SolidWorks' 3D Content Central
  (search "wperko").
- **Demos:** a video showing it working and comparing sizes
  ([YouTube `WgHBmt8g67w`](https://www.youtube.com/watch?v=WgHBmt8g67w)), and an animated GIF
  on brainless.org.
- **Origin:** one of his entries to Make magazine's 2010 MakerBot giveaway contest.

![All eleven parts](renders/all_parts.png)

## What's here

All eleven STLs load cleanly and are in millimetres. The last two (marked ★) were added
2026-11-10.

| File | Size (mm) | What it looks like | Print |
|---|---|---|---|
| `../../Third-Party/Addons/SwivelHips/Plastic-Left-Front-Back-4-RoboNova-1.STL` | 61 × 100 × 5 | Left pelvis plate, with the new servo's horn and idler holes | "4" probably means 4 in all (front + back, both sides): check against the video |
| `../../Third-Party/Addons/SwivelHips/Plastic-Right-Front-Back-4-RoboNova-1.STL` | 78.5 × 100 × 5 | Right pelvis plate | as above |
| `../../Third-Party/Addons/SwivelHips/Left-A-Plastic-SwivelHips.STL`, `Left-B-…` | about 42 × 45 × 46 | L-brackets: from the swivel servo down to the existing hip-roll servo | 1 each |
| `../../Third-Party/Addons/SwivelHips/Right-A-Plastic-SwivelHips.STL`, `Right-B-…` | about 42 × 45 × 46 | Same for the right leg | 1 each |
| `../../Third-Party/Addons/SwivelHips/InnerSideShoulder-SwivelHips-HSR-8498HB-RoboNova-1.STL` | 48 × 42 × 5 | Frame round an HSR-8498HB body (octagonal cut-out) | probably 2 |
| `../../Third-Party/Addons/SwivelHips/OuterSideShoulder--SwivelHips-HSR-8498HB-RoboNova-1.STL` | 48 × 43 × 5 | E-shaped frame for the other side of the servo | probably 2 |
| `../../Third-Party/Addons/SwivelHips/1mmServoIdlerHornPlastic-RoboNova-1.STL` | 20 × 11 × 20 | Thin idler horn with a plain shaft | 2 |
| ★ `../../Third-Party/Addons/SwivelHips/1mmServoDriveHornPlastic-RoboNova-1.STL` | 20 × 11.2 × 20 | Thin **drive** horn with a **splined bore** for the servo's output shaft | 2 |
| ★ `../../Third-Party/Addons/SwivelHips/Top-Plastic-SwivelHips.STL` | 98 × 58 × 5 | Plate as wide as the chest, with a mounting-hole grid on each side and a centre hole. Probably the new lower body plate that both swivel units hang from. | 1 |

![The two added parts](renders/new_parts.png)

**Is anything missing?** As STL files, the set now looks complete: left and right versions
of each bracket, both pelvis plates, the top plate, the servo frames and both horns. What
**isn't** there:
- **Instructions:** there are none, only the designer's video and GIF.
- **The aluminium bracket versions:** the designer said he'd upload these as SolidWorks
  files, but they don't appear anywhere. The "Plastic-…" parts are printable stand-ins.
- **Non-printed parts:**
  - **2 more HSR-8498HB servos** (channels 5 and 23)
  - screws
  - "a rubber band" (from the designer's notes; its job isn't explained)

**The printed splined horn is the weakest point.** A 1 mm plastic spline "estimated by eye"
on a servo output that takes the whole leg's twisting load will probably slip or strip. Use
a **genuine Hitec metal or plastic horn** for the HSR-8498HB on the drive side if the
brackets' hole pattern allows, and keep the printed one as a spacer or template.

**Without printing:** the same joint can be built from a spare set of Hitec's metal brackets
(the robot ends up about 3.5 cm taller): `..\Spare-Bracket-Joints\`.

## Would the extra joint help?

**What it adds:** a hip **yaw** joint, so each leg can rotate about the vertical. That's the
joint every modern humanoid has and the RoboNova-1 lacks.

| Helps | Doesn't help (much) |
|---|---|
| **Turning on the spot:** proper pivot turns instead of the current shuffling side-steps, and much less foot slip | **Balance:** yaw doesn't help the robot stay upright; the ankles and hip roll do that |
| **Turning while walking:** curved paths instead of walk, stop, turn, walk | Walking on rough ground |
| Pointing the feet: neater stance, kicks, dance moves | |
| Sonar walking would turn more reliably (the owner's code turns with `left_turn`/`right_turn` shuffles) | |

**The costs:**
- **Weight:** two more servos plus brackets, about 150 g (more than 10% of the robot), all
  in the pelvis.
- **Stiffness:** printed plastic in the most heavily loaded joint of the robot. Any give
  there makes walking wobblier, which could cost more stability than the low centre of
  gravity gains.
- **Power:** two more servos on an already marginal battery.
- **Software:** every walking and turning move needs rewriting to use the new joints. Other
  moves just hold them at centre.

**Verdict:** a real improvement for **turning**, and a fun project, but not a stability
upgrade. It's worth it **after** the robot walks well as it is (battery, zero points). If
the Mk II is your longer-term plan, hip yaw belongs in its design from the start, with
stronger servos and stiffer brackets.

## Should you build it?

**Points against, for now:**
- **Never tested by its designer.** He wrote that he didn't have a printer to build it. I
  haven't found anyone who has, so expect fit problems. It was designed for a 2010 CupCake
  printer's tolerances, and the splined horn bore was "eyeballed".
- **It means taking the pelvis apart** and replacing load-bearing plates with printed
  plastic. Print in PETG or ASA with plenty of walls, not PLA.
- **Two more HSR-8498HB servos**, which are discontinued (see the add-ons index for used
  sources).
- **Software is ready, untested:** since 2026-11-12 the move library holds channels 5 and 23
  at centre in every move (the factory moves sent them 60-70, which would have twisted the
  feet), and has two turns on the spot, `yaw_left` and `yaw_right`. `Mapping-Robot.bas` runs
  them with `Z` and `C` once `HAS_YAW = 1`. Check which way ch 5 turns with the robot probe
  first (`Humanoid/RoboNova1/Simulation/moves/README.md`).
- The robot gets slightly wider and deeper; the cover and the throne may need checking.

**Points for:**
- Real turning on the spot, and the classic upgrade for this robot.
- The robot keeps its height (about 30 cm), so the centre of gravity stays low.

**My view:** get the robot working as it is first (battery, zero points, the standard
moves). If you then want better turning, print **one side** in PETG, test-fit it against
the real pelvis and servo, and only then commit. If you're likely to go to the Mk II
(`..\RoboNova-MkII-Bus-Servos\`), a hip-yaw joint is easier to design in there from the start.

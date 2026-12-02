# The RoboZak's third-party files (out of git)

Other people's work about the RoboZak, kept on the maintainer's PC: none of it has a licence to
re-share (`../../../THIRD-PARTY.md` lists each item and where to find a public copy). Only this
README is in git (`../../../.gitignore`).

| Path | What |
|---|---|
| `RoboZak_F-001.pdf` | The Italian partwork's first issue (2007): what the robot is and how it's built up |
| `RoboZak/` | **The CDs that came with the robot**: the Japanese partwork's (De Agostini Japan, programs by Mugen-Kobo: "Ver. DeA1.00"), 15 CDs copied one folder each, named by the disc's colour; 553 files, 107 MB as copied, 157 files, 19 MB since the clean-up (below). Indexed below |

## The CDs (`RoboZak/`)

Each Program and Motion CD opened a menu page linking to its files in `data/`. **Cleared out
2026-12-01** (to the Recycle Bin, at the maintainer's word; 56 items, 87 MB): the menu pages and
their pictures (`*.html`, `images/`), `ShellExec.exe`, `autorun.inf`, `Thumbs.db`, the DirectX and
.NET 1.1 installers (`Green/DirectX/`, `Green/DotNetFramework/`: Microsoft's, needed only by the RZ-1
software), the old Windows Installer (`InstMsiA/W.exe`) and the empty `Extra1/`. Everything below
is what's left. The robot is the **RZ-1** on them. Names are in Japanese; the English is ours.

| Folder | Disc | What's on it |
|---|---|---|
| `Blue/` | roboBASIC v2.5 | `roboBASIC v25.msi` and its installer (`setup.exe`): the Japanese build, not the RoboNova's |
| `Green/` | The RZ-1 software | `setupRZ-1.exe` (and `RZ-1ForSis650Seriese.exe`, a build for PCs with SiS 650 graphics); needs .NET Framework 1.1 and DirectX 9.0c (`ReadMe.txt`; their installers cleared out, Microsoft's), so probably won't install on Windows 11: kept for reference |
| `Red1/` | Program CD 1 | `基本モーション1.bas`, `基本モーション2.bas`: basic motions 1 and 2 (16 servos) |
| `Blue2/` | Program CD 2 | `タッチセンサー1.bas`, `タッチセンサー2.bas`: touch sensor 1 and 2 (16 servos); `data/Motion_Data/`: all 61 motions of the Motion CDs, by name, in 7 groups (greetings, other, sports, dance, feelings, attacks, moving) |
| `Yellow3/` | Program CD 3 | `グリッパー1.bas`: gripper 1, "RZ-1 Two Hand Type" (18 servos: the pincers added); `data/update/`: new versions of Red1's and Blue2's programs; `data/Motion_Data/グリッパー/`: 5 pincer motions: overarm throw 1 and 2, throw-in, exploring, new push-ups |
| `Red4/` | Program CD 4 | `グリッパー2＋加速度.bas`: gripper 2 with the accelerometer; `音声認識.bas`: voice recognition |
| `Blue5/` | Program CD 5 | `赤外線20関節.bas`: infrared remote, **20 joints** (the hip yaws added); `無線タッチサウンド.bas`, `無線胸光サウンド.bas`, `無線足裏光.bas`: wireless with touch and sound, chest light and sound, sole lights; `rb27/`: **roboBASIC v2.72** (`roboBASIC v272.msi`); `rz1_set/`: the robot's setup for roboBASIC: `userRobot.dat` (20 motors in use, each placed on the pictures), `ROBOZAK.bmp` (a photo, from the front), `ROBOZAK_ZERO.bmp` |
| `Yellow1/` | Motion CD 1 | 01 bow, 02 left hand wave, 03 banzai, 04 delight, 05 flapping, 06 2 steps forward, 07 squat |
| `Red2/` | Motion CD 2 | 01 right hand wave, 02 1 step left, 03 1 step right, 04 left muscle pose, 05 right muscle pose, 06 left side punch, 07 right side punch, 08 lie face down, 09 get up from its back |
| `Blue3/` | Motion CD 3 | 01 8-step trot, 02 forward roll, 03 backward roll, 04 handstand, 05 left front punch, 06 right front punch, 07 lie on its back, 08 get up from its front, 09 self-introduction |
| `Yellow4/` | Motion CD 4 | 01 left turn, 02 right turn, 03 left cartwheel, 04 right cartwheel, 05 crouching banzai, 06 regret, 07 right lift, 08 right put down, 09 left-right hook |
| `Red5/` | Motion CD 5 | 01 breaststroke, 02 wave, 03 crouching attack, 04 left lift, 05 left put down, 06 right heel drop, 07 left heel drop, 08 crying, 09 deep bow |
| `Blue6/` | Motion CD 6 | 01 push-ups, 02 right falling kick, 03 left falling kick, 04 tai chi 1 left, 05 tai chi 2 left, 06 stand on the right foot, 07 stand on the left foot, 08 lift with both hands, 09 anger |
| `Yellow7/` | Motion CD 7 | 01 left-arm push-ups, 02 right-arm push-ups, 03 sulking, 04 right foot kick, 05 left foot kick, 06 tai chi 1 right, 07 tai chi 2 right, 08 2 steps back, 09 put down with both hands; `rbb/IR_Remocon_Template01.bas`: the remote's program template, all 24 channels |

**The files:** `.bas` are roboBASIC programs, each built on the same infrared remote template; `.rsf`
are roboScript motions (a line of text, "This is roboScripts file!", the motion's name, then
`MOVE G24,...`, `SPEED` and `WAIT` lines), the Motion CDs' named `CD<disc>_<nn>.rsf`.

**What they say about the robot** (read from the programs, not yet checked on it): it was built up in
three steps, as the programs' `GETMOTORSET G24` lines show. First **16 servos**, the RoboNova's
channels (0-4, 6-8, 12-14, 18-22). Then the **pincers** on **ch 9** (left arm) and **ch 15** (right),
18 servos (`グリッパー1.bas`). Then the **hip yaws** on **ch 5** and **ch 23**, 20 servos
(`赤外線20関節.bas`, and `userRobot.dat`'s 20 motors). Channels 10, 11, 16 and 17 are never used.
The gyros are set on ch 0 and 18 (`GYROSET`), and the touch sensor is read on AD1, the sound
sensor on AD3. The 20-joint standing pose is `MOVE G24,100,76,145,93,100,100,100,30,80,77,100,100,100,30,80,77,100,100,100,76,145,93,100,94`.

**Their moves** are to be imported into a library kept on this PC only, never published (proposal
[0103](../../../Development/Proposals/0103-importing-a-robots-makers-moves.md) and Decision
[0049](../../../Development/Decisions/0049-a-robots-makers-moves-imported-kept-local.md), both still to be accepted).

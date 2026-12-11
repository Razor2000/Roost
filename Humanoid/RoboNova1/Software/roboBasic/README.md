# roboBASIC programs: what makes them

**The programs you download are in [`../../Programs/`](../../Programs/README.md)**, one folder for each
variant (proposal 0060, 2026-12-02). This folder holds what makes them: each generated program's
template and move list, `regenerate_all.py` (which writes every variant's folder), `make_probe.py`,
the hand-written `Safe-Idle.bas` and `Overall-Template-v272-fixed.bas` it copies into each, the move
library's listing (`MoveLibrary.bas`), the compile record, the Windows fix (`Windows-fix/`) and the
previous owner's programs. Below, a program named on its own (`Calibration.bas`) is its copy in the
variant's folder.

The Control Room makes a program for a variant too (the Program tab's *Make it for this variant*, a stage's
Upload step, and every one of a variant's when it's saved: proposal 0096), by the same functions
(`regenerate_all.make_program`); the hosted copy makes them in the page.

`Movement-Templates\` holds 57 files downloaded 2026-11-08 from the community archive
[sherckuith/sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive)
(`15_movement_templates`). The archive's author says they were collected from various sources
and **not all tested**. Try anything new with the robot on a soft surface and your hand near the
switch.

## What's in there

| Files | What they are |
|---|---|
| `1_RUN` … `19_Upstair`, dated 20070307 | Hitec's **2007 "advanced" motion set**: run, fast turns, Matrix lean, goalkeeper, cheer, single-foot stand, hand clapping, hand shaking, break dance, three dances, sit-and-walk in four directions, push-ups, climbing a step |
| `Advanced_Overall_Template_Program-Version_1.00_20070307.bas` | The 2007 moves combined into one remote-controlled program, like the CD1 overall template |
| `*_(Version 1.00 20051115).bas` + `Overall Tempate Program(...).bas` | The same 2005 factory templates as on CD1 |
| `Overall Tempate Program_revised01.bas` | A revised factory template |
| `Overall_modification_with_fast_walk_and_fast_turn.bas` | Factory template with faster walking and turning |
| `Overall_modification_bt.bas` | Factory template adapted for the Bluetooth module |
| `KungFu_by_Walt_Perko_&_Matt_Bauer.bas`, `Martial_Arts_Moves.txt`, `Taekwondo.bas` | Martial-arts routines by community members |
| `Presentation.bas` (156 KB) | A long show routine |
| `Matrix_Move.bas` | A single short move |

## How to use one

Open it in roboBASIC, check the servo-direction (`DIR`) lines match the factory template, then
click **Run All**. Uploading **replaces** whatever program is on the robot. You can always go back
by uploading the CD1 overall template.

Add-on programs (sensor walking, Bluetooth, RC, compass, voice, speech) are in each add-on's
folder under `..\..\Addons\`.

The previous owner's own programs, including the one probably loaded on your robot, are in
`Previous-Owner\`.

## Resetting the robot safely: `Safe-Idle.bas`

Uploading any program replaces the one on the controller; there's no separate "erase".
`Safe-Idle.bas` is a do-nothing program that switches all servos off, so uploading it is the
safest way to clear the previous owner's program (which snaps the servos to a pose at power-on
without reading where they are). See the steps in `..\..\Getting-Started.md`.

## Generated programs (tested on the PC)

Each is built from a `<Name>.template.bas` plus just the library moves listed in
`<Name>.template.moves.txt` (`Routines.bas` from `routines.json`; `Get-It-Working.bas` from
`make_probe.py`, with the stored moves `robot.json`'s `"stored_moves"` lists, run by number from the Probe: proposal 0110; once `robot.json`'s `"zero_test"` has `"now"`, the zero write test, a quick test; and the filmed checks `robot.json`'s `"checks"` lists, each its template's lines between `'@CHECK_BEGIN` and `'@CHECK_END`, run by number from the Probe's *Filmed checks*: proposal 0116). **Never edit a generated `.bas`**: change its source, then regenerate them
all:

```bash
.venv/Scripts/python.exe Software/roboBasic/regenerate_all.py
```

`Development/check_all.py` checks they're up to date (`../../../../Development/Testing.md`).

**The Control Room's Program tab** (`../../../../Software/Programming/`) does the same from the browser: it changes a
program's settings (its template's `CONST` lines) and regenerates, checks for roboBASIC keywords used as
names, opens a program in roboBASIC, and records what was compiled and what's on the robot in the
variant's own `compiled.json` (`../../Variants/<Folder>/`, proposal 0115). Press *It compiled* or *It's on the robot* there after each compile or download.

`Humanoid/RoboNova1/Software/test_robot_program.py` runs the mission programs on the PC with pretend
sensors and checks every line they send. **Compiled in roboBASIC v2.72 (2026-11-12):**
Calibration (also run on the robot), Mapping-Robot and Probe. Mapping-Robot and
Owner-Safe-Start have changed since, so compile them again.

| Program | Does | Guide |
|---|---|---|
| `Mapping-Robot.bas` | Takes one letter per move over Bluetooth (`W` forward, `A`/`D` turn, `R` scan, `Z`/`C` SwivelHips turns with `HAS_YAW = 1`…), runs that library move, and reports its sensor readings, tilt and battery. Refuses to walk into something close; only gets up while it's down (from its back with `backward_standup`, which the physics simulation says works with the LCD backpack on too); IR Power key = servos off | `../../../../Software/Mapping/README.md` |
| `Routines.bas` | The easy and medium course routines: IR key 1 = easy (stand up and show off), key 2 = medium (mood walks, the robot dance, kicks, rolls, handstand, push-ups; asks before each move: key 1 go, key 3 skip). Gets up after a fall with `HAS_TILT = 1`. Not yet compiled | `../../../../Mission/Courses.md` |
| `Calibration.bas` | The filmed calibration routine: 63 announced steps that measure joints, body, steps, turns, speed, touch and the distance sensor | `../../Mission/Calibration.md` |
| `Zero-Check.bas` | Stage 4 (Zero), the zero-point check: the standard pose front and side, then every servo at 100, with the leg servos' readings (`J` lines); crouched at both ends. Stock's only: the others run it from `Get-It-Working.bas` (`& 1`, proposal 0116). Not yet compiled | `../../Mission/Checks.md` |
| `Speed-Test.bas` | Stage 5 (Calibrate), the speed test: on its back, both arms forward and back at SPEED 3, 6, 10 and 15 (`mv_cal_arm_swing`, the one move that takes its caller's SPEED); folded at both ends. Stock's only (the others: `& 2`). Not yet compiled | `../../Mission/Checks.md` |
| `Calibration-Simple.bas` | Stage 5 (Calibrate), first part: the stance, the zero-point pose, three walks and three turns each way; crouched at both ends. Stock's only (the others: `& 3`). Not yet compiled | `../../Mission/Checks.md` |
| `Power-Test.bas` | The bench power test: 10 announced tests in a 50 × 50 cm space with the robot lying on its back throughout, so it can't fall (legs folded, straightened, folded and straightened three times, lifted, the shoulder rolls, the arms; no get-ups), pausing before each so the watt meter can be read and reset; starts and ends crouched, servos off at the end. Its first version compiled and ran on 2026-11-19; this one not yet | `../../Mission/Power-Test.md` |

**The move lists** are in `Mapping-Robot.template.moves.txt`,
`Calibration.template.moves.txt`, `Power-Test.template.moves.txt`, `Zero-Check.template.moves.txt`, `Speed-Test.template.moves.txt`, `Calibration-Simple.template.moves.txt` and `Owner-Safe-Start.template.moves.txt` (the last written
by `switch_program.py`). To add a move to a program, add it to its list and regenerate.

## `MoveLibrary.bas`: the move library (generated, not yet compiled)

Every move in `Owner-Safe-Start.bas` (60 of them) as a subroutine, `mv_bow_pose`,
`mv_forward_walk` and so on, generated from `..\..\Simulation\moves\library\moves.json` by
`gen_bas.py`. The idea: programs call only these (`GOSUB mv_forward_walk`), so every move
the robot makes has been checked, first in the simulator and then on the robot. Each move's
comment line gives where it came from and its check result. **Don't edit it by hand**; see
`..\..\Simulation\moves\README.md`.

- It hasn't been through the roboBASIC compiler yet. It uses only the statements the
  original routines use, with longer labels (`mv_` + the original name, up to 21
  characters).
- The whole library is about 5,000 lines, more than the controller may hold alongside a
  program: generate only the moves a program uses (`gen_bas.py --only bow_pose,standard_pose`).
- `Owner-Safe-Start.bas` now calls it (see below and `..\..\Simulation\moves\README.md`).

## `Owner-Safe-Start.bas`: the owner's program with a safe, self-testing start-up

**Generated since 2026-11-12:** `Owner-Safe-Start.template.bas` plus its library moves. Its
move routines call the library (`GOSUB mv_...`) where that loses nothing; the rest are kept
as written and proven to move identically (`Owner-Safe-Start.switch-report.txt` lists each
one and why). Not yet compiled in this form. The version before the switch is kept in
`..\..\Simulation\moves\library\source\`.

The previous owner's `Full - with remote.bas` (all its moves, remote keys, sonar walking and the
dart launcher), with a new start-up. Each step is shown on the LCD and plays a note:

| Step | LCD | Checks / does |
|---|---|---|
| | `RoboNova start` | Note C |
| 1 | `1 Battery AD6` | Battery 5.8-7.5 V (`BATT_MIN` 148 … `BATT_MAX` 192). For a 2S LiFePO4 set `BATT_MIN` to 159. **This robot has nothing on AD6** (checked 2026-11-24), so this step, the low-battery warning and the fuel gauge read an empty port until the voltage divider is fitted (`..\..\Addons\Voltage-Monitor\`) |
| 2 | `2 Tilt AD0` | Robot upright (30-180, the owner's fall thresholds) |
| 3 | `3 Sonar AD3` | Chest MaxSonar reading 3-253 and steady |
| 4 | `4 Distance AD1` | The "offset" distance sensor, 3-253 and steady |
| 5 | `5 Light AD2` | Light sensor, 1-254 and steady |
| 6 | `6 AD4 / AD5` | Just shows the readings (not known what's plugged in there) |
| | `SELF-TEST FAILED` | If any check failed: servos stay **off**; remote **1** = check again, **0** = start anyway |
| | `Starting in 5s` | 5-second countdown with beeps: hold the robot upright |
| 7 | `7 Reading servos` | Reads every servo's position (`GETMOTORSET`), so nothing snaps |
| 8 | `8 Servos on` | Switches servos on, **except ch 16** (the dart launcher's trigger) |
| 9 | `9 Standing up` | Moves slowly (speed 5) to the standing pose |
| | `I've come to drink ur brains.` | Ready: the owner's main loop and remote keys from here |

### Remote controls

Every key shows its LCD text and plays a short note (G) before it moves, and most moves end
back in the standing pose. Keys are only read between moves. `..\..\Third-Party\Docs\Images\remocon_keys.jpg`
shows the remote.

| Key | LCD | What it does |
|---|---|---|
| **Power** | `Sit / stand` | Toggle: sits down and switches **all servos off**; press again to read servo positions, switch on (not the dart launcher's trigger) and stand |
| **1** | `Fire!` / `Dart not loaded` (`Bow` with no launcher) | If loaded: raises the right arm, aims (ch 15), fires (ch 16) and stands. If not: shows `3 = load` and does nothing. **Dart launcher set as not fitted:** bows (factory key 1). |
| **2** | `Sonar walk on` / `off` | Toggle autonomous sonar walking (see *Sonar walking* below) |
| **3** | `Dart: load` / `Dart: unload` (`Sit down` with no launcher) | Toggle the dart launcher's catch: 160 = loaded (holds the spring), 100 = released. The first press switches the trigger servo on. **Dart launcher set as not fitted:** sits, then stands (factory key 3). |
| **4** | `Sit, hands up` | Sits with arms raised, then stands |
| **5** | `Foot up` | Lifts a foot |
| **6** | `Body move` | Body sway routine |
| **7** | `Flap arms` | Flaps both arms |
| **8** | `Punch R then L` | Right punch, then left punch |
| **9** | `Bow` | Bows (factory key 1 move). Handstand when tumbles are allowed (dart launcher not fitted) |
| **0** | `Fast walk` | Fast walk forward (4 strides); stops early if it falls |
| **▲** 1st row | `Walk forward` | One forward walking sequence |
| **▼** 1st row | `Walk backward` | One backward walking sequence |
| **◀** 1st row | `Step left` | Side-step left |
| **▶** 1st row | `Step right` | Side-step right |
| **■** 1st row | `Sit (toggle)` | Sits; press again to stand (servos stay on) |
| **▲** 2nd row | `Hands up` | Raises both arms (factory key 2 move). Forward tumble when tumbles are allowed (dart launcher not fitted) |
| **▼** 2nd row | `Sit down` | Sits, then stands (factory key 3 move). Backward tumble when tumbles are allowed (dart launcher not fitted) |
| **◀** 2nd row | `Sensors on` | Sensor display on (see below). Left tumble when tumbles are allowed (dart launcher not fitted) |
| **▶** 2nd row | `Sensors off` | Sensor display off. Right tumble when tumbles are allowed (dart launcher not fitted) |
| **■** 2nd row | `Forward punch` | Punches forward |
| **A** | `Left attack` | Left attack move |
| **B** | `Right attack` | Right attack move |
| **C** | `Step fwd-left` | Steps forward to the left |
| **D** | `Step fwd-right` | Steps forward to the right |
| **E** | `Dart: fitted` / `Dart: not fitted` | **Dart launcher setting:** switches between dart launcher fitted and not fitted (see below). Was "play note C". |
| **F** | `Note D` | Plays a note |
| **G** | `Batt 6.8V 72%` + bar | **Fuel gauge** for 3 s (see below). Was "play note E". |
| **\*** | `Turn left` | Turns left on the spot |
| **#** | `Turn right` | Turns right on the spot |
| **P1** | `Get up (front)` | Gets up from lying face down |
| **P2** | `Get up (back)` | Gets up from lying on its back |

**Bluetooth gamepad** (Hitec/Multiplex #136067, through the Bluetooth module on the
ERX/ETX port at 4,800 baud). It's read between moves, alongside the IR remote, so either can
be used. If no module is fitted, nothing happens; set `BtOn = 0` near the top to skip it
completely.

| Pad key | Code | Does (same as IR key) |
|---|---|---|
| **Up / Down** | 69 / 66 | Walk forward / backward (▲ / ▼ 1st row) |
| **Left / Right** | 68 / 67 | Step left / right (◀ / ▶ 1st row) |
| **L / R** | 71 / 70 | Turn left / right (\* / #) |
| **A** | 73 | Fire the dart, if loaded; bow with no launcher (1) |
| **B** | 74 | Load / unload a dart; sit with no launcher (3) |
| **C** | 72 | Sonar walking on/off (2) |
| **D** | 65 | Dart launcher fitted / not fitted (E) |
| **Start** | 75 | Sit and switch servos off / stand up (Power) |

The pad needs **1 × AAA battery**, and pairs with the module in the robot. See
`..\..\Addons\Bluetooth\Controller-136067\`. Not yet tested on the robot. **The Bluetooth
module is fitted**, inside the chest under the head (photo `..\..\Media\002.jpg`); check that
its lead goes to the ERX/ETX pins.

**Keys on special screens:**

| Screen | Key | Does |
|---|---|---|
| `SELF-TEST FAILED` (servos off) | **1** | Runs the sensor checks again |
| | **0** | Starts anyway |
| `Can't get up` (servos off) | **1** | Stand it up by hand first: countdown, reads servo positions, switches on, stands |

**Automatic (no key):**
- Battery low → `Low Voltage` and output port 52 blinks.
- Fallen over → stops sonar walking and gets up by itself. After 2 failed attempts it switches
  off and shows `Can't get up`.

Other changes from the owner's version:
- **Dart:** the trigger servo (ch 16) is only switched on when you first press **3**
  (load/unload), so the dart launcher can't fire during start-up.
- **Key 1 fires only a loaded dart.** In the owner's version, key 1 *flipped* the catch, so
  pressing it with the dart launcher unloaded actually loaded it. Now it shows `Dart not loaded / 3 = load`
  instead. Press 3 to load, then 1 to aim and fire.
- **Handstand and tumbles locked out while the dart launcher is fitted** (they throw the robot onto its
  arms). They follow the dart launcher setting: see "Dart launcher setting" below. While locked, those keys do
  the **factory moves the owner had replaced** on keys 1-3:

  | Key | Unlocked (factory) | Locked (default) |
  |---|---|---|
  | 9 | Handstand | **Bow** (factory key 1) |
  | ▲ 2nd row | Forward tumble | **Hands up** (factory key 2) |
  | ▼ 2nd row | Backward tumble | **Sit down**, then stand (factory key 3) |
  | ◀ 2nd row | Left tumble | **Sensor display on** (see below) |
  | ▶ 2nd row | Right tumble | **Sensor display off** |

- **Dart launcher-safe moves:** 139 move lines across 45 routines (sit, punches, attacks, flap arms, fast
  walk, get-ups and others) set ch 16 to 100. That's the factory value for a channel the stock
  robot doesn't use, but on this robot it releases the dart launcher's catch. They now leave ch 16 alone;
  only `dart_load` moves it. The **Power key** stand-up (`standard_pose16`) also switched all 24
  channels on, ch 16 included; it now reads positions and switches on everything except ch 16,
  like the start-up.
- **Every key shows its move on the LCD** and plays a short note (G) before moving, so you can
  see the remote was received. F still plays a note; E is now the dart launcher setting and G the
  battery gauge.

### Dart launcher setting (fitted or not)

`DartFitted = 1` near the top of the program means the dart launcher is on the right hand;
`DartFitted = 0` means it isn't. **IR key E** or **gamepad D** switches it at any time, and the
LCD shows the result. It's also shown at start-up, after the fuel gauge.

| | Dart launcher fitted (1) | Not fitted (0) |
|---|---|---|
| Key 1 / pad A | Aim and fire (only if loaded) | **Bow** (factory key 1) |
| Key 3 / pad B | Load / unload | **Sit down**, then stand (factory key 3) |
| Trigger servo (ch 16) | Switched on at the first load | Never switched on (switched off if it was) |
| Key 9, 2nd-row arrows | Bow, hands up, sit, sensor display (tumbles locked) | **Handstand and tumbles** (factory) |
| LCD line 2 | `1=fire 3=load` | `Factory moves` |

**With the dart launcher set as not fitted, the keys are Hitec's factory layout again**, apart from 2
(sonar walking), E (this setting) and G (battery gauge).

- **Safety:** it won't switch to "not fitted" while the dart launcher is **loaded**. It shows `Unload
  dart launcher first`, because switching the trigger servo off could let a cocked catch go.
- **Not remembered:** the setting goes back to the value at the top of the program when the
  robot is switched off (the MR-C3024 has no simple way to store it). Edit `DartFitted` there
  to change the default.
- **Tumbles:** `TumbleMode` near the top sets how they follow the Dart:
  - `1` (default): allowed only while the dart launcher is set as not fitted
  - `0`: never allowed, e.g. if you're worried about the left grip, which they also land on
  - `2`: always allowed, even with the dart launcher fitted. The LCD warns `Tumbles ON (!)`.

### Fuel gauge

Shown **at start-up** (just before the countdown), **when you press G**, and on the
**battery screen of the sensor display**:

```
Batt 6.8V 72%
###########-----
```

It averages 8 readings of the battery monitor (AD6), converts them to volts
(10 × reading / 256), and estimates the charge from a voltage table for the battery type.
Set the type near the top of the program:
- `BattType = 0`: the stock 5-cell NiMH (full about 7.0 V, empty 5.8 V)
- `BattType = 1`: a 2S LiFePO4 (full about 6.8 V at rest, empty 6.0 V). This also moves the
  low-battery warning to 6.2 V.

It's a **voltage estimate**, not a true fuel gauge:
- Read it with the robot **standing still**: voltage sags while servos work.
- LiFePO4 holds an almost flat 6.5–6.7 V for most of its charge, so its middle percentages
  are rough.
- Check the shown voltage against a multimeter once. If they differ by more than 0.1 V, the
  thresholds in `batt_pct` can be shifted.

A true fuel gauge counts the current going out (coulomb counting). That needs a current
sensor, which comes with the ESP32 upgrade (`..\..\Addons\Per-Limb-Current-Sensing\`).

### Sensor display (◀ / ▶ on the 2nd row)

◀ turns it on, ▶ turns it off. It shows one sensor at a time, with its name on line 1 and the
live reading on line 2, moving on about every 1.5-2 s (`SHOW_PASSES`). The order is AD0 tilt,
AD1 side distance, AD2 light, AD3 sonar, AD4, AD5, then AD6 battery (also shown in volts). It
keeps running while you use other keys, between moves. Use it to find your sensors' normal
readings and set the limits at the top of the file.

### Sonar walking (key 2)

Each pass of the main loop:
1. Reads the chest sonar (AD3) twice and keeps the **nearer** reading, plus the side sensor
   (AD1). The LCD shows `Fwd 45 Side 120` and `Clear: walk` or `Blocked: look`.
2. **Clear** (AD3 ≥ `SONAR_STOP`, 10, about 50 cm): walks forward one step sequence.
3. **Blocked:** turns right, waits 0.3 s to stop swaying, and reads again. If still blocked, it
   turns left twice and reads again. If clear either way, it walks.
4. **Blocked every way:** turns round (`TURNS_ROUND` left turns). It doesn't walk until the
   next pass has read again. After `BOXED_MAX` (3) turn-rounds in a row it stops sonar walking
   (`Boxed in`).
5. **Stops sonar walking** if the sonar reads below 3 (unplugged: `Sonar fault`) or the robot
   falls over (`Fell over`).

**Side sensor (AD1):** off by default (`SideNear = 0`), because which way it reads isn't known
yet. Switch the sensor display on, hold your hand about 15 cm from the sensor and note AD1. If
it reads **higher** when your hand is closer (as Sharp sensors do), put that number in
`SideNear`; from then on anything that close counts as blocked too.

### Fall detection

The owner's version only checked the tilt sensor between keys, and a single reading started a
get-up. Now `fall_check` reads AD0 and, if it looks like a fall, reads again 0.3 s later; only
two agreeing readings count. It runs:
- **every pass of the main loop** (`robot_tilt`), as before
- **at the start of `standard_pose`.** Almost every move ends there, so a fall during any move
  is caught before the robot tries to stand up on the floor. The standing pose is skipped, and
  the main loop runs the right get-up straight away.
- **after every turn in sonar walking,** and **after each stride of fast walking** (key 0), which
  stops early if it has fallen

After a get-up, `standard_pose` checks again. If the robot is still down after `GETUP_MAX` (2)
attempts, it **switches all servos off** and shows `Can't get up / Stand me, key 1`. Stand it
up by hand and press 1: it runs the countdown, reads the servo positions, switches on and
stands.

Limits: the tilt sensor only measures front/back, so it **can't see a fall onto a side**. If no
tilt sensor is plugged in (reading above 250), it never reports a fall.
- **Standing pose centres the hip-roll servos** (ch 4 and 22, set to 100 as in the factory
  pose). The owner's version left them wherever they were, which the new start-up no longer
  forces into place.
- **`grab` loop fixed:** a `GOTO` left its loop after the first grab; it now repeats three
  times. (No key uses it.)
- **Low-battery warning switched back on**, with the owner's bug fixed (it printed "Low Voltage"
  every time it ran, which is probably why they commented it out).

**Not yet compiled:** these changes haven't been through roboBASIC. If it reports an error, the
line number points to it. Things most likely to need a tweak: the `INTEGER` maths for the
battery volts on the sensor display, `FOR n = 1 TO TURNS_ROUND` (a constant as the loop end),
and `RETURN` from inside the `fast_walk` loop. Calls nest at most 4 deep (the controller allows
5).

Each check reads the sensor twice, 0.1 s apart. "LOW", "HIGH" or "JUMPY" (readings differ by
more than 25) counts as a failure. The limits are first guesses: the screen shows every reading,
so adjust the `CONST` values near the top once you've seen what your sensors normally read.

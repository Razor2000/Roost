# Bringing the RoboNova-1 back to life

**Stage 1 of the mission** (`Humanoid/RoboNova1/Mission/README.md`): a robot that stands, walks and turns from the
remote. Next are the other pre-map stages: power (the battery check), zero and
calibrate (stages 3, 4 and 5, `Humanoid/RoboNova1/Mission/Checks.md`).

Built from the Hitec manual on CD2 (`ROBONOVA-Manual-ENG.pdf`, pages 50-65) and the CD2
quick-start poster. The extra checks for an old robot that's been in storage are mine. Work
through the parts in order: each one proves something before you risk the next.

## Part 1: Inspect (no power)

1. **Battery.** Take off the battery cover on the underside (two 3×4 mm thumbscrews) and unplug
   the pack from the controller. The stock pack is a **6 V, 1,000 mAh, 5-cell NiMH**, probably from
   about 2005.
   - If it's swollen, leaking, crusty or corroded, **don't charge it**. Recycle it and get a
     replacement 6 V 5-cell NiMH (about 1,000-2,000 mAh), moving the plug across or using an
     adapter.
   - Even if it looks fine, a 15-20-year-old NiMH pack is unlikely to hold a useful charge.
2. **Frame.** Look for cracked brackets, missing or loose screws, and pinched or frayed servo
   wires, especially at the hips and knees.
3. **Servos.** Gently move each joint by hand, slowly. Feel for grinding, a clicking "skip" (a
   stripped gear) or a joint that's seized. Note any suspect ones.
   Replacement Karbonite gear sets were sold, see `Addons\Mechanical\`.
4. **Wiring.** Open the back body cover. Check every servo plug is seated on the controller with
   the **grey (signal) wire** in the right row. Manual p.42-43 has the servo-to-port map.

## Part 2: Charge

5. With the pack plugged into the controller and the **switch off**, plug the charger into the
   controller's charge jack, then into the wall.
   - The charger LED is **red** while charging and **green** when done. About 70 minutes from
     flat, says the manual.
   - Stay nearby the first time, and stop if the pack gets hot.
6. **Unplug the charger before switching the robot on.** The quick-start poster is emphatic
   about this.

> **Optional, safer first power-up:** if you have a bench power supply, set it to 6.0 V with a
> 3 A current limit and feed it in through the battery connector instead (check polarity
> twice). The current limit protects the servos if something is jammed.

## Part 3: First power-up (factory program, no PC)

The controller keeps the last program uploaded to it. From the factory, power-on runs a
program that puts the robot into its **basic standing pose, arms hanging at its sides**.

7. Stand the robot on a **flat, smooth table**, away from the edge. Keep a finger near the
   switch. Don't hold the robot while switching on (manual warning).
8. Switch on. After a short pause it should move into the standing pose.
   - **Small deviations (under about 5°) are normal**, and the zero-point calibration in step 18
     fixes them.
   - **Switch off immediately** if:
     - a servo buzzes or strains, or the robot lurches into a very wrong pose
     - anything smokes or smells hot
     - a joint looks like it's pushing against its end stop
   
   A stalled servo overheats quickly.
9. After a minute, switch off and touch each servo. **None should be hot.** A hot one is fighting
   a jam or a snagged cable.
10. **IR remote test,** if you have the remote and the IR sensor on the head (plugged into
    **AD7**). Point it at the head:

    | Key | Action |
    |---|---|
    | Power | Motors on, then stand; press again to sit, then motors off |
    | 1 | Bow |
    | 2 | Raise arms |
    | 3 | Sit |
    | ▲ / ▼ | Forward / back |
    | ◀ / ▶ | Step left / right |

    The full table is on manual p.57.

If it was previously owned, the controller may have someone else's program in it, so part 3
might look different. Parts 4-6 put the factory program back.

> **Your robot's likely program** (see `Docs\Previous-Owner-Robot.md`): the previous owner's
> *Full - with remote* program, compiled 2009-11-20.
> - On power-up it shows "I've come to drink your brains.." on an LCD, plays a short tune and
>   stands **without reading servo positions first, so it may jump into the pose quickly.**
> - It then keeps reading a **tilt sensor on AD0**. If that sensor is missing or broken, the input
>   can float and **trigger the get-up routines unexpectedly.**
> - Have your hand on the switch, and **check what's physically fitted before part 3**: an LCD,
>   sensors on the head or chest, and two extra servos on the right arm (a wrist and a "dart launcher").
> - Its remote keys differ from the factory table above. For example, 1 fires the dart and 2 starts
>   autonomous walking; see that README.

## Part 4: Software (PC)

11. Install **roboBASIC v2.5 from CD2**: `CD2\software\robobasicv25e\setup.exe`. That's the
    newer build, and it installs roboBASIC, roboScript and roboRemocon together.
12. Right-click `RoboBASIC-Windows-fix\register_robobasic_ocx.bat` and choose **Run as
    administrator**. Don't use compatibility mode.
    If the icons are still grey, try the Safe Mode trick in that folder's README.
13. **Cable:**
    - Plug the robot's serial programming cable (small jack plug → DB9; a RoboSavvy user says the board jack is 2.5 mm 3-pole) into a **USB-to-RS232
      adapter**. An FTDI-chip adapter is best.
    - The small plug goes **straight down into the jack at the top of the controller**, just
      behind the head.
14. In Device Manager (right-click Start → Device Manager → Ports (COM & LPT)), note the
    adapter's COM number. If it's above COM4, change it to COM1-4 under Properties → Port
    Settings → Advanced.

## Part 5: Connect

15. Robot on the table, cable connected, **switch on**, then open roboBASIC.
16. Set it up:
    - **Set → Controller Type → MR-C3024**
    - **Set → Set Port** → *Com Port (Serial)*, your COM number, leave the 3000 ms timeout
17. **Controller → Controller Information** (the ⓘ icon). If it's talking, you'll see the
    Controller ID, firmware version (e.g. 2.5), memory and the name of the program in it.
    **Write those down**: it's the first proof the robot's brain works.

    **What program is in it?** The same window's *Program* box shows the stored program's
    **name, date, time and size**:
    - **`action_a`, dated around 2005/11, about 8,100 bytes:** that's Hitec's factory template.
      The manual's example shows `action_a`, 2005/11/11, 8103 bytes, which is the size
      roboBASIC reports when compiling the template `action_auto.bas`.
    - **Anything else** (another name, a later date, a different size): a previous owner
      uploaded their own program.

    - **Your robot:** the previous owner's source code survived in
      `Software\roboBasic\Previous-Owner\Full - with remote.bas`, so you can reload it any
      time.

    **Check the firmware version too.** The previous owner may have flashed **i-Bot's custom
    firmware** (2.72-based, for their LCD; see `Addons\LCD-Display\`).
    - If Controller Information shows **2.7x**, or roboBASIC v2.5 can't talk to the robot properly,
      use **roboBASIC v2.72** (`Third-Party\Install\Software\roboBASIC_v272E(20080509)\`), not v2.5.
    - Don't let any version reflash the firmware until you know what's on it.

    The manual describes no way to download the program's *source code* back from the robot,
    because the controller only keeps the compiled version. If the previous owner's program
    matters to you, record what it does first: power it on and try each remote key. Step 17b
    **overwrites it**.

17b. **Reset the program safely** with `Programs\stock\Safe-Idle.bas` (or the folder of the variant it is now). Uploading any program
    replaces the old one; there's no separate "erase". This one does nothing and switches every
    servo off, so the robot stays limp. The previous owner's program is the risky one: at
    power-on it snaps all servos to its standing pose without first reading where they are, then
    may run its get-up routines if the tilt sensor reads oddly.
    - **Power:** use a charged battery, with the charger **unplugged** (the DC socket on the
      board is the charging connector, not a power supply). A brown-out mid-upload just means a
      failed upload; if one fails, simply upload again.
    - **Position:** lay the robot **on its back on a towel**, arms by its sides, with nothing
      it could kick, and keep a hand near the power switch.
    - **Software:** use the roboBASIC version matching the firmware from step 17 (v2.5 for
      2.5). If any window offers to **update or upgrade the firmware, say No**. Uploading a
      program never needs that.
    - Open `Programs\stock\Safe-Idle.bas` and click **Run All** (▶▶). It compiles and uploads.
    - **Check it worked:** switch off, then on again. The robot should stay completely limp:
      no beeps, no movement. Controller Information now shows the program's new name and size.
    - The previous owner's source stays in `Software\roboBasic\Previous-Owner\` if you ever want it back.

## Part 6: Calibrate and reload

18. **Zero points** (manual p.64-65): **Compile → Set Zero Point**, then **Read**.
    **The robot will move**, so let go of it first.
    - Compare its pose to the picture (arms straight out, legs straight).
    - Nudge each servo's number with the ▲/▼ arrows until the joints line up.
    - Click **Write** to save the settings, or **Insert** to send them straight to the robot.
    - The legs matter most: the feet must sit flat, and the legs about 8 mm apart.
    - **If it fails with a connection or power error** while Controller Information works:
      this is the first step that switches the servos on, and a weak battery sags under that
      load and resets the controller. Check the battery (see "If something fails"). The
      quickest test is your bench supply with an inline watt meter, which shows the current
      and the voltage dip (`Addons\Battery-LiFePO4\`, "Bench and battery harness").
19. Open `Programs\stock\Overall-Template-v272-fixed.bas` and click **Run All** (the ▶▶ icon) to
    upload it. (It's the CD1 Overall Template with one fix: roboBASIC v2.72 rejects the
    original because of a missing `ENDIF` at line 220, in the battery-voltage check.)
    The piezo speaker beeps and the robot stands. This puts the factory program back.
    **Your robot: unload the dart launcher first.** The standing pose moves ch 16, the dart launcher's trigger
    catch, to its released position, so a cocked dart launcher fires at start-up (see
    `Addons\Dart-Launcher\README.md`).
20. Test the moves from the IR remote, or from **roboRemocon** on the PC.
    Start with the gentle ones: bow, raise arms, sit/stand. Leave walking, tumbling and the
    handstand until the stand pose and zero points look right.

## If something fails

| Symptom | Likely cause |
|---|---|
| Nothing at all on power-up | Dead battery or connector; try the bench supply |
| One joint limp or twitching | Servo plug loose, wrong row, or the servo has failed |
| Joint grinds or skips under load | Stripped servo gears |
| roboBASIC: "communication error" | Wrong COM port, adapter driver, cable not fully seated, or robot switched off |
| Controller Information works, but zero points (or anything that switches the servos on) fails with a connection/power error | Battery sagging under servo load. Measure it with a multimeter on the battery plug: a healthy charged 6 V pack reads about **6.8-7.2 V** off the robot and should stay **above about 5.8 V** while the servos are on. If it drops lower, or the charger won't finish (blinking green), the pack is worn: replace it with a 5-cell NiMH (6 V, 1000+ mAh), or test with a 6 V bench supply (3 A or more) on the battery plug |
| Compiler: "no ENDIF" at line 220 of the CD1 template | v2.72 is stricter than v2.5; use `Programs\stock\Overall-Template-v272-fixed.bas` |
| Grey toolbar icons / blank code pane | OCX registration; see `RoboBASIC-Windows-fix\` |
| Robot falls when standing | Zero points; redo step 18 |

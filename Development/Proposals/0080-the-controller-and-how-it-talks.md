# 0080: The controller and how it talks: its ports, what each carries, and what that changes

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-11-28; built with 0041 and 0087 as one piece of work: **The work** below; left: D6, E3 and G1; group F parked by proposal 0109) |
| **Opened** | 2026-11-27 |
| **Robots** | Any (the RoboNova first: [0081](../../Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md) is its part) |
| **Where** | On the PC |
| **Area** | A robot's `robot.json` and add-ons; programming (the Program tab, the program makers); the Control Room (the project page, Control, the stages' to-do lists) |
| **Issue** | (none yet) |

## The problem

A robot's controller can be reached in several ways, and the software knows only one bit about
them: **Talks back**, on or off (0061). The RoboNova's
MR-C3024 shows how much more there is:

- it **beeps** (`MUSIC`, the on-board buzzer): out only, heard by the person (or a microphone);
- it **shows text** on the LCD backpack (`PRINT` on the LCD port): out only, seen by the person
  or the camera, and only at 9600 baud with the firmware it has (`firmware.json`);
- it **hears the IR remote** (`REMOCON`): in only, from the person's hand;
- it **talks both ways on ERX/ETX** (`ERX`, `ETX`), through the **Bluetooth module** or a
  **USB-TTL lead** in its place: the only way the PC can drive it and read it while it runs;
- it **takes programs over the programming jack**, but only from roboBASIC.

None of that is written down where the engines can read it. So:

- **The programs hard-code it.** Every RoboNova template says `ETX 4800` itself (66 times in
  `Mapping-Robot.template.bas`), and each one picks its own mix of beeps, LCD lines and serial
  lines. A program made for the Bluetooth module can't say the same things by beeps on Stock;
  [0076](../../Humanoid/RoboNova1/Proposals/0076-show-me-probe.md) writes a second probe for that.
- **The Control Room guesses.** It offers a serial port and a baud to type, whatever the variant
  has; it doesn't know that Stock can only be watched and listened to, that a USB-TTL lead and the
  Bluetooth module are the same port, or that ALL OFF can't reach a robot on the IR remote.
- **Talks back is too coarse.** "Off" covers both "beeps its step numbers and shows them on the
  LCD" and "says nothing at all", which want different to-do lists and different programs.
- **Each new robot repeats it.** The Baja King's ESP32 (USB and Wi-Fi), the arms (USB G-code, a
  display on the board), a quadcopter's telemetry radio: each would be another special case.

## The idea

**Each controller lists its ports, and each port says what it carries, which way, and how the PC
reaches it.** Add-ons fill ports (they already say `"ports": {"uart": 1}`); a variant's ports
are then known, and three things are made from them: the programs, the Control Room's pages, and
which stages' to-do lists apply.

### 1. The controller's ports, in its `robot.json`

`"controller"` grows from a name into a section (the name moves inside it):

```jsonc
"controller": {
  "name": "Hitec MR-C3024",
  "ports": {
    // The kinds of port are a shared list (Software/ports.py); each robot fills in its own.
    "uart":    {"label": "ERX/ETX", "way": "both", "bauds": [4800, 9600], "baud": 4800,
                "carries": ["commands", "readings", "status"], "empty_until": "a link add-on"},
    "display": {"label": "LCD port", "way": "out", "baud_from": "firmware",   // 9600 with i-Bot's build
                "carries": ["status", "readings"], "empty_until": "a display add-on"},
    "ir":      {"label": "IR receiver port", "way": "in", "carries": ["commands"],
                "empty_until": "the IR receiver add-on"},
    "analog_in": {"count": 8, "names": ["AD0", "AD1", "AD2", "AD3", "AD4", "AD5", "AD6", "AD7"],
                  "way": "in", "carries": ["readings"]},
    // built in: always there, nothing plugs in; listed for what they carry, never counted
    "buzzer":  {"label": "on-board buzzer", "way": "out", "built_in": true, "carries": ["status"]},
    "program": {"label": "programming jack", "way": "in", "built_in": true,
                "carries": ["programs"], "pc": "native tool"}
  },
  "channels": [0, 23]                     // its servo channels, first to last (0087)
},
"power": {"pack": "6 V NiMH", "supply_ma": 3000}   // the stock pack, apart from the board (0087)
```

**The port format** (A1, the maintainer, 2026-11-28), shared with
[0087](0087-what-a-variant-has-room-for.md), which counts them:

- **One entry per kind, with a `"count"`** (1 if left out), and **`"names"`** for its pins where the
  robot knows them. An add-on asks by kind and count (`"ports": {"analog_in": 1}`, any free one) and
  may name its pin (`"pins": ["AD3"]`), so two add-ons on one pin are caught.
- **Built-in ports** (the buzzer, the programming jack) say `"built_in": true`: listed for what they
  carry, **never counted**, and an add-on asking for one is a problem. The **IR receiver isn't
  built in**: it's an add-on that fills the `ir` port (the maintainer, 2026-11-28), so a variant
  without it can't be told what to do by the remote.
- **The servo channels** are the controller's (`"channels"`, by number); **the supply** is the
  robot's own `"power"` section, not the board's, and a battery add-on replaces it.
- **A controller add-on's own ports** (`"provides": {"ports": {...}}`) are written exactly like a
  controller's, with what each carries and how the PC reaches it, so the chain (PC → ESP32 →
  MR-C3024) is followed from them:

```jsonc
// the ESP32 sensor head add-on
"impact": {
  "ports": {"uart": 1},                  // fills the MR-C3024's
  "provides": {"ports": {
    "usb":  {"way": "both", "pc": "serial",    "carries": ["programs", "commands", "readings"]},
    "wifi": {"way": "both", "pc": "websocket", "carries": ["commands", "readings", "status"]},
    "i2c":  {"count": 2, "way": "both"}
  }}
}
```

**What a port can carry** is a short shared list, the words the rest of the software uses:

| Carries | Means | Example |
|---|---|---|
| **programs** | A program goes onto the controller | the programming jack (roboBASIC), the ESP32's USB (Arduino) |
| **commands** | The robot is told what to do while it runs | ERX letters; the IR remote's keys |
| **readings** | Numbers come back while it runs | ETX report lines (distance, battery, tilt) |
| **status** | Where it is in its program: ready, step 3, done, fault | three beeps; *Step 3* on the LCD; a `S 3` line |

**How the PC reaches each port** is its `"pc"`, one of a short list: a **transport** of
[0041](0041-links-as-plug-ins.md) (`serial`, `ble-nus`, `websocket`) for a port with a link
on it; **microphone** (beeps); **camera** (an LCD or LEDs, seen on the film); **the person**
(they read it or press the remote and tick the page); **native tool** (roboBASIC, the Arduino IDE).

**Add-ons fill ports.** The Bluetooth module, the HC-05 and the USB-TTL lead all fill `uart`
(only one at a time: ports are already counted); each says how the PC reaches it (`"pc": "serial"`)
and its baud. The LCD backpack fills `display`. A **controller add-on** (the RoboNova's ESP32
head) brings ports of its own (USB, Bluetooth LE, Wi-Fi) and fills one of the first controller's
(`uart`): the software follows the chain, so the PC reaching the ESP32 reaches the MR-C3024
through it.

### 2. What the variant can do, worked out from them

`Software/robots.py` works out, for each variant, **how it talks** (the maintainer's name,
2026-11-27): which ports are filled, what each carries, and how the PC reaches each. Three answers
come out of it, replacing the one bit (the maintainer's choice, 2026-11-27):

| How it answers | When | Example |
|---|---|---|
| **Live** | A port carries commands and readings both ways, and the PC reaches it by a transport | The Bluetooth module, the USB-TTL lead, the ESP32 head |
| **Signs only** | No live link, so it answers by **one sign**, picked by the person: beeps (the Control Room hears them through the microphone) or the LCD (read from the video) | Stock: beeps; Stock with the LCD backpack: beeps or the LCD, whichever is picked |
| **Nothing** | It says nothing at all while it runs | A robot with no buzzer, display or link |

**One sign, never two** (the maintainer, 2026-11-27): with no link, the person picks how the robot
answers back to the Control Room, and the program says everything that way. A variant with only
one (Stock: the buzzer) has it picked already; the pick is kept with the variant and changed on
its *How it talks* card.

**Talks back** (0061) stays the name on the page for *live*, so nothing it built changes: on is
live, off is the other two. The page's mouse-over says which off it is (*"Off: it beeps its
steps"*, *"Off: it shows its steps on the LCD"*), and the to-do lists can use it (below).

### 3. Programs say what they mean; the maker writes it for the ports

Today a template writes the bytes. Instead it says **what** it's telling or asking, and the
program maker writes **how**, for the ports of the variant it's made for:

```basic
' In the template (the same for every variant):
SayStep = 3 : GOSUB say_step          ' "I'm at step 3"
SayVal = Dist : GOSUB say_reading     ' a reading, if anything can carry one
GOSUB hear_command                    ' the next command, from whichever port carries commands
```

The maker adds the `say_*` and `hear_*` routines from one small file per port kind (`say-uart.bas`
sends `S 3`; `say-display.bas` prints *Step 3*; `say-buzzer.bas` beeps three times), for the one
port the program answers by: the live link, or the picked sign. A reading with nowhere to go (a
number by beeps) is left out, and the program's header says so. The baud comes from the port,
never typed in a template.

**Beeps count a step only where the template marks it** (the maintainer, 2026-11-27): counting
takes time (three beeps are about a second) and every routine takes program space, so in the
beeps build an unmarked `say_step` says nothing. A start-up jingle stays, made so it can't be
mistaken for a count.

**Commands come from one list per robot** (the maintainer, 2026-11-27), in its folder and shared
by its programs: each command (forward, turn, scan, servos off) with the letter it takes on a link
and the key it takes on the IR remote, so
`Mapping-Robot` and `Routines` stop having two keymaps, and a command is made only for the
channels the variant has ([0078](0078-a-robot-is-its-moves.md)).

**Each program says what it needs:** `Mapping-Robot` needs *live*; `Routines` needs *commands*
(the IR remote is enough); the show-me probe needs *status*. A program is offered only for a
variant that has what it needs, the way the stages say *needs Talks back*.

**So one program, made for each variant:** the probe on the Bluetooth module answers over it;
the same probe on Stock beeps each channel's number (0076 becomes this probe made for Stock,
not a second program). A robot's programs are made **once per way of answering** (the
maintainer, 2026-11-27), not per variant: a live build, a beeps build and an LCD build, as far as
the robot has each. Fewer builds to compile, and a variant runs the one that matches its link or
its picked sign.

### 3b. What it reads, and what it can do: from the variant's add-ons too

Added 2026-11-28 (the maintainer: how each variant changes the robot's own program, and what it
can be used for). The ports say how a program talks; **the add-ons say what it can sense and move**,
and today the templates keep their own copy of that. `Mapping-Robot.template.bas` starts with 15
settings typed by hand for "your robot": which distance sensor (`SENSOR = 1`, the MaxSonar), its port
(`DIST_PORT = 3`), its stop threshold (`STOP_RAW`, `STOP_IR`), whether it's on a pan servo and which
channel (`HAS_PAN`, `PAN_CH`), the tilt sensor's port and limits (`TILT_PORT`, `TILT_MIN`,
`TILT_MAX`), the low sensors' ports (`LOW_PORT_L`, `LOW_PORT_R`), the battery's (`BATT_PORT`), and
SwivelHips (`HAS_YAW`). They're set per robot on the Program tab, not per variant, and nothing
changes them when a variant's add-ons do: Gyros, compass, turning head moves the tilt sensor to AD5
and puts the Sharp IR on a pan servo, and the program would still read the tilt sensor on AD0 and
never sweep the Sharp.

**So the reading code is made from the add-ons, as the talking code is made from the ports:**

- **Each sensor part says how a program reads it,** per language, in the shared sensor models
  (`Software/sensors.json`, the same entry as its simulator model in
  0091: the maintainer, 2026-11-28), and an add-on
  names its part: the routine that reads it
  (`AD(pin)`, twice and averaged; an I²C read for the compass), how a raw value becomes a distance or
  an angle, and its thresholds (the MaxSonar's *blocked below 3*, about 15 cm; the Sharp's *above
  44*, since its readings rise as things get closer). The pin comes from the add-on's place on the
  controller (0087's `pins`: the MaxSonar on AD3).
- **Thresholds start as the sensor model's default and are then measured** (the maintainer,
  2026-11-28): a stage that measures one (Calibrate, Finds its limits) keeps it with the variant,
  marked measured with where it came from (as `body.json`'s measured values are), and programs use it
  from then on.
- **A template says what it wants, by what the add-ons give:** `GOSUB read_distance`,
  `GOSUB read_tilt`, `GOSUB scan` (a sweep where the distance sensor is on a pan servo, one reading
  where it isn't), `GOSUB read_heading`, `GOSUB read_battery`. The maker writes each routine for the
  variant from the add-on that gives it, as it writes `say_` and `hear_` from the ports; a template
  never names a port, a sensor model or a threshold.
- **The settings that are left are the person's choices**, not facts about the robot (how far to
  walk, how many moves before reporting); the Program tab shows the rest as worked out from the
  variant, read-only, with the add-on each came from.
- **Each program says what it needs, in add-ons' words too:** `Mapping-Robot` needs *distance* and a
  live link; the get-up routine needs *tilt*; a scan needs *scan*. The Program tab offers a program
  only for a variant that has what it needs, and says what to fit for one it hasn't (*"needs a
  distance sensor: Stock has none"*), the way the stages do.
- **Builds by variant:** a program is made for each variant it's used on (its sensors, its ports
  and how it answers), and `compiled.json` records the variant each was made for, so a program on
  the robot made for another variant is warned about (above). Variants with the same sensors and
  the same way of answering share a build.

**What each variant can then be used for** is shown on its project page's *How it talks* card,
renamed **What it can do**: how it answers (live, signs only, nothing), what it senses (the
distance sensor on AD3, the tilt sensor on AD0), what it can be told (by the link, by the remote),
and which programs it can run, each with what it needs. For the RoboNova:

| Variant | Senses | Told by | Runs |
|---|---|---|---|
| Stock | nothing but its servos' positions | the IR remote | the show-me probe, the routines on the remote |
| Current | distance (the chest MaxSonar, AD3), tilt (AD0), light (AD2), the LED pair (AD1) | the link, the remote | the probe, mapping, the routines |
| Gyros, compass, turning head | distance on a pan servo (the Sharp, AD7) and ahead (the MaxSonar, AD3), tilt (AD5), the LED pair (AD1), heading (the compass), balance (the gyros) | the link (no remote: AD7 is the Sharp's) | the probe, mapping with a scan and a heading |

### 4. What changes in the Control Room

- **The project page: a *How it talks* card.** A drawing of the controller with its ports, what's
  in each, what each carries and how the PC reaches it (a key listing only what's drawn), and the
  answer: *Live over the Bluetooth module (COM7)*, or *Signs only: beeps* (or *the LCD*), with the
  pick between them where the variant has both. The Talks back switch stays where it is.
- **Control (0055): the link column offers only the variant's live ports**, by name (*Bluetooth
  module*, *USB-TTL lead*), with the baud filled in from the port. With no live port, the column
  offers the picked sign instead: *Listen* (the microphone) for beeps, or *Watch* (the camera) for
  the LCD. The terminal shows what was heard or read, or ticked, as lines, so a stage's record
  looks the same either way.
- **The Control Room listens for the beeps** (the maintainer, 2026-11-27): with the PC's
  microphone (Web Audio, asked for only when the person presses *Listen*), it counts the buzzer's
  tones and shows each count in the terminal as a status line (*heard: step 3*), so a robot that
  answers with signs only fills in its own record. The person's tick stays, to confirm or correct
  what was heard: motors and a room make noise, so a count is trusted only once it's been checked
  against the film. Nothing heard is kept but the counts. **The tones are picked from a recording** (the maintainer, 2026-11-27):
  a test program at the robot plays candidate pitches while the servos move, and the clearest
  become one pitch for counts and another for faults, written in the robot's ports.
- **The Control Room reads the LCD from the video** (the maintainer, 2026-11-27), when the LCD is
  the picked sign: the camera (the Control Room's robot camera, `Robot-Camera/`) looks at the
  backpack's 16x2 text and shows each new line in the terminal (*read: Step 3*), with the person's
  tick beside it as for the beeps. It reads the text with a text-reading (OCR) library (the maintainer,
  2026-11-28): a download, so what, where from and how big is asked before it's fetched.
- **The programming jack carries programs only** (the maintainer, 2026-11-27): it isn't looked
  into as a live port.
- **ALL OFF says what it can reach.** On a live port it sends the stop; with none it says *no link:
  use the switch* (or the IR remote's Power key, for a program that listens to it). That's a
  Hazard Log line: the stop must never look as if it was sent when it couldn't be.
- **The Program tab shows the build for the variant**, what it needs and which ports it uses, and
  warns when the program recorded on the robot was made for a different variant (*made for the
  Bluetooth module; this variant has none*). `compiled.json` records the variant each was made for.
- **Identify reports the ports the program uses**, where the program can say so (its header line).
- **The stages' to-do lists** (0061's `actions` and `actions_without`) can also be picked by what
  it carries: a stage can say *needs status* (the show-me probe, the power ramp's step beeps), so
  a robot that says *nothing* is told what to fit, rather than given a list it can't do.
- **On the Sim side**, the demo robots get ports from the generic add-ons; the simulated robot's
  beeps play in the browser and its LCD lines are drawn on the model (0054), so a program made for
  signs only can be tried before it goes on the robot.

### Other robots

| Robot | Its ports (sketch) | How it answers |
|---|---|---|
| The RoboNova (Stock) | buzzer, programming jack; the IR receiver (an add-on, fitted as sold); uart and LCD port empty | Signs only |
| The RoboNova (Bluetooth module, or the USB-TTL lead) | the same, uart filled | Live |
| The Baja King's ESP32 | USB (programs, live), Wi-Fi (live), its LEDs | Live |
| The arms (Marlin or GRBL) | USB (G-code: commands, readings), the board's display and buzzer | Live |
| A demo robot | from its generic add-ons | Whatever they give |

## Why it's worth it

- **One program for every variant,** not a probe for the Bluetooth module and another for Stock,
  and no hand-typed baud to get wrong.
- **The Control Room shows only what will work** with the variant in front of it, and says how
  to follow it when the PC can't read it: the first stages of a stock robot (0061) get a page
  that fits them.
- **The stop is honest** about what it can reach.
- **A new robot is its ports,** filled in once, not a new special case in the Control Room or a
  new template: helpful for series 3, *any robot* (`../../Mission/README.md`).
- It's the piece between 0041 (how bytes travel and what they mean) and 0055 (the page): 0041
  says how to talk on a port, this says which ports there are. **The two are done together**
  (the maintainer, 2026-11-27): 0041's `"link"` section becomes the live ports' part of this one
  (a live port names its transport), so `robot.json` has one place for both. The dialect is each
  program's, not the port's (the maintainer, 2026-11-28): the same port speaks letters under
  `Mapping-Robot.bas` and the probe's bytes under `Probe.bas`.

## What it would change

- **Shared or a robot's?** Shared: the kinds of port and what they can carry
  (`Software/ports.py`, with its test), working out a variant's ways to talk (`Software/robots.py`,
  `Software/addons.py`: an add-on's port gets `"pc"` and its settings), the microphone listener
  (`Software/Control-Room/js/`), the program makers' `say_`
  and `hear_` routines for each language (`Software/Programming/`), the Control Room's card and
  pages. **The robot's:** its controller's ports in its `robot.json`, its add-ons' `addon.json`, its
  commands list, and its templates rewritten to say what they mean: the RoboNova's are
  [0081](../../Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md).
- `robot.json`'s `"controller"` becomes a section; `Software/Control-Room/js/project.js` reads its
  name from inside it. `"talks_back"` on a controller (the arms) is then worked out from its ports.
- Pages: the project page's card, Control's link column (0055), the Program tab, ALL OFF's message.
  `Product/Site-Map.md` and `Product/Features.md` once built.
- `Development/Glossary.md`: **how it talks** (a variant's ports and what they carry), **port**
  (already the add-ons' word for a socket on the controller), what it **carries** (programs,
  commands, readings, status), and **live** / **signs only** / **nothing**.
  Not "channel": that's a servo's number.
- Decisions to read first: 0004 (never reflash: the LCD port's baud comes from the firmware on
  it), 0029 (comments in `robot.json`), 0033 (variants), 0041 (the match rule, if film-only
  checks change).
- **Safety:** no new hardware, but ALL OFF's reach changes what the person must do to stop the
  robot. A Hazard Log line for it, and the IR remote's Power key as a stop only where the program
  listens for it (`../Hazard-Log.md`).
- Nothing from anyone else.

## How we'd know it works

- `Software/test_ports.py`: every robot's ports are sound (known kinds, add-ons fill ports that
  exist, one link per uart, the chain through a controller add-on ends at the controller), and each
  variant's answer comes out as expected (RoboNova Stock: signs only, beeps; with the LCD
  backpack: signs only, the picked sign; with the Bluetooth module: live). PC-tested.
- The program makers: a live, a beeps and an LCD build from one template; `test_robot_program.py`
  checks the lines sent, the beeps (as `MUSIC` calls) and the LCD text (as `PRINT`s) in each;
  the regenerated Bluetooth builds say exactly what today's do. PC-tested, then
  compiled in roboBASIC, then robot-tested by the maintainer (with a date).
- The Control Room: the card and Control's column for each demo robot and the RoboNova's variants;
  ALL OFF's message with no live port (`npm run typecheck`, the page tests).

## Other ways

- **Keep the templates' settings, filled in from the variant** (the maker writes `DIST_PORT = 3`
  from the add-ons, and the templates stay as they are): less to change, but a template still
  picks among sensor models with `IF SENSOR = 1`, and a new sensor still means editing every template.

- **Keep Talks back as one bit, and write the second programs by hand** (0076's way). Fine for one
  robot and one probe; every program that needs to run on Stock and on the Bluetooth module is
  then two, and the next robot repeats it.
- **Put the ports in 0041's `"link"` section.** A link is one live way to the PC; beeps, the LCD
  and the programming jack aren't links, and the programs need them too. So the other way round:
  0041's `"link"` becomes the live ports' part of this (agreed, above).
- **Every sign at once** (a step to the LCD *and* the buzzer). It was the first draft; the
  maintainer chose one sign, never both (2026-11-27): one way for the Control Room to follow it,
  and less program space.
- **Keep Talks back on/off**, saying which kind of off only in its mouse-over. Less to change, but
  the stages couldn't tell *beeps its steps* from *says nothing*.
- **Trust the microphone alone.** Tone counting in a room with motors running is unproven, so the
  person's tick stays beside it.

## Open questions

Answered by the maintainer on 2026-11-28 (0041's, under its **Discussion**): **Where links live:** `Software/Links/` (`transports/`, `dialects/`), beside the engines; `Software/commands.py`'s controllers (Probe.bas, the SSC-32, the Maestro) become dialects there. **How the browser finds them:** a generated `Software/Links/links.json`, made from the folder, listed in `Development/generated.json`, `check_all.py` failing if it's stale (it works on the hosted copy). **The letters dialect's version:** no version in the `?` reply means v1, so `Mapping-Robot.bas` doesn't change; a later version says itself. **G-code:** the transports stay send and readLine; the G-code dialect queues, sending a line and waiting for `ok` (or an error) before the next. **Before or with 0027:** this first, with 0080 (phase 3); 0027's Bluetooth LE and Wi-Fi are transport files afterwards (phase 7).

## The work: 0080 and 0087 together (a draft, 2026-11-28)

**One list for both** this proposal and [0087](0087-what-a-variant-has-room-for.md) (what a variant
has room for), since the maintainer asked for them to be built as one piece of work (2026-11-28);
0041 comes in with this one. Each step says which proposal it's from. **Nothing here starts until
both are Accepted**; the marks are a draft, checked again then. "Settled" steps go to the
settled-step agent one at a time once the steps before them are done.

**A. The formats (first, since everything reads them)**

- [x] **A1. One port format for both** (0080, 0087): decided with the maintainer on 2026-11-28 (**The
  port format**, under **The idea**): a count per kind with optional pin names, channels in the
  controller, the supply in the robot's `"power"`, built-in ports listed but not counted (the IR
  receiver an add-on), `provides` in the controller's own format. Left to do: write it into the
  docstring of `Software/ports.py` when A3 makes it, and into `Software/addons.py`'s (`pins`) with A5.
  *Settled* (folded into A3 and A5). Done 2026-11-28: in `ports.py`'s and `addons.py`'s docstrings.
- [x] **A2. With 0041:** the transports and dialects, and its `"link"` as the live ports' part
  (0080). *Needs judgement* (0041's questions answered 2026-11-28: `Software/Links/`, with
  `commands.py`'s controllers as dialects there; a generated `links.json`; letters v1 with no
  version given; the G-code dialect queues on `ok`). Split 2026-11-28 into five, done in order:
  - [x] **A2a. The folder, and the controllers as dialects:** `Software/Links/` with its README (what
    a link, a transport and a dialect are, and the contract each keeps); `dialects/letters.md`, the
    letters spec (moved from `rnmap/protocol.py`'s comment, which then points to it: no version means
    v1); `dialects/probe.py`, `ssc32.py`, `maestro.py`, each controller's bytes, found by looking in
    the folder; `commands.py` (and its test) moved into `Software/Links/`, its controllers those
    dialects; `make_links.py` writing `links.json` (in `Development/generated.json`; a test fails if
    it's stale); the glossary's link, transport, dialect. `commands.py` leaves Pyodide's list: the
    hosted copy reaches no robot (the maintainer, 2026-11-28). *Needs judgement.*
    Done 2026-11-28, PC-tested: `Software/Links/` (README, `dialects/letters.md`, `probe.py`,
    `ssc32.py`, `maestro.py`, `commands.py`, `make_links.py`, `links.json`, the tests); `commands.py`
    finds the controller dialects by looking in the folder and gives the same bytes as before
    (`test_commands.py` 12 of 12, unchanged); `test_links.py` 4 of 4; the probe's commands tried in
    the browser through the restarted server; the old `Software/commands.py` in the Recycle Bin.
  - [x] **A2b. The G-code dialect:** `dialects/gcode.py` sends a move's lines one at a time, each
    after the arm's `ok` (an `error` stops it), against a transport's `send` and `readLine`; tested on a
    fake arm. *Needs judgement.* Done 2026-11-28, PC-tested: `send_lines(transport, lines)`: comments
    and blank lines never sent; `ok` (with Marlin's numbers too) sends the next; Grbl's `error:N`,
    Marlin's `Error:`, `ALARM` and `!!` stop the move, naming the line and the reply, nothing after it
    sent; any other line (`busy`) is kept and the wait starts again; silence past the timeout (10 s a
    line) stops it, so a dropped link is noticed. Python only: the Control Room drives no arm until
    0025. Tested in `test_links.py` on a fake arm (8 checks, the example arm's first move among them).
  - [x] **A2c. The transports moved in:** `transports/serial.js`, `demo.js` (from the Control Room's
    `link.js`), `serial.py`, `sim.py` (from `run_robot.py`), the contract test (`test_links.py`,
    `test_links.mjs`: a loopback, a timeout, closing twice, a lost link reported). *Needs judgement.*
    Done 2026-11-28, PC-tested: each a `Transport` keeping the contract (`open(settings)`,
    `send`, `readLine(ms)`, `close()`), taking what it needs in its settings (the page's port, baud and
    raw log; the Python session; an arena and a profile); a lost link now reported (`ConnectionError`,
    or a rejected `readLine` in the page, at once to whoever is waiting). `links.py` loads one by its
    path, so `serial.py` can't hide pyserial. `run_robot.py` and `app.py` use them (the name `SimLink`
    kept), `link.js`'s `SerialLink` and `DemoLink` are thin subclasses passing the page's choices, and
    the page's Python gets `links.py` and `transports/sim.py` in `/Links/` (`LINKS_FILES`, checked by
    `test_app.py`). Tests: `test_links.py` 19, `test_links.mjs` 9, `test_app.py` 41; tried in the
    browser: the demo robot connected, answered its header and walked forward, the map updating.
  - [x] **A2d. The letters dialect's code:** `letters.py` and `letters.js` (from `run_robot.py`'s and
    `link.js`'s `exchange()`), the mapper and the Control Room calling them. Done 2026-11-28 (PC-tested):
    one `exchange(transport, letter, header, timeout)` in each language, returning ok, the lines and why;
    `on_raw` logs each line, `on_line` feeds it and can stop the exchange with a reason (the page's
    unknown sensor, or Disconnect pressed meanwhile); another program answering the header stops it,
    naming Probe.bas when it's that. `run_robot.py --sim 6` scores as before; the page's Python gets
    `dialects/letters.py` too (`LINKS_FILES`, each file's folder made from its path). Tests:
    `test_links.py` 25, `test_links.mjs` 14; tried in the browser: the demo robot's header, scan and
    a forward walk, logged line by line, no errors.
  - [x] **A2e. A live port names its transport, each program its dialect,** and the Connection tab
    offers only the robot's. Decided by the maintainer, 2026-11-28: the dialect goes **on each
    program**, not the port (what's running decides it), and it's **built now with a fallback**: a
    robot whose ports don't say yet how the PC reaches them (until B1 and B2) keeps Real and Sim as
    always. Done 2026-11-28 (PC-tested): a link add-on says `"pc"` and `"baud"` in its impact
    (`Software/addons.py`, checked against `ports.PCS`); `robots.py`'s `links(variant)` gives the
    transports of its live ports (the controller's ports, add-ons' own ports and link add-ons; a port
    is live when it carries commands, isn't `empty_until` and the PC reaches it by a transport), or
    None while nothing says, with why; `/api/robot` passes them on. The Real/Sim switch turns Real
    off for a variant with no live link, or one whose link the page hasn't got (only serial so far);
    the Connection tab says how the PC reaches the variant. A roboBASIC program says its dialect in a
    `' Speaks: letters` line (`Mapping-Robot.bas` letters, `Probe.bas` probe, from their template
    and `make_probe.py`; the step programs, which only send status lines, and `Owner-Safe-Start.bas`'s
    gamepad say none until 0081's builds); a firmware build says `"speaks"` (the Moveo's and Thor's
    G-code, the Baja King's sketch letters). `programs.py` and `firmware.py` read and check them, the
    Program tab tags each, and Identify says which dialect answered. Tests: `test_robots.py` 92,
    `test_programs.py` 26, `test_firmware.py` 20; tried in the browser: the RoboNova's Connection tab
    (not listed yet: Real and Sim), the switch with no link, a websocket-only link and serial, the
    Program tab's tags, and Identify on the demo robot (Mapping-Robot, speaks letters v1).
- [x] **A3. The kinds of port and what they carry** (0080): `Software/ports.py` (the kinds, the
  carries list, `problems()` for a controller section) and its test; `check_all.py` runs it; the
  glossary's words (how it talks, port, carries, live, signs only, nothing; mount).
  *Settled* (2026-11-28; A1 decided). The design (the format is **The port format** above):
  - `KINDS = ("servo", "analog_in", "digital_in", "i2c", "uart", "display", "ir", "buzzer",
    "program", "usb", "wifi", "ble")`; `CARRIES = ("programs", "commands", "readings", "status")`;
    `WAYS = ("in", "out", "both")`; `PCS = ("serial", "ble-nus", "websocket", "microphone",
    "camera", "the person", "native tool")`; `FIELDS = ("label", "count", "names", "way",
    "carries", "built_in", "pc", "bauds", "baud", "baud_from", "empty_until")`.
  - `problems(ports, where="ports")`: `ports` is `{kind: entry}`; returns a list of strings, `[]`
    if sound. Each kind in `KINDS`; each entry a dict whose keys are all in `FIELDS`; `way` given
    and in `WAYS`; `carries`, if given, a list of `CARRIES`; `count`, if given, a whole number of 1
    or more (1 if left out); `names`, if given, a list of distinct strings exactly `count` long;
    `built_in`, if given, true or false; `pc`, if given, one of `PCS`; `bauds`, if given, a list of
    whole numbers above 0, and `baud`, if given, a whole number above 0 that is one of `bauds` when
    both are given; `label`, `baud_from` and `empty_until`, if given, text. Also
    `count(entry)` (its count, 1 if left out). Standard library only, a docstring like `addons.py`'s.
    No robot's files change in this step (B1 moves the ports).
  - `Software/test_ports.py`, in `check_all.py`'s `TESTS`: 0080's RoboNova sketch (uart, ir,
    analog_in with 8 names, buzzer and program built in) has no problems; and each is caught: an
    unknown kind, an unknown field, a port with no way, an unknown carry, `names` not `count` long,
    a `baud` not in its `bauds`, a `pc` not in `PCS`.
  - `Development/Glossary.md`: entries for **How it talks**, **Port** (a kind of socket on a
    controller: `Software/ports.py`), **Carries** (programs, commands, readings, status), **Live /
    Signs only / Nothing**, **Mount** (a place on the body one part fills: 0087), each a row like its
    neighbours, in its alphabetical place; extend a row that's already there rather than add a second.

  Touches: `Software/ports.py` (new), `Software/test_ports.py` (new), `Development/check_all.py`,
  `Development/Glossary.md`. Done when: `check_all.py` passes (all but "Saved simulation results up
  to date", out of date before this step), and `test_ports.py` passes the checks above.
  Done 2026-11-28 by the settled-step agent, checked against the done-test: `ports.py`'s lists exactly
  as above, `test_ports.py` 17 of 17, five glossary rows (How it talks, Live / Signs only / Nothing,
  Port, Carries, Mount), the full check failing only on the queued results. PC-tested.
- [x] **A4. The mount lists and a drawn part's mount** (0087): `Software/Addons/mounts.json` from
  0087's tables; `body.py`'s part keys get `"mount"`, checked against the kind's list and the
  robot's own. *Settled* (2026-11-28). The design:
  - `Software/Addons/mounts.json`, plain JSON: `{"about": "...", "kinds": {kind: {mount: count}}}`,
    with 0087's tables exactly: **humanoid** head 1, chest 1, back 1, shoulder_l 1, shoulder_r 1,
    hand_l 1, hand_r 1, low_front 1, inside 2, battery 1; **car** roof 1, bumper_front 1,
    bumper_rear 1, side_l 1, side_r 1, deck 1, underneath 1, inside 2, battery 1; **arm** tool 1,
    wrist 3, base 2, inside 1; **hexapod** top 1, front 1, rear 1, underneath 1, feet 6, inside 2,
    battery 1; **quadcopter** top 1, underneath 2, front 2, rear 1, side_l 1, side_r 1, stack 2,
    battery 1. Its "about" says what a mount is (0087), that the inside and stack counts are guesses
    until a robot gives its own (robot.json "mounts" replaces a count, or adds a place), and that
    `Software/body.py` and (from A5) `Software/addons.py` read it.
  - `Software/body.py`: `"mount"` added to `PART_KEYS` and to the docstring's list of part fields
    (the place on the body the part fills, from its kind's list in `Addons/mounts.json` or the
    robot's own); a function `mounts(kind, own=None)` giving `{mount: count}`, the kind's list with
    `own` (a robot.json "mounts" dict) laid over it; `problems(b, name, kind, servo_values=None,
    mounts=None)` gains `mounts` (the robot's own, optional): a part's `mount`, if given, must be
    text naming one of `mounts(kind, mounts)` when the kind has a list (any text when it hasn't).
    `Development/check_all.py`'s body check passes `rb.data.get("mounts")` to it.
  - `Software/test_body.py`: a known mount ("head" on a humanoid) is accepted; an unknown one
    ("nose") is reported, naming the part; a robot's own place ("backpack", passed as its mounts) is
    accepted; `mounts("humanoid", {"inside": 3})["inside"] == 3`.
  - `Software/Addons/README.md`: a row for `mounts.json` in its table.

  Touches: `Software/Addons/mounts.json` (new), `Software/body.py`, `Software/test_body.py`,
  `Software/Addons/README.md`, `Development/check_all.py`. Done when: `check_all.py` passes (all but
  "Saved simulation results up to date"), and `test_body.py` passes the checks above.
  Done 2026-11-28 by the settled-step agent, checked against the done-test: the five tables exactly,
  `test_body.py` 80 of 80 (six new checks), the full check failing only on the queued results. It
  stopped on one thing the step missed: `addons.generic()` read `mounts.json` as an add-on (every
  `.json` in `Addons/` is one); fixed outside its files, `addons.NOT_ADDONS`. PC-tested.
- [x] **A5. The add-on format and `fit()`** (0087): `addons.py` takes `mounts` (by kind for a
  generic add-on), `provides`, `many`, and `per` multiplying mounts; `fit(used, controller, mounts,
  drawn)` gives used, have and problems: a port kind it hasn't got, a channel taken twice or outside
  the controller's, a full mount, and current over the supply as a warning. *Settled* (2026-11-28).
  The design (plain data in, so it's wired into `robots.problems` at C1, not here):
  - **The format** (`addons.py`, its docstring's impact list too): `IMPACT_KEYS` gains `"mounts"`,
    `"pins"` and `"provides"`; `KEYS` (the add-on's top level) gains `"many"`.
    - `impact.mounts`: `{mount: count}`, or for a generic add-on `{kind: {mount: count}}` (a value
      that's a dict means by kind). Multiplied by `per`, like ports.
    - `impact.pins`: a list of pin names it takes (`["AD3"]`: 0080's port format, the port's
      `names`); never multiplied.
    - `impact.provides`: `{"ports": {kind: entry}}` (an entry in A1's format, checked by
      `ports.problems`), and/or `"supply_ma"` (a number above 0: a power add-on's supply, in place of
      the robot's).
    - `many`: true if the add-on may be fitted more than once in one variant (two grippers);
      false if left out.
  - **`impact(a, s=None, kind=None)`** gains `kind`, and its result gains `"mounts"` (the kind's,
    for a generic add-on: `{}` if the kind isn't listed), `"pins"` (a list) and `"provides"` (as
    given, `{}` if none). `problems(a)` checks the three new impact keys and `many` as above (a
    `mounts` count a whole number of 1 or more; `pins` a list of distinct text; `provides` only
    `ports` and `supply_ma`).
  - **`fit(fitted, ports=None, channels=None, mounts=None, supply_ma=None, kind=None, drawn=())`** ->
    `{"used": {...}, "have": {...}, "problems": [...], "warnings": [...]}`, where `fitted` is
    `[(add-on, settings)]` (a variant's, as `robots.Robot.fitted` gives); `ports` the controller's,
    either `{kind: count}` (today's `variants.json` `"ports"`) or `{kind: entry}` (A1's format: its
    count `ports.count(entry)`, and a `built_in` one counts as 0 for add-ons; None: not checked, as for
    a robot whose `variants.json` gives none, the demo robots today); `channels` the
    controller's channel numbers (None: not checked); `mounts` the robot's places, `{mount: count}`
    (`body.mounts(kind, own)`; None: not checked); `supply_ma` the robot's (None: not checked); `drawn`
    the mounts the robot's own drawing's parts already fill (a list of names, one per part). `used`
    and `have` each hold `"ports"`, `"channels"` (used: a list), `"mounts"` and `"current_ma"`; have's
    ports include every fitted add-on's `provides.ports`, and a `provides.supply_ma` replaces the
    supply. The problems (each naming the add-ons involved):
    - a port kind an add-on takes that the controller hasn't got ("<id> needs 1 can port; it has none");
    - a port kind taken more times than there are ("its add-ons need 2 uart ports; it has 1: <ids>");
    - a pin taken by two add-ons, or a pin not among its port's `names` when they're given;
    - a channel taken by two add-ons; a channel not among `channels` when given;
    - a mount it hasn't got; a mount taken more times than it holds, less what `drawn` fills;
    - an add-on fitted twice that hasn't `many`.
    The one warning: the add-ons' `power_ma` summed over the supply ("draws up to 900 mA; its supply is
    600 mA").
  - **Tests** (`Software/test_robots.py`, made-up add-ons and data, nothing on disk): a variant over
    a port; a port kind the controller hasn't got; a channel taken twice; a channel outside the
    controller's; a pin taken twice; two add-ons wanting one mount; a drawn part filling the only
    head; a controller add-on's `provides` making room (two i2c add-ons fit only with it); a battery's
    `provides.supply_ma` replacing the supply; the current warning, a warning not a problem; an add-on
    fitted twice (refused) and with `many` (fine); a generic add-on's mounts by kind (a humanoid's
    head, a car's roof); `per` multiplying mounts; ports given as counts and as A1 entries giving the
    same; and every robot's every variant through `fit()` with its `variants.json` `"ports"` (None
    where it gives none) and no channels, mounts or supply has no problems.

  Touches: `Software/addons.py`, `Software/test_robots.py`. Done when: `check_all.py` passes (all but
  "Saved simulation results up to date"), and `test_robots.py` passes the tests above.
  Done 2026-11-28 by the settled-step agent, checked against the done-test: `test_robots.py` 85 of
  85 (20 new), the full check failing only on the queued results; every RoboNova variant fits its
  ports (gyros-head using all 8 analog inputs), and an add-on fitted twice is refused. Small choices
  the step left open, made by the agent: pin names are pooled from every port's `names` (not
  matched to the kind); `provides.ports` isn't multiplied by `per`; of several `supply_ma`, the last
  wins; a flat `mounts` on a generic add-on applies to every kind; one problem line per add-on for a
  port kind the controller hasn't got, one summed line for too few. PC-tested.

**B. Each robot's numbers**

- [x] **B1. The controller section in every robot** (0080, 0087): `"controller"` becomes a section
  (its name inside), with its ports (A1's format) and channels, and the robot's `"power"` beside it; `variants.json`'s `"ports"`
  moves into it and goes; `robots.py` reads it there, `project.js` reads the name from inside it,
  and `addrobot.py` copies it into a new robot. The demo robots first. *Settled once A1 and A3 are
  done* (the demo robots, whose numbers are typical); the real robots' channels and supply are
  *needs judgement* (from their manuals, marked guesses until measured). Touches: every
  `robot.json` and `variants.json`, `Software/robots.py`, `Software/addrobot.py`,
  `Software/Control-Room/js/project.js`, their tests. Done when: `check_all.py` passes, and no
  `variants.json` has `"ports"`. Split 2026-11-28 into two:
  - [x] **B1a. The section, the demo robots' numbers, the real robots' ports moved.** *Settled*
    (2026-11-28; A1 and A3 done; the format is 0087's, "a robot's robot.json"). The design:
    - **The format** (`robot.json`): `"controller": {"name": text, "about": text (optional),
      "channels": [first, last] (optional: whole numbers, 0 or more, first ≤ last), "ports": {kind:
      entry} (optional, `ports.problems()`)}`; beside it `"power": {"pack": text, "supply_ma": a
      number above 0}` (optional). A string `"controller"` is a problem from now on ("should be a
      section: {name, about, channels, ports}"). A `"servo"` kind isn't listed on the demo
      controllers: step C1 works free servo sockets out from `channels` (0087), so a typed count isn't
      needed there.
    - **`Software/robots.py`:** `controller()` (the section, `{}` without one); `controller_channels()`
      (the list `first..last`, or None); `ports()` (the section's ports, or None); `supply_ma()`
      (`power.supply_ma`, or None). `problems()` checks the section and `"power"` as above (unknown
      keys too: `CONTROLLER_KEYS = ("name", "about", "channels", "ports")`, `POWER_KEYS = ("pack",
      "supply_ma", "note")`). The variants check that compared add-ons' ports with `variants.json`'s
      `"ports"` reads `ports()` instead (counting each entry with `ports.count()`, a `built_in` one as
      0). `"ports"` leaves `FILE_KEYS` and `FILE_ORDER`. `talks_back()`'s message uses the
      controller's name. `summary()` gains `"controller": controller().get("name", "")`. `links()`
      already reads `controller().get("ports")`; make it use `ports()`.
    - **The demo robots' controllers** (typical numbers; `"about"` says "typical: change it to your
      board's"). Every entry has `"way"`; `analog_in` names are `AD0`… as many as its count.
      - **Example-Humanoid, Example-Humanoid-18:** `"a 24-channel servo controller"`, channels
        `[0, 23]`; ports `uart` (label "TX/RX", way both, carries commands/readings/status, pc serial,
        baud 9600, bauds [9600, 115200]), `analog_in` (count 8, way in, carries readings), `i2c`
        (way both, carries readings), `buzzer` (built_in, way out, carries status, pc microphone),
        `program` (built_in, way in, carries programs, pc native tool). Power: `"6 V NiMH, 5
        cells"`, supply_ma 3000.
      - **Example-Spider:** as the humanoid's, but `"a 32-channel servo controller"`, channels
        `[0, 31]`; power `"7.4 V LiPo, 2 cells"`, supply_ma 5000.
      - **Example-Car:** `"a microcontroller board with a motor driver"`, channels `[0, 3]`; ports
        `usb` (built_in, way both, carries programs/commands/readings/status, pc serial, baud 115200),
        `uart` (way both, carries commands/readings), `analog_in` (count 4, way in, readings),
        `digital_in` (count 4, way in, readings), `i2c` (way both, readings). Power: `"7.2 V NiMH, 6
        cells"`, supply_ma 3000.
      - **Example-Arm:** `"a 3D-printer board running G-code firmware"`, channels `[0, 5]`; ports
        `usb` (built_in, way both, carries programs/commands/readings/status, pc serial, baud 115200),
        `uart` (way both), `digital_in` (count 6, way in, readings: the end stops), `analog_in`
        (count 4, way in, readings), `i2c` (way both). Power: `"12 V supply"`, supply_ma 5000.
      - **Example-Quadcopter:** `"a flight controller"`, channels `[0, 7]`; ports `usb` (built_in,
        way both, carries programs/status, pc native tool), `uart` (count 2, way both, carries
        commands/readings/status, pc serial, baud 57600: a telemetry radio and a GPS), `analog_in`
        (way in, readings: the battery), `i2c` (way both, readings). Power: `"3-cell LiPo, through a
        5 V regulator"`, supply_ma 3000.
    - **The real robots, mechanically** (their channels and supply are B1b): the string becomes
      `{"name", "about"}`, split where the string already splits, and `variants.json`'s `"ports"`
      moves into `"ports"` as `{kind: {"count": n, "way": ...}}` (way: `analog_in`, `digital_in`
      "in"; `i2c`, `uart` "both"; `servo`, `display` "out"; a count of 1 written as no `"count"`):
      RoboNova `{"name": "Hitec MR-C3024", "about": "programmed in roboBASIC v2.72 (never reflash its
      firmware)"}`; Moveo `{"name": "Arduino Mega + RAMPS 1.4", "about": "running Marlin (G-code)"}`;
      Thor `{"name": "Arduino Mega + Thor's ControlPCB", "about": "running AngelLM's GRBL fork (7
      axes, G-code)"}`; Baja King `{"name": "ESP32 (designed, not built)", "about": "for now its
      RadioLink R6F receiver (steering, throttle) and TBLE-02S ESC; the ESP32 on the car is designed,
      not built (Computer-Control.md)"}`; Spider `{"name": "unknown yet", "about": "drawn and
      simulated, not yet connected"}`. Any `//` comment above the line says what the section is.
    - **`Software/addrobot.py`:** a new robot gets its demo's `"controller"` and `"power"` (or, made
      from a robot, that robot's, when it has them), then the answers: `controller.name` replaces the
      name, `controller.channels` (a count n) becomes `[0, n-1]`, `controller.link` (`"<pc>
      <baud>"`, e.g. `"serial 9600"`) sets `pc` and `baud` on its first port that carries commands
      (a problem if the pc isn't one of `ports.PCS`). The README line `Controller: …` uses the name.
    - **`Software/Control-Room/js/project.js`:** the hosted copy's `talks_back_why` reads
      `rbj.controller.name` (a string `rbj.controller` still read, for a page cached before this).
    - **Tests:** `test_robots.py`: every robot's section is sound; no `variants.json` has
      `"ports"`; each problem caught (a string controller, an unknown key, channels `[5, 2]`, a bad
      port, `supply_ma` 0); the RoboNova's `ports()` has its 8 `analog_in`, `controller_channels()`
      None until B1b, the example humanoid's `[0..23]` and `supply_ma()` 3000. `test_addrobot.py`: a
      new humanoid gets the demo's section; the answers' name, channels 18 (`[0, 17]`) and link
      `"serial 115200"` applied; a bad pc caught.

    Touches: every `robot.json` and `variants.json`, `Software/robots.py`, `Software/addrobot.py`,
    `Software/Control-Room/js/project.js`, `Software/test_robots.py`, `Software/test_addrobot.py`,
    and the docs that describe `robot.json`'s keys or `variants.json`'s `"ports"` (find them with a
    search). Done when: `check_all.py` passes (all but "Saved simulation results up to date"), no
    `variants.json` has `"ports"`, and the tests above pass.
    Done 2026-11-28 by the settled-step agent, checked against the done-test: every robot's section
    sound, no `variants.json` with `"ports"`, `test_robots.py` 109 and `test_addrobot.py` 64. Two
    small calls of its own: a `controller.link` answer may leave out the baud (only `pc` set); and
    until C1 counts free servo sockets from the channels, `test_robots.py`'s "every variant fits"
    check gives a controller with no `servo` entry a large one (Example-Humanoid-18's grip asks for one).
  - [x] **B1b. The real robots' channels and supply,** from their manuals and records, each marked
    where it came from (`"documented"` or a guess in its `"note"`): the MR-C3024's channels, the
    RoboNova's pack; the arms' and the car's. *Needs judgement.* Decided by the maintainer and done
    2026-11-28 (PC-tested): no figure without a source. The RoboNova's channels `[0, 23]` (the manual,
    printed page 2: up to 24 servos) and its pack (6 V NiMH, 5 cells, 1,000 mAh: pages 2 and 6-7), with
    **no `supply_ma`** until 3 Power measures what's left for add-ons; its typed `"servo": 8` dropped
    (step C1 works spare sockets out from the channels). The Moveo `[0, 4]` (5 axes), Thor `[0, 6]`
    (its GRBL fork's 7 axes), the Baja King `[0, 1]` (its ESP32's steering and throttle outputs,
    `Computer-Control.md`), none with a supply; the Spider stays unknown. A section's
    `"documented": {key: where it came from}` (as in `body.json`) is checked by `robots.py`. Tests:
    `test_robots.py` 112.
- [x] **B2. The RoboNova's ports and its link add-ons' `"pc"`**
  ([0081](../../Humanoid/RoboNova1/Proposals/0081-the-robonovas-ports.md), the robot's own part).
  Done 2026-11-28 (PC-tested; 0081 accepted by the maintainer the same day): its ports from 0081's
  table, the IR receiver on AD7 by name (the hardware's, not an `ir` port), the Bluetooth module
  serial 4800, the ESP32 head's own ports. Stock has no live link and Current reaches the PC over
  serial: tried in the browser (Real off on Stock, saying why; on for Current). `test_robots.py` 116.
  Until C1, `addons.fit()` on the real data says the grip, the dart launcher and the scanning head
  need servo ports the controller doesn't list: C1 counts them from the channels.
- [x] **B3. Mounts on every add-on and drawn part** (0087): the generic add-ons by kind, each
  robot's own add-ons, each example's drawn parts; and the three examples that don't fit yet (the
  car's Ok scanner on the front bumper beside its drawn pan sensor; the quadcopter's front and
  underneath at 2; the humanoids' chest). *Needs judgement:* where the car's scanner goes is the
  maintainer's pick, and a changed example variant makes its results stale (its experiments are
  scheduled, never run: Decision 0019). Done 2026-11-28 (PC-tested), with the maintainer's picks: a
  car's scanner on the **roof** (the generic scanner's car mount), the example car's **front bumper
  holding 2** (its `robot.json` `"mounts"`: the Good gripper beside the drawn front sensor), the
  RoboNova's **compass on its back** (inside stays 2), and **one shoulder per gyro**, by a new `side`
  on each gyro. No variant or drawing changed shape, so no results go stale from it. The add-on format
  gained `mounts_each` (a mount per listed item, from its setting, like `channels_each`: the grip's
  hands, the gyros' shoulders) and `mounts` in `once` (a bundle that takes one place whatever it
  lists: the as-found board inside, a cluster of distance sensors on the chest). The generic add-ons
  have mounts by kind from 0087's tables (a position fix takes none on an arm: the camera's off the
  arm); the RoboNova's, the arms' and the Baja King's own add-ons theirs; the examples' drawn sensors
  and boards a `"mount"`. Every variant of every robot fits (`test_robots.py` 123). C1 makes it a
  check in `robots.problems()`.

**C. What the engines work out**

- [x] **C1. A variant's problems from `fit()`, and how it talks** (0087, 0080): `robots.py`'s
  `problems()` uses `fit()` in place of today's port check; how a variant talks (live, signs only,
  nothing, with its picked sign), and Talks back worked out from it. *Settled once A5 and B1 are
  done.* Touches: `Software/robots.py`, `Software/test_robots.py`, `Software/test_ports.py`. Done
  when: `check_all.py` passes over every robot, and the RoboNova's variants answer as 0080's
  **How we'd know it works** says. *Settled* (2026-11-28; A5, B1 to B3 done). The design:
  - **`Robot.fit(variant=None)`** (main one if not named): `addons.fit(self.fitted(variant), ports,
    self.controller_channels(), body.mounts(kind, self.data.get("mounts")), self.supply_ma(), kind,
    drawn)`. `drawn`: the `"mount"` of every part of the variant's drawing (its own `"body"` if
    variants.json names one, else the robot's), one per part. `ports`: `self.ports()`, or None
    without one; and when the controller has channels and its ports list no `"servo"`, a
    `"servo": {"way": "out", "count": n}` is added, n = the controller's channels less
    `self.body_channels()` (the spare sockets, worked out, never typed: 0087). A count of 0 is left
    out (so an add-on needing one gets "it has none").
  - **`problems()`:** the variants check's own port comparison (against `ports()`) goes; in its
    place each variant's `fit()["problems"]`, each prefixed with the variant's `where` as the other
    variant problems are. `fit()`'s warnings (current over the supply) are not problems.
  - **`talks(variant=None)`**: how it talks, `{"how": "live" | "signs" | "nothing" | None,
    "transports": [...], "signs": [...], "sign": str | None, "why": text}`.
    - `None` when `links(variant)[0]` is None (nothing says yet how the PC reaches its ports);
      `why` is `links()`'s.
    - `"live"` when `links(variant)[0]` isn't empty: `transports` is that list.
    - Otherwise the **signs** it has: a port (the controller's, or an add-on's `provides`) whose
      `pc` is `"microphone"` gives `"beeps"`, `"camera"` gives `"lcd"`, in that order, each once.
      A port with `"empty_until"` counts only when a fitted add-on's `ports` fills its kind (the
      RoboNova's LCD port once the backpack is on). None: `"nothing"`.
    - **The picked sign:** a new variant key `"sign"` in `variants.json` (`VARIANT_KEYS`), one of
      `"beeps"`, `"lcd"`. With one sign it's that one (picked already); with more, the variant's
      `"sign"`, or None and `why` "two signs: pick one on its How it talks card". `problems()` adds
      one when `"sign"` names a sign the variant hasn't got (or isn't one of the two words).
    - `why` in words: "live: serial"; "signs only: it beeps its steps"; "signs only: it shows its
      steps on the LCD"; "says nothing while it runs".
  - **`talks_back()`** keeps its signature and (bool, why): from `talks()` when its `how` isn't None
    (on when live; off with the talks `why`), else the old rule (robot.json `"talks_back"`, or an
    add-on's `talks_back`), so the Moveo, Thor and the Baja King, whose ports name no `pc`, answer as
    today. Every robot's answer stays as today's (the RoboNova: Stock off, Current and Gyros on).
  - **`summary()`** gains `"talks": self.talks(variant)`.
  - **Tests.** `test_robots.py`: the stand-in `"servo": 99` in "every variant fits" goes (fit()
    counts the spare sockets now); `fit()` on the RoboNova gives `servo` 8 and no problems for
    every variant; a fake robot with channels [0, 3] and a 4-channel body gets "it has none" for a
    servo add-on; `problems()` catches a variant over its ports, one over its mounts, and a `"sign"`
    it hasn't got. `test_ports.py` (0080's **How we'd know it works**): every robot's ports are sound
    (`ports.problems` over each `ports()`), and each controller add-on that `provides` ports fills one
    of the robot's own (its `ports`); the RoboNova Stock `talks()` is signs, `["beeps"]`, picked
    `"beeps"`; Stock plus the LCD backpack (a fitted list made in the test) is signs `["beeps",
    "lcd"]` with `sign` None until a `"sign"` is given, then that one; Current is live `["serial"]`;
    the example humanoid live; the Moveo None (its old `talks_back` still True).

  Touches: `Software/robots.py`, `Software/test_robots.py`, `Software/test_ports.py`, and the docs
  that describe `variants.json`'s keys (search for `VARIANT_KEYS` or `"build"`). Done when:
  `check_all.py` passes (all but "Saved simulation results up to date"), and the tests above pass.
  Done 2026-11-28 by the settled-step agent, checked against the done-test: the RoboNova's Stock
  signs only (beeps, picked), Current and Gyros live over serial, each with 8 spare servo sockets and
  no problems; every robot's Talks back as before (all 25 robot-variant pairs compared);
  `test_robots.py` 130, `test_ports.py` 28. Its own calls: a live Talks back keeps the old wording
  ("Bluetooth module gives it a link"); `fit()` runs only for a variant whose add-ons all exist, and
  a robot that lists no ports (the Spider) isn't given a servo count. The `"sign"` key gets its
  words on the page with D1 (the How it talks card).

**D. The Control Room**

- [x] **D1. The fit, from the server** (0087): `GET /api/variant/fit` (a variant's add-ons as
  they'd be, its used, have, problems and what it redoes), in `openapi.json`. *Settled once C1 is
  done.* Touches: `Software/Control-Room/serve.py`, `Software/Control-Room/openapi.json`,
  `Software/Control-Room/test_app.py`. Done when: `check_all.py` passes, and `test_app.py` gets a
  fit for a variant over its uart and one that fits.
  Done 2026-12-01, PC-tested (the settled-step agent): `serve.py` `variant_fit` and `GET /api/variant/fit?robot=&variant=&addons=` (the add-ons as they would be, JSON; nothing written), answering used, have, problems, warnings and what it redoes; in `openapi.json`; `test_serve.py` (a fit over its uart, one that fits, the refusals).
- [x] **D2. The variant dialog** (0087): the budget bar, the fitted add-ons and the list to add
  from (by type, with a search), each one's settings as a form (the JSON behind a toggle), the same
  add-on twice, remove and swap, what it redoes as you go. Perhaps its own `js/variantdialog.js`.
  *Needs judgement* (the dialog's design, drawn first).

  **Drawn 2026-12-01, for the maintainer's OK** (0087's *What's left* and *Changing a variant's add-ons*;
  replaces 0052's table of ticks; opened by ✎ and ＋ New variant on the project page):

  ```
  ┌ RoboNova-1 · Current (main) ─────────────────────────────────────────────── [✕] ┐
  │ ⚠ Stock's add-ons change: its move-library build and the arena results go out of  │
  │   date, and Current and Gyros keep its notes. Saved changes queue the reruns.     │
  │ Ports  servo 2/8  analog_in 4/8  uart 0/1  i2c 0/4   Mounts head 0/1 ● chest 1/1  │
  │ Current 420 / 3000 mA         Weight +62 g (4%)                                    │
  │ Would redo: Calibrate onwards (a sensor added)                                     │
  ├──────────────────────────────────────┬─────────────────────────────────────────────┤
  │ Fitted                               │ Add                     [search……………]     │
  │ ▸ MaxSonar-EZ1    chest · AD3   ✕    │ Distance                                    │
  │ ▾ Grip (right)    ch 15         ✕    │   Sharp GP2Y0A02 IR        ＋               │
  │     opens to  [ 60 ]° (10–90)        │   Sharp GP2Y0A41 (short)   ＋ (greyed:      │
  │     closes to [ 140]° (90–170)       │     "needs the head: Sonar has it")        │
  │     Swap for…   Show the JSON        │ Link                                        │
  │ ▸ Grip (left)     ch 9          ✕    │   Bluetooth module (uart)  ＋               │
  │ ▸ Tilt sensor     AD0           ✕    │ Heading · Touch · Scan · Display · …        │
  ├──────────────────────────────────────┴─────────────────────────────────────────────┤
  │ Name [Current            ]  About [As it is now…                    ]               │
  │                                                  [Check]  [Cancel]  [Save]          │
  └────────────────────────────────────────────────────────────────────────────────────┘
  ```

  The budget bar and *Would redo* follow every change (D1's dry run); a full port or mount is
  marked ●, one over is red naming who shares it, and Save stays off until it's fixed. On a phone
  the two lists stack (Fitted first). The warning line shows only for Stock or a variant the library
  or simulator stands for (D3).
  Done 2026-12-01, PC-tested, as drawn above (the maintainer's OK the same day): `js/variantdialog.js` (project.js re-exports it for the Variants page): the budget bar and *Would redo* worked out on every change (D1's route and a dry run), a full kind ●, one over in red naming who shares it and Save off; the fitted add-ons each a form from its settings (numbers with unit and range, pick lists, ticks, list rows with ＋ another and ✕), Show the JSON, ✕, Swap for…; the list to add from by type with a search, one that wouldn't fit greyed with why. Tried in the browser pane on the RoboNova's Current (the ESP32 head pushed the uart and the head over: both named, Save off). Not built: the same add-on twice (0087's `"many"`: no add-on needs it yet).
- [x] **D3. Changing Stock's add-ons, and what goes stale** (0087): the warning naming the build,
  the simulator key's results and the variants that keep its notes; on Save, those marked out of
  date and their experiments scheduled (the dialog says to press Start). *Needs judgement* (what
  counts as stale). Touches 0052's rule: its text changed to match once 0087 is accepted.
  Done 2026-12-01, PC-tested: `serve.py` lets Stock (and a variant the library stands for) change its add-ons (0052's rule, changed to match); the dialog's warning names its move-library build, its arena and move-check results and the variants that keep its notes, shown once its add-ons change; on Save those are queued again (`/api/batch/rerun_all`, never run: the dialog says to press Start). `test_serve.py`.
- [x] **D4. The Variants page's budget column** (0087). *Settled once D1 is done.* Touches:
  `Software/Control-Room/js/variants.js`, its page test. Done when: `check_all.py` and
  `npm run typecheck` pass, and the page test shows `uart 1/1` for a variant with the Bluetooth module.
  Done 2026-12-01, PC-tested (the settled-step agent): a Budget column (`budgetHTML` in `js/variants.js`, each variant's fit fetched once), `uart 1/1` for the Bluetooth module, one over in bold with its problems; `test_variants.mjs`. Seen in the browser pane.
- [x] **D5. How it talks, on the pages** (0080): the *How it talks* card, Control's link column,
  the Program tab's builds. *Needs judgement.*
  Done 2026-12-01, PC-tested: `robots.py` `port_table()` (in the summary as `"ports"`; `test_robots.py`); the project page's **How it talks** card (`howTalksHTML` in `js/project.js`: a row per port, ● used ○ free → how the PC reaches it ◇ an add-on's own port, a key listing only the marks drawn, the answer, the sign picked where a variant has two, saved through `save_variant`'s `"sign"`, refused if it hasn't got it: `test_serve.py`); Control's link column names the live ports and fills in their baud, or says the sign (`linkWays` in `js/control.js`); the Program tab says which build the variant needs (the builds are group E). Listening and watching are group F. Seen in the browser pane on the RoboNova's Current.
- [ ] **D6. ALL OFF's message** when there's no live port (0080). *Never settled* (the stop).

**E. Programs**

- [x] **E1. The `say_` and `hear_` routines for roboBASIC,** and a maker that adds them by the
  variant's ports (0080). *Needs judgement.*
  Done 2026-12-02, PC-tested, with the maintainer's answers (the maker in Python, run in the page by Pyodide on the hosted copy with 0096, Decision 0052; the
  routines shared in `Software/Programming/robobasic/`): `maker.py` and `routines/` (say over the link, by beeps
  with provisional pitches until F1, on the LCD, or nothing; hear the link and the IR remote); `test_maker.py`
  (each made program run in the roboBASIC interpreter).
- [x] **E2. The commands list, one per robot,** and the makers reading it (0080). *Needs judgement.*
  Done 2026-12-02: `commands.json` beside `robot.json` (`"paths": "commands"`; the maintainer's format), the
  RoboNova's from Mapping-Robot's letters and its remote keys; the maker's `hear_command` and `do_command` from it
  (a move only where the library says the variant can, a *does* only where the program has `cmd_<name>`); every
  robot's checks check it (*Its commands list sound*).
- [ ] **E3. The RoboNova's templates rewritten** to say what they mean (0081): live, beeps and LCD builds.

- [x] **E4. How a program reads each sensing add-on** (0080 3b): the add-on format's `"program"`
  section (per language: the read routine, the conversion, the thresholds) and the RoboNova's sensing
  add-ons filled in from today's templates' settings. *Needs judgement* (the format's first draft).
  Done 2026-12-02: `Software/sensors.json`'s `"robobasic"` (read, samples, blocked) on the distance parts, an
  add-on's `"program"` for the rest (the tilt and light sensors, the IR receiver's `"hears"`); a measured
  threshold kept with the part in the variant's body drawing (the maintainer); kept out of the simulator's fits.
- [x] **E5. The `read_` routines made from the add-ons,** and the templates asking for readings by what
  they give, never a port; the Program tab showing the worked-out settings read-only, and offering a
  program only for a variant that has what it needs. *Needs judgement.*
  Done 2026-12-02: `read_distance`, `read_tilt`, `read_light` made from the add-ons (the compass and the scan left
  out, said in the header: no way to read them written yet); a template's `' Needs:` line (Mapping-Robot's: live,
  distance); the Program tab shows what the variant's programs answer by, hear and read (read-only) and marks a
  program not for this variant. The RoboNova's templates aren't rewritten to use it yet (E3, its 0081).
- [x] **E6. Builds by variant,** shared where two variants' sensors and answers match; `compiled.json`
  records the variant. *Settled once E5 is done* (its files and test written then).
  Done 2026-12-02 with 0060 and E5: each variant's own folder (`Programs/<variant>/`, the same text where they
  match), a template using the maker made once per variant by `regenerate_all.py`, `compiled.json` by variant.
- [x] **E7. *What it can do*:** the project page's card (how it answers, what it senses, what it can
  be told, which programs it runs). *Needs judgement* (the card's design).
  Done 2026-12-02, PC-tested: How it talks renamed *What it can do* (`canDoHTML` in `js/project.js`): its summary line
  (how it answers, what it senses, how many of its programs it runs), then Answers, Senses (each by its add-on and pin,
  marked where its programs can't read it), Told by (its link, the remote, how many commands it can be given), Runs
  (and which programs aren't this variant's, with what they need), Left out; its ports table below, as before. From
  `serve.py`'s `can_do` (in the robot summary; `test_serve.py`); the hosted copy shows the answer and the ports only.
  Seen in the browser pane on the RoboNova's Current.

**F. At the robot, and by ear and eye** (parked 2026-12-11 by proposal 0109, Decision 0058: *signs only* is no longer a way to do a stage, since every robot has a link from stage 2. It comes back if a robot that can't be given a link is to be taken past stage 2.)

- [ ] **F1. The tones recorded at the robot:** a test program of candidate pitches, with the
  servos moving, recorded; the count and fault pitches picked from it (0080). *The maintainer's.*
- [ ] **F2. Listening for the beeps:** the microphone's count in the terminal, with the person's
  tick; tried against that recording (0080). *Needs judgement.*
- [ ] **F3. Reading the LCD from the video:** each new line in the terminal, with the person's
  tick, by a text-reading (OCR) library; tried against a film of the backpack (0080). *Needs judgement*; the library is a
  download: what, where from and how big asked first.
- [ ] **F4. The Hazard Log line** for the stop's reach (0080). *Never settled.*

**G. Finished**

- [ ] **G1. Both proposals Done:** `Product/Features.md` (the budget, the dialog, how it talks),
  the READMEs of what changed (`Software/Addons/`, `Software/`, the Control Room), the changelog.
  *Needs judgement* (the words).

## Discussion

- 2026-11-27: written at the maintainer's request: the RoboNova's controller can be reached by
  beeps, the LCD, Bluetooth or a USB-TTL lead (and more); plan how that's configured, and how it
  changes making programs and the Control Room's work with each robot.
- 2026-11-27, the maintainer (answers to the open questions): the name is **how it talks**; three
  answers (live, signs only, nothing); the microphone listens for beeps in this proposal; done
  together with 0041; beeps count a step only where marked; a start-up jingle kept, distinct from
  a count; one build per answer; one commands list per robot. The text above is changed to match.
- 2026-11-27, the maintainer: the programming jack is programs only; the buzzer's pitches are
  picked from a recording at the robot.
- 2026-11-27, the maintainer: with no link, the person picks **one** sign for the robot to answer
  back by, beeps (heard through the microphone) or the LCD (read from the video), never both. So
  the builds are live, beeps and LCD, and the Control Room reads the LCD from the camera.
- 2026-11-28, the maintainer: build this together with [0087](0087-what-a-variant-has-room-for.md)
  (what a variant has room for), as one piece of work: the controller section here also gets its servo
  channels by number and its supply, and 0087 counts the ports, channels, mounts and current against them.
- 2026-11-28, the maintainer, on the port format (A1): a count per kind, with pin names where known
  (an add-on may name its pin); the servo channels in the controller, the supply apart in the robot's
  `"power"`; built-in ports listed, not counted; **the IR receiver is an add-on, not built in**; a
  controller add-on's `provides` in the controller's own format. The text above is changed to match.
- 2026-11-28, the maintainer: how each variant changes the robot's own program, and what it can be
  used for, goes here (3b): the reading code made from the add-ons, as the talking code is from the
  ports; a program offered only for a variant that has what it needs; a *What it can do* card.
- 2026-11-28, the maintainer, on the open questions: a sensor's reading code in the shared sensor
  models (`Software/sensors.json`, with 0091's simulator models), not in each add-on; thresholds the
  model's default until measured at a stage, then kept per variant; the LCD read from the video by a
  text-reading (OCR) library, which is a download: what, where from and how big is asked before it's
  fetched (step F3).
- 2026-11-28, the maintainer: 0041's open questions answered (there); 0080, 0041 and 0087 Accepted, built together as
  phase 3 (`NEXT-STEPS.md`), starting with the formats (A1 to A5).
- 2026-12-03: proposal [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (accepted 2026-12-11; its A1 built the same day) changes this: *signs only* no longer a way to do a stage (group F and the beeps and LCD builds parked); each dialect says how its robot is driven (stored moves, targets, streamed). The ports and *how it talks* stay. Group F is parked.

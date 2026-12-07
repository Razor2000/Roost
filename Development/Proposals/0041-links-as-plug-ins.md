# 0041: Links as plug-ins: a transport and a dialect, one file each

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-11-28; built together with 0080 and 0087: 0080's **The work**) |
| **Opened** | 2026-11-19 |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | Drive and map (the link); for developers (`../../Product/Features.md`) |
| **Issue** | (none yet) |

## The problem

A robot is reached through a **link**, and each link is written into the code twice and wired in
by hand. The Control Room has `SerialLink` (Web Serial: USB or Classic Bluetooth) and `DemoLink`
in `Software/Control-Room/js/link.js`; the mapper's command line has its own `SerialLink` and
`SimLink` in `Software/Mapping/run_robot.py`. They share the same idea (open, send a letter, read a
line with a timeout, close), but nothing names that shape, the method names differ (`readLine` and
`readline`), and the Connection tab knows only those two. Two other things are tangled into each link:

- **How bytes travel** (the *transport*: Web Serial, Web Bluetooth, a WebSocket, pyserial, the
  simulator), and
- **What the bytes mean** (the *dialect*: the RoboNova's letters in and report lines out,
  `Software/Mapping/rnmap/protocol.py`; G-code for the arms, 0025; the Baja King's ESP32 speaks
  the letters too, `Car/Tamiya-Baja-King/Computer-Control.md`).

Three proposals are about to add links: [0027](0027-ble-or-wifi-link.md) (Bluetooth LE or Wi-Fi),
[0025](0025-arms-g-code-driver.md) (G-code to the arms) and the Baja King's ESP32. Done the current
way, each is a new class edited into `link.js` and maybe `run_robot.py`. Someone outside the
project with a different board (a LoRa radio, a Raspberry Pi over TCP, an ESP-NOW bridge) would
have to learn both files to add theirs. It's the part of Roost a newcomer is most likely to want
to extend, and the hardest to extend today.

## The idea

A link is two pieces chosen separately: a **transport** and a **dialect**. Each is one file in a
known folder, found by looking in that folder (the way `Software/robots.py` finds robots), never
by a list in an engine.

```
Software/Links/
  README.md                how to write a transport or a dialect, and the contract
  transports/
    serial.js  serial.py   Web Serial / pyserial (today's SerialLink, moved)
    demo.js    sim.py      the demo and the simulator (today's DemoLink, SimLink, moved)
    ble-nus.js             Web Bluetooth, Nordic UART Service (0027)
    websocket.js           Wi-Fi, a WebSocket to an ESP32 (0027)
  dialects/
    letters.md             the spec: one letter in, report lines out, "D" when done
    letters.js letters.py  parsing those lines (from protocol.py and link.js's exchange())
    gcode.js   gcode.py    (0025)
  test_links.py  test_links.mjs   the contract every transport and dialect must pass
```

**A transport** moves bytes and nothing else. It exports a short name (`"serial"`), a label for the
Connection tab, `available()` (can this browser or system use it? Firefox has no Web Serial or Web
Bluetooth), its settings (a baud rate, an address) and four methods:
`open(settings)`, `send(bytes)`, `readLine(timeoutMs)` (a line, or null on a timeout) and `close()`.
The Python ones have the same names and meanings.

**A dialect** turns a command into what's sent and the lines that come back into readings. It has
a written spec (`letters.md`) so firmware in any language (roboBASIC, Arduino, MicroPython,
ESP-IDF) can speak it without reading our code, a version, and an answer to **Identify** (the
Connection tab's existing check) so the Control Room can say "this robot speaks letters v1".

**Each robot says which it can use**, in its `robot.json`:

```jsonc
"link": {
  "transports": ["serial", "ble-nus"],   // the Connection tab offers only these (and the demo)
  "dialect": "letters",
  "serial": {"baud": 4800}               // each transport's settings for this robot
}
```

A robot without a `"link"` gets today's behaviour (serial, letters), so nothing has to change at once.

**The contract test** runs every transport against a loopback (bytes sent come back) and every
dialect against the simulator: open, send, read lines, time out cleanly, close twice without
failing, report a lost connection rather than hang. A new transport is then "write one file, pass
the test", which is the step that makes this friendly to contributors.

## Why it's worth it

- **0027, 0025 and the Baja King get easier:** each adds a file, not a branch in `link.js`.
- **Contributors can add a board** without learning the Control Room. Transports and sensor
  conversions are good first issues once the contract test exists (0030, publishing on GitHub).
- **Firmware authors get a spec**, not a Python file to reverse-engineer: series 3 (any robot,
  `Mission/README.md`) needs people to bring robots that speak Roost's dialect.
- **The demo and the simulator stop being special cases:** they become transports like the rest,
  so the tests that use them test the same path the real robot does.

## What it would change

- **Shared or a robot's?** The transports, dialects, spec and contract test are shared
  (`Software/Links/`). Which ones a robot uses, and its settings, go in its `robot.json` (`"link"`).
- `Software/Control-Room/js/link.js`: keeps the session (busy, exchange, Ping, Identify, the raw
  log), loses the link classes. The Connection tab lists the robot's transports instead of having
  Serial and Demo built in. `Product/Site-Map.md` if the tab's layout changes.
- `Software/Mapping/run_robot.py`: `--link serial --port COM5` (or `--link sim`), its classes moved.
- `Software/Mapping/rnmap/protocol.py`: the sensor conversions stay; the line format moves to the
  `letters` dialect and its spec.
- `Development/Glossary.md`: **link**, **transport** and **dialect**. Not "mod" or "add-on":
  an add-on is hardware (`Addons/`), and a second meaning would confuse both.
- `Development/Platforms.md`: which transports run where (Web Bluetooth: Chrome and Edge on PC and
  Android, not Firefox or Safari on iOS).
- Decisions to read first: 0007 (the Control Room), 0022 (pages served, not one file: a WebSocket
  needs the served copy), 0029 (`robot.json` may carry comments).
- **Safety:** no new hardware, but a link that drops mid-move must still be noticed. The contract
  test checks a lost connection is reported, and the existing "waiting for the robot" timeout
  (`warnings` in `robot.json`) stays the same for every transport (`../Hazard-Log.md`).
- Nothing from anyone else: the Nordic UART Service is a published UUID, not code.

## How we'd know it works

- The contract tests pass for every transport and dialect (PC-tested), in `check_all.py`.
- Today's tests still pass unchanged after `SerialLink`, `DemoLink` and `SimLink` move: the
  simulated runs give the same tables (`batch.py`'s results, scheduled, not run by an assistant).
- The Control Room's demo and the RoboNova over Classic Bluetooth work as before:
  robot-tested only when the maintainer has run it on the robot (with a date).

## Other ways

- **Do nothing; add 0027's classes to `link.js`.** Quickest for one link; the third and fourth
  links repeat the work in two languages, and an outsider has to edit the Control Room's core.
- **One plug-in per board (transport and dialect together).** Simpler to explain, but the
  RoboNova, the Baja King and any ESP32 robot speak the same letters over different transports;
  joining them means copying the parser each time.
- **Python packages with entry points (`uv add roost-link-lora`).** Lets a link live outside the
  repository. Worth it once others write links; folder discovery comes first and doesn't stop
  that later, and the browser half can't use Python packages anyway.
- **Use ROS 2 for every link.** ROS 2 arrives at stage 20 (0032, Decision 0008), not for the
  roboBASIC robot or the browser; the dialect could later be bridged to ROS 2 topics.

## Open questions

Answered by the maintainer on 2026-11-28 (under **Discussion**): **Where links live:** `Software/Links/` (`transports/`, `dialects/`), beside the engines; `Software/commands.py`'s controllers (Probe.bas, the SSC-32, the Maestro) become dialects there. **How the browser finds them:** a generated `Software/Links/links.json`, made from the folder, listed in `Development/generated.json`, `check_all.py` failing if it's stale (it works on the hosted copy). **The letters dialect's version:** no version in the `?` reply means v1, so `Mapping-Robot.bas` doesn't change; a later version says itself. **G-code:** the transports stay send and readLine; the G-code dialect queues, sending a line and waiting for `ok` (or an error) before the next. **Before or with 0027:** this first, with 0080 (phase 3); 0027's Bluetooth LE and Wi-Fi are transport files afterwards (phase 7).

## Discussion

- 2026-11-19: written at the maintainer's request, after asking how to make the project more open
  to contributors, with the communication layer (Bluetooth or later options) as add-on pieces.
- 2026-11-27, the maintainer: to be done together with [0080](0080-the-controller-and-how-it-talks.md)
  (Discussing): this proposal's `"link"` section becomes the live ports' part of the controller's
  ports there, and its open questions are that proposal's too.
- 2026-11-28, the maintainer, on the open questions: **Where links live:** `Software/Links/` (`transports/`, `dialects/`), beside the engines; `Software/commands.py`'s controllers (Probe.bas, the SSC-32, the Maestro) become dialects there. **How the browser finds them:** a generated `Software/Links/links.json`, made from the folder, listed in `Development/generated.json`, `check_all.py` failing if it's stale (it works on the hosted copy). **The letters dialect's version:** no version in the `?` reply means v1, so `Mapping-Robot.bas` doesn't change; a later version says itself. **G-code:** the transports stay send and readLine; the G-code dialect queues, sending a line and waiting for `ok` (or an error) before the next. **Before or with 0027:** this first, with 0080 (phase 3); 0027's Bluetooth LE and Wi-Fi are transport files afterwards (phase 7). Accepted, built with 0080 and 0087.

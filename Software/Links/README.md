# Links: how the PC talks to a robot

A **link** is how the PC (or a phone) reaches a robot while its program runs: a **transport**,
which moves bytes, and a **dialect**, which says what the bytes mean. They're chosen separately, each
one file in this folder, found by looking in the folder, never listed in an engine (proposal
[0041](../../Development/Proposals/0041-links-as-plug-ins.md), built with
[0080](../../Development/Proposals/0080-the-controller-and-how-it-talks.md)). The RoboNova, the Baja
King and any ESP32 robot speak the same letters over different transports; joined into one plug-in
per board, the letters would be copied each time.

| Folder or file | What it is |
|---|---|
| [`dialects/`](dialects/) | What the bytes mean: [`letters.md`](dialects/letters.md) (one letter in, report lines out) with its code, `letters.py` and `letters.js` (one `exchange()` for the mapper and the Control Room), and each controller's own bytes for the probe and live commands: `probe.py` (Get-It-Working.bas on the MR-C3024), `ssc32.py` (an SSC-32), `maestro.py` (a Pololu Maestro); and `gcode.py`, an arm's G-code sent a line at a time, each after its `ok` |
| [`transports/`](transports/) | What moves the bytes: `serial.py` and `serial.js` (a COM port or a paired Bluetooth module: the PC's side, and the page's Web Serial), `sim.py` (the simulated robot, for `run_robot.py --sim` and, in the page's Python, the demo robot), `demo.js` (the page's side of the demo robot); later Bluetooth LE and Wi-Fi (proposal 0027) |
| [`links.py`](links.py) | Finds a transport or a dialect by name, from its file (never imported by name: `serial.py` mustn't hide pyserial) |
| [`commands.py`](commands.py) | Every live command's bytes, only for the channels a variant has (proposal 0078): asks the controller's dialect for them. Behind `serve.py`'s `/api/command` |
| [`links.json`](links.json) | **Generated** by [`make_links.py`](make_links.py): every transport and dialect in the folders, for the browser, which can't list a folder. `test_links.py` fails if it's out of date |
| [`test_commands.py`](test_commands.py), [`test_links.py`](test_links.py), [`test_links.mjs`](test_links.mjs) | Their tests, in `Development/check_all.py`: every transport against the contract (a loopback, a timeout, closing twice, a lost link reported), and the letters dialect against scripted replies and the simulated robot |

## The contract

**A transport** moves bytes and nothing else: its short name (`"serial"`), a label, whether this
browser or system can use it, its settings (a baud rate, an address), and `open(settings)`,
`send(bytes)`, `readLine(timeoutMs)` (a line, or nothing on a timeout) and `close()`, the same names
and meanings in JavaScript and Python. A lost connection is reported, never waited on for ever.

**A dialect** turns a command into what's sent, and the lines that come back into readings. Each has
a name and a version (none given means version 1), and a written spec where firmware in any
language has to speak it ([`letters.md`](dialects/letters.md)). A **controller dialect** (the
probe's, the SSC-32's, the Maestro's) gives the bytes for a jog, an off, all off and its questions,
with its channels, its range and its unit; [`commands.py`](commands.py) checks a command against the
variant's channels before asking it. The G-code dialect ([`gcode.py`](dialects/gcode.py)) sends a
move's lines one at a time, each after the arm's `ok`; an `error`, an `ALARM` or silence stops the
move, naming the line. The letters dialect's `exchange(transport, letter)` sends one letter and reads
its lines up to `D` (the header's up to its `S` line), each passed to `on_raw` (to log it) and then
`on_line` (to map it); it stops, saying why, on no reply in time, another program answering the
header, or a reason `on_line` gives back.

**How it's driven** (proposal 0109, section B): every dialect's `.py` says `DRIVES` (`"stored"`: a move's
name, the move kept in the robot's program; `"targets"`: a step at a time, each answered; `"streamed"`:
every joint many times a second, no answer) and `STOP`, when ALL OFF is heard (`"between moves"`,
`"between steps"`, `"at once"`); a streamed one also `RATE_HZ` and `QUIET` (what the robot does when the
stream goes quiet). `make_links.py` copies them into `links.json` and `problems()` checks them (stored
moves can't hear the stop at once). The letters are stored moves heard between moves; the probe's and
G-code are targets heard between steps (no immediate stop, Grbl's `!` or Marlin's `M112`, is sent yet);
the SSC-32 and the Maestro targets heard at once. Control shows it beside the link
(`Software/Control-Room/js/driving.js`).

**Adding one:** a file in the right folder (both halves where the page and the PC both need it), with
its `DRIVES` and `STOP`, then `make_links.py` to list it. Nothing else changes: the engines find it.

## Which a robot uses

A robot's controller lists its ports in its `robot.json` (proposal 0080, "The port format"); a live
port names how the PC reaches it (`"pc"`: a transport), and so does a link add-on (its impact's `"pc"`
and `"baud"`). `Software/robots.py`'s `links(variant)` gives the transports a variant's live ports
use, and the Control Room offers Real only when one of them is a transport the page has; a robot whose
ports don't say yet keeps Real and Sim as always. **The dialect is each program's**, since what's
running decides it: a roboBASIC program's `' Speaks: letters` line, a firmware build's `"speaks"` in
`firmware.json` (`Software/Programming/`).
Without serve.py (the hosted copy) no robot is reached at all: only the demo robot.

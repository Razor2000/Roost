#!/usr/bin/env python3
"""Tests for the links folder (proposals 0041 and 0080): links.json is what make_links.py makes now, every
controller dialect keeps the contract (Software/Links/README.md), and commands.py finds each one.

    .venv/Scripts/python.exe -I Software/Links/test_links.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import commands     # noqa: E402
import make_links   # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
import testbots     # noqa: E402  (the test robots: Software/Testbots/, proposal 0099)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def gyros_head():
    """The test RoboNova's Gyros, compass, turning head variant's fit (rnmap/fit.py): the IR head and the chest sonar."""
    from rnmap.fit import fit
    import robots
    return fit(robots.robot(testbots.FOLDER), "gyros-head")


def nova_profile():
    """The test RoboNova's mapper profile (Software/Testbots/test_nova/, proposal 0099)."""
    import jsonc
    import robots
    from rnmap.profile import Profile
    return Profile(jsonc.load(robots.robot(testbots.FOLDER).path("profile")))


def main():
    r = []
    testbots.register()
    with open(make_links.OUT, encoding="utf-8") as f:
        saved = f.read()
    r.append(check("links.json is up to date (run Software/Links/make_links.py)", saved == make_links.text()))
    built = make_links.build()
    r.append(check("the letters dialect is listed with its spec",
                   built["dialects"].get("letters", {}).get("spec") == "dialects/letters.md"))
    ways = {n: (d.get("drives"), d.get("stop")) for n, d in built["dialects"].items()}
    r.append(check("how each dialect is driven and when the stop is heard (proposal 0109, section B): the letters stored moves heard "
                   "between moves; the probe and G-code targets between steps (no immediate stop sent yet); the SSC-32 and Maestro at once",
                   ways == {"letters": ("stored", "between moves"), "probe": ("targets", "between steps"), "gcode": ("targets", "between steps"),
                            "ssc32": ("targets", "at once"), "maestro": ("targets", "at once")} and make_links.problems(built) == [], str(ways)))
    bad_ways = {"about": "", "transports": {}, "dialects": {
        "a": {"py": "a.py", "drives": "pushed", "stop": "between moves"}, "b": {"py": "b.py", "drives": "stored", "stop": "at once"},
        "c": {"py": "c.py", "drives": "streamed", "stop": "at once"}, "d": {"py": "d.py", "drives": "streamed", "stop": "at once", "rate_hz": 50, "quiet": "holds then goes limp"},
        "e": {"spec": "e.md"}}}
    found = make_links.problems(bad_ways)
    r.append(check("...a wrong way, stored moves heard at once, or a streamed one without its rate and quiet stop: each a problem; a sound streamed one and a spec alone none",
                   len(found) == 3 and [p.split(":")[0] for p in found] == ["dialect a", "dialect b", "dialect c"], "; ".join(found)))
    ctl = {n for n, d in built["dialects"].items() if d.get("controller")}
    r.append(check("the controller dialects: probe, ssc32, maestro, each found by commands.py",
                   ctl == {"probe", "ssc32", "maestro"} and ctl == set(commands.CONTROLLERS), ", ".join(sorted(ctl))))
    bad = []
    for name in sorted(ctl):
        m = commands._DIALECT[name]
        if name != m.NAME:
            bad.append(f"{name}: NAME is {m.NAME!r}, not its file's name")
        if not (isinstance(m.CHANNELS, int) and m.CHANNELS > 0 and m.MIN < m.CENTRE < m.MAX):
            bad.append(f"{name}: its channels or range")
        if not (isinstance(m.LABEL, str) and isinstance(m.UNIT, str) and isinstance(m.MOVES, bool)
                and isinstance(m.VERSION, int) and m.VERSION >= 1 and isinstance(m.ASKS, tuple)):
            bad.append(f"{name}: its LABEL, UNIT, MOVES, VERSION or ASKS")
        for fn in ("jog", "off", "all_off", "ask"):
            if not callable(getattr(m, fn, None)):
                bad.append(f"{name}: no {fn}()")
        if not bad and not (isinstance(m.jog(0, m.CENTRE), bytes) and isinstance(m.off(0), bytes) and isinstance(m.all_off(), bytes)):
            bad.append(f"{name}: its commands aren't bytes")
        for what in m.ASKS:
            if not isinstance(m.ask(what, 0), bytes):
                bad.append(f"{name}: ask({what!r}) isn't bytes")
    r.append(check("every controller dialect keeps the contract (names, range, unit, version, its four commands as bytes)",
                   not bad, "; ".join(bad)))
    r += _gcode()
    r += _transports()
    r += _letters()
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


class FakeArm:
    """A transport to a pretend arm: it answers each line it's sent from a script ({line: [replies]},
    "ok" by default), or with nothing (silence) to a line in `silent`."""

    def __init__(self, script=None, silent=()):
        self.script, self.silent, self.sent, self.queue = script or {}, set(silent), [], []

    def send(self, data):
        line = data.decode().strip()
        self.sent.append(line)
        self.queue += [] if line in self.silent else self.script.get(line, ["ok"])

    def readLine(self, timeout_ms):
        return self.queue.pop(0) if self.queue else None


class Loopback:
    """A device whose bytes come straight back (read(n) / write(b)); lose() breaks it."""

    def __init__(self):
        import queue
        self.q, self.broken = queue.Queue(), None

    def write(self, b):
        self.q.put(bytes(b))

    def read(self, n):
        import queue
        if self.broken:
            raise self.broken
        try:
            return self.q.get(timeout=0.05)
        except queue.Empty:
            return b""

    def lose(self):
        self.broken = OSError("the device was unplugged")


def _transports():
    """The Python transports' contract (step A2c): open, send, readLine, a timeout, closing twice, a lost link."""
    import time
    import links
    r = []
    built = make_links.build()["transports"]
    r.append(check("the transports are listed: serial (Python and the page's), sim (Python), demo (the page's)",
                   built == {"demo": {"js": "transports/demo.js"}, "serial": {"py": "transports/serial.py", "js": "transports/serial.js"},
                             "sim": {"py": "transports/sim.py"}}, str(built)))
    try:
        links.transport("pigeon")
        unknown = False
    except ValueError:
        unknown = True
    r.append(check("links.transport finds one by name, and refuses one there isn't", unknown and links.transport("serial").NAME == "serial"))

    dev = Loopback()
    t = links.transport("serial").Transport()
    t.open({"device": dev})
    t.send("M W\nD\n")
    got = [t.readLine(1000), t.readLine(1000)]
    t0 = time.time()
    none = t.readLine(150)
    r.append(check("serial: what's sent comes back a line at a time; nothing gives None after the timeout",
                   got == ["M W", "D"] and none is None and time.time() - t0 >= 0.1, str(got)))
    t.close()
    t.close()
    r.append(check("serial: closing twice is fine", True))
    dev = Loopback()
    t = links.transport("serial").Transport()
    t.open({"device": dev})
    dev.lose()
    try:
        t.readLine(3000)
        lost = "returned"
    except ConnectionError as e:
        lost = str(e)
    r.append(check("serial: a lost link is reported (ConnectionError), not waited on", "lost" in lost, lost))

    sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
    from rnmap.sim import Arena
    import jsonc
    arena = Arena(jsonc.load(os.path.join(HERE, "..", "Mapping", "arenas", "arena_e.json")))
    profile = nova_profile()
    t = links.transport("sim").Transport()
    t.open({"arena": arena, "profile": profile, "fit": gyros_head(), "seed": 1})
    t.send(profile.commands["header"])
    header = t.readLine(0) + " | " + t.readLine(0)      # the extra sensor's S2 line, then the main one's S line
    t.send(b"W")
    lines = []
    while (line := t.readLine(0)) is not None:
        lines.append(line)
    r.append(check("sim: the header answers its sensors (the fit's IR head and chest sonar); a move answers M, its readings and D, then None",
                   header == "S2 EZ1 | S GP2Y0A02" and lines[0] == "M W" and lines[-1] == "D" and any(x.startswith("A ") for x in lines),
                   f"{header}; {len(lines)} lines"))
    t.close()
    t.close()
    try:
        t.readLine(0)
        closed = False
    except ConnectionError:
        closed = True
    r.append(check("sim: closing twice is fine, and a closed link refuses to read", closed))
    return r


class Scripted:
    """A transport that answers each letter with a script of lines (or nothing)."""

    def __init__(self, replies):
        self.replies, self.out, self.sent = replies, [], []

    def send(self, data):
        letter = data if isinstance(data, str) else data.decode()
        self.sent.append(letter)
        self.out += self.replies.get(letter, [])

    def readLine(self, timeout_ms):
        return self.out.pop(0) if self.out else None


def _letters():
    """The letters dialect (step A2d): one letter out, lines back up to D; the header up to its S line."""
    import links
    L = links.dialect("letters")
    r = []
    t = Scripted({"?": ["S EZ1"], "W": ["M W", "A 0 112", "T 100", "D"]})
    fed, raw = [], []
    head = L.exchange(t, "?", on_line=fed.append, on_raw=raw.append)
    move = L.exchange(t, "W", on_line=fed.append, on_raw=raw.append)
    r.append(check("letters: the header ends at its S line; a move at D; each line read, logged and fed in order",
                   head == {"ok": True, "lines": ["S EZ1"], "why": ""}
                   and move == {"ok": True, "lines": ["M W", "A 0 112", "T 100", "D"], "why": ""}
                   and fed == raw == ["S EZ1", "M W", "A 0 112", "T 100", "D"] and t.sent == ["?", "W"], f"{head}; {move}"))
    import jsonc
    sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
    from rnmap.sim import Arena
    arena = Arena(jsonc.load(os.path.join(HERE, "..", "Mapping", "arenas", "arena_e.json")))
    profile = nova_profile()
    sim = links.transport("sim").Transport()
    sim.open({"arena": arena, "profile": profile, "fit": gyros_head(), "seed": 1})
    head = L.exchange(sim, profile.commands["header"], header=profile.commands["header"])
    move = L.exchange(sim, profile.codes[next(iter(profile.codes))], header=profile.commands["header"])
    r.append(check("letters: against the simulated robot, the header and a move both finish",
                   head["ok"] and head["lines"][-1].startswith("S ") and move["ok"] and move["lines"][-1] == "D",
                   f"{head['why']}{move['why']}"))
    t = Scripted({"W": ["M W"]})
    out = L.exchange(t, "W", timeout_ms=10)
    r.append(check("letters: no D before the timeout: not ok, the lines so far, and why",
                   not out["ok"] and out["lines"] == ["M W"] and "no reply to 'W'" in out["why"]))
    t = Scripted({"?": ["I PROBE MR-C3024 1"]})
    fed = []
    out = L.exchange(t, "?", on_line=fed.append)
    r.append(check("letters: another program answering the header stops it, saying which, and isn't fed",
                   not out["ok"] and "Get-It-Working.bas" in out["why"] and fed == []))
    t = Scripted({"?": ["S LASER9", "D"]})
    out = L.exchange(t, "?", on_line=lambda ln: "unknown sensor" if L.sensor_of(ln) == "LASER9" else None)
    r.append(check("letters: on_line can stop it with its own reason (a sensor the mapping code doesn't know)",
                   not out["ok"] and out["why"] == "unknown sensor"))
    r.append(check("letters: sensor_of reads S and S2, is_end knows D and the header's S line",
                   L.sensor_of("S2 GP2Y0A41") == "GP2Y0A41" and L.sensor_of("A 0 1") is None
                   and L.is_end("D", "W") and L.is_end("S EZ1", "?") and not L.is_end("S EZ1", "W")))
    return r


def _gcode():
    """The G-code dialect (step A2b): each line after the arm's ok, an error or silence stops the move."""
    sys.path.insert(0, os.path.join(HERE, "dialects"))
    import gcode
    sys.path.insert(0, os.path.join(HERE, "..", "Arm"))
    import arm_moves
    r = []
    arm = FakeArm()
    out = gcode.send_lines(arm, ["; a comment", "G90", "", "G1 X10 Y5 F1800  ; first", "M280 P0 S40 (the gripper)"])
    r.append(check("G-code: each line sent after the last one's ok, its comments and blank lines never sent",
                   arm.sent == ["G90", "G1 X10 Y5 F1800", "M280 P0 S40"] and [ln for ln, _ in out] == arm.sent))
    arm = FakeArm({"G1 X90 F1800": ["echo:busy: processing", "echo:busy: processing", "ok T:20.0 /0.0"]})
    out = gcode.send_lines(arm, ["G1 X90 F1800", "G1 X0 F1800"])
    r.append(check("...a busy arm is waited for, its other lines kept with the line; an ok with numbers counts",
                   arm.sent == ["G1 X90 F1800", "G1 X0 F1800"] and out[0][1] == ["echo:busy: processing"] * 2))

    def stops(arm, lines):
        try:
            gcode.send_lines(arm, lines, timeout_ms=50)
            return ""
        except gcode.GcodeError as e:
            return str(e)
    for what, reply in (("an error (Grbl)", "error:22"), ("an error (Marlin)", "Error:Unknown command"), ("an alarm", "ALARM:1")):
        arm = FakeArm({"G1 X999": [reply]})
        why = stops(arm, ["G90", "G1 X999", "G1 X0"])
        r.append(check(f"...{what} stops the move there, naming the line and the reply; nothing after it is sent",
                       "G1 X999" in why and reply in why and arm.sent == ["G90", "G1 X999"]))
    arm = FakeArm(silent=["G1 Y10"])
    why = stops(arm, ["G1 Y10", "G1 Y0"])
    r.append(check("...silence (the link dropped) stops it too, never waited on for ever",
                   "no 'ok'" in why and arm.sent == ["G1 Y10"]))
    earm, elib = arm_moves.load(testbots.KINDS["arm"])
    lines = arm_moves.gcode(earm, elib["moves"][0])
    arm = FakeArm()
    gcode.send_lines(arm, lines)
    r.append(check("...the example arm's first move: every G-code line arm_moves makes, sent in order",
                   arm.sent == [gcode.clean(ln) for ln in lines if gcode.clean(ln)] and len(arm.sent) >= 2,
                   f"{len(arm.sent)} lines"))
    r.append(check("the G-code dialect is listed, and isn't a controller dialect (it has no jog)",
                   make_links.build()["dialects"].get("gcode") == {"py": "dialects/gcode.py", "drives": "targets", "stop": "between steps"}))
    return r


if __name__ == "__main__":
    sys.exit(main())

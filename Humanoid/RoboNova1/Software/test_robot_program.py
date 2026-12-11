#!/usr/bin/env python3
"""Test Mapping-Robot.bas (Programs/<its main variant>/) without the robot.

    python test_robot_program.py

Runs the real program text in the move converter's roboBASIC interpreter
(Simulation/moves/bas_moves.py) with pretend sensor readings and command letters,
captures every byte it would send on ETX, and checks the lines. Then feeds them to the
mapper, to prove the two ends understand each other. It can't check timing, the real
sensors or whether roboBASIC's compiler accepts the program: only the logic and the text.

The interpreter uses normal maths precedence; roboBASIC works strictly left to right with
no brackets. They agree only because the program keeps to ONE operation per line: keep it so.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))            # the robot's folder (Humanoid/RoboNova1)
sys.path.insert(0, os.path.join(REPO, "Simulation", "moves"))
sys.path.insert(0, os.path.join(REPO, "..", "..", "Software", "Mapping"))   # the shared Mapping engine
from bas_moves import Program, PROGRAMS   # noqa: E402
from rnmap.mapper import Mapper       # noqa: E402
from rnmap.profile import Profile     # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Software"))   # Software/: jsonc.py
import jsonc   # noqa: E402  (JSON files with // comments, Decision 0029)
import robots  # noqa: E402  (where robot.json says its files are: Software/robots.py)

RB = robots.robot(os.path.relpath(REPO, robots.ROOT).replace(os.sep, "/"))

BAS = os.path.join(PROGRAMS, "Mapping-Robot.bas")
CAL = os.path.join(PROGRAMS, "Calibration.bas")
PWR = os.path.join(PROGRAMS, "Power-Test.bas")
# The filmed checks are programs of their own only for a variant without the link (Stock); the others keep them
# inside Get-It-Working.bas (proposal 0116: test_probe.py tests them there)
STOCK = os.path.join(os.path.dirname(PROGRAMS), "stock")
ODO = Profile(jsonc.load(RB.path("profile")))
# the moves as the library has them, so these tests follow the library (design_moves.py)
LIB = {m["name"]: m for m in json.load(open(RB.path("library"), encoding="utf-8"))["moves"]}


def run(keys, ad, start="power_on", settings=None):
    prog = Program(BAS, settings)
    io = {"rx": [ord(c) for c in keys], "tx": [], "ad": ad, "remocon": 0}
    frames, notes = prog.run(start, io=io)
    text = bytes(io["tx"]).decode("ascii")
    moving = [f for f in frames if f["set"]]          # not the countdown's DELAYs
    return [l for l in text.split("\r\n") if l], moving


def check(name, got, want):
    ok = got == want
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   got: ", got)
        print("   want:", want)
    return ok


def main():
    upright = {3: 20, 0: 100, 6: 180}            # sonar 20 (about 1 m), tilt level, battery 7.0 V
    results = []

    lines, frames = run("", upright)
    results.append(check("start-up: header and first scan", lines,
                         ["S EZ1", "A 0 20", "T 100", "V 180", "D"]))
    results.append(check("start-up: stands up (one standard-pose frame)", len(frames), 1))

    lines, frames = run("W", upright)
    results.append(check("W: walks forward, reports", lines[5:],
                         ["M W", "A 0 20", "T 100", "V 180", "D"]))
    n_walk = len(LIB["forward_walk"]["frames"])
    results.append(check(f"W: the walk's {n_walk} frames ran", len(frames), 1 + n_walk))

    lines, frames = run("W", {3: 2, 0: 100, 6: 180})
    results.append(check("W with something 10 cm ahead: refuses (B), doesn't walk", lines[5:],
                         ["M W", "B", "A 0 2", "T 100", "V 180", "D"]))
    results.append(check("   ...and no walking frames", len(frames), 1))

    lines, _ = run("?ADQEPS", upright)
    moves = [l for l in lines if l.startswith("M ") or l.startswith("S ")]
    results.append(check("? and every move letter", moves,
                         ["S EZ1", "S EZ1", "M A", "M D", "M Q", "M E", "M P", "M S"]))

    lines, _ = run("K\r\n", upright)
    results.append(check("unknown letters and CR/LF are ignored", lines,
                         ["S EZ1", "A 0 20", "T 100", "V 180", "D"]))

    lines, frames = run("Z", upright)
    results.append(check("Z without SwivelHips (HAS_YAW = 0): no move, just a report",
                         (lines[5:], len(frames)), (["A 0 20", "T 100", "V 180", "D"], 1)))
    for key, ch in (("Z", 5), ("C", 23)):
        lines, frames = run(key, upright, settings={"has_yaw": 1})
        yaw = [f["raw"][ch] for f in frames if ch in f["set"]]
        results.append(check(f"{key} with SwivelHips: turns ch {ch} out to 120 and back, reports M {key}",
                             (lines[5], yaw[-2:], len(frames)), (f"M {key}", [120, 100], 1 + 11)))

    lying = {3: 20, 0: 10, 6: 180}               # tilt 10: on its front
    lines, frames = run("WU", lying)
    results.append(check("fallen: reports F; W is refused (just a report)", lines[:12],
                         ["S EZ1", "A 0 20", "T 10", "F", "V 180", "D",
                          "A 0 20", "T 10", "F", "V 180", "D", "M U"]))
    results.append(check("   ...U runs the front get-up then stands (frames > 1)", len(frames) > 2, True))

    on_back = {3: 20, 0: 220, 6: 180}            # tilt 220: on its back
    _, frames = run("U", on_back)
    push = [f["servos"][6] for f in LIB["backward_standup"]["frames"] if f["servos"][6] is not None]
    results.append(check(f"on its back: U runs the back get-up (its arm moves: ch 6 to {push})",
                         [f["raw"][6] for f in frames if 6 in f["set"]][-len(push) - 1:-1], push))

    close = {3: 2, 0: 100, 6: 180}               # something right in front: W refuses, J doesn't
    lines, frames = run("J", close)
    knee = LIB["jump_forward"]["frames"][0]["servos"][2]
    results.append(check(f"J jumps (the crouch: knees to {knee}) even with something close ahead, reports M J",
                         (any(2 in f["set"] and f["raw"][2] == knee for f in frames), "M J" in lines), (True, True)))

    lines, _ = run("?R", {3: 60, 0: 100, 6: 180, 4: 40, 5: 90}, settings={"has_low": 1})
    results.append(check("HAS_LOW = 1: the header says S2 GP2Y0A41 before S; a scan adds K -25 and K 25 (AD4, AD5)",
                         (lines[0], lines[1], "K -25 40" in lines, "K 25 90" in lines), ("S2 GP2Y0A41", "S EZ1", True, True)))

    big = {3: 213, 0: 100, 6: 255}               # three-digit numbers
    lines, _ = run("", big)
    # 212, not 213: the program averages two readings as half + half, which drops 1 on odd
    # values (at most 5 cm short for the sonar: on the cautious side)
    results.append(check("three-digit numbers", lines, ["S EZ1", "A 0 212", "T 100", "V 255", "D"]))

    lines, _ = run("", upright, settings={"has_pan": 1})
    results.append(check("pan servo fitted (HAS_PAN = 1): a sweep of 7, signed angles",
                         [l for l in lines if l.startswith("A ")],
                         [f"A {a} 20" for a in (-60, -40, -20, 0, 20, 40, 60)]))

    lines, _ = run("W", {3: 60, 0: 100, 6: 180}, settings={"sensor": 2})
    results.append(check("Sharp GP2D12 (SENSOR = 2): header, and 60 (about 11 cm) blocks",
                         [lines[0]] + lines[5:7], ["S GP2D12", "M W", "B"]))

    # the PC end: feed a run's lines to the mapper
    lines, _ = run("WWADW", upright)
    m = Mapper((-1, -1, 2, 2), (0.0, 0.0, 90), ODO)
    for l in lines:
        m.feed(l)
    results.append(check("mapper reads the robot's lines (5 moves, sonar model)",
                         (m.moves, m.sensor[0], m.last_move), (5, "cone", "forward_walk")))

    # the calibration routine: 12 key presses take it through every section
    prog = Program(CAL)
    io = {"rx": [ord("k")] * 12, "tx": [], "ad": {3: 40}, "remocon": 0, "motorin": {6: 187, 12: 189}}
    frames, _ = prog.run("calibration_start", io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    steps = [int(l[2:]) for l in lines if l.startswith("N ")]
    results.append(check("calibration: steps 1-63 announced in order", steps, list(range(1, 64))))
    results.append(check("calibration: 60 touch readings, 40 sensor readings",
                         (sum(l == "P 187 189" for l in lines), sum(l == "A 0 40" for l in lines)),
                         (60, 40)))
    results.append(check("calibration: every key press used (none left over)", io["rx"], []))

    prog = Program(PWR)
    io = {"rx": [ord("k")] * 5, "tx": [], "ad": {6: 150}, "remocon": 0}
    frames, _ = prog.run("power_test_start", io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    steps = [int(l[2:]) for l in lines if l.startswith("N ")]
    results.append(check("power test: tests 1-10 announced in order", steps, list(range(1, 11))))
    results.append(check("power test: a battery reading after each test",
                         sum(l == "V 150" for l in lines), 10))
    results.append(check("power test: every key press used (none left over)", io["rx"], []))
    moving = [f for f in frames if f["set"]]
    crouch = LIB["sit_down_pose"]["frames"][-1]["servos"][0:5]     # sit_down_pose's left leg: knees folded
    results.append(check("power test: starts and ends folded (sit_down_pose)",
                         (moving[0]["raw"][0:5], moving[-1]["raw"][0:5]), (crouch, crouch)))
    text = open(PWR, encoding="utf-8").read()
    walks = [w for w in ("walk", "shift", "turn", "tumbling") if f"GOSUB mv_{w}" in text
             or any(f"GOSUB mv_{n}" in text for n in (f"forward_{w}", f"backward_{w}", f"left_{w}", f"right_{w}"))]
    results.append(check("power test: no walks, turns or tumbles (it stays on the spot)", walks, []))
    # it lies on its back throughout (it fell from its bow, standing, on 2026-12-02): nothing that rolls it over or stands it up
    results.append(check("power test: no get-ups (it stays on its back)", [n for n in LIB if "standup" in n and f"mv_{n}" in text], []))
    results.append(check("power test: it says to lay it on its back", 'PRINT "Lay me on back"' in text, True))
    results.append(check("power test: every servo off at the end",
                         text.index("MOTOROFF G24") < text.index("Done: switch off"), True))

    # The zero-point check (stage 4) and the simple calibration (stage 5's first part): the same shape.
    for name, start, keys, n_steps in (("Zero-Check", "zero_check_start", 4, 5),
                                       ("Calibration-Simple", "simple_cal_start", 5, 13)):
        path = os.path.join(STOCK, name + ".bas")
        io = {"rx": [ord("k")] * keys, "tx": [], "ad": {6: 150}, "remocon": 0,
              "motorin": {0: 101, 18: 99}}
        frames, _ = Program(path).run(start, io=io)
        lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
        steps = [int(l[2:]) for l in lines if l.startswith("N ")]
        results.append(check(f"{name}: steps 1-{n_steps} announced in order", steps, list(range(1, n_steps + 1))))
        results.append(check(f"{name}: every key press used (none left over)", io["rx"], []))
        moving = [f for f in frames if f["set"]]
        results.append(check(f"{name}: starts and ends in the crouch",
                             (moving[0]["raw"][0:5], moving[-1]["raw"][0:5]), (crouch, crouch)))
        text = open(path, encoding="utf-8").read()
        results.append(check(f"{name}: every servo off at the end",
                             text.index("MOTOROFF G24") < text.index("Done: switch off"), True))
        if name == "Zero-Check":
            legs = [l for l in lines if l.startswith("J ")]
            results.append(check("Zero-Check: the leg servos' readings, twice (front and side)",
                                 (len(legs), legs[0], legs[5]), (20, "J 0 101", "J 18 99")))

    # The speed test: one key, then the arm swing at SPEED 3, 6, 10 and 15, each really at that SPEED
    # (the move takes its caller's SPEED), on its back throughout.
    path = os.path.join(STOCK, "Speed-Test.bas")
    io = {"rx": [ord("k")], "tx": [], "ad": {6: 150}, "remocon": 0, "motorin": {}}
    frames, _ = Program(path).run("speed_test_start", io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    results.append(check("Speed-Test: steps 1-6 announced in order",
                         [int(l[2:]) for l in lines if l.startswith("N ")], list(range(1, 7))))
    results.append(check("Speed-Test: every key press used (none left over)", io["rx"], []))
    swing = LIB["cal_arm_swing"]["frames"][0]["servos"]
    ups = [f for f in frames if f["set"] and [f["raw"][6], f["raw"][12]] == [swing[6], swing[12]]]
    results.append(check("Speed-Test: the swings run at SPEED 3, 6, 10, 15", [f["speed"] for f in ups], [3, 6, 10, 15]))
    moving = [f for f in frames if f["set"]]
    results.append(check("Speed-Test: starts and ends folded (sit_down_pose)",
                         (moving[0]["raw"][0:5], moving[-1]["raw"][0:5]), (crouch, crouch)))
    text = open(path, encoding="utf-8").read()
    results.append(check("Speed-Test: it says to lay it on its back", 'PRINT "Lay me on back"' in text, True))
    results.append(check("Speed-Test: every servo off at the end",
                         text.index("MOTOROFF G24") < text.index("Done: switch off"), True))

    n = sum(results)
    print(f"\n{n} / {len(results)} passed")
    sys.exit(0 if n == len(results) else 1)


if __name__ == "__main__":
    main()

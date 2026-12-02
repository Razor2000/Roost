#!/usr/bin/env python3
"""Test the shared roboBASIC package (proposal 0104) on a made-up robot: the reader (its own standing pose and servo
speed, a Shift-JIS file), the writer's round trip on a made-up library, the check, and that none of it reads a
robot's folder.

    .venv/Scripts/python.exe Software/Programming/robobasic/test_robobasic.py
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)

READ = []                                    # every file opened while the package runs


def _hook(event, args):
    if event == "open" and args and isinstance(args[0], str):
        READ.append(os.path.abspath(args[0]))


sys.addaudithook(_hook)
import reader    # noqa: E402
import writer    # noqa: E402
import check     # noqa: E402
import keywords  # noqa: E402

ROBOT = {"standard_pose": [90] * 24, "servo": {"top_deg_s": 150.0}, "robobasic": {"encoding": "shift_jis"}}
SETUP = reader.setup(ROBOT)


def frame(vals, speed=5, hold=0):
    s = [None] * 24
    for c, v in vals.items():
        s[c] = v
    return {"servos": s, "speed": speed, "highspeed": False, "hold_ms": hold}


def move(name, frames, start="standard", end="standard"):
    return {"name": name, "origin": "made up", "status": "simulated", "check": {"result": "OK", "worst_margin_mm": 12.0},
            "floor": False, "sets_trigger": False, "frames": frames, "aliases": [], "start": start, "end": end}


def check_(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))
    return bool(ok)


def main():
    r = []
    with tempfile.TemporaryDirectory() as d:
        # ---- the reader: the made-up robot's pose and speed, a Shift-JIS file (a Japanese maker's comments)
        bas = os.path.join(d, "walk.bas")
        with open(bas, "w", encoding="shift_jis", newline="\r\n") as f:
            f.write("' 歩く (walk)\nSPEED 15\nMOVE G6A, 100, 120\nWAIT\nDELAY 200\nEND\n")
        prog = reader.Program(bas, robot=SETUP)
        with open(bas, "w", encoding="shift_jis", newline="\r\n") as f:
            f.write("' 歩く (walk)\nstep:\n\tSPEED 15\n\tMOVE G6A, 100, 120\n\tWAIT\n\tDELAY 200\n\tRETURN\n")
        prog = reader.Program(bas, robot=SETUP)
        frames, _ = prog.run("step")
        f0 = frames[0]
        r.append(check_("reader: a Shift-JIS program read, as its robot.json's robobasic section says", "step" in prog.labels))
        r.append(check_("reader: channels it doesn't set stay at the robot's own standing pose (90, not the RoboNova's)",
                        f0["raw"][0] == 100 and f0["raw"][1] == 120 and f0["raw"][5] == 90))
        r.append(check_("reader: SPEED 15 is the robot's own servo top speed (150 deg/s: 30 deg in 0.2 s)",
                        abs(f0["move_s"] - 30 / 150.0) < 0.02, str(f0["move_s"])))
        r.append(check_("reader: refuses to read without its robot", _refused(lambda: reader.Program(bas))))

        # ---- the writer: a made-up library, round trip
        lib = {"moves": [move("nod", [frame({0: 110, 18: 95}), frame({0: 100, 18: 100}, hold=300)]),
                         move("lean", [frame({12: 70}, speed=8)], end="leaning")]}
        libp = os.path.join(d, "moves.json")
        import json
        with open(libp, "w", encoding="utf-8") as f:
            json.dump(lib, f)
        text, written, n = writer.make(libp, SETUP, header=lambda lb: [f"' {len(lb['moves'])} made-up moves"])
        r.append(check_("writer: every move a subroutine, its header the robot's words, its round trip proved",
                        written == ["nod", "lean"] and text.startswith("' 2 made-up moves") and "mv_nod:" in text and n == 5, str(n)))
        tpl = "' Use.bas\nmain:\n\tGOSUB mv_lean\n\tGOSUB mv_nod\n\tEND\n'@LIBRARY_MOVES@\n"
        used, _, _ = writer.make(libp, SETUP, only=["lean", "nod"], into_text=tpl)
        r.append(check_("writer: into a template, only the moves asked for", "mv_lean:" in used and "'@LIBRARY_MOVES@" not in used))
        r.append(check_("writer: a move not in the library is refused", _refused(lambda: writer.make(libp, SETUP, only=["fly"]))))

        # ---- the check: a program on the library, and one with a move written out
        prog_p = os.path.join(d, "Use.bas")
        with open(prog_p, "w", encoding="latin-1", newline="\r\n") as f:
            f.write(used)
        lines, failing = check.report(reader.Program(prog_p, robot=SETUP), {m["name"]: m for m in lib["moves"]},
                                      body=set(range(24)), name="Use.bas")
        r.append(check_("check: a program that only calls library moves passes; a lean then a nod is flagged as a pose handover",
                        failing and any("nod starts from the standard pose, but lean ends in 'leaning'" in x for x in lines)))
        with open(prog_p, "w", encoding="latin-1", newline="\r\n") as f:
            f.write("' Own.bas\nmain:\n\tGOSUB own_wave\n\tEND\nown_wave:\n\tMOVE G6B, 150\n\tWAIT\n\tRETURN\n")
        lines, failing = check.report(reader.Program(prog_p, robot=SETUP), {m["name"]: m for m in lib["moves"]},
                                      body=set(range(24)), name="Own.bas")
        r.append(check_("check: a move written out in the program is found, and fails it",
                        failing and any("own_wave" in x and "NOT in the library" in x for x in lines)))
        with open(prog_p, "w", encoding="latin-1", newline="\r\n") as f:
            f.write("' Dart.bas\nmain:\n\tMOVE G6C, , , , , 160\n\tEND\n")
        lines, failing = check.report(reader.Program(prog_p, robot=SETUP), {}, body=set(range(16)), alone=16, name="Dart.bas")
        r.append(check_("check: the channel the robot lets move alone (a launcher's trigger) is allowed outside the library", not failing))

    r.append(check_("keywords: roboBASIC's own words", "GOSUB" in keywords.ROBOBASIC_WORDS and "TILT" in keywords.ROBOBASIC_WORDS))
    robot_dirs = [os.path.join(REPO, k) for k in ("Humanoid", "Arm", "Car", "Flying", "Hexapod")]
    read_robots = [p for p in READ if any(p.startswith(x + os.sep) for x in robot_dirs)]
    r.append(check_("none of it reads a robot's folder: its robot comes in through setup()", not read_robots, ", ".join(read_robots[:3])))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


def _refused(fn):
    try:
        fn()
    except (ValueError, KeyError, TypeError):
        return True
    return False


if __name__ == "__main__":
    main()

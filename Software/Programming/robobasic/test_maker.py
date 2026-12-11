#!/usr/bin/env python3
"""Test the roboBASIC program maker (maker.py, proposal 0080 group E) on the test RoboNova (proposal 0099):
a small template made for each of its variants, checked as text and run in the roboBASIC interpreter.

    .venv/Scripts/python.exe Software/Programming/robobasic/test_maker.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "Software"))
sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
import maker      # noqa: E402
import robots     # noqa: E402
import testbots   # noqa: E402  (the test robots: Software/Testbots/)
import addons     # noqa: E402

import reader     # noqa: E402  (the shared roboBASIC reader, proposal 0104)

TEMPLATE = """' Test.bas: a template that says what it means (proposal 0080, group E).
' Needs: answers, commands
DIM Steps AS BYTE
'@DECLARE@

test_start:
	GOSUB say_begin
	SayStep = 3
	SayCount = 1
	GOSUB say_step
	GOSUB read_distance
	SayTag = 65
	SayVal = Dist
	GOSUB say_reading
	GOSUB read_tilt
	GOSUB hear_command
	GOSUB do_command
	END

cmd_get_up:
	RETURN

cmd_off:
	RETURN

'@ROUTINES@
"""


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))
    return bool(ok)


def refused(fn, *a):
    try:
        fn(*a)
    except ValueError:
        return True
    return False


def main():
    testbots.register()
    rb = robots.Robot(testbots.FOLDER)
    r = []

    # ---- what each variant answers by, hears and reads
    cur, st, gh = maker.plan(rb, "current"), maker.plan(rb, "stock"), maker.plan(rb, "gyros-head")
    r.append(check("Current answers over its live link at 4800 baud, hears it and the IR remote",
                   cur["answers"] == "live" and cur["baud"] == 4800 and cur["hears"] == ["uart", "ir"], str(cur)))
    r.append(check("...and reads distance from the MaxSonar on AD3 (blocked below 3, two samples) and tilt on AD0",
                   any(s["pin"] == 3 and s["blocked"] == {"below": 3} and s["samples"] == 2 for s in cur["reads"]["distance"])
                   and cur["reads"]["tilt"][0]["pin"] == 0 and cur["reads"]["tilt"][0]["fallen"] == {"below": 30, "above": 180}))
    r.append(check("Stock answers by beeps (its sign) and hears only the remote; it reads nothing",
                   st["answers"] == "beeps" and st["hears"] == ["ir"] and st["reads"] == {}, str(st)))
    r.append(check("gyros-head: tilt on AD5 (moved there), no remote (AD7 is the Sharp's); the compass and the scan left out, said why",
                   gh["reads"]["tilt"][0]["pin"] == 5 and "ir" not in gh["hears"]
                   and any("heading" in w for w in gh["left_out"]) and any("scan" in w for w in gh["left_out"]), str(gh["left_out"])))

    # ---- needs (step E5)
    r.append(check("what a variant hasn't, in words: Stock has no live link and nothing to read distance from",
                   [w.split(":")[0] for w in maker.missing(rb, "stock", ["live", "distance", "commands"])] == ["live", "distance"]))
    r.append(check("a need it doesn't know is said, not passed", maker.missing(rb, "current", ["teleport"])))
    r.append(check("refuses to make a program for a variant without what it needs",
                   refused(maker.make, TEMPLATE.replace("answers, commands", "live, distance"), rb, "stock")))
    r.append(check("refuses a template that declares the maker's variables itself",
                   refused(maker.make, TEMPLATE.replace("DIM Steps AS BYTE", "DIM Cmd AS BYTE"), rb, "current")))
    plain = "' Old.bas\nMOVE G6A, 100\n"
    r.append(check("a template not made this way yet is left as it is", maker.make(plain, rb, "current") == (plain, [])))

    # ---- Current: made, then run
    text, moves = maker.make(TEMPLATE, rb, "current", "Test")
    r.append(check("Current's: a header saying what it was made for, its routines, no markers left",
                   "Made for" in text and "'@DECLARE@" not in text and "'@ROUTINES@" not in text and "say_step:" in text
                   and "ETX 4800" in text and "MUSIC" not in text))
    r.append(check("its commands from the robot's list: the moves it can do, cmd_get_up as the template has it, none it hasn't",
                   "mv_forward_walk" in text and "GOSUB cmd_get_up" in text and "cmd_header" not in text and "forward_walk" in moves))
    lib_moves = "\n".join(f"mv_{m}:\n\tRETURN" for m in moves)      # stand-ins for the library's moves
    path = os.path.join(REPO, "out", "test_maker_current.bas")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="latin-1", newline="\r\n") as f:
        f.write(text + "\n" + lib_moves + "\n")
    io = {"rx": [ord("W")], "tx": [], "ad": {3: 2, 0: 100}, "remocon": 0}
    reader.Program(path, robot=reader.setup(rb.data)).run("test_start", io=io)
    said = bytes(io["tx"]).decode("ascii")
    r.append(check("run: it says its step and its reading over the link (\"N 3\", \"A 2\")",
                   said.startswith("N 3\r\n") and "A 2\r\n" in said, repr(said)))

    # ---- Stock: by beeps
    stext, _ = maker.make(TEMPLATE, rb, "stock", "Test")
    r.append(check("Stock's: beeps a counted step (provisional pitches, said so), never the link, and its reading is left out",
                   'MUSIC "C"' in stext and "ETX" not in stext and "provisional" in stext and "a number can't be beeped" in stext))
    r.append(check("...and hears the remote: its Power key (16) is the off command's letter, X",
                   "IF HearKey = 16 THEN Cmd = 88" in stext))

    # ---- the formats
    cmds = maker.commands(rb)
    lib = maker._library(rb)
    r.append(check("the test RoboNova's commands list is sound", not maker.commands_problems(cmds, set(lib)),
                   "; ".join(maker.commands_problems(cmds, set(lib)))))
    r.append(check("a commands list's faults: a letter twice, both a move and a does, a move not in the library",
                   len(maker.commands_problems({"a": {"letter": "W", "move": "nope"}, "b": {"letter": "W", "move": "x", "does": "y"}}, {"x"})) == 3))
    r.append(check("an add-on's program section's faults: another way to read, three samples, a threshold out of range",
                   len(addons.read_problems({"read": "I2C", "samples": 3, "blocked": {"below": 300}}, "x")) == 3))

    # ---- Get-It-Working.bas: a robot's servo directions are its own (robot.json "programming": "dirs")
    import probe
    rows = [[1, 0, 0, 1, 0, 0], [1, 1, 1, 1, 1, 1], [0, 0, 0, 0, 0, 0], [0, 1, 1, 0, 1, 0]]
    r.append(check("the servo directions come from robot.json, as the four DIR lines",
                   probe.dirs_of({"programming": {"dirs": rows}}) == tuple(map(tuple, rows))
                   and "DIR G6D,0,1,1,0,1,0" in probe.text(dirs=probe.dirs_of({"programming": {"dirs": rows}}))))
    r.append(check("...and none, three rows, a 2 or a short row is refused, as is a program made with none",
                   all(refused(probe.dirs_of, {"programming": p}) for p in
                       ({}, {"dirs": rows[:3]}, {"dirs": rows[:3] + [[2, 0, 0, 0, 0, 0]]}, {"dirs": rows[:3] + [[0] * 5]}))
                   and refused(probe.text)))

    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

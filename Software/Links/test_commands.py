#!/usr/bin/env python3
"""Tests for commands.py (proposal 0078, Decision 0045): each controller's bytes as its driver sends them,
and no command for a channel the variant hasn't got, except the probe finding channels.

    .venv/Scripts/python.exe -I Software/Links/test_commands.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commands  # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def refused(fn, *a, **k):
    try:
        fn(*a, **k)
        return False
    except commands.Refused:
        return True


def main():
    r = []
    body = [0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22]          # the RoboNova's stock channels
    # the bytes, as probe.html's drivers send them today
    r.append(check("Get-It-Working.bas: J, the channel, the value; O and the channel; Z",
                   commands.jog("probe", 2, 120, body) == bytes([74, 2, 120])
                   and commands.off("probe", 2, body) == bytes([79, 2]) and commands.all_off("probe") == b"Z"))
    r.append(check("SSC-32: #<ch>P<us>T300 and a return; P0 to switch off",
                   commands.jog("ssc32", 3, 1500, [3]) == b"#3P1500T300\r" and commands.off("ssc32", 3, [3]) == b"#3P0\r"))
    r.append(check("Maestro: 0x84, the channel, the target in quarter-microseconds as two 7-bit bytes",
                   commands.jog("maestro", 1, 1500, [1]) == bytes([0x84, 1, 6000 & 0x7F, (6000 >> 7) & 0x7F])
                   and commands.off("maestro", 1, [1]) == bytes([0x84, 1, 0, 0])))
    r.append(check("the probe's questions: ?, L, G, H and a channel",
                   [commands.ask("probe", w) for w in ("who", "list", "ad")] == [b"?", b"L", b"G"]
                   and commands.ask("probe", "hold", 10) == bytes([72, 10])))
    r.append(check("the SSC-32's and the Maestro's: VER, QP <ch>, 0x90 and the channel; nothing else",
                   commands.ask("ssc32", "who") == b"VER\r" and commands.ask("ssc32", "position", 3) == b"QP 3\r"
                   and commands.ask("maestro", "position", 1) == bytes([0x90, 1]) and refused(commands.ask, "maestro", "list")))

    # only the variant's channels
    r.append(check("refused: a channel the variant hasn't got (ch 10 on the stock RoboNova)",
                   refused(commands.jog, "probe", 10, 100, body) and refused(commands.off, "probe", 10, body)))
    r.append(check("...but the probe finding channels may reach it (stage 2)", commands.jog("probe", 10, 100, body, probe=True) == bytes([74, 10, 100])))
    # proposal 0107: the probe's slow move, checked as a jog is; and the dialect's armed moves, as bytes
    from dialects import probe as probe_dialect
    r.append(check("the probe's nudge: P, the channel, 100 + the units; refused beyond 10, for 0, or a controller without one",
                   commands.nudge("probe", 2, 5, body) == bytes([80, 2, 105]) and commands.nudge("probe", 2, -5, body) == bytes([80, 2, 95])
                   and refused(commands.nudge, "probe", 2, 11, body) and refused(commands.nudge, "probe", 2, 0, body)
                   and refused(commands.nudge, "ssc32", 3, 5, [3])))
    r.append(check("the probe's arm and rock: Y and its two bytes (or two zeros to disarm), U and the units; a rock beyond 5 refused, and a controller without them",
                   commands.arm("probe") == bytes([89, 165, 90]) and commands.arm("probe", False) == bytes([89, 0, 0]) and commands.rock("probe", 3) == bytes([85, 3])
                   and refused(commands.rock, "probe", 6) and refused(commands.rock, "ssc32", 3) and refused(commands.arm, "ssc32")))
    r.append(check("the probe's target and go: Q, the channel, the value, and M; a channel it hasn't or a value out of range refused, and a controller without them",
                   commands.target("probe", 2, 100, body) == bytes([81, 2, 100]) and commands.go("probe") == bytes([77])
                   and refused(commands.target, "probe", 10, 100, body) and refused(commands.target, "probe", 2, 300, body)
                   and refused(commands.target, "ssc32", 3, 1500, [3]) and refused(commands.go, "ssc32")))
    r.append(check("the probe's slow move (walk): W, the channel, the value; refused for a channel it hasn't, or a controller without one",
                   commands.walk("probe", 2, 105, body) == bytes([87, 2, 105]) and refused(commands.walk, "probe", 10, 100, body)
                   and refused(commands.walk, "probe", 2, 300, body) and refused(commands.walk, "ssc32", 3, 1500, [3])))
    r.append(check("the probe's armed moves: arm (its two bytes, or none of them), pace, rock, target, go",
                   probe_dialect.arm() == bytes([89, 165, 90]) and probe_dialect.arm(False) == bytes([89, 0, 0])
                   and probe_dialect.pace(40) == bytes([86, 40]) and probe_dialect.rock(5) == bytes([85, 5])
                   and probe_dialect.target(3, 100) == bytes([81, 3, 100]) and probe_dialect.go() == bytes([77])))

    r.append(check("the probe's zero write test (a quick test): !, its step; a step it hasn't, a robot whose program hasn't the test, or a controller with none, refused",
                   commands.zerotest("probe", "write") == bytes([33, 1]) and commands.zerotest("probe", "measure") == bytes([33, 2])
                   and commands.zerotest("probe", "back") == bytes([33, 3]) and refused(commands.zerotest, "probe", "erase")
                   and refused(commands.zerotest, "probe", 2) and refused(commands.zerotest, "probe", ["write"])
                   and refused(commands.zerotest, "probe", "write", False) and refused(commands.zerotest, "ssc32", "write")))
    r.append(check("the probe's stored move (proposal 0110): #, its number; one the robot's program hasn't, a number that isn't one, or a controller with none, refused",
                   commands.run("probe", 2, 7) == bytes([35, 2]) and commands.run("probe", 2) == bytes([35, 2])
                   and refused(commands.run, "probe", 8, 7) and refused(commands.run, "probe", 0, 7) and refused(commands.run, "probe", 1, 0)
                   and refused(commands.run, "probe", 40) and refused(commands.run, "probe", True) and refused(commands.run, "ssc32", 1)))
    r.append(check("the probe's filmed check (RoboNova proposal 0116): &, its number; Next: N and the step's number; out of range, or a controller with none, refused",
                   commands.check("probe", 2, 3) == bytes([38, 2]) and commands.next_step("probe", 4) == bytes([78, 4])
                   and refused(commands.check, "probe", 4, 3) and refused(commands.check, "probe", 0) and refused(commands.check, "probe", True)
                   and refused(commands.check, "probe", 1, 0) and refused(commands.check, "ssc32", 1)
                   and refused(commands.next_step, "probe", 0) and refused(commands.next_step, "probe", 61) and refused(commands.next_step, "maestro", 1)))

    def bad(fn, *a):
        try:
            fn(*a)
            return False
        except ValueError:
            return True
    r.append(check("...a rock over 5 units, or a pace over 100 ms, is refused", bad(probe_dialect.rock, 6) and bad(probe_dialect.rock, 0) and bad(probe_dialect.pace, 101)))
    stray = set(b"CONNECT DISCONNECT OK ERROR 0123456789ABCDEF-\r\n")
    r.append(check("...none of their letters is in the lines a Bluetooth module sends by itself (RoboNova proposal 0097)",
                   not {probe_dialect.LETTERS[k] for k in ("pace", "walk", "arm", "rock", "target", "go", "nudge", "run", "zerotest", "check")} & stray
                   and not set(probe_dialect.ARM) & stray))
    r.append(check("refused: a value outside the controller's range, a channel it hasn't got, a controller there isn't",
                   refused(commands.jog, "probe", 2, 250, body) and refused(commands.jog, "maestro", 30, 1500, [30])
                   and refused(commands.jog, "nope", 2, 100, body) and refused(commands.jog, "probe", True, 100, body)))
    r.append(check("stopping reaches every channel the controller has (a limp channel moves nothing)",
                   commands.all_off("ssc32").count(b"P0\r") == 32 and len(commands.all_off("maestro")) == 4 * 24))

    # a library move cut to the variant
    start = [100] * 24
    frames = [{"speed": 5, "servos": [110] + [None] * 9 + [120] + [None] * 13},     # ch 0 and ch 10 (the head)
              {"speed": 5, "servos": [110] * 1 + [None] * 23},                      # nothing changes
              {"speed": 5, "servos": [None, 90] + [None] * 22}]
    r.append(check("a move cut to the variant: ch 10 left out on stock, an unchanged frame dropped, blanks never sent",
                   commands.cut(frames, body, start) == [{0: 110}, {1: 90}]
                   and commands.cut(frames, body + [10], start) == [{0: 110, 10: 120}, {1: 90}]))
    r.append(check("...as Get-It-Working.bas jogs, one entry per frame",
                   commands.move("probe", frames, body, start) == [bytes([74, 0, 110]), bytes([74, 1, 90])]))
    r.append(check("refused: a library move to a controller in microseconds (no conversion yet)",
                   refused(commands.move, "ssc32", frames, body, start)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

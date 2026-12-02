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
    r.append(check("Probe.bas: J, the channel, the value; O and the channel; Z",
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
    r.append(check("...as Probe.bas jogs, one entry per frame",
                   commands.move("probe", frames, body, start) == [bytes([74, 0, 110]), bytes([74, 1, 90])]))
    r.append(check("refused: a library move to a controller in microseconds (no conversion yet)",
                   refused(commands.move, "ssc32", frames, body, start)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

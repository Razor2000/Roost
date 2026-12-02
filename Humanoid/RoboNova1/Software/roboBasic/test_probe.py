#!/usr/bin/env python3
"""Test Probe.bas on the PC: run its real text with pretend servos and AD inputs.

    python test_probe.py

Uses the move converter's roboBASIC interpreter (Simulation/moves/bas_moves.py).
Checks the text it sends and which servo it moves; it can't check the compiler or timing.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "Simulation", "moves"))
from bas_moves import Program, PROGRAMS   # noqa: E402

BAS = os.path.join(PROGRAMS, "Probe.bas")   # its main variant's (proposal 0060)
# a stock RoboNova: Hitec servos on the 16 stock channels and the grips; ch 16 is a Futaba
# (can't report), others empty
SERVOS = dict.fromkeys((0, 1, 2, 3, 4, 6, 7, 8, 9, 12, 13, 14, 15, 18, 19, 20, 21, 22), 100)
SERVOS[2] = 145
AD = {0: 100, 3: 20, 6: 180, 7: 255}


def run(rx):
    prog = Program(BAS)
    io = {"rx": list(rx), "tx": [], "ad": AD, "remocon": 0, "motorin": SERVOS}
    frames, _ = prog.run("probe_start", io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    moved = {c: f["raw"][c] for f in frames for c in f["set"]}
    return lines, moved


def check(name, got, want):
    ok = got == want
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   got: ", got)
        print("   want:", want)
    return ok


def main():
    r = []
    lines, moved = run(b"?")
    r.append(check("? identifies itself", lines, ["I PROBE MR-C3024 1", "D"]))
    r.append(check("   ...and moves nothing", moved, {}))

    lines, _ = run(b"L")
    want = [f"C {c} {SERVOS.get(c, 0)}" for c in range(32)] + ["D"]
    r.append(check("L lists all 32 channels (0 = nothing there)", lines, want))

    lines, _ = run(b"G")
    r.append(check("G reads all 8 AD inputs", lines,
                   [f"G {p} {AD.get(p, 0)}" for p in range(8)] + ["D"]))

    lines, moved = run(b"H" + bytes([2]))
    r.append(check("H 2: holds ch 2 where it is (145), no jump", (lines, moved),
                   (["H 2 145", "D"], {2: 145})))

    lines, moved = run(b"H" + bytes([5]))
    r.append(check("H 5: nothing there, so it isn't switched on", (lines, moved), (["H 5 0", "D"], {})))

    lines, moved = run(b"J" + bytes([3, 120]))
    r.append(check("J 3 120: moves ch 3 to 120 and reads back", (lines, moved),
                   (["J 3 120 100", "D"], {3: 120})))

    lines, moved = run(b"J" + bytes([3, 250]))
    r.append(check("J 3 250: clamped to 190", (lines, moved), (["J 3 190 100", "D"], {3: 190})))

    lines, moved = run(b"J" + bytes([40, 120]))
    r.append(check("J 40: no such channel, ignored", (lines, moved), (["D"], {})))

    lines, _ = run(b"O" + bytes([3]) + b"Z")
    r.append(check("O 3 and Z", lines, ["O 3", "D", "Z", "D"]))

    lines, _ = run(b"XLQ"[:1] + b"?")
    r.append(check("unknown letters ignored", lines, ["I PROBE MR-C3024 1", "D"]))

    n = sum(r)
    print(f"\n{n} / {len(r)} passed")
    sys.exit(0 if n == len(r) else 1)


if __name__ == "__main__":
    main()

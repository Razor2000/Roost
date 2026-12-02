#!/usr/bin/env python3
"""Test Routines.bas on the PC: pretend IR remote presses, check which moves run.

    python test_routines.py

Runs the program's real text with the move converter's interpreter (bas_moves.py). It checks
the logic (keys, asking, skipping, getting up) and that each move's frames are the library's;
it can't check the compiler or timing.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from bas_moves import Program, PROGRAMS   # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "Software"))   # Software/: jsonc.py
import jsonc   # noqa: E402  (JSON files with // comments, Decision 0029)

BAS = os.path.join(PROGRAMS, "Routines.bas")
LIB = {m["name"]: m for m in json.load(open(os.path.join(HERE, "library", "moves.json"),
                                            encoding="utf-8"))["moves"]}
SPEC = jsonc.load(os.path.join(HERE, "routines.json"))["routines"]


def run(keys, ad=None, settings=None):
    prog = Program(BAS, settings)
    io = {"rx": [], "tx": [], "ad": ad or {}, "remocon": list(keys)}
    frames, notes = prog.run("power_on", io=io)
    return [f for f in frames if f["set"]], notes


def moving_frames(moves):
    return sum(sum(1 for fr in LIB[m]["frames"] if any(v is not None for v in fr["servos"]))
               for m in moves)


def check(name, got, want):
    ok = got == want
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   got: ", got)
        print("   want:", want)
    return ok


def main():
    r = []
    frames, _ = run([0, 0, 0])
    r.append(check("switched on, no key: nothing moves", len(frames), 0))

    easy = [s["move"] for s in SPEC["easy"]["steps"]]
    frames, _ = run([0, 1, 0])
    r.append(check("key 1: the whole easy routine runs, every move's frames",
                   len(frames), moving_frames(easy)))

    med = SPEC["medium"]["steps"]
    asks = [s for s in med if s.get("say")]
    keys = [2, 0] + [1, 0, 1, 0] + [3, 0] * (len(asks) - 2)
    frames, _ = run(keys)
    want = ["walk_confident", "walk_goose", "standard_pose"]      # step 4 has no question
    r.append(check("key 2: medium asks before each move; go, go, then skip the rest",
                   len(frames), moving_frames(want)))

    frames, _ = run([2, 0, 0, 0, 16, 0])
    r.append(check("Power key while it's asking: no moves", len(frames), 0))

    # get up: a kick, then lying on its front (tilt 10) with the tilt sensor fitted
    i = next(n for n, s in enumerate(asks) if s["move"] == "right_attack")
    keys = [2, 0] + [3, 0] * i + [1, 0] + [3, 0] * (len(asks) - i - 1)
    frames, _ = run(keys, ad={0: 10}, settings={"has_tilt": 1})
    want = ["standard_pose", "right_attack", "forward_standup", "standard_pose"]
    r.append(check("kick, then fallen on its front: gets up, then stands",
                   len(frames), moving_frames(want)))
    frames, _ = run(keys, ad={0: 100}, settings={"has_tilt": 1})
    r.append(check("kick, still upright: just stands",
                   len(frames), moving_frames(["standard_pose", "right_attack", "standard_pose"])))

    n = sum(r)
    print(f"\n{n} / {len(r)} passed")
    sys.exit(0 if n == len(r) else 1)


if __name__ == "__main__":
    main()

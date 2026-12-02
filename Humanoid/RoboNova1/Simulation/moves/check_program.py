#!/usr/bin/env python3
"""Check that a RoboNova program only uses moves from its library: the shared roboBASIC check
(Software/Programming/robobasic/check.py, proposal 0104), told the RoboNova's body channels, its programs' logic
routines and its dart trigger (ch 16, which may move on its own: the dart, not a body move).

    python check_program.py                          # Owner-Safe-Start.bas (its main variant's)
    python check_program.py --bas MyProgram.bas
    python check_program.py --strict                 # exit code 1 if anything breaks the rules
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from bas_moves import Program, PROGRAMS   # noqa: E402  (the shared reader, set up for the RoboNova; puts robobasic/ on the path)
from build_library import LOGIC, BODY, TRIGGER_CH   # noqa: E402  (the RoboNova's routines that aren't moves, its body, its dart trigger)
import check   # noqa: E402  (the shared roboBASIC check)
from check import frames_key, lib_key, without   # noqa: E402,F401  (as before, for its scripts)

DEFAULT_BAS = os.path.join(PROGRAMS, "Owner-Safe-Start.bas")
LIB = os.path.join(HERE, "library", "moves.json")


def body_only(frames):
    """Frames without the dart trigger (ch 16), as the library stores them."""
    return without(frames, TRIGGER_CH)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bas", default=DEFAULT_BAS)
    ap.add_argument("--lib", default=LIB)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    lib = {m["name"]: m for m in json.load(open(a.lib, encoding="utf-8"))["moves"]}
    lines, failing = check.report(Program(a.bas), lib, BODY, LOGIC, TRIGGER_CH, os.path.relpath(a.bas, REPO), "gen_bas.py")
    print("\n".join(lines))
    if a.strict and failing:
        sys.exit(1)


if __name__ == "__main__":
    main()

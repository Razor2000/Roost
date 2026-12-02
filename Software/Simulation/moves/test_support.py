#!/usr/bin/env python3
"""Test the support polygon (support.py, proposal 0082): the hull of the feet down, and the margin of the
centre of mass's shadow inside it (half the side for a square's centre), negative outside.

    .venv/Scripts/python.exe Software/Simulation/moves/test_support.py
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import support  # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    return ok


def main():
    sq = [(0, 0), (0.2, 0), (0.2, 0.2), (0, 0.2)]
    r = [check("a square of four feet, the centre in the middle: half its side", abs(support.margin(sq, (0.1, 0.1)) - 0.1) < 1e-12),
         check("off-centre: the nearest edge", abs(support.margin(sq, (0.05, 0.1)) - 0.05) < 1e-12),
         check("outside: below 0, by how far", abs(support.margin(sq, (0.3, 0.1)) + 0.1) < 1e-12),
         check("a foot inside the others changes nothing (the hull)",
               support.margin(sq + [(0.1, 0.05)], (0.1, 0.1)) == support.margin(sq, (0.1, 0.1)) and len(support.hull(sq + [(0.1, 0.05)])) == 4)]
    tri = [(0, 0), (0.3, 0), (0.15, 0.26)]                        # a tripod gait's three feet down
    m = support.margin(tri, (0.15, 0.0866))
    r.append(check("a tripod's three feet, the shadow at their centre: inside, the in-circle's radius", abs(m - 0.0866) < 1e-3, str(m)))
    r.append(check("two feet: no area, minus the distance to their line", abs(support.margin([(0, 0), (0.2, 0)], (0.1, 0.05)) + 0.05) < 1e-12))
    r.append(check("no feet down: it can't stand", support.margin([], (0, 0)) == -math.inf))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

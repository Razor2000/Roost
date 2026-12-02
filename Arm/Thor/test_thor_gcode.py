#!/usr/bin/env python3
"""The Thor's own test (proposal 0099): its moves' G-code is what its own GUI (Asgard) would send. Run as one of its
checks, in the Control Room (Software/checks.py; its robot.json "tests"), never by Development/check_all.py, which
tests the arm engine on the test arm only.

    .venv/Scripts/python.exe Arm/Thor/test_thor_gcode.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Software", "Arm"))
import arm_moves as am   # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def main():
    r = []
    thor, lib = am.load("Arm/Thor")
    mv = {m["name"]: m for m in lib["moves"]}
    g = am.gcode(thor, mv["zero"])
    r.append(check("zero is Asgard's all-joints line (art2 on B and C), then the gripper",
                   g[1:] == ["G90", "G1 A0 B0 C0 D0 X0 Y0 Z0 F600", "M3 S0"], " | ".join(g)))
    g = am.gcode(thor, mv["ready"])
    r.append(check("ready sends only the joints it sets", g[-1] == "G1 B30 C30 D45 Y45 F600", g[-1]))
    r.append(check("gripper_open is M3 S255", am.gcode(thor, mv["gripper_open"])[-1] == "M3 S255"))
    t = am.seconds(thor, mv["turn_left"], am.start_pose(thor, lib, mv["turn_left"]))
    r.append(check("turn_left: 45 degrees at 10 deg/s, plus a pause", t == 5.0, f"{t} s"))
    print(f"{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

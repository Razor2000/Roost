#!/usr/bin/env python3
"""Test the kinds of robot (Software/kinds.json and kinds.py, proposal 0119 part A): the file is sound, every robot's
kind is in it, each test robot is its kind's, an unknown kind is an error (never quietly a walker), and the engines
read what it says.

    .venv/Scripts/python.exe Software/test_kinds.py

Reads the test robots (Software/Testbots/) only, never a real robot's files. Standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "Mapping"))
import jsonc      # noqa: E402
import kinds      # noqa: E402
import robots     # noqa: E402
import testbots   # noqa: E402
import addrobot   # noqa: E402
import physics_ready   # noqa: E402
sys.path.insert(0, os.path.join(HERE, "Simulation", "physics"))
import measure    # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def raises(f):
    try:
        f()
    except ValueError:
        return True
    return False


class _Rb:
    def __init__(self, kind):
        self.data = {"kind": kind}


def main():
    testbots.register()
    results = []
    bad = kinds.problems()
    results.append(check("kinds.json is sound", not bad, "; ".join(bad)))
    results.append(check("the five kinds, in the Roost's order", kinds.names() == ["humanoid", "arm", "car", "hexapod", "quadcopter"],
                         str(kinds.names())))
    results.append(check("a quadcopter's folder is Flying (addrobot.py reads it)", addrobot.FOLDERS["quadcopter"] == "Flying"))
    ks = {jsonc.load(os.path.join(HERE, "..", *f.split("/"), "robot.json")).get("kind"): k for k, f in testbots.KINDS.items()}
    results.append(check("each kind's test robot is that kind", all(a == b for a, b in ks.items()) and len(ks) == 5, str(ks)))
    root = os.path.normpath(os.path.join(HERE, ".."))
    unknown = sorted({jsonc.load(os.path.join(root, *n.split("/"), "robot.json")).get("kind") for n in robots.names(root)} - set(kinds.names()))
    results.append(check("every robot's kind is in kinds.json", not unknown, str(unknown)))
    results.append(check("how each kind's moves are measured: a hexapod walks, a car drives, a quadcopter flies",
                         [measure.kind_of(_Rb(k)) for k in ("humanoid", "hexapod", "car", "quadcopter")] == ["walker", "walker", "car", "quadcopter"]))
    results.append(check("an unknown kind, or an arm, is an error, never quietly a walker",
                         raises(lambda: measure.kind_of(_Rb("boat"))) and raises(lambda: measure.kind_of(_Rb("arm")))))
    results.append(check("what a car can't map without", physics_ready.must(_Rb("car")) == ["forward", "backward", "turn left", "turn right"]))
    results.append(check("a demo's size: a humanoid's height, an arm's reach, a car's length",
                         (kinds.size_m("humanoid", {"height_m": 0.31}), kinds.size_m("arm", {}), kinds.size_m("car", {"radius_m": 0.2}))
                         == (0.31, 0.35, 0.4)))
    d = jsonc.load(kinds.FILE)
    d["kinds"]["boat"] = {**d["kinds"]["car"], "engine": "sail", "testbot": "Software/Testbots/nothing"}
    p = kinds.problems(d)
    results.append(check("a bad entry is caught (folder twice, unknown engine, no test robot)",
                         any("folder" in x for x in p) and any("engine" in x for x in p) and any("testbot" in x for x in p), "; ".join(p)))
    print(f"\n{sum(results)} passed, {len(results) - sum(results)} failed")
    return all(results)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

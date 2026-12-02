"""Tests for simrun.judge: "Done" means a run did what its mode is for, on its true path.

    .venv/Scripts/python.exe Software/Mapping/test_judge.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simrun import judge  # noqa: E402

ARENA = {"route": [[0.0, 0.0], [1.0, 0.0], [2.0, 0.0]], "finish": [2.0, 0.0]}


class Robot:
    def __init__(self, path):
        self.path = path


def run(mode, path, coverage=0.97, return_cm=10.0, arena=ARENA):
    return judge(arena, Robot(path), {"coverage": coverage, "return_cm": return_cm}, mode)


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" ({detail})" if detail and not ok else ""))
    return ok


def main():
    there_and_back = [(0, 0), (1, 0), (2, 0), (1, 0), (0, 0)]
    r = [
        check("map: mapped enough and home is done", run("map", [(0, 0)])["done"]),
        check("map: reaching the end doesn't matter, mapping does",
              not run("map", there_and_back, coverage=0.9)["done"] and run("map", there_and_back, coverage=0.9)["why"] == "mapped 90%"),
        check("map: not home isn't done, wherever the robot thought it was",
              not run("map", [(0, 0)], return_cm=64)["done"] and "64 cm" in run("map", [(0, 0)], return_cm=64)["why"]),
        check("find: reached the finish and home is done", run("find", there_and_back)["done"]),
        check("find: 25 cm short of the finish counts, 35 cm doesn't",
              run("find", [(0, 0), (1.75, 0)])["done"] and not run("find", [(0, 0), (1.65, 0)])["done"]),
        check("route: every point in order is done", run("route", there_and_back)["route_reached"] == 3 and run("route", there_and_back)["done"]),
        check("route: out of order stops at the one missed",
              run("route", [(0, 0), (2, 0), (0, 0)])["route_reached"] == 1
              and "route point 2 of 3" in run("route", [(0, 0), (2, 0), (0, 0)])["why"]),
        check("no finish: End is blank", not run("map", [(0, 0)], arena={})["has_end"]),
        check("both reasons when both fail", run("find", [(0, 0)], return_cm=50)["why"].count(";") == 1),
    ]
    print(f"{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

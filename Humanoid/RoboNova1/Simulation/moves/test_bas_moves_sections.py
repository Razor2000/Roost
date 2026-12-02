#!/usr/bin/env python3
"""The RoboNova's own test (proposal 0099): bas_moves.py (which the player's data is made with) reads only the
robot.json sections it lists (ROBOT_SECTIONS), so its results fingerprint only those (Decision 0031). Run as one of
its checks in the Control Room (its robot.json "tests"); moved from Software/Mapping/test_freshness.py, which tests
the software on the test robots only.

    .venv/Scripts/python.exe Humanoid/RoboNova1/Simulation/moves/test_bas_moves_sections.py
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "Software")))
sys.path.insert(0, HERE)
import jsonc   # noqa: E402  (Software/jsonc.py)


class Recorder(dict):
    """A robot.json that writes down which of its top-level sections were read."""
    def __init__(self, data):
        super().__init__(data)
        self.seen = set()

    def __getitem__(self, key):
        self.seen.add(key)
        return super().__getitem__(key)

    def get(self, key, default=None):
        self.seen.add(key)
        return super().get(key, default)


def main():
    real_load, seen = jsonc.load, []

    def load(p, *a, **k):
        data = real_load(p, *a, **k)
        if os.path.basename(p) == "robot.json":
            data = Recorder(data)
            seen.append(data)
        return data
    jsonc.load = load
    try:
        import bas_moves
        bas_moves = importlib.reload(bas_moves)
    finally:
        jsonc.load = real_load
    read = set().union(*(d.seen for d in seen)) if seen else set()
    ok = bool(read) and read <= set(bas_moves.ROBOT_SECTIONS)
    print(f"{'PASS' if ok else 'FAIL'}  bas_moves.py reads only the robot.json sections it lists (ROBOT_SECTIONS)  ({', '.join(sorted(read))})")
    print(f"\n{int(ok)} / 1 passed")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

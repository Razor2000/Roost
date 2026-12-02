#!/usr/bin/env python3
"""Search for a roll-over that works: from lying on the back (with the LCD backpack) onto the
front. Round 1 (one leg planted and driven over, the left arm pressing down) tipped it only
about 34 degrees. Round 2, here: both knees up, then both legs swung over to the right while
the left arm presses down and out, then a second push. Prints the settings that roll it;
build_library.py's getup_moves uses the chosen ones.

    .venv/Scripts/python.exe Simulation/physics/search_roll.py
"""

import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import physics as P   # noqa: E402

L = {"ar": 0, "ap": 1, "kn": 2, "hp": 3, "hr": 4, "sp": 6, "sr": 7, "el": 8}
R = {"ar": 18, "ap": 19, "kn": 20, "hp": 21, "hr": 22, "sp": 12, "sr": 13, "el": 14}
STRAIGHT = {"ar": 100, "ap": 55, "kn": 180, "hp": 80, "hr": 100}
ARM_DOWN = {"sp": 100, "sr": 30, "el": 80}


def frame(changes, speed, hold_ms):
    s = [None] * 24
    for ch, v in changes.items():
        s[ch] = max(10, min(190, v))
    return {"servos": s, "speed": speed, "hold_ms": hold_ms, "line": 0}


def both(d):
    return {**{L[k]: v for k, v in d.items()}, **{R[k]: v for k, v in d.items()}}


def roll_frames(tuck_hp, tuck_kn, swing, push_sp, push_sr, speed):
    """swing: hip roll for the legs going over to the right (left leg in, right leg out)."""
    return [
        frame(both({**STRAIGHT, **ARM_DOWN}), 8, 300),                                   # flat
        frame({R["sr"]: 165, R["sp"]: 100, R["el"]: 100,                                 # right arm by the head,
               **both({"hp": tuck_hp, "kn": tuck_kn, "ap": 100})}, 8, 200),              # both knees up
        frame({L["hr"]: 100 - swing, R["hr"]: 100 + swing,                               # legs over to the right,
               L["sp"]: push_sp}, speed, 300),                                           # left arm presses down
        frame({L["sr"]: push_sr, L["el"]: 100}, speed, 600),                             # and out: a second push
    ]


def main():
    grid = {"tuck_hp": [150, 180], "tuck_kn": [40, 80], "swing": [50, 80],
            "push_sp": [10, 40], "push_sr": [90, 140], "speed": [12, 15]}
    found, best = [], []
    keys = list(grid)
    for vals in itertools.product(*grid.values()):
        p = dict(zip(keys, vals))
        r = P.run(roll_frames(**p), start="back", backpack=True, after=1.0)
        facing = min(row["facing"] for row in r["frames"] + [{"facing": r["end"]["facing"]}])
        side = min(row["right_side_up"] for row in r["frames"])
        best.append((facing, side, p))
        if facing < -0.7:
            found.append(p)
            print("ROLLS OVER:", p, f"facing {facing:+.2f}", flush=True)
    best.sort(key=lambda b: b[0])
    print(f"\n{len(found)} of {len(best)} roll over. Closest five:")
    for facing, side, p in best[:5]:
        print(f"  facing up {facing:+.2f}  right side up {side:+.2f}  {p}")
    json.dump([{"facing": f, "side": s, **p} for f, s, p in best[:20]],
              open(os.path.join(HERE, "search_roll.json"), "w"), indent=1)


if __name__ == "__main__":
    main()

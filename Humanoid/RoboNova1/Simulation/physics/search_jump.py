#!/usr/bin/env python3
"""Search for a forward jump: Hitec's jump (a deep crouch, then the legs snap straight) with a
forward lean before the push. Prints how far each version travels and whether it lands
upright; build_library.py's jump_forward uses the chosen one.

    .venv/Scripts/python.exe Simulation/physics/search_jump.py
"""

import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import physics as P   # noqa: E402

LEGS = {"ap": (1, 19), "kn": (2, 20), "hp": (3, 21)}
STD = {"ap": 76, "kn": 145, "hp": 93}


def frame(legs, speed, hold_ms, arms=None):
    s = [None] * 24
    for k, v in legs.items():
        for ch in LEGS[k]:
            s[ch] = v
    for ch, v in (arms or {}).items():
        s[ch] = v
    return {"servos": s, "speed": speed, "hold_ms": hold_ms, "line": 0}


def jump_frames(lean_ap, push_ap, push_hp, push_speed):
    arms_fwd = {6: 150, 7: 30, 8: 80, 12: 150, 13: 30, 14: 80}            # arms forward for the swing
    return [
        frame({"ap": 161, "kn": 22, "hp": 135}, 10, 500),                   # Hitec's crouch
        frame({"ap": lean_ap, "kn": 22, "hp": 135}, 6, 200, arms_fwd),      # lean forward over the toes
        frame({"ap": push_ap, "kn": 160, "hp": push_hp}, push_speed, 300),  # push
        frame(STD, 10, 300, {6: 100, 7: 30, 8: 80, 12: 100, 13: 30, 14: 80}),   # land in the standard pose
    ]


def main():
    best = []
    for lean_ap, push_ap, push_hp, sp in itertools.product([161, 172, 185], [40, 60, 80], [100, 120, 140], [15]):
        frames = jump_frames(lean_ap, push_ap, push_hp, sp)
        r = P.run(frames, "stand", after=1.0, trace=False)
        e = r["end"]
        best.append((e["dx_mm"], e["upright"] > 0.85, lean_ap, push_ap, push_hp, sp, e["max_lift_mm"]))
    best.sort(key=lambda b: (b[1], b[0]), reverse=True)
    print("forward mm | lands upright | lean ankle | push ankle | push hip | speed | highest the feet got (mm)")
    for b in best[:10]:
        print(f"  {b[0]:6.0f}   {str(b[1]):5s}   {b[2]:3d}   {b[3]:3d}   {b[4]:3d}   {b[5]:2d}   {b[6]:4.0f}")


if __name__ == "__main__":
    main()

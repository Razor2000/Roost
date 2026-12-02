#!/usr/bin/env python3
"""Test the measuring of the mapper's moves (measure.py, proposal 0089 step 2): the estimates drawn within their
ranges and repeatable, each kind's move measured in the robot's own axes, the 9-of-10 rule, and the move check
saving them (the fingerprints). Few runs, to stay quick.

    python test_measure.py

Needs MuJoCo (`uv sync --group sim`); without it, says so and passes.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import mujoco  # noqa: F401
    import measure   # noqa: E402
except ImportError:
    print("SKIP  MuJoCo isn't installed (uv sync --group sim)\n\n0 / 0 passed (skipped)")
    sys.exit(0)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    rb = measure.robots.robot
    car, quad, nova = rb(testbots.KINDS["car"]), rb(testbots.KINDS["quadcopter"]), rb(testbots.FOLDER)
    d1, d2 = measure.draws(car, "stock", "forward"), measure.draws(car, "stock", "forward")
    r.append(check("10 draws, seeded (the same each time, different per move), each within its range",
                   len(d1) == 10 and d1 == d2 and d1 != measure.draws(car, "stock", "reverse")
                   and all(abs(d["mass"] - 1) <= 0.1 and abs(d["friction"] - 1) <= 0.2 and abs(d["power"] - 1) <= 0.1 for d in d1)))
    fwd = measure.measure(car, "stock", "forward", runs=3)
    left = measure.measure(car, "stock", "forward_left", runs=3)
    r.append(check("the car's forward: on its wheels every run, forward (dx), measured at its time (0.6 s), a little spread",
                   fwd["passes"] and fwd["passed"] == 3 and 0.1 < fwd["dx"] < 0.2 and abs(fwd["dy"]) < 0.01
                   and fwd["time_s"] == 0.6 and 0 < fwd["sx"] < 0.01, str(fwd)))
    r.append(check("its forward_left: forward, to its left (dy +) and turned left (dth +)",
                   left["dx"] > 0.05 and left["dy"] > 0.01 and left["dth"] > 10, str(left)))
    yaw = measure.measure(quad, "stock", "yaw_left", runs=2)
    slide = measure.measure(quad, "stock", "slide_left", runs=2)
    r.append(check("the quadcopter's yaw_left turns 30 degrees left in place; slide_left goes to its left (dy +), from hovering",
                   yaw["passes"] and abs(yaw["dth"] - 30) < 2 and abs(yaw["dx"]) < 0.02
                   and slide["passes"] and slide["dy"] > 0.15 and abs(slide["dx"]) < 0.02, f"{yaw} {slide}"))
    walk = measure.measure(nova, "stock", "forward_walk", runs=2)
    r.append(check("the RoboNova's forward_walk: stays up, about the profile's 7 cm forward, its own time",
                   walk["passes"] and 0.04 < walk["dx"] < 0.1 and walk["time_s"] > 2, str(walk)))
    up = measure.measure(nova, "stock", "get_up", runs=1)
    r.append(check("a get-up names two library moves, both must pass: get_up's are measured as one",
                   up is not None and up["runs"] == 1 and up["passes"] == (up["passed"] == 1), str(up)))
    r.append(check("a move with no physics field isn't measured (the example humanoid's jump_forward)",
                   measure.measure(rb(testbots.KINDS["humanoid"]), "stock", "jump_forward", runs=1) is None))
    import cells
    made = cells.made_from(car)
    r.append(check("the move check's results depend on measure.py and the profile (its physics fields)",
                   {"Software/Simulation/physics/measure.py", testbots.KINDS["car"] + "/car-example.json"} <= set(made)
                   and testbots.FOLDER + "/profile.json" in cells.made_from(nova), str(sorted(made))))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

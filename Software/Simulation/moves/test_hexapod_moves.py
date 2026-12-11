#!/usr/bin/env python3
"""Test the hexapod gait maker (hexapod_moves.py, proposal 0082): the example spider's move library is what the
maker makes now (it's generated: never edited by hand); every move's every frame keeps the centre of mass
MIN_MARGIN_MM inside the feet that are down, inside its servos' values; a foot put somewhere comes back there
(its leg solved against the model); and the tripod gait keeps three feet down. Its walking in the physics is
test_physics.py's.

    .venv/Scripts/python.exe Software/Simulation/moves/test_hexapod_moves.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.normpath(os.path.join(HERE, "..", ".."))]
import hexapod_moves as H  # noqa: E402
import robots              # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    return ok


def main():
    rb = robots.robot(testbots.KINDS["hexapod"])
    h = H.Hexapod(rb)
    lib = H.library(rb)
    names = [m["name"] for m in lib["moves"]]
    lo, hi = rb.data["servo"]["values"]
    r = [check("the spider's moves: stand, sit, the tripod walk each way and turn each way, the wave walk",
               names == ["standard_pose", "sit", "forward_walk", "backward_walk", "left_turn", "right_turn", "wave_walk"], str(names)),
         check("its library is what the maker makes now (generated, never edited: hexapod_moves.py --robot ...)", not H.stale(rb)),
         check(f"every move keeps the centre of mass {H.MIN_MARGIN_MM:g} mm inside the feet that are down, every frame",
               all(m["check"]["result"] == "ok" and m["check"]["worst_margin_mm"] >= H.MIN_MARGIN_MM for m in lib["moves"]),
               str({m["name"]: m["check"]["worst_margin_mm"] for m in lib["moves"]})),
         check("every servo value inside its servo's", all(lo <= v <= hi for m in lib["moves"] for f in m["frames"] for v in f["servos"])),
         check("its standard pose is the maker's stance, within half a value (robot.json standard_pose: its moves start where it stands)",
               lib["moves"][0]["frames"][0]["servos"] == list(rb.data["standard_pose"])
               and max(abs(x - y) for x, y in zip(h.pose(h.stand_feet())[0], rb.data["standard_pose"])) <= 0.5)]
    home = h.stand_feet()
    target = H._moved(home["front right"], dy=0.02, dz=0.015)
    q = h.ik("front right", target, h.angles(h.std))
    got = h.foot("front right", q)
    r.append(check("a foot asked for somewhere comes back there (its leg solved against the model, within 0.1 mm)",
                   max(abs(a - b) for a, b in zip(got, target)) < 1e-4, str([round(x * 1000, 2) for x in got])))
    r.append(check("its gait is its robot.json's (proposal 0119 part E), every key the designer has",
                   h.g == rb.data["gait"] and set(rb.data["gait"]) == set(H.GAIT) and set(H.GAIT) <= set(H.robots.GAIT_KEYS)))
    downs = [len(d) for _, d, _ in H.plans(h)["forward_walk"]]
    r.append(check("the tripod gait keeps three feet down, six between swings", downs == [3, 6, 3, 6, 3, 6], str(downs)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

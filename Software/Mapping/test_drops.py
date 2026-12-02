#!/usr/bin/env python3
"""Test an arena's drops (proposal 0084 step 4): edges a robot falls off, which no sensor sees, and which the
explorer keeps a car its stopping distance (its profile's stop_m) from. The table top's edges are its drops.

    python test_drops.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import profiles                                 # noqa: E402  (puts Software/ on the path: jsonc)
import jsonc                                    # noqa: E402
import simrun                                   # noqa: E402
from rnmap.explorer import Explorer             # noqa: E402
from rnmap.mapper import Mapper                 # noqa: E402
from rnmap.profile import Profile               # noqa: E402
from rnmap.sim import Arena, SimRobot           # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 2, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    table = jsonc.load(os.path.join(HERE, "arenas", "table_top.json"))
    r.append(check("the table top's four edges are drops, not walls", len(table["drops"]) == 4 and table["walls"] == []))
    car = Profile(jsonc.load(profiles.path("test-car")))
    r.append(check("the example car's profile has its stopping distance (stop_m, from its move check's stop_from_top)",
                   0.1 < car.stop < 0.3, str(car.stop)))
    desk = {"name": "a desk", "walls": [], "boxes": [], "drops": [[0, 0, 1.2, 0], [1.2, 0, 1.2, 0.6], [1.2, 0.6, 0, 0.6],
                                                                       [0, 0.6, 0, 0]],
            "start": [0.6, 0.3, 0], "map_bounds": [-0.2, -0.2, 1.4, 0.8], "explore_bounds": [0, 0, 1.2, 0.6],
            "interior": [0, 0, 1.2, 0.6]}
    a = Arena(desk)
    r.append(check("no sensor sees a drop (nothing to bounce off): a ray to the edge finds nothing",
                   a.raycast(0.6, 0.3, 0.0, 2.0) is None and a.raycast(0.6, 0.3, 0.0, 2.0, z=0.1) is None))
    r.append(check("a robot touching or over a drop falls; one in the middle doesn't",
                   a.falls(1.15, 0.3, 0.11) and a.falls(1.3, 0.3, 0.01, 1.1, 0.3) and not a.falls(0.6, 0.3, 0.11)))
    fit = simrun.fit_of({"robot": "test-car", "variant": "stock"})   # the test car (proposal 0099)
    edge = dict(desk, start=[1.0, 0.3, 0])                  # facing the right-hand edge, 20 cm from it
    robot = SimRobot(Arena(edge), car, fit, seed=1)
    lines = robot.execute("forward")
    r.append(check("driven forward over the edge it reports F and is down (the run ends there), not B",
                   "F" in lines and "B" not in lines and robot.fell, str(lines[:3])))
    m = Mapper(a.map_bounds, edge["start"], car)
    m.x, m.y, m.th = 1.0, 0.3, 0.0
    near = Explorer(a.explore_bounds, car, "default", drops=a.drops)
    blind = Explorer(a.explore_bounds, car, "default")
    r.append(check("the explorer won't plan a move that ends nearer a drop than its radius and stop_m; without the drops it would",
                   not near.safe(m, 1.15, 0.3) and blind.safe(m, 1.15, 0.3) and near.safe(m, 0.85, 0.3)))
    import run_sim
    from rnmap.explorer import _seg_dist
    least, falls = [], []
    for seed in (1, 2, 3):
        believed = []
        s = run_sim.run(desk, car, fit, seed, 150, on_step=lambda mv, lines, rb, mp, b=believed: b.append(
            min(_seg_dist(mp.x, mp.y, *d) for d in desk["drops"])))[4]
        least.append(round(min(believed), 3))
        falls.append(s["fell"])
    gap = car.radius + car.stop
    r.append(check("exploring the desk (3 runs of 150 moves), where it believes it is never comes nearer a drop than its "
                   "radius and stop_m (it starts 30 cm from the long edges; whether it really falls is a result: this car "
                   "feels its way, and on a bare desk nothing corrects its drift)", min(least) >= gap - 1e-6,
                   f"nearest {min(least):.3f} m, its gap {gap:.2f} m; fell: {falls}"))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

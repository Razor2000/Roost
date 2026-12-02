#!/usr/bin/env python3
"""Build a map from a saved log of the robot's report lines.

    python map_log.py out/E_6_s1.log                     # -> out/E_6_s1_map.png
    python map_log.py robot_run.log --arena arenas/arena_e.json   # also score it against the arena

Works the same for a simulator log or one captured from the real robot (a Bluetooth
serial terminal saving the lines it receives). Without --arena, the map starts at
(0, 0) facing "up"; with it, at the arena's start pose and the arena is drawn and scored
(the robot's true final position isn't known for a real run, so no return error).
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rnmap.mapper import Mapper   # noqa: E402
from rnmap.png import render      # noqa: E402
from rnmap.sim import Arena       # noqa: E402
from rnmap.profile import Profile  # noqa: E402
from rnmap.score import score     # noqa: E402
import profiles                   # noqa: E402
import jsonc                      # noqa: E402  (profiles put Software/ on the path: JSON with // comments)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--arena")
    ap.add_argument("--robot", default=None,
                    help="robot profile: a name in robots/index.json (e.g. robonova1, car-example) or a .json path; its moves and size "
                         "(default: the default robot's, roost.json)")
    a = ap.parse_args()
    a.robot = a.robot or profiles.default()
    odo = Profile(profiles.load(a.robot))
    arena = Arena(jsonc.load(a.arena)) if a.arena else None
    if arena:
        m = Mapper(arena.map_bounds, arena.start, odo)
    else:
        m = Mapper((-2.0, -1.0, 2.0, 3.0), (0.0, 0.0, 90), odo)
    with open(a.log, encoding="utf-8", errors="replace") as f:
        for line in f:
            m.feed(line.strip())
    out = os.path.splitext(a.log)[0] + "_map.png"
    with open(out, "wb") as f:
        f.write(render(m, arena.segs if arena else None))
    print(f"{m.moves} moves; map -> {out}")
    if arena:
        s = score(m, arena, (m.x, m.y))
        s.pop("return_cm")
        print("Score against the arena (no return error for a log):", s)


if __name__ == "__main__":
    main()

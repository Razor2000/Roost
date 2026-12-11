#!/usr/bin/env python3
"""Practise mapping in the simulator.

    python run_sim.py                              # one run of the robot's main variant: out/E_<variant>_s1.png, .log, .json
    python run_sim.py --robot robonova1 --variant gyros-head   # a robot's variant, from its add-ons
    python run_sim.py --variant current --arena arenas/arena_e_plus.json --seed 3
    python run_sim.py --compare                    # every variant of the robot x 5 runs -> results.md
    python run_sim.py --list                       # the robot's variants

A run is a robot's variant (proposal 0091): what it senses is worked out from its add-ons (rnmap/fit.py), and
how well its moves match their nominal odometry is the robot's own (its profile). Each run draws a different floor and noise (seed).
The robot's report lines are saved in the .log, in the same format the real robot will send,
so the mapper can be pointed at a real robot's log unchanged.
"""

import argparse
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rnmap.sim import Arena, SimRobot                     # noqa: E402
from rnmap.profile import Profile                        # noqa: E402
from rnmap.mapper import Mapper                          # noqa: E402
from rnmap.explorer import Explorer, goal_points   # noqa: E402
from rnmap.score import score                            # noqa: E402
from rnmap.png import render                             # noqa: E402
import profiles                                          # noqa: E402
import jsonc                                             # noqa: E402  (beside profiles: JSON with // comments)


def load(path):
    """An arena or profile file (// comments allowed)."""
    return jsonc.load(path)


def run(arena_d, profile, fit, seed, max_moves, look=0, spacing=0.4, mode=None, on_step=None):
    """fit: a variant's fit (rnmap/fit.py, simrun.fit_of).
    mode: None or "map" (map mode); "route" (the arena's route in order) or "find" (find the
    way to its finish), then explore (rnmap/explorer.py). on_step(move, lines, robot, mapper), if given, is
    called after the start and after each move, once the mapper has read its lines (replay.py
    records a run to watch with it); it only watches, so the run is the same with or without it."""
    arena = Arena(arena_d)
    robot = SimRobot(arena, profile, fit, seed, max_moves)
    m = Mapper(arena.map_bounds, arena.start, profile)
    ex = Explorer(arena.explore_bounds, profile, robot.variant,
                  feel=robot.kit == "touch",
                  look=look, look_spacing=spacing,
                  route=goal_points(arena_d, mode), drops=arena.drops)
    log = robot.header() + robot.sense() + ["D"]
    if profile.flies:                                      # up first (it scans in the air)
        log += robot.execute(profile.move_of[profile.first_of("takeoff")])
    for line in log:
        m.feed(line)
    if on_step:
        on_step("start", log, robot, m)
    while robot.moves < max_moves and not robot.fell:
        mv = ex.next_move(m)
        if mv is None:
            break
        lines = robot.execute(mv)
        log += lines
        for line in lines:
            m.feed(line)
        if on_step:
            on_step(mv, lines, robot, m)
    if profile.flies:                                      # and down again
        mv = profile.move_of[profile.first_of("land")]
        lines = robot.execute(mv)
        for line in lines:
            m.feed(line)
        if on_step:
            on_step(mv, lines, robot, m)
    s = score(m, arena, (robot.x, robot.y))
    s.update({"moves": robot.moves, "minutes": round(robot.time_s / 60, 1),
              "finished": ex.phase == "home" and robot.moves < max_moves and not robot.fell,
              "fell": robot.fell,
              "bumps": sum(1 for l in log if l == "B")})
    return arena, robot, m, log, s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arena", default=os.path.join(HERE, "arenas", "arena_e.json"))
    ap.add_argument("--robot", default=None,
                    help="robot profile: a name in robots/index.json (e.g. robonova1, car-example) or a .json path; moves, size, "
                         "variants (default: the default robot's, roost.json)")
    ap.add_argument("--variant", help="one of the robot's variants (its Variants/ folders), run from its add-ons "
                    "(default: its main one)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-moves", type=int, default=400)
    ap.add_argument("--mode", choices=("map", "route", "find"), default="map",
                    help="map: explore, map, go home; route: the arena's route in order first; "
                         "find: find the way to its finish first (then explore, then home)")
    ap.add_argument("--look", type=int, default=0,
                    help="degrees: sweep the body left and right at each new spot (for a sensor "
                         "that only looks ahead; halves the bumps, costs some coverage)")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    a = ap.parse_args()
    a.robot = a.robot or profiles.default()

    import simrun
    rob = os.path.splitext(os.path.basename(profiles.path(a.robot)))[0]
    every = list(simrun.robot_of(rob).variants())
    if a.list:
        for vid, v in simrun.robot_of(rob).variants().items():
            print(f"{vid:24s} {v.get('name', vid)}")
        return
    arena_d, odo = load(a.arena), Profile(profiles.load(a.robot))
    os.makedirs(a.out, exist_ok=True)
    tag = os.path.splitext(os.path.basename(a.arena))[0].replace("arena_", "").upper()
    if rob != profiles.default():                # the default robot's files keep their plain names
        tag += "_" + rob
    if a.variant and a.compare:
        sys.exit("--compare runs every variant; give --variant for one run")
    if not a.compare:
        t0 = time.time()
        variant = a.variant or simrun.robot_of(rob).main()
        fit = simrun.fit_of({"robot": rob, "variant": variant})
        arena, robot, m, log, s = run(arena_d, odo, fit, a.seed, a.max_moves, a.look, mode=a.mode)
        base = os.path.join(a.out, f"{tag}_{variant}_s{a.seed}")
        with open(base + ".log", "w", encoding="utf-8") as f:
            f.write("\n".join(log) + "\n")
        with open(base + ".png", "wb") as f:
            f.write(render(m, arena.segs, robot.path))
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump(s, f, indent=1)
        print(f"Variant {variant}, arena {arena.name}, seed {a.seed}: {s}")
        print(f"Wrote {base}.png / .log / .json in {time.time() - t0:.1f} s")
        return

    rows = []
    for st in every:
        fit = simrun.fit_of({"robot": rob, "variant": st})
        res = []
        for seed in range(1, a.seeds + 1):
            arena, robot, m, log, s = run(arena_d, odo, fit, seed, a.max_moves, a.look, mode=a.mode)
            res.append(s)
            if seed == 1:
                with open(os.path.join(a.out, f"{tag}_{st}_s1.png"), "wb") as f:
                    f.write(render(m, arena.segs, robot.path))
        avg = lambda k: sum(r[k] for r in res) / len(res)   # noqa: B023 (used in this loop pass only)
        rets = [r["return_cm"] for r in res]
        rows.append((st, simrun.robot_of(rob).variants()[st].get("name", st), avg("coverage"), avg("wall_error_cm"), avg("false_cm"),
                     avg("boxes_found"), res[0]["boxes"], (statistics.median(rets), max(rets)),
                     avg("minutes"), sum(r["finished"] for r in res), avg("bumps")))
        print(f"variant {st}: done")
    lines = [f"# Simulated mapping results: arena {arena_d['name']}", "",
             f"`run_sim.py --compare`, {a.seeds} runs per variant (each a different floor and noise), "
             f"at most {a.max_moves} moves. Averages. Robot: {odo.name} (`robots/` profile); sensor models: "
             "`rnmap/sim.py` (estimates until measured).", "",
             "| Variant | Name | Coverage | Wall error | Phantom | Boxes found | Return error (median / worst) | Time | Finished | Bumps |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for st, desc, cov, wall, fal, bf, nb, ret, mins, fin, bumps in rows:
        lines.append(f"| {st} | {desc} | {cov * 100:.0f} % | {wall:.0f} cm | {fal:.0f} cm | "
                     f"{bf:.1f} / {nb} | {ret[0]:.0f} / {ret[1]:.0f} cm | {mins:.0f} min | {fin}/{a.seeds} | {bumps:.0f} |")
    out = os.path.join(a.out, f"results_{tag}.md")       # a quick look: the docs' tables come from batch.py
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))
    print("Wrote", out)


if __name__ == "__main__":
    main()

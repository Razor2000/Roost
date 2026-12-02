#!/usr/bin/env python3
"""One simulated run, recorded move by move to watch in the simulation player.

    .venv/Scripts/python.exe Software/Mapping/replay.py arena_e robonova1 gyros-head map 3

The experiments (batch.py) keep only each run's numbers. To watch one, it's run again here
with the same simulator, variant (its fit, from its add-ons) and seed (run_sim.run, so it is the same
run as its row in the table) and recorded: where the robot really is, where it thinks it is, its sensor
readings, bumps, and its map after every move. The Control Room asks serve.py for it
(GET /api/sim/run, by variant; a what if's add-ons are looked up from its row) and the player (Software/Simulation/player/sim-player.html?run=...) draws it.
Recordings are kept in out/batch/replays/, under the same fingerprint as the run's cached
numbers, so a second look is instant.
"""

import contextlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import batch      # noqa: E402

REPLAYS = os.path.join(batch.OUT, "replays")
FORMAT = 2                     # bump when the recording's layout changes (old ones are made again)
STATES = {"unknown": "u", "free": "f", "occ": "o"}


def check(job):
    """The run asked for must be one an experiment could have: known arena, robot, variant (or a
    what if that batch.check_whatifs accepts) and mode, a seed and move limit within the form's limits.
    Raises ValueError otherwise."""
    opts = batch.options()
    for part, key in (("arenas", "arena"), ("robots", "robot"), ("modes", "mode")):
        if job.get(key) not in [o["key"] for o in opts[part]]:
            raise ValueError(f"not one of the {part}: {job.get(key)}")
    w = job.get("whatif")
    if w:
        batch.check_whatifs([{"robot": job["robot"], "name": w.get("name"), "addons": w.get("addons")}])
        if job.get("variant") != w["name"]:
            raise ValueError("a what if's variant is its name")
    elif job.get("variant") not in [v["variant"] for v in opts["variants"] if v["robot"] == job["robot"]]:
        raise ValueError(f"not one of {job['robot']}'s variants: {job.get('variant')}")
    for key, (lo, hi) in (("seed", batch.LIMITS["seeds"]), ("max_moves", batch.LIMITS["max_moves"])):
        v = job.get(key)
        if not isinstance(v, int) or isinstance(v, bool) or not lo <= v <= hi:
            raise ValueError(f"{key} must be a whole number from {lo} to {hi}")
    return job


def job_of(arena, robot, variant, mode, seed, max_moves=800, whatif=None):
    """The job for one run: a what if (given, or looked up by its name from a saved row or experiment
    when the robot has no such variant) carries its add-ons."""
    job = {"arena": arena, "robot": robot, "variant": variant, "mode": mode, "seed": seed, "max_moves": max_moves}
    whatif = whatif or (find_whatif(robot, variant) if variant not in batch.variant_names(robot) else None)
    if whatif:
        job["whatif"] = {"name": variant, "addons": whatif["addons"]}
    return job


def find_whatif(robot, name):
    """A what if's definition ({"name", "addons"}) from the saved results (an arena's table, an
    experiment's results) or an experiment file that has it; None if nothing does."""
    for folder in (batch.arena_dir(), batch.RESULTS):
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if f.endswith(".json") and f != "index.json":
                for x in batch.load(os.path.join(folder, f)).get("rows", []):
                    if x.get("whatif") and x["robot"] == robot and x["variant"] == name:
                        return {"name": name, "addons": x["addons"]}
    for n in batch.experiments():
        for w in batch.experiment(n).get("whatifs") or []:
            if w["robot"] == robot and w["name"] == name:
                return {"name": name, "addons": w["addons"]}
    return None


def who(job):
    """Which variant (or what if) a recording is of. Two variants with one fit share their runs, so a
    kept recording is told whose it is each time it's read, not when it was made."""
    name = job["variant"] if job.get("whatif") else batch.variant_names(job["robot"]).get(job["variant"], job["variant"])
    shown = name + (" (what if)" if job.get("whatif") else "")
    return {"job": job, "variant": job["variant"], "name": shown, "whatif": bool(job.get("whatif"))}


def record(job):
    """Run it and record every move. Returns the player's data (the same layout as
    export_sim.py's mapping runs, plus who, where and how)."""
    import run_sim
    import simrun
    from rnmap.profile import Profile
    arena_d = batch.load(os.path.join(HERE, "arenas", job["arena"] + ".json"))
    prof_d, why = simrun.profile_for(job)           # the moves and numbers its row ran with (proposal 0089)
    if why:
        raise ValueError(f"{job['robot']} {job['variant']} has no arena runs: {why}")
    mode = batch.MODES[job["mode"]]
    if mode == "route" and not arena_d.get("route") or mode == "find" and not arena_d.get("finish"):
        raise ValueError(f"{job['arena']} has no {'route' if mode == 'route' else 'finish'}, so it has no {job['mode']} runs")
    steps = []

    def on_step(move, lines, robot, m):
        rays = []
        for line in lines:
            p = line.split()
            if p and p[0] == "R" and len(p) >= 3:
                with contextlib.suppress(ValueError):          # a line it can't read is left out
                    rays.append([float(p[1]), int(float(p[2]))])
        grid = "".join(STATES.get(m.state(i, j), "u") for j in range(m.ny) for i in range(m.nx))
        steps.append({"move": move, "true": [round(robot.x, 4), round(robot.y, 4), round(robot.th, 4)],
                      "belief": [round(m.x, 4), round(m.y, 4), round(m.th, 4)],
                      "rays": rays, "bump": "B" in lines, "grid": grid, "t": round(robot.time_s, 1)})

    arena, robot, m, _, s = run_sim.run(arena_d, Profile(prof_d), simrun.fit_of(job), job["seed"], job["max_moves"],
                                        mode=mode, on_step=on_step)
    batch.judge(arena_d, robot, s, job["mode"])
    return {"format": FORMAT, **who(job), "robot": prof_d.get("name", job["robot"]),
            "seed": job["seed"], "mode": job["mode"],
            "arena": {"name": arena.name, "segs": arena.segs, "boxes": arena.boxes,
                      "bounds": arena.map_bounds, "start": list(arena.start),
                      "zones": arena_d.get("zones", []), "finish": arena_d.get("finish"),
                      "route": arena_d.get("route", [])},
            "grid": {"x0": m.x0, "y0": m.y0, "nx": m.nx, "ny": m.ny, "cell": m.cell},
            "sensor": robot.sensor["type"], "score": s, "steps": steps}


def replay(arena, robot, variant, mode, seed, max_moves=800, folder=None, whatif=None):
    """The recording of one run: from out/batch/replays/ (or folder) if it was made before
    (and nothing that decides it has changed since), otherwise run and kept. A variant of the robot,
    or a what if (its add-ons given, or found from its saved row by its name)."""
    folder = folder or REPLAYS
    job = check(job_of(arena, robot, variant, mode, seed, max_moves, whatif))
    path = os.path.join(folder, f"{batch.fingerprint(job, batch.code_hash())}-{FORMAT}.json")
    if not os.path.isfile(path):
        data = record(job)
        os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, separators=(",", ":"))
    return {**batch.load(path), **who(job)}    # always as read back, so the first look and the next are the same


def seeds_of(text):
    """"1-30" or "1,4,7" -> [1, ..., 30] (each within the form's limits, at most 200)."""
    lo, hi = batch.LIMITS["seeds"]
    out = []
    for part in str(text).split(","):
        a, _, b = part.strip().partition("-")
        if not a.isdigit() or (b and not b.isdigit()):
            raise ValueError("seeds: like 1-30 or 1,4,7")
        out += range(int(a), int(b or a) + 1)
    if not out or len(out) > hi or min(out) < lo or max(out) > hi:
        raise ValueError(f"seeds: from {lo} to {hi}, at most {hi} of them")
    return sorted(set(out))


def _record_and_keep(job, folder):
    """In a worker process: one run's recording, made and kept (many() runs these in parallel)."""
    replay(job["arena"], job["robot"], job["variant"], job["mode"], job["seed"], job["max_moves"], folder, job.get("whatif"))


def many(arena, robot, variant, mode, seeds, max_moves=800, whatif=None):
    """Every run of one row of an experiment, together: each seed's path and bumps (no maps:
    the player draws all the robots on one plan), and its numbers. Runs not recorded yet are
    made in parallel, like batch.py's, and kept for next time."""
    seeds = seeds_of(seeds)
    jobs = [check(job_of(arena, robot, variant, mode, sd, max_moves, whatif)) for sd in seeds]
    code = batch.code_hash()
    todo = [j for j in jobs if not os.path.isfile(os.path.join(REPLAYS, f"{batch.fingerprint(j, code)}-{FORMAT}.json"))]
    if len(todo) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=min(len(todo), max(1, (os.cpu_count() or 2) - 1))) as pool:
            list(pool.map(_record_and_keep, todo, [REPLAYS] * len(todo)))
    runs, first = [], None
    for j in jobs:
        d = replay(j["arena"], j["robot"], j["variant"], j["mode"], j["seed"], j["max_moves"], whatif=j.get("whatif"))
        first = first or d
        runs.append({"seed": j["seed"], "score": d["score"],
                     "steps": [{"move": st["move"], "true": st["true"], "bump": st["bump"], "t": st["t"]} for st in d["steps"]]})
    return {"format": FORMAT, "many": True, "robot": first["robot"], "variant": variant,
            "name": first["name"], "whatif": first["whatif"],
            "mode": mode, "max_moves": max_moves, "arena": first["arena"], "runs": runs}


def main():
    a = sys.argv[1:]
    if len(a) < 5:
        print(__doc__)
        return 2
    d = replay(a[0], a[1], a[2], a[3], int(a[4]), int(a[5]) if len(a) > 5 else 800)
    s = d["score"]
    print(f"{d['robot']}, {d['arena']['name']}, {d['name']}, {d['mode']}, seed {d['seed']}: "
          f"{len(d['steps']) - 1} moves, mapped {s['coverage']:.0%}, done {s['done']}{' (' + s['why'] + ')' if s['why'] else ''}, bumps {s['bumps']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

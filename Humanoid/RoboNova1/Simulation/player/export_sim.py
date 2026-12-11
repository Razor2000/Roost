#!/usr/bin/env python3
"""Export simulation data for the player page (sim-player.html).

    python export_sim.py              # writes data/balance.json and data/course_*.json

1. balance.json: library moves played through the balance check, 15 samples a second. Each
   sample has the robot's stick figure, its soles, the area it stands on (support polygon),
   its centre of mass, and the margin (+ inside the feet, - outside: it would tip).
2. course_<variant>.json: a run of the mapping simulator in arena E, move by move: where the
   robot really is, where it thinks it is, its sensor readings, bumps, and the map so far. The
   variants are the robot's main one and the one after it in its variants' order (robot.json "variants" "order", proposal 0091), run from
   their add-ons (rnmap/fit.py); tour_<variant>.json adds the animation of every move it uses.
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
REPO = os.path.normpath(os.path.join(SIM, ".."))           # the robot's folder (Humanoid/RoboNova1)
ROOT = os.path.normpath(os.path.join(REPO, "..", ".."))          # the top: the shared software
sys.path.insert(0, os.path.join(SIM, "moves"))
sys.path.insert(0, os.path.join(ROOT, "Software", "Mapping"))
sys.path.insert(0, os.path.join(ROOT, "Software"))   # jsonc.py: JSON files with // comments
import jsonc                                               # noqa: E402
import check_moves as cm                                   # noqa: E402
from bas_moves import STANDARD_POSE                        # noqa: E402
from rnmap.sim import Arena, SimRobot, MODELS              # noqa: E402
from rnmap.profile import Profile                          # noqa: E402
from rnmap.mapper import Mapper                            # noqa: E402
from rnmap.explorer import Explorer, goal_points                        # noqa: E402

OUT = os.path.join(HERE, "data")
FPS = 15
BALANCE_MOVES = ["forward_walk", "left_turn", "left_shift", "bow_pose", "foot_up", "yaw_left",
                 "sit_down_pose"]
ROBOT = "robonova1"     # the profile the courses run (a robot's name in Software/Mapping/robots/index.json)
SEEDS = (3, 1)          # the seed of the main variant's course, and of the one after it
MIN_STEPS = 4      # samples per movement at least, as the balance check does (fast steps play slower)


def courses():
    """The variants run in arena E for the player, each with its seed: the robot's main one and the one after it, by
    its variants' order (the last again if the main one is last)."""
    import robots
    rb = robots.robot(os.path.relpath(REPO, ROOT).replace(os.sep, "/"))
    order = list(rb.variants())
    at = order.index(rb.main())
    return [(order[min(at + k, len(order) - 1)], seed) for k, seed in enumerate(SEEDS)]


def profile_path():
    """The robot's profile, where its robot.json says (paths.profile)."""
    import robots
    return robots.robot(os.path.relpath(REPO, ROOT).replace(os.sep, "/")).path("profile")


def sample(robot, raw):
    return robot.figure(raw)                 # the balance check's pose, as the player draws it


def load_lib():
    return {m["name"]: m for m in json.load(open(os.path.join(SIM, "moves", "library", "moves.json"),
                                                 encoding="utf-8"))["moves"]}


def with_stands(names):
    """Back to the standard pose between moves, as programs do."""
    order = ["standard_pose"]
    for name in names:
        order += [name, "standard_pose"]
    return order


def routine_order(name):
    """A routine from routines.json, in the order the robot runs it (get-ups: standing)."""
    spec = jsonc.load(os.path.join(SIM, "moves", "routines.json"))
    order = []
    for st in spec["routines"][name]["steps"]:
        order.append(st["move"])
        if st.get("getup"):
            order.append("standard_pose")
    return order, spec["routines"][name]["title"]


def balance(order=None, title="Is it stable?", subtitle="The balance check", intro=None):
    robot = cm.Robot(cm.URDF, os.path.join(SIM, "moves", "joint_map.csv"))
    lib = load_lib()
    raw, speed, t = list(STANDARD_POSE), 5, 0.0
    samples, moves = [], []
    order = order or with_stands(BALANCE_MOVES)
    for name in order:
        mv = lib[name]
        start = len(samples)
        for fr in mv["frames"]:
            if fr["speed"] is not None:
                speed = fr["speed"]
            target = [raw[c] if v is None else v for c, v in enumerate(fr["servos"])]
            delta = max(abs(a - b) for a, b in zip(target, raw))
            move_s = delta / (300.0 * speed / 15)
            n = max(MIN_STEPS, round(move_s * FPS))
            for k in range(1, n + 1):
                pose = [a + (b - a) * k / n for a, b in zip(raw, target)]
                s = sample(robot, pose)
                s.update(t=round(t + k / FPS, 3), move=name)
                samples.append(s)
            t += n / FPS
            raw = target
            hold = round(fr.get("hold_ms", 0) / 1000 * FPS)
            for _ in range(min(hold, FPS * 2)):            # long holds shortened to 2 s
                t += 1 / FPS
                s = dict(samples[-1], t=round(t, 3))
                samples.append(s)
        for _ in range(FPS // 2):                          # a short pause between moves
            t += 1 / FPS
            samples.append(dict(samples[-1], t=round(t, 3)))
        worst = min(s["margin"] for s in samples[start:])
        moves.append({"name": name, "start": start, "end": len(samples), "floor": mv["floor"],
                      "mood": mv.get("mood", ""),
                      "check": mv["check"]["result"], "worst": worst,
                      "status": mv["status"], "notes": mv.get("auto_notes", "")[:160]})
        print(f"  {name}: {len(samples) - start} samples, worst margin {worst:+.0f} mm "
              f"({mv['check']['result']})")
    return {"fps": FPS, "moves": moves, "samples": samples, "title": title, "subtitle": subtitle,
            "intro": intro or "The RoboNova's moves through the balance check: centre of mass vs the feet"}


def course(variant, seed, max_moves=400, arena_file="arena_e.json", mode=None):
    """A run of a variant in an arena: map mode, or route or find mode ("route", "find")."""
    import simrun
    fit = simrun.fit_of({"robot": ROBOT, "variant": variant})
    arena_d = jsonc.load(os.path.join(ROOT, "Software", "Mapping", "arenas", arena_file))     # // comments allowed
    prof = Profile(jsonc.load(profile_path()))
    arena = Arena(arena_d)
    robot = SimRobot(arena, prof, fit, seed, max_moves)
    m = Mapper(arena.map_bounds, arena.start, prof)
    ex = Explorer(arena.explore_bounds, prof, robot.variant, feel=robot.kit == "touch",
                  route=goal_points(arena_d, mode))
    states = {"unknown": "u", "free": "f", "occ": "o"}

    def grid():
        return "".join(states.get(m.state(i, j), "u") for j in range(m.ny) for i in range(m.nx))

    def rays(lines):
        out = []
        for l in lines:
            p = l.split()
            if p[0] == "R" and len(p) >= 3:
                out.append([float(p[1]), int(p[2])])
        return out

    steps = []
    lines = robot.header() + robot.sense() + ["D"]
    for l in lines:
        m.feed(l)
    steps.append({"move": "start", "true": [robot.x, robot.y, robot.th],
                  "belief": [m.x, m.y, m.th], "rays": rays(lines), "bump": False,
                  "grid": grid(), "t": 0})
    while robot.moves < max_moves:
        mv = ex.next_move(m)
        if mv is None:
            break
        lines = robot.execute(mv)
        for l in lines:
            m.feed(l)
        steps.append({"move": mv, "true": [round(robot.x, 4), round(robot.y, 4), round(robot.th, 4)],
                      "belief": [round(m.x, 4), round(m.y, 4), round(m.th, 4)],
                      "rays": rays(lines), "bump": "B" in lines, "grid": grid(),
                      "t": round(robot.time_s, 1)})
    from rnmap.score import score
    s = score(m, arena, (robot.x, robot.y))
    s.update(moves=robot.moves, minutes=round(robot.time_s / 60, 1),
             finished=ex.phase == "home" and robot.moves < max_moves)
    print(f"  variant {variant}: {len(steps) - 1} moves, coverage {s['coverage']:.0%}, "
          f"back at the door {s['return_cm']:.0f} cm")
    parts = [MODELS["sensors"][x["part"]]["name"] for x in fit["sensors"]] + ([MODELS["headings"][fit["heading"]]["name"]] if fit["heading"] else [])
    return {"variant": variant, "name": simrun.robot_of(ROBOT).variants()[variant].get("name", variant),
            "label": ", ".join(parts) or "touch only", "seed": seed,
            "arena": {"name": arena.name, "segs": arena.segs, "boxes": arena.boxes,
                      "bounds": arena.map_bounds, "start": list(arena.start),
                      "zones": arena_d.get("zones", []), "finish": arena_d.get("finish"),
                      "route": arena_d.get("route", [])},
            "grid": {"x0": m.x0, "y0": m.y0, "nx": m.nx, "ny": m.ny, "cell": m.cell},
            "sensor": robot.sensor["type"], "score": s, "steps": steps}


PROFILE_TO_LIBRARY = {"get_up": "forward_standup"}      # profile move name -> library move


def tour(variant, seed):
    """A run in arena E plus the animation of every move it uses (from the balance check's
    samples), so the player can show the robot stepping round the arena."""
    run = course(variant, seed)
    used = sorted({st["move"] for st in run["steps"][1:]})
    anims = {}
    for m in used:
        lib_name = PROFILE_TO_LIBRARY.get(m, m)
        b = balance(order=[lib_name], title="", subtitle="")
        keep = ("bones", "soles", "com", "margin", "stance")
        anims[m] = [{k: smp[k] for k in keep} for smp in b["samples"]]
    run.update(anims=anims, fps=FPS)
    return run


def main():
    os.makedirs(OUT, exist_ok=True)
    lib = load_lib()
    sets = {
        "balance": {},
        "walks": {"order": with_stands([n for n in lib if n.startswith("walk_")]),
                      "title": "Walk styles", "subtitle": "Eight moods of the same walk",
                      "intro": "The normal walk reshaped: stride, knee lift, sway, arm swing, speed, pauses"},
        "dances": {"order": with_stands([n for n in lib if n.startswith("dance_")]),
                       "title": "Dances", "subtitle": "Five dances from the move library",
                       "intro": "Each dance is one library move, balance-checked as a whole"},
        # every library move, for sim-player.html?move=<name> (one move through the balance check)
        "library": {"order": with_stands([n for n in lib if n != "standard_pose"]),
                        "title": "Move library", "subtitle": "Every move through the balance check",
                        "intro": "Every library move: centre of mass vs the feet"},
    }
    for r in ("easy", "medium"):
        order, title = routine_order(r)
        sets["routine_" + r] = {"order": order, "title": f"Course: {r}", "subtitle": title,
                                    "intro": f"The {r} course routine, as Routines.bas runs it"}
    only = sys.argv[1:]
    for name, kw in sets.items():
        if only and name not in only:
            continue
        print(name + ":")
        with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(balance(**kw), f, separators=(",", ":"))
    for variant, seed in courses():
        if not only or f"tour_{variant}" in only:
            print(f"tour, variant {variant}:")
            with open(os.path.join(OUT, f"tour_{variant}.json"), "w", encoding="utf-8") as f:
                json.dump(tour(variant, seed), f, separators=(",", ":"))
        if only and f"course_{variant}" not in only:
            continue
        print(f"course, variant {variant}:")
        with open(os.path.join(OUT, f"course_{variant}.json"), "w", encoding="utf-8") as f:
            json.dump(course(variant, seed), f, separators=(",", ":"))
    # Course 1 (the real course, Media/Private/005.mp4), in route mode: the overview video's scene 4, on the second variant
    last = courses()[-1][0]
    if not only or f"course1_route_{last}" in only:
        print(f"course 1, variant {last}, route mode:")
        with open(os.path.join(OUT, f"course1_route_{last}.json"), "w", encoding="utf-8") as f:
            json.dump(course(last, 1, 800, "arena_a.json", "route"), f, separators=(",", ":"))
    if not only:
        write_sources()
    for n in sorted(os.listdir(OUT)):
        print(f"  data/{n}: {os.path.getsize(os.path.join(OUT, n)) // 1024} KB")


def write_sources():
    """data/sources.json: every file the data was made from, with its fingerprint: the code it
    ran (each module it imported from the repository) and what that code read. The Control Room's
    freshness check (Software/Mapping/freshness.py) compares them with the files as they are
    now. Written only after a full export, so it never claims data a partial one didn't make.
    robot.json counts only by the sections bas_moves.py reads (Decision 0031), and every file is
    fingerprinted the way the freshness check does it (Software/fingerprint.py: without comments)."""
    import glob
    import hashlib
    import bas_moves
    import fingerprint
    files = {os.path.abspath(m.__file__) for m in list(sys.modules.values())
             if getattr(m, "__file__", None) and os.path.abspath(m.__file__).startswith(ROOT + os.sep)
             and m.__file__.endswith(".py")}
    files.add(os.path.abspath(__file__))
    moves, urdf = os.path.join(SIM, "moves"), os.path.join(SIM, "urdf")
    files |= {os.path.join(moves, "library", "moves.json"), os.path.join(moves, "routines.json"),
              os.path.join(moves, "joint_map.csv"),
              profile_path(),
              os.path.join(ROOT, "Software", "Mapping", "arenas", "arena_e.json"),
              os.path.join(ROOT, "Software", "Mapping", "arenas", "arena_a.json")}
    files |= set(glob.glob(os.path.join(urdf, "*.urdf"))) | set(glob.glob(os.path.join(urdf, "meshes", "*.stl")))

    def fp(name):
        return hashlib.sha256(fingerprint.named(os.path.join(ROOT, name))).hexdigest()[:16]
    names = [os.path.relpath(f, ROOT).replace(os.sep, "/") for f in sorted(files) if os.path.isfile(f)]
    manifest = os.path.relpath(os.path.join(REPO, "robot.json"), ROOT).replace(os.sep, "/")
    names += [fingerprint.section_name(manifest, k) for k in bas_moves.ROBOT_SECTIONS]
    import robots                                       # the variants the courses stand for: their add-ons (Decision 0044)
    rb = robots.robot(os.path.relpath(REPO, ROOT).replace(os.sep, "/"))
    names += [n for variant, _ in courses() for n in rb.addon_sections(variant=variant)]
    made = {n: fp(n) for n in names}
    with open(os.path.join(OUT, "sources.json"), "w", encoding="utf-8") as f:
        json.dump({"written": time.strftime("%Y-%m-%d %H:%M"), "made_from": made}, f, indent=1)


if __name__ == "__main__":
    main()

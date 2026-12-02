"""One simulated run of an experiment, as batch.py runs it and replay.py shows it.

Kept apart from batch.py on purpose: this file, run_sim.py and the simulator's own modules
(rnmap/) are the code that decides a run's numbers, so they alone go into each run's
fingerprint (batch.CODE). Changing batch.py's queue, tables or physics side then doesn't
throw away every run worked out so far.
"""

import copy
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODES = {"map": None, "route": "route", "find": "find"}
END_M = 0.30          # "reached" a point (the finish, a route point): its true path came within this of it
HOME_M = 0.30         # "home": it really stopped within this of its start
# What each mode is for, so "Done" means it did that (Decision 0023). Judged on where the robot
# really went, not where it thought it was: "finished" is only what the robot believed.
MAPPED = 0.95         # map mode: at least this much of the floor mapped
TASKS = {"map": f"mapped {MAPPED:.0%} and got home",
         "route": "reached every route point in order and got home",
         "find": "reached the finish and got home"}


FIT_TTL_S = 10          # a fit is worked out again after this (a file may have changed), not for every seed
_fits: dict = {}
_physics: dict = {}


def forget_fits():
    """Work every fit (and every physics check) out again next time (the tests, after changing a variant)."""
    _fits.clear()
    _physics.clear()


def physics_of(job):
    """Physics before the arena (proposal 0089, Decision 0047): physics_ready.check() for a job's robot and
    variant, on the moves its fit's move set has: {"ready", "refused", "needs_check", "moves", "left_out",
    "numbers", "written"} (written: its move check's date). A what if's moves are its own, measured with its add-ons
    (the maintainer, 2026-12-01). Worked out once for every seed (again after FIT_TTL_S)."""
    key = (job["robot"], job["variant"], json.dumps(job.get("whatif"), sort_keys=True))
    got = _physics.get(key)
    if got and time.monotonic() - got[0] < FIT_TTL_S:
        return got[1]
    import physics_ready
    import profiles
    from rnmap.profile import Profile
    out = {"ready": False, "refused": None, "needs_check": [], "moves": [], "left_out": {}, "numbers": {}, "written": None}
    try:
        rb = robot_of(job["robot"])
    except ValueError:
        rb = None
    if rb is None:
        out["refused"] = "no physics model (a profile with no robot folder: proposal 0089)"
    else:
        _, v = Profile(profiles.load(job["robot"])).variant(fit_of(job).get("moves"))
        out.update(physics_ready.check(rb, job["variant"], moves=v["moves"], whatif=job.get("whatif")))
        res = physics_ready.results(rb) if rb.has("physics_results") else None
        out["written"] = (res or {}).get("written")
    _physics[key] = (time.monotonic(), out)
    return out


def physics_part(job):
    """What of the physics check decides a job's run (its fingerprint): the moves it may use and their
    measured numbers, or why it can't run."""
    p = physics_of(job)
    return {"moves": sorted(p["moves"]), "numbers": p["numbers"], "refused": p["refused"],
            "needs_check": bool(p["needs_check"])}


def why_not(p):
    """Why a job can't run, from physics_of(), or None."""
    if p["ready"]:
        return None
    if p["refused"]:
        return "refused: " + p["refused"]
    return "its move check is needed first (" + ", ".join(p["needs_check"]) + ": proposal 0089)"


def profile_for(job):
    """The profile a job runs with (proposal 0089): only the moves the physics passed, each moved by what the physics
    measured, its spread never below the profile's guess (the physics can say a move varies more, never less: the
    maintainer, 2026-12-01), and its run-level variation from the physics too (run_spreads). (profile dict, None), or
    (None, why it can't run)."""
    import profiles
    from rnmap.profile import Profile
    p = physics_of(job)
    if why_not(p):
        return None, why_not(p)
    d = copy.deepcopy(profiles.load(job["robot"]))
    for name, n in p["numbers"].items():
        m = d["moves"][name]
        m.update(dx=n["dx"], dy=n["dy"], dth=n["dth"], time_s=n["time_s"],
                 sx=max(n["sx"], m.get("sx", 0.01)), sth=max(n["sth"], m.get("sth", 2.0)))
    vname, _ = Profile(profiles.load(job["robot"])).variant(fit_of(job).get("moves"))
    v = d.setdefault("variants", {}).setdefault(vname, {})
    v["moves"] = list(p["moves"])
    v.update(run_spreads(d["moves"], p["numbers"]))
    return d, None


def run_spreads(moves, numbers):
    """A run's own variation, from the physics (the maintainer, 2026-12-01): its 10 runs of a move each drew the
    conditions a run meets (the masses, the floor's friction, the servos' speed), so their spread is how much one run
    differs from another, which the simulator draws once a run. walk_spread: the walks' spread as a share of their
    distance, and turn_spread the turns' of their angle, each times sqrt(3) (the simulator draws its scale evenly
    within +-spread); curve_deg: the walks' spread in heading (it draws a run's veer from a normal curve that wide).
    Moves the physics didn't pass, or that hardly move, don't count, and no move counts for more than 100 %; a kind
    with none, or a spread of 0 (nothing in the physics varies it: a perfect flight controller), keeps the profile's
    guess. The battery running down over a run (sag) isn't in the physics: the profile's guess stays."""
    walks, turns, veers = [], [], []
    for name, n in numbers.items():
        role = moves[name].get("role")
        dist = math.hypot(n["dx"], n["dy"])
        if role in ("forward", "backward", "strafe") and dist >= 0.01:
            walks.append(min(1.0, n["sx"] / dist))
            veers.append(n["sth"])
        elif role == "turn" and abs(n["dth"]) >= 2:
            turns.append(min(1.0, n["sth"] / abs(n["dth"])))
    out = {}
    for key, vals, k in (("walk_spread", walks, math.sqrt(3)), ("curve_deg", veers, 1.0), ("turn_spread", turns, math.sqrt(3))):
        x = k * sum(vals) / len(vals) if vals else 0.0
        if x > 0:                                   # none at all: not in the physics (a perfect flight controller)
            out[key] = round(x, 4)
    return out


def robot_of(name):
    """The robot folder a profile ("robonova1") belongs to, as a robots.Robot; ValueError if it has none
    (a profile kept in robots/ has no variants)."""
    import profiles
    import robots
    for e in profiles.entries():
        if e["file"][:-5] == name and e.get("robot"):
            return robots.robot(e["robot"])
    raise ValueError(f"{name} has no robot folder, so no variants")


def whatif_robot(rb, whatif):
    """The robot as if fitted with a what if's add-ons ({"name", "addons": [{"addon", "settings"?}]},
    proposal 0091 step 3b): a copy of it whose fitted() gives those, the robot itself untouched."""
    import addons
    known, extra = rb.addons(), whatif["addons"]
    other = copy.copy(rb)
    other.fitted = lambda variant=None: [(known[x["addon"]], addons.settings(known[x["addon"]], x.get("settings")))
                                         for x in extra]
    return other


def fit_of(job):
    """The fit (rnmap/fit.py) of a job's variant, or of its what if; worked out once for every seed of
    it (and again after FIT_TTL_S, so a long-running server sees a changed file)."""
    key = (job["robot"], job["variant"], json.dumps(job.get("whatif"), sort_keys=True))
    got = _fits.get(key)
    if got and time.monotonic() - got[0] < FIT_TTL_S:
        return got[1]
    from rnmap.fit import fit
    rb = robot_of(job["robot"])
    if job.get("whatif"):
        rb = whatif_robot(rb, job["whatif"])
    elif job["variant"] not in rb.variants():
        raise ValueError(f"{job['robot']} has no variant called {job['variant']}")
    f = fit(rb, job["variant"])
    _fits[key] = (time.monotonic(), f)
    return f


def run_job(job):
    """One simulated run (in a worker process). Returns its numbers. A job is {"arena", "robot" (its
    profile), "variant", "mode", "seed", "max_moves"}, and for a what if "whatif": {"name", "addons"}
    (the variant then its name)."""
    import jsonc
    import run_sim
    from rnmap.profile import Profile
    arena_d = jsonc.load(os.path.join(HERE, "arenas", job["arena"] + ".json"))   # profiles put jsonc on the path
    prof_d, why = profile_for(job)
    if why:
        return {"skipped": why}
    prof = Profile(prof_d)
    mode = MODES[job["mode"]]
    if mode == "route" and not arena_d.get("route") or mode == "find" and not arena_d.get("finish"):
        return {"skipped": f"{job['arena']} has no {'route' if mode == 'route' else 'finish'}"}
    t0 = time.time()
    _, robot, _, _, s = run_sim.run(arena_d, prof, fit_of(job), job["seed"], job["max_moves"], mode=mode)
    judge(arena_d, robot, s, job["mode"])
    s["seconds"] = round(time.time() - t0, 2)
    return s


def judge(arena_d, robot, s, mode):
    """Add to a run's numbers whether it did its mode's task (TASKS), from its true path:
    "End" (came within END_M of the arena's finish, or its route's last point), the route
    points reached in order, and "done" with "why" not when it wasn't. Shared with replay.py,
    so a run watched matches its row in the table."""
    goal = arena_d.get("finish") or (arena_d.get("route") or [None])[-1]
    near = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1]) < END_M   # noqa: E731
    s["has_end"] = goal is not None
    s["reached_end"] = goal is not None and any(near(p, goal) for p in robot.path)
    route, k = arena_d.get("route") or [], 0
    for p in robot.path:                                   # in order: each after the one before
        while k < len(route) and near(p, route[k]):
            k += 1
    s["route_reached"], s["route_points"] = k, len(route)
    home = s["return_cm"] <= HOME_M * 100
    if mode == "map":
        miss = [] if s["coverage"] >= MAPPED else [f"mapped {s['coverage']:.0%}"]
    elif mode == "route":
        miss = [] if k == len(route) else [f"route point {k + 1} of {len(route)} missed"]
    else:
        miss = [] if s["reached_end"] else ["didn't reach the finish"]
    miss += [] if home else [f"stopped {s['return_cm']:.0f} cm from the start"]
    s["done"], s["why"] = not miss, "; ".join(miss)
    return s

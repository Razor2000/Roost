#!/usr/bin/env python3
"""Run simulation experiments in batches: in parallel, cached, written up as tables.

    .venv/Scripts/python.exe Software/Mapping/batch.py schedule --arenas arena_a --variants robonova1/stock --note "why"
    .venv/Scripts/python.exe Software/Mapping/batch.py schedule --arenas all --variants all --modes all --note "everything"
    .venv/Scripts/python.exe Software/Mapping/batch.py list                         # named experiments (only the tests' smoke)
    .venv/Scripts/python.exe Software/Mapping/batch.py queue                        # what's scheduled
    .venv/Scripts/python.exe Software/Mapping/batch.py start                        # run the queue (the page's Start)
    .venv/Scripts/python.exe Software/Mapping/batch.py status

An experiment is a JSON file in experiments/: which arenas, variants ("robonova1/current": a robot
with one of its variants), what ifs (a robot with add-ons its variants don't have together: "whatifs":
[{"robot", "name", "addons": [{"addon", "settings"?}]}], proposal 0091), modes (map, route, find) and
seeds to run (every combination). It can also be just those options, with no name (`schedule
--arenas ... --variants ... --modes ... --seeds ... --moves ...`, or the Experiments tab's + New,
proposal 0079): the queue shows a summary of them. A run is a robot's variant: what the simulator
reads is the variant's fit (rnmap/fit.py), worked out from its add-ons. Each run's result is cached
under a fingerprint of everything that decides it (the arena and robot files, the fit, mode, seed and
move limit, and the simulator's code), so two variants with one fit share their runs, and running an
experiment again only computes what changed. Runs
go in parallel on every core but one. Results: results/<experiment>.md and .json for a named
experiment, and for every full run (FULL_SEEDS or more), named or not, its arena's table:
results/arenas/<arena>.md and .json, every combination run in that arena (a row each, the
latest full run of it), listed in results/arenas/index.json.

Scheduling is manual on purpose: `schedule` only adds an experiment to the queue
(out/batch/queue.json); nothing runs until someone runs `start` (the Control Room's Experiments
page has the button, when served by Software/Control-Room/serve.py on this PC). Progress goes to
out/batch/status.json, which the page shows.

A quick look (`run` or `schedule` with --seeds N, fewer than the experiment's): only seeds 1 to
N, about N/30 of the time, for trying an idea. Its table goes to out/batch/quick/, never to
results/: the docs' tables are always the experiment's full seeds. Its runs are the same ones
the full experiment makes (seed for seed), so they're cached for it.
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # Software/ (robots.py)
import profiles   # noqa: E402  (a robot's profile, wherever it lives)
import robots     # noqa: E402  (each robot's folder and robot.json)
import jsonc      # noqa: E402  (JSON files with // comments: experiments, arenas)
import fingerprint as meaning  # noqa: E402  (Software/fingerprint.py: a file's content without its comments)
import addons     # noqa: E402  (Software/addons.py: a what if's add-ons and their settings are checked)
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
EXPERIMENTS = os.path.join(HERE, "experiments")
RESULTS = os.path.join(HERE, "results")
OUT = os.path.join(HERE, "out", "batch")
CACHE = os.path.join(OUT, "cache")
QUICK = os.path.join(OUT, "quick")     # quick looks (--seeds): never in results/
QUEUE = os.path.join(OUT, "queue.json")
STATUS = os.path.join(OUT, "status.json")
STOP = os.path.join(OUT, "stop")       # exists = "stop": its own file, so the runner's progress never overwrites it
# the code that decides a run's numbers (simrun.py says why batch.py itself isn't in it)
CODE = [os.path.join(HERE, "simrun.py"), os.path.join(HERE, "run_sim.py")] + [os.path.join(HERE, "rnmap", f) for f in
                                              ("sim.py", "mapper.py", "explorer.py", "profile.py", "score.py", "protocol.py")]
from simrun import END_M, HOME_M, MODES, TASKS, fit_of, forget_fits, judge, physics_of, physics_part, robot_of, run_job, why_not   # noqa: E402,F401  (also batch.<name>, for replay.py and the tests)


# ---------------------------------------------------------------- files
def _retry(fn):
    """Windows refuses to replace a file another process is reading this instant: try again briefly."""
    for i in range(50):
        try:
            return fn()
        except PermissionError:
            if i == 49:
                raise
            time.sleep(0.02)


def load(path):
    def read():
        return jsonc.load(path)
    return _retry(read)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"   # the server and the runner both write here
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
    _retry(lambda: os.replace(tmp, path))         # never a half-written file for the page to read


def request_stop(stop=True):
    """Ask the runner to stop after the current experiment (or clear the request)."""
    if stop:
        os.makedirs(OUT, exist_ok=True)
        open(STOP, "w").close()
    elif os.path.exists(STOP):
        os.remove(STOP)


def stop_requested():
    return os.path.exists(STOP)


def experiment(name):
    if not name.replace("-", "").replace("_", "").isalnum():
        raise ValueError(f"not an experiment name: {name}")
    path = os.path.join(EXPERIMENTS, name + ".json")
    if not os.path.isfile(path):
        raise ValueError(f"no experiment called {name} (experiments/{name}.json)")
    e = load(path)
    e["name"] = name
    return e


def experiments():
    return sorted(f[:-5] for f in os.listdir(EXPERIMENTS) if f.endswith(".json"))


# ---------------------------------------------------------------- an experiment's options (the page's + New)
PROTECTED = {"smoke"}                  # test_batch.py relies on it
LIMITS = {"seeds": (1, 200), "max_moves": (50, 5000)}
MAX_RUNS = 20000                       # a typo shouldn't schedule a week of simulation
FULL_SEEDS = 30                        # fewer seeds is a quick look: never in the arenas' tables


def robot_variants():
    """Each mapping robot's variants (its Variants/ folders, proposals 0048 and 0115): the simulator runs every one, from its add-ons
    (rnmap/fit.py). [{"key": "robonova1/stock", "robot", "variant", "name"}], robots in the usual order, each
    robot's variants in its file's order."""
    out = []
    for r in profiles.mapping_entries():
        if not r.get("robot"):
            continue                                     # a profile kept in robots/: no variants
        try:
            vs = robots.robot(r["robot"]).variants()
        except (OSError, ValueError, KeyError):
            continue
        for vid, v in vs.items():
            out.append({"key": f"{r['file'][:-5]}/{vid}", "robot": r["file"][:-5], "variant": vid,
                        "name": v.get("name", vid)})
    return out


def options():
    """What an experiment can be made of: every arena, robot and mode, with a label each, and each
    robot's variants (what + New offers)."""
    arenas = [a for a in load(os.path.join(HERE, "arenas", "index.json"))["files"]   # not those that
              if load(os.path.join(HERE, "arenas", a["file"])).get("maps", True)]     # say "maps": false (the table top)
    return {"arenas": [{"key": a["file"][:-5], "label": a.get("name", "")} for a in arenas],
            "robots": [{"key": r["file"][:-5], "label": r.get("name", "")} for r in profiles.mapping_entries()],
            "variants": [{**v, **variant_physics(v["robot"], v["variant"])} for v in robot_variants()],
            "modes": [{"key": "map", "label": "explore and map, then go home"},
                      {"key": "route", "label": "follow the arena's route"},
                      {"key": "find", "label": "find the arena's finish"}],
            "limits": LIMITS, "max_runs": MAX_RUNS}


def variant_physics(robot, variant):
    """What the physics check says of a variant, for + New (proposal 0089): {"folder": its robot's folder, "physics":
    {"state": "ready", "needs_check" or "refused", "why", "left_out": [moves]}}."""
    p = physics_of(_probe(robot, variant))
    state = "ready" if p["ready"] else "refused" if p["refused"] else "needs_check"
    n = len(p["needs_check"])
    why = p["refused"] or (f"its move check runs first ({n} move{'s' if n != 1 else ''} to measure)" if n else "")
    return {"folder": _folder(robot), "physics": {"state": state, "why": why, "left_out": sorted(p["left_out"])}}


WHATIF_NAME = re.compile(r"[a-z0-9-]+")


def check_whatifs(chosen):
    """A list of what ifs ({"robot", "name", "addons": [{"addon", "settings"?}]}), checked: a robot that
    has variants, a name of lower-case letters, digits and dashes that isn't one of its variants' (and
    not used twice), each add-on one that robot knows, its settings sound. Returns them cleaned;
    raises ValueError for anything not allowed."""
    if not isinstance(chosen, list):
        raise ValueError("whatifs should be a list")
    out, seen = [], set()
    for w in chosen:
        if not isinstance(w, dict):
            raise ValueError("a what if is {robot, name, addons}")
        robot, name, ads = w.get("robot"), w.get("name"), w.get("addons")
        rb = robot_of(robot)                                   # ValueError: no such robot, or none with variants
        if not isinstance(name, str) or not WHATIF_NAME.fullmatch(name):
            raise ValueError(f"a what if's name is lower-case letters, digits and dashes: {name!r}")
        if name in rb.variants() or (robot, name) in seen:
            raise ValueError(f"{robot} already has a variant or what if called {name}")
        if not isinstance(ads, list) or not ads:
            raise ValueError(f"what if {name}: give it at least one add-on")
        known, clean = rb.addons(), []
        for x in ads:
            aid = x.get("addon") if isinstance(x, dict) else None
            if aid not in known:
                raise ValueError(f"what if {name}: {robot} has no add-on called {aid}")
            st = x.get("settings")
            if st is not None and not isinstance(st, dict):
                raise ValueError(f"what if {name}: {aid}'s settings should be an object")
            bad = addons.setting_problems(known[aid], st, f"what if {name}, {aid}")
            if bad:
                raise ValueError("; ".join(bad))
            clean.append({"addon": aid, **({"settings": st} if st else {})})
        seen.add((robot, name))
        out.append({"robot": robot, "name": name, "addons": clean})
    return out


def check_spec(spec):
    """An experiment's options, checked: arenas, modes, seeds, max_moves, and variants (each a robot
    with one of its own variants, "robonova1/stock": what + New sends) and/or whatifs (check_whatifs).
    Each part known and in the usual order, the limits, no more than MAX_RUNS runs. Raises ValueError
    for anything not allowed. Returns them, cleaned: variants as [{"robot", "variant"}] and whatifs as
    check_whatifs gives them."""
    opts, e = options(), {}
    chosen = spec.get("variants") or []
    if not isinstance(chosen, list):
        raise ValueError("variants should be a list")
    keys = [f"{c.get('robot')}/{c.get('variant')}" if isinstance(c, dict) else c for c in chosen]
    known = {v["key"]: v for v in opts["variants"]}
    bad = [k for k in keys if k not in known]
    if bad:
        raise ValueError(f"not one of the robots' variants: {', '.join(map(str, bad))}")
    e["variants"] = [{"robot": v["robot"], "variant": v["variant"]} for v in opts["variants"] if v["key"] in keys]
    e["whatifs"] = check_whatifs(spec.get("whatifs") or [])
    if not e["variants"] and not e["whatifs"]:
        raise ValueError("pick at least one of the variants")
    for part in ("arenas", "modes"):
        chosen, known = spec.get(part), [o["key"] for o in opts[part]]
        if not isinstance(chosen, list) or not chosen:
            raise ValueError(f"pick at least one of the {part}")
        bad = [c for c in chosen if c not in known]
        if bad:
            raise ValueError(f"not one of the {part}: {', '.join(map(str, bad))}")
        e[part] = [k for k in known if k in chosen]             # in the usual order, no repeats
    for part, (lo, hi) in LIMITS.items():
        v = spec.get(part)
        if not isinstance(v, int) or isinstance(v, bool) or not lo <= v <= hi:
            raise ValueError(f"{part} must be a whole number from {lo} to {hi}")
        e[part] = v
    n = len(jobs(e))
    if n > MAX_RUNS:
        raise ValueError(f"{n} runs is more than {MAX_RUNS}: fewer combinations or seeds")
    return e


def variants_of(e):
    """What an experiment (or a set of options) runs, as [(robot, variant, what_if)]: its "variants"
    (a key "robonova1/stock" or {"robot", "variant"}) then its "whatifs" (the variant is the what if's
    name, the third the what if)."""
    out = []
    for v in e.get("variants") or []:
        r, vid = (v["robot"], v["variant"]) if isinstance(v, dict) else v.split("/", 1)
        out.append((r, vid, None))
    out += [(w["robot"], w["name"], w) for w in e.get("whatifs") or []]
    return out


def summary(spec):
    """One line saying what a set of options runs, for the queue (in place of a name):
    "robonova1 stock, current · arena_e · map · 30 runs each, up to 800 moves" (more than 3 robots:
    their count and the variants'); a what if is named with "(what if)"."""
    by = {}
    for r, v, w in variants_of(spec):
        by.setdefault(r, []).append(f"{v} (what if)" if w else v)
    n = sum(map(len, by.values()))
    who = "; ".join(f"{r} {', '.join(vs)}" for r, vs in by.items()) if len(by) <= 3 else \
        f"{n} variants of {len(by)} robots"
    arenas = ", ".join(spec["arenas"]) if len(spec["arenas"]) <= 3 else f"{len(spec['arenas'])} arenas"
    return " · ".join([who, arenas, ", ".join(spec["modes"]),
                       f"{spec['seeds']} run{'' if spec['seeds'] == 1 else 's'} each, up to {spec['max_moves']} moves"])


def everything_spec():
    """The options of every combination there is: every arena and mode, and every robot's every
    variant (its Variants/ folders, proposal 0079) the physics check doesn't refuse (proposal 0089: its move check, if it
    needs one, queued first), 30 runs each (fewer if that would pass MAX_RUNS,
    then a quick look), up to 800 moves."""
    opts = options()
    keys = {"arenas": [o["key"] for o in opts["arenas"]], "modes": [o["key"] for o in opts["modes"]],
            "variants": [v["key"] for v in opts["variants"] if v["physics"]["state"] != "refused"]}
    seeds = max(1, min(30, MAX_RUNS // math.prod(len(v) for v in keys.values())))
    return check_spec({**keys, "seeds": seeds, "max_moves": 800})


# ---------------------------------------------------------------- jobs and the cache
def jobs(e):
    """Every run of an experiment: (arena, robot, variant, mode, seed) for each of its variants and what
    ifs (variants_of); a what if's job carries it, "whatif": {"name", "addons"}, its name as the variant."""
    out = []
    for arena in e["arenas"]:
        for robot, variant, w in variants_of(e):
            for mode in e.get("modes", ["map"]):
                for seed in range(1, e.get("seeds", 5) + 1):
                    job = {"arena": arena, "robot": robot, "variant": variant, "mode": mode,
                           "seed": seed, "max_moves": e.get("max_moves", 800)}
                    if w:
                        job["whatif"] = {"name": w["name"], "addons": w["addons"]}
                    out.append(job)
    return out


_bytes = {}


def file_bytes(path):
    """What a file's fingerprint is made from: its content without comments, docstrings or line-end
    differences (Software/fingerprint.py), so rewording a comment never makes results out of date;
    read again only when the file changes."""
    st = os.stat(path)
    key = os.path.abspath(path)
    if _bytes.get(key, (None,))[0] != (st.st_mtime_ns, st.st_size):
        with open(path, "rb") as f:
            _bytes[key] = ((st.st_mtime_ns, st.st_size), meaning.meaning(path, f.read()))
    return _bytes[key][1]


def file_hash(path):
    """A file's fingerprint (16 hex digits)."""
    return hashlib.sha256(file_bytes(path)).hexdigest()[:16]


def named_hash(name):
    """The fingerprint of a saved name: a whole file, or one section of a JSON file
    ("Humanoid/RoboNova1/robot.json#servo", Decision 0031)."""
    file, key = meaning.split(name)
    return hashlib.sha256(meaning.section(file, key)).hexdigest()[:16] if key else file_hash(file)


def rel(path):
    """A path relative to the repository, with forward slashes (as saved in the results)."""
    try:
        return os.path.relpath(path, robots.ROOT).replace(os.sep, "/")
    except ValueError:                           # another drive (a test's temporary folder)
        return os.path.abspath(path).replace(os.sep, "/")


def code_hash():
    h = hashlib.sha256()
    for p in CODE:
        h.update(file_bytes(p))
    return h.hexdigest()[:16]


_profile_paths: dict = {}


def job_files(job):
    """The files a run reads besides the code: its arena and its robot's profile (where each
    robot's profile is, looked up again only when robots/index.json changes)."""
    key = (job["robot"], os.stat(profiles.INDEX).st_mtime_ns)
    if key not in _profile_paths:
        _profile_paths[key] = profiles.path(job["robot"])
    return os.path.join(HERE, "arenas", job["arena"] + ".json"), _profile_paths[key]


_bases: dict = {}


def fit_part(job):
    """What of a job's variant's fit decides its run: all but its names (a variant with the same
    sensors, heading, fix and moves as another gives the same runs) and the add-ons it can't model."""
    return {k: v for k, v in fit_of(job).items() if k not in ("robot", "variant", "not_simulated")}


def fingerprint(job, code):
    """A run's fingerprint: the code, the arena and profile files, and the variant's fit, the moves the physics
    check lets it use with their measured numbers (physics_part, proposal 0089: so a run goes out of date with the
    physics results it used), mode, seed and move limit (fit_of: worked out once for every seed of a variant)."""
    files = job_files(job)
    key = (code, *files, *(os.stat(f).st_mtime_ns for f in files))
    if key not in _bases:                        # the same start for every run of one arena and robot
        h = hashlib.sha256(code.encode())
        for file in files:
            h.update(file_bytes(file))
        _bases[key] = h
    h = _bases[key].copy()
    h.update(json.dumps({"fit": fit_part(job), "physics": physics_part(job),        # proposal 0089
                         **{k: job[k] for k in ("mode", "seed", "max_moves")}}, sort_keys=True).encode())
    return h.hexdigest()[:24]


def spec_of(e):
    """The settings that decide an experiment's runs (what its results were made for): its variants as
    "robonova1/stock" keys, its what ifs, whatever way they were written."""
    return {"arenas": e.get("arenas", []),
            "variants": [f"{r}/{v}" for r, v, w in variants_of(e) if not w],
            "whatifs": [{"robot": w["robot"], "name": w["name"], "addons": w["addons"]} for _, _, w in variants_of(e) if w],
            **{k: e.get(k, d) for k, d in (("modes", ["map"]), ("seeds", 5), ("max_moves", 800))}}


def row_key(job):
    return (job["arena"], job["robot"], job["variant"], job["mode"])


def row_name(row):
    """The variant's name a row is shown by: a what if's marked; a row saved before variants has
    only its old stage key."""
    return (row.get("name") or f"stage {row.get('stage')}") + (" (what if)" if row.get("whatif") else "")


def row_variant(row):
    """A saved row's variant; one saved before runs were by variant has only its old stage key,
    "stage 6" (out of date: it can't be told which variant it was)."""
    return row.get("variant") or f"stage {row.get('stage')}"


_folders: dict = {}
_stands: dict = {}         # (folder, variant, its files' times) -> stands_for()
_stands_files: dict = {}   # folder -> its variants' folder (Variants/, a folder a variant: proposal 0115)


def _folder(robot):
    """A profile's robot folder ("robonova1" -> "Humanoid/RoboNova1"), or None for a profile kept
    in robots/ (no variants); looked up again only when robots/index.json changes."""
    key = os.stat(profiles.INDEX).st_mtime_ns
    if _folders.get("_at") != key:
        _folders.clear()
        _folders.update({e["file"][:-5]: e.get("robot") for e in profiles.entries()}, _at=key)
    return _folders.get(robot)


def stands_for(robot, variant=None):
    """The add-ons of the variant a row stands for (every variant's if None), {name: fingerprint}
    (Decision 0044): a row of results is about that variant, so it goes out of date when its add-ons
    change. {} for a robot with no folder, or no such variant (a what if: its add-ons are in its fit)."""
    folder = _folder(robot)
    if not folder:
        return {}
    files = [os.path.join(robots.ROOT, *folder.split("/"), "robot.json")]
    try:
        top = _stands_files.get(folder) or robots.robot(folder).path("variants")
        _stands_files[folder] = top
        files += [top] + [os.path.join(top, f, robots.VARIANT_FILE) for f in sorted(os.listdir(top))
                          if os.path.isfile(os.path.join(top, f, robots.VARIANT_FILE))]
        key = (folder, variant, *(os.stat(f).st_mtime_ns for f in files))
        if key not in _stands:
            rb = robots.robot(folder)
            _stands[key] = {n: named_hash(os.path.join(robots.ROOT, n)) for n in rb.addon_sections(variant=variant)}
    except (OSError, ValueError, KeyError):
        return {}
    return _stands[key]


def row_fingerprint(fps, robot=None, variant=None):
    """One row of a results table: a fingerprint of its runs' fingerprints and, given its robot and
    variant, of that variant's add-ons (stands_for, Decision 0044; nothing for a what if)."""
    stands = stands_for(robot, variant) if robot and variant else {}
    text = "|".join(sorted(fps)) + ("|" + json.dumps(stands, sort_keys=True) if stands else "")
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def inputs(e):
    """Every file an experiment's runs read, with its fingerprint, saved with the results so a
    later check can say which one changed; and the add-ons of the variants its rows stand for
    (Decision 0044)."""
    todo = variants_of(e)
    robots_in = list(dict.fromkeys(r for r, _, _ in todo))
    files = list(CODE) + [os.path.join(HERE, "arenas", a + ".json") for a in e["arenas"]] + \
        [profiles.path(r) for r in robots_in]
    for r in robots_in:                          # the physics results its runs used (proposal 0089)
        p = physics_results_file(r)
        if p:
            files.append(p)
    out = {rel(f): file_hash(f) for f in files}
    for r, v, w in todo:
        if not w:
            out.update(stands_for(r, v))
    return out


def physics_results_file(robot):
    """A profile's robot's physics results (results.json, from its move check), or None."""
    try:
        rb = robot_of(robot)
    except ValueError:
        return None
    if not rb.has("physics_results"):
        return None
    p = os.path.join(rb.path("physics_results"), "results.json")
    return p if os.path.isfile(p) else None


def _probe(robot, variant, whatif=None):
    """A job standing for every run of a variant (or what if), for the physics check (which doesn't depend on the
    arena or seed)."""
    job = {"arena": "-", "robot": robot, "variant": variant, "mode": "map", "seed": 1, "max_moves": 800}
    if whatif:
        job["whatif"] = {"name": whatif["name"], "addons": whatif["addons"]}
    return job


def no_model(robot, variant):
    """Has this variant's robot no physics model at all (proposal 0089: its rows leave the arena tables)?"""
    return (physics_of(_probe(robot, variant))["refused"] or "").startswith("no physics model")


def physics_plan(e):
    """What the physics check says of an experiment's variants and what ifs before it's queued (proposal 0089):
    ([why each refused one can't run], [(robot folder, what if or None) whose move check must run first])."""
    refused, first = [], []
    for r, v, w in variants_of(e):
        p = physics_of(_probe(r, v, w))
        if p["refused"]:
            refused.append(f"{r} {v}{' (what if)' if w else ''}: {p['refused']}")
            continue
        folder = _folder(r)
        if not (p["needs_check"] and folder):
            continue
        base = physics_of(_probe(r, (robot_of(r).file() or {}).get("main", v))) if w else p
        if base["needs_check"] and (folder, None) not in first:     # its own results first, then a what if's
            first.append((folder, None))
        if w:
            first.append((folder, {"name": w["name"], "addons": w["addons"]}))
    return refused, first


def _queue_checks_first(first, note, by):
    """Queue each move check needed first (a robot's, all its moves on every variant; or a what if's mapper moves)
    unless the same is already queued."""
    for folder, w in first:
        if not any(i.get("kind") == "moves" and i.get("robot") == folder and i.get("whatif") == w for i in queue()):
            schedule_moves(folder, note=f"needed first by an experiment (proposal 0089): {note}".rstrip(": "), by=by,
                           whatif=w)


# ---------------------------------------------------------------- running
def status_update(**kw):
    st = load(STATUS) if os.path.isfile(STATUS) else {}
    st.update(kw, updated=time.strftime("%Y-%m-%d %H:%M:%S"))
    save(STATUS, st)


def quick_seeds(e, seeds):
    """The seeds a quick look runs: seeds (if fewer than the experiment's own), else None (the full run)."""
    return seeds if seeds and seeds < e.get("seeds", 5) else None


def run(name, workers=None, quiet=False, seeds=None):
    """Run one experiment: cached runs are reused, the rest in parallel. Writes the results:
    to results/, or with seeds (fewer than the experiment's) a quick look to out/batch/quick/."""
    e = experiment(name)
    quick = quick_seeds(e, seeds)
    if quick:
        e = {**e, "seeds": quick, "quick_of": e.get("seeds", 5)}
    code, made_from = code_hash(), inputs(e)            # as they were when it started
    label = f"{name} (quick: {quick} seeds)" if quick else name
    runs, secs, computed = _compute(jobs(e), code, label, workers, quiet)
    folder = QUICK if quick else RESULTS
    write_results(e, runs, secs, computed, code, made_from, folder)
    if not quick:
        refreshed = refresh_covered(code, skip=name)
        if refreshed and not quiet:
            print(f"also brought up to date from the cache: {', '.join(refreshed)}", flush=True)
        if name not in PROTECTED and e.get("seeds", 5) >= FULL_SEEDS:
            write_arenas(runs, code)
    status_update(running=False, done=len(runs), last=label, last_seconds=secs)
    if not quiet:
        print(f"done in {secs} s -> {rel(os.path.join(folder, name + '.md'))}", flush=True)
    return secs


def run_spec(spec, workers=None, quiet=False, label=None):
    """Run a set of options with no name (the queue's, proposal 0079): cached runs reused, the
    rest in parallel. A full run (FULL_SEEDS or more) goes into its arenas' tables; fewer seeds
    is a quick look, its table in out/batch/quick/ (named by a fingerprint of the options)."""
    spec = check_spec(spec)
    label = label or summary(spec)
    code = code_hash()
    runs, secs, computed = _compute(jobs(spec), code, label, workers, quiet)
    if spec["seeds"] >= FULL_SEEDS:
        write_arenas(runs, code)
        refresh_covered(code)                            # the named experiments' tables, while there are any
        where = os.path.join(arena_dir(), "index.json")
    else:
        key = "quick-" + hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
        write_results({**spec, "name": key, "about": label, "quick_of": FULL_SEEDS}, runs, secs, computed,
                      code, None, QUICK)
        where = os.path.join(QUICK, key + ".md")
    status_update(running=False, done=len(runs), last=label, last_seconds=secs)
    if not quiet:
        print(f"done in {secs} s -> {rel(where)}", flush=True)
    return secs


def _compute(job_list, code, label, workers=None, quiet=False):
    """Every run in job_list, from the cache where it's there, the rest in parallel, with the
    progress in out/batch/status.json. Returns ([(job, result)], seconds, how many computed)."""
    todo, results = [], {}
    for j in job_list:
        fp = fingerprint(j, code)
        cached = os.path.join(CACHE, fp + ".json")
        if os.path.isfile(cached):
            results[fp] = (j, load(cached))
        else:
            todo.append((fp, j))
    total, done = len(todo) + len(results), len(results)
    status_update(running=True, experiment=label, total=total, done=done, cached=len(results), started=time.strftime("%H:%M:%S"),
                  pid=os.getpid())
    if not quiet:
        print(f"{label}: {total} runs, {len(results)} cached, {len(todo)} to run", flush=True)
    t0 = time.time()
    if todo:
        n = workers or max(1, (os.cpu_count() or 2) - 1)
        with ProcessPoolExecutor(max_workers=min(n, len(todo))) as pool:
            futures = {pool.submit(run_job, j): (fp, j) for fp, j in todo}
            for fut in as_completed(futures):
                fp, j = futures[fut]
                try:
                    r = fut.result()
                except Exception as ex:                       # a failed run is recorded, not fatal
                    r = {"error": f"{type(ex).__name__}: {ex}"}
                if "error" not in r:
                    save(os.path.join(CACHE, fp + ".json"), r)
                results[fp] = (j, r)
                done += 1
                status_update(done=done)
    return list(results.values()), round(time.time() - t0, 1), len(todo)


def refresh_covered(code=None, skip=None):
    """Rewrite the table of every other experiment whose runs are all in the cache now but whose
    saved table isn't up to date (so one big run, like Everything, refreshes the smaller ones it
    covers: seconds, nothing simulated). Not the tests' own. Returns the names it rewrote."""
    code = code or code_hash()
    out = []
    for n in experiments():
        if n == skip or n in PROTECTED:
            continue
        e = experiment(n)
        fps = [(fingerprint(j, code), j) for j in jobs(e)]
        if not all(os.path.isfile(os.path.join(CACHE, fp + ".json")) for fp, _ in fps):
            continue
        groups = {}
        for fp, j in fps:
            groups.setdefault(row_key(j), []).append(fp)
        path = os.path.join(RESULTS, n + ".json")
        if os.path.isfile(path):
            saved = load(path)
            rows = {(x["arena"], x["robot"], row_variant(x), x["mode"]): x.get("fingerprint") for x in saved.get("rows", [])}
            if saved.get("spec") == spec_of(e) and rows == {k: row_fingerprint(v, k[1], k[2]) for k, v in groups.items()}:
                continue                                  # already current
        write_results(e, [(j, load(os.path.join(CACHE, fp + ".json"))) for fp, j in fps], 0, 0, code, inputs(e), RESULTS)
        out.append(n)
    return out


def likely(k, n):
    """The range a k-in-n result really supports (Wilson, 95 %), as two fractions: 3 in 5 is
    anywhere from 23 % to 88 %, so it can't be told from 4 in 5; 18 in 30 is 42-75 %."""
    if not n:
        return [0.0, 1.0]
    z, ph = 1.96, k / n
    mid, half = ph + z * z / (2 * n), z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return [round(max(0.0, (mid - half) / (1 + z * z / n)), 3), round(min(1.0, (mid + half) / (1 + z * z / n)), 3)]


def spread(values):
    """Where the middle 80 % of the runs fell: [10th, 90th percentile]."""
    v = sorted(values)
    return [v[int(0.1 * (len(v) - 1) + 0.5)], v[int(0.9 * (len(v) - 1) + 0.5)]]


def write_index():
    """results/index.json: every experiment's results, with the arenas, robots and variants in
    them, so the Control Room (even hosted, with no server to ask) finds the results for an arena."""
    out = []
    for f in sorted(os.listdir(RESULTS)) if os.path.isdir(RESULTS) else []:
        if not f.endswith(".json") or f == "index.json":
            continue
        r = load(os.path.join(RESULTS, f))
        rows = r.get("rows", [])
        out.append({"experiment": r["experiment"], "about": r.get("about", ""), "written": r.get("written", ""),
                    "runs": sum(x.get("runs", 0) for x in rows),
                    "arenas": sorted({x["arena"] for x in rows}), "robots": sorted({x["robot"] for x in rows}),
                    "variants": list(dict.fromkeys(x.get("name") or row_variant(x) for x in rows)),
                    "modes": list(dict.fromkeys(x["mode"] for x in rows))})
    save(os.path.join(RESULTS, "index.json"), out)
    return out


def write_results(e, runs, secs, computed, code=None, made_from=None, folder=RESULTS):
    """The table: one row per arena, robot, variant and mode, averaged over the seeds. Saved with
    what it was made from (each row's fingerprint, every input file's, the experiment's
    settings), so freshness.py can tell later whether it's still up to date. A quick look
    (e["quick_of"]) goes to its own folder, out of results/index.json."""
    code = code or code_hash()
    rows = make_rows(runs, code)
    out = {"experiment": e["name"], "about": e.get("about", ""), "written": time.strftime("%Y-%m-%d %H:%M"),
           "max_moves": e.get("max_moves", 800),
           "seconds": secs, "computed": computed, "rows": rows,
           "spec": spec_of(e), "code": code, "made_from": made_from or inputs(e)}
    if e.get("quick_of"):
        out["quick_of"] = e["quick_of"]
        out["seeds"] = e["seeds"]
    out["total_runs"] = len(runs)
    save(os.path.join(folder, e["name"] + ".json"), out)
    write_table(out, folder)
    if folder == RESULTS:
        write_index()


def variant_names(robot):
    """A robot's variants' names, {id: name} ({} for a profile with no folder)."""
    folder = _folder(robot)
    try:
        return {vid: v.get("name", vid) for vid, v in robots.robot(folder).variants().items()} if folder else {}
    except (OSError, ValueError, KeyError):
        return {}


def make_rows(runs, code):
    """One row per arena, robot, variant, mode and move limit, averaged over the seeds, each with its
    runs' fingerprint (so a later check can tell it's out of date), in the usual order. A row has its
    variant's id and "name"; a what if's has "whatif": true and its "addons" (to run it again)."""
    groups = {}
    for j, r in runs:
        groups.setdefault((j["arena"], j["robot"], j["variant"], j["mode"], j["max_moves"]), []).append((j, r))
    names, rows = {}, []
    for (arena, robot, variant, mode, moves), pairs in groups.items():
        js, rs = [j for j, _ in pairs], [r for _, r in pairs]
        w = js[0].get("whatif")
        who = {"robot": robot, "variant": variant,
               "name": variant if w else names.setdefault(robot, variant_names(robot)).get(variant, variant),
               **({"whatif": True, "addons": w["addons"]} if w else {})}
        fp = row_fingerprint([fingerprint(j, code) for j in js], robot, variant)
        ph = physics_of(js[0])                                 # the physics results it used (proposal 0089)
        who["physics"] = {"written": ph.get("written"), "left_out": ph["left_out"]}
        ok = [r for r in rs if "coverage" in r]
        if not ok:
            rows.append({"arena": arena, **who, "mode": mode, "runs": 0, "fingerprint": fp,
                         "seeds": len(js), "max_moves": moves,
                         "note": (rs[0].get("skipped") or rs[0].get("error", "?"))})
            continue
        n = len(ok)
        each = sorted(((j["seed"], r) for j, r in zip(js, rs) if "coverage" in r), key=lambda x: x[0])
        def avg(k, ok=ok, n=n):
            return sum(r[k] for r in ok) / n
        ends = sum(r["reached_end"] for r in ok) if ok[0].get("has_end", True) else None
        fin = sum(r["finished"] for r in ok)
        done = sum(r["done"] for r in ok)
        rows.append({"arena": arena, **who, "mode": mode, "runs": n,
                     "done": done, "done_range": likely(done, n), "task": TASKS[mode],
                     "reached_end": ends, "end_range": None if ends is None else likely(ends, n),
                     "finished": fin, "finished_range": likely(fin, n),
                     "bumps_range": spread([r["bumps"] for r in ok]),
                     "coverage": round(avg("coverage"), 3), "bumps": round(avg("bumps"), 1),
                     "home_cm": round(avg("return_cm"), 1), "boxes_found": round(avg("boxes_found"), 1),
                     "boxes": ok[0]["boxes"], "minutes": round(avg("minutes"), 1),
                     "wall_cm": round(avg("wall_error_cm"), 1), "phantom_cm": round(avg("false_cm"), 1),
                     "fingerprint": fp, "seeds": len(js), "max_moves": moves,
                     # each run, for the page's "Watch a run" (replay.py runs that one again to show it)
                     "each": [{"seed": sd, "done": r["done"], "why": r["why"], "finished": r["finished"],
                               "reached_end": r.get("reached_end"),
                               "coverage": r["coverage"], "bumps": r["bumps"]} for sd, r in each]})
    return sort_rows(rows)


def sort_rows(rows):
    """Arena, robot, variant (its file's order, then the what ifs, then rows saved before variants),
    mode, move limit."""
    orders = {}

    def where(r):
        if "variant" not in r:
            return (2, 0, str(r.get("stage")))
        if r.get("whatif"):
            return (1, 0, r["variant"])
        order = orders.setdefault(r["robot"], {v: i for i, v in enumerate(variant_names(r["robot"]))})
        return (0, order.get(r["variant"], 99), r["variant"])
    rows.sort(key=lambda r: (r["arena"], r["robot"], where(r), list(MODES).index(r["mode"]), r.get("max_moves", 800)))
    return rows


# ---------------------------------------------------------------- the arenas' tables (proposal 0079)
def arena_dir():
    return os.path.join(RESULTS, "arenas")      # looked up each time: the tests point RESULTS elsewhere


def _key(row):
    return (row["robot"], row_variant(row), row["mode"], row.get("max_moves", 800))


def write_arenas(runs, code=None):
    """Put a full run's rows into its arenas' tables (results/arenas/<arena>.json and .md), each
    replacing the row of the same robot, variant, mode and move limit (a row saved before variants, by
    stage, goes when its robot has a new row of the same mode and move limit in that arena); then make every other row
    of every arena's table again from the cache where its runs have changed and all of them
    are there (so after a code change, one big run refreshes the rest). Returns the arenas written."""
    code = code or code_hash()
    new, old = {}, {}
    for row in make_rows(runs, code):
        new.setdefault(row["arena"], {})[_key(row)] = row
        old.setdefault(row["arena"], set()).add((row["robot"], row["mode"], row["max_moves"]))   # the old rows (by stage) it takes the place of
    have = {f[:-5] for f in os.listdir(arena_dir()) if f.endswith(".json") and f != "index.json"} \
        if os.path.isdir(arena_dir()) else set()
    written = []
    for arena in sorted(set(new) | have):
        path = os.path.join(arena_dir(), arena + ".json")
        saved = load(path) if os.path.isfile(path) else {}
        rows, made = {}, list(new.get(arena, {}).values())
        for row in saved.get("rows", []):
            if "variant" not in row and (row["robot"], row["mode"], row.get("max_moves", 800)) in old.get(arena, ()):
                continue                                   # made again, by variant
            fresh = None if _key(row) in new.get(arena, {}) else _refreshed(row, code)
            made += [fresh] if fresh else []
            rows[_key(row)] = fresh or row
        rows.update(new.get(arena, {}))
        gone = [k for k, r in rows.items() if "variant" in r and not r.get("whatif") and no_model(r["robot"], r["variant"])]
        for k in gone:                                     # no physics model, no arena rows (proposal 0089)
            rows.pop(k)
        if made or gone:
            made_from = {**_still_used(saved.get("made_from", {}), arena, list(rows.values())), **_inputs_of(arena, made)}
            write_arena(arena, sort_rows(list(rows.values())), made_from)
            written.append(arena)
    write_arena_index()
    return written


def _inputs_of(arena, rows):
    """What these rows of an arena's table were made from (inputs()): their variants' and what ifs'."""
    return inputs({"arenas": [arena],
                   "variants": sorted({f"{r['robot']}/{r['variant']}" for r in rows if "variant" in r and not r.get("whatif")}),
                   "whatifs": [{"robot": r["robot"], "name": r["variant"], "addons": r["addons"]}
                               for r in rows if r.get("whatif")]})


def _still_used(made_from, arena, rows):
    """A table's saved made_from without what none of its rows uses any more (a robot whose rows left it): the rest
    kept as they were, so freshness can still say what changed."""
    now = _inputs_of(arena, rows)
    return {k: v for k, v in made_from.items() if k in now}


def row_jobs(row):
    """The runs a row of an arena's table was made from (a row saved before variants: none)."""
    if "variant" not in row:
        return []
    out = [{"arena": row["arena"], "robot": row["robot"], "variant": row["variant"], "mode": row["mode"],
            "seed": sd, "max_moves": row.get("max_moves", 800)} for sd in range(1, row.get("seeds", row["runs"]) + 1)]
    if row.get("whatif"):
        for j in out:
            j["whatif"] = {"name": row["variant"], "addons": row.get("addons", [])}
    return out


def _refreshed(row, code):
    """The row made again from the cache, if its runs have changed (a new fingerprint) and every
    one of them is cached; else None (it stays as it is: out of date, if its runs changed)."""
    js = row_jobs(row)
    if not js:
        return None                                   # saved before variants: only a new run replaces it
    fps = [fingerprint(j, code) for j in js]
    if row_fingerprint(fps, row["robot"], row["variant"]) == row.get("fingerprint"):
        return None
    paths = [os.path.join(CACHE, fp + ".json") for fp in fps]
    if not all(os.path.isfile(p) for p in paths):
        return None
    return make_rows([(j, load(p)) for j, p in zip(js, paths)], code)[0]


def write_arena(arena, rows, made_from):
    """Save one arena's table, with what its rows were made from (each file's fingerprint as it
    was when a row of it was last written: freshness.py says which has changed since)."""
    names = {o["key"]: o["label"] for o in options()["arenas"]}
    out = {"arena": arena, "name": names.get(arena, arena), "written": time.strftime("%Y-%m-%d %H:%M"),
           "total_runs": sum(r.get("seeds", r["runs"]) for r in rows), "rows": rows, "made_from": made_from}
    save(os.path.join(arena_dir(), arena + ".json"), out)
    write_arena_table(out)


def write_arena_index():
    """results/arenas/index.json: each arena's table, with the robots, variants and modes in it."""
    out = []
    for f in sorted(os.listdir(arena_dir())) if os.path.isdir(arena_dir()) else []:
        if f.endswith(".json") and f != "index.json":
            t = load(os.path.join(arena_dir(), f))
            rows = t["rows"]
            out.append({"arena": t["arena"], "name": t.get("name", ""), "written": t["written"], "rows": len(rows),
                        "runs": t["total_runs"], "robots": list(dict.fromkeys(x["robot"] for x in rows)),
                        "variants": list(dict.fromkeys(row_name(x) for x in rows)),
                        "modes": list(dict.fromkeys(x["mode"] for x in rows))})
    save(os.path.join(arena_dir(), "index.json"), out)
    return out


def write_tables():
    """Rewrite every results table (.md) from its saved results (.json): nothing is run. For a
    change to how the tables look."""
    names = []
    for f in sorted(os.listdir(RESULTS)) if os.path.isdir(RESULTS) else []:
        if f.endswith(".json") and f != "index.json":
            write_table(load(os.path.join(RESULTS, f)), RESULTS)
            names.append(f[:-5])
    for f in sorted(os.listdir(arena_dir())) if os.path.isdir(arena_dir()) else []:
        if f.endswith(".json") and f != "index.json":
            write_arena_table(load(os.path.join(arena_dir(), f)))
            names.append("arenas/" + f[:-5])
    return names


def write_table(out, folder=RESULTS):
    """The Markdown table for one experiment's saved results, each row by its variant's name."""
    rows = out["rows"]
    runs_total = out.get("total_runs", sum(r["runs"] for r in rows))
    md = [f"# {out['experiment']}", "", out.get("about", ""), ""]
    if out.get("quick_of"):
        md += [f"**A quick look: seeds 1-{out.get('seeds', '?')} of a full run's {out['quick_of']}, so the ranges are wide. "
               "Not for the docs: run it in full for `results/`.**", ""]
    md += [f"Written by `batch.py` on {out['written']}: {runs_total} runs ({out['computed']} computed, "
           f"{runs_total - out['computed']} from the cache) in {out['seconds']} s. " + legend(), ""]
    md += table_lines(rows, with_arena=True)
    with open(os.path.join(folder, out["experiment"] + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")


def write_arena_table(out):
    """The Markdown table of one arena's results: every combination run there."""
    rows = out["rows"]
    md = [f"# {out['name'] or out['arena']} (`{out['arena']}`)", "",
          f"Every combination run in this arena at {FULL_SEEDS} seeds or more, a row each (its latest full run). "
          f"Written by `batch.py` on {out['written']}: {len(rows)} rows, {out['total_runs']} runs. " + legend(), "",
          physics_line(rows), ""]
    md += table_lines(rows, with_arena=False, with_moves=len({r.get("max_moves", 800) for r in rows}) > 1)
    with open(os.path.join(arena_dir(), out["arena"] + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")


def physics_line(rows):
    """What a table's rows rest on (proposal 0089): each robot's physics results (its move check's date) and, by
    variant, the moves the physics left out of its runs."""
    by = {}
    for r in rows:
        ph = r.get("physics")
        if not ph:
            continue
        e = by.setdefault(r["robot"], {"written": ph.get("written"), "left": {}})
        for m in ph.get("left_out", {}):
            e["left"].setdefault(m, set()).add(row_name(r))
    if not by:
        return "**Physics:** these rows were run before the physics check decided their moves (proposal 0089)."
    parts = []
    for robot, e in by.items():
        left = "; ".join(f"`{m}` ({', '.join(sorted(vs))})" for m, vs in e["left"].items())
        parts.append(f"{robot}: its move check of {e['written'] or '?'}" + (f", left out: {left}" if left else ", every move used"))
    return ("**Physics** (proposal 0089): only the moves the physics check passed, moved by what it measured. "
            + ". ".join(parts) + ".")


def legend():
    """What a results table's columns mean (every table says it the same way)."""
    return ("A row is a robot's variant (what it's fitted with: its add-ons, its `variant.json`), by name; "
          "a *what if* is add-ons tried that no variant has. Averages over the seeds. A count like 18/30 (42-75 %) "
          f"shows the range it really supports: **two rows differ only if their ranges don't overlap.** "
          f"**Done** = how many runs did what their mode is for, judged on where the robot really went: map: {TASKS['map']}; "
          f"route: {TASKS['route']}; find: {TASKS['find']} (reached = came within {END_M * 100:.0f} cm, home = stopped within "
          f"{HOME_M * 100:.0f} cm of the start); **End** = how many came within {END_M * 100:.0f} cm of the course's finish "
          "(or its route's last point), – if it has neither; **thought done** = how many the robot believed it had finished "
          "(explored, then headed home, before running out of moves), wherever it really was; **bumps** = the average (and where the middle 80 % of runs fell); "
          "**home** = how far from the start it ended; **walls** = how far the mapped walls are from the real ones, "
          "**phantom** = how far its mapped walls that aren't real are from any real one (blur).")


def table_lines(rows, with_arena=True, with_moves=False):
    """A results table's Markdown lines: its head and a line per row."""
    cols = (["Arena"] if with_arena else []) + ["Robot", "Variant", "Mode"] + (["Move limit"] if with_moves else []) + \
        ["Done", "End", "Thought done", "Mapped", "Walls", "Phantom", "Bumps", "Home", "Blocks found", "Minutes"]
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]

    def count(k, n, rng):
        return f"{k}/{n} ({rng[0]:.0%}-{rng[1]:.0%})".replace("%-", "-")

    for r in rows:
        lead = ([r["arena"]] if with_arena else []) + [r["robot"], row_name(r), r["mode"]] + \
            ([str(r.get("max_moves", 800))] if with_moves else [])
        if not r["runs"]:
            md.append("| " + " | ".join(lead + [r["note"]]) + " |" + " |" * 9)
            continue
        md.append("| " + " | ".join(lead + [
            count(r["done"], r["runs"], r["done_range"]),
            "–" if r["reached_end"] is None else count(r["reached_end"], r["runs"], r["end_range"]),
            count(r["finished"], r["runs"], r["finished_range"]), f"{r['coverage']:.0%}",
            f"{r['wall_cm']:.0f} cm", f"{r['phantom_cm']:.0f} cm",
            f"{r['bumps']:.0f} ({r['bumps_range'][0]}-{r['bumps_range'][1]})", f"{r['home_cm']:.0f} cm",
            f"{r['boxes_found']:.1f}/{r['boxes']}", f"{r['minutes']:.1f}"]) + " |")
    return md


# ---------------------------------------------------------------- the queue (scheduled, started by hand)
def queue():
    return load(QUEUE) if os.path.isfile(QUEUE) else []


def schedule(name, note="", by="Claude", seeds=None):
    """Add an experiment to the queue; with seeds (fewer than its own), a quick look."""
    e = experiment(name)                                      # it must exist
    refused, first = physics_plan(e)                          # physics before the arena (proposal 0089)
    if refused:
        raise ValueError("can't run in the arena: " + "; ".join(refused))
    _queue_checks_first(first, note, by)
    quick = quick_seeds(e, seeds)
    item = {"experiment": name, "note": note, "by": by, "scheduled": time.strftime("%Y-%m-%d %H:%M"),
            "runs": len(jobs({**e, "seeds": quick} if quick else e))}
    if quick:
        item["seeds"] = quick
    q = queue()
    q.append(item)
    save(QUEUE, q)
    return q


def schedule_spec(spec, note="", by="Claude"):
    """Add a set of options with no name to the queue (proposal 0079), shown by its summary."""
    spec = check_spec(spec)
    refused, first = physics_plan(spec)                       # physics before the arena (proposal 0089)
    if refused:
        raise ValueError("can't run in the arena: " + "; ".join(refused))
    _queue_checks_first(first, note, by)
    q = queue()
    q.append({"kind": "spec", "experiment": summary(spec), "spec": spec, "note": note, "by": by,
              "scheduled": time.strftime("%Y-%m-%d %H:%M"), "runs": len(jobs(spec))})
    save(QUEUE, q)
    return q


def unschedule(index):
    q = queue()
    if 0 <= index < len(q):
        q.pop(index)
        save(QUEUE, q)
    return q


def queued(kind, name):
    """Is this already waiting in the queue? kind "experiment" (name: the experiment), "spec" (name:
    its summary), "arena" (a queued spec runs in that arena), "moves" or "player" (name: the robot)."""
    for item in queue():
        k = item.get("kind", "experiment")
        if kind == "arena" and k == "spec" and name in item["spec"]["arenas"]:
            return True
        if k == kind and (item["experiment"] if k in ("experiment", "spec") else item.get("robot")) == name:
            return True
    return False


# ---------------------------------------------------------------- a robot's slow checks (proposal 0099)
def schedule_check(robot, key, variant=None, note="", by="Claude"):
    """Add one of a robot's slow checks (Software/checks.py: a simulator run, a long test) to the queue, unless it's
    queued already. Returns whether it was added. Nothing runs until someone starts the queue (Decision 0019)."""
    if any(i.get("kind") == "check" and (i.get("robot"), i.get("check"), i.get("variant")) == (robot, key, variant)
           for i in queue()):
        return False
    q = queue()
    q.append({"kind": "check", "experiment": f"check: {robot} {key}" + (f" ({variant})" if variant else ""),
              "robot": robot, "check": key, "variant": variant, "note": note, "by": by,
              "scheduled": time.strftime("%Y-%m-%d %H:%M"), "runs": 1})
    save(QUEUE, q)
    return True


def run_check(item):
    """A robot's slow check from the queue: run and recorded in its checks' record (Software/checks.py)."""
    sw = os.path.dirname(HERE)
    if sw not in sys.path:
        sys.path.insert(0, sw)
    import checks
    status_update(current=item["experiment"], done=0, total=1)
    checks.run_queued(item["robot"], item["check"], item.get("variant"))
    status_update(done=1)


# ---------------------------------------------------------------- the simulation player's data
def player_options():
    """The robots whose simulation player data can be made again (robot.json: player_data and
    player_export)."""
    return [r for r in robots.names() if robots.robot(r).has("player_data") and robots.robot(r).has("player_export")]


def schedule_player(robot, note="", by="Claude"):
    """Add making a robot's simulation player data again (its export script) to the queue."""
    if robot not in player_options():
        raise ValueError(f"no robot with simulation player data called {robot}")
    q = queue()
    q.append({"kind": "player", "experiment": f"player data: {robot}", "robot": robot, "note": note, "by": by,
              "scheduled": time.strftime("%Y-%m-%d %H:%M"), "runs": 1})
    save(QUEUE, q)
    return q


def run_player(item):
    """The player data from the queue: the robot's export script, its progress (a line per
    dataset) on the page. Raises if it fails."""
    import subprocess
    script = robots.robot(item["robot"]).path("player_export")
    status_update(running=True, experiment=item["experiment"], total=11, done=0, cached=0,
                  started=time.strftime("%H:%M:%S"), pid=os.getpid())
    t0, done, tail = time.time(), 0, []
    p = subprocess.Popen([sys.executable, "-I", script], cwd=os.path.dirname(script),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout:
        tail = (tail + [line.rstrip()])[-5:]
        if line.rstrip().endswith(":") and not line.startswith(" "):
            done += 1
            status_update(done=min(done, 11))
    if p.wait() != 0:
        raise RuntimeError(" / ".join(t for t in tail if t))
    secs = round(time.time() - t0, 1)
    status_update(running=False, done=11, last=item["experiment"], last_seconds=secs)
    return secs


# ---------------------------------------------------------------- move checks (the physics test ladder)
MATRIX = os.path.normpath(os.path.join(HERE, "..", "Simulation", "physics", "matrix.py"))
_move_opts = {}


def move_options():
    """The robots whose moves can be checked in the physics simulation (a move library, a model and
    somewhere for the results), each with its moves and its variants (each simulated on the weights
    its add-ons give, proposal 0091); and whether MuJoCo is installed. Read again only when those
    files change."""
    import importlib.util
    out = []
    for name in robots.names():
        rb = robots.robot(name)
        if not any(rb.has(k) for k in ("library", "flights", "drives", "arm_moves")) or not all(rb.has(k) for k in ("urdf", "physics_results")):
            continue
        what = next(k for k in ("flights", "drives", "arm_moves", "library") if rb.has(k))
        files = (rb.path(what), os.path.join(rb.dir, "robot.json"), rb.path("variants"),
                 *(os.path.join(f, robots.VARIANT_FILE) for f in rb.variant_folders().values()))
        key = tuple(os.path.getmtime(f) for f in files if os.path.exists(f))
        if _move_opts.get(name, (None,))[0] != key:
            lib = _check_moves(rb)
            results = os.path.join(rb.path("physics_results"), "results.json")
            _move_opts[name] = (key, {"robot": name, "name": rb.data.get("name", name),
                                      "moves": [m["name"] for m in lib],
                                      "variants": [{"key": vid, "name": v.get("name", vid)}
                                                   for vid, v in rb.variants().items()],
                                      "results": os.path.relpath(results, robots.ROOT).replace(os.sep, "/")})
        out.append(_move_opts[name][1])
    return {"robots": out, "mujoco": importlib.util.find_spec("mujoco") is not None}


def _check_moves(rb):
    """What a robot's move check runs: its library's moves, a flying robot's flights (proposal 0083), a wheeled
    one's drives (proposal 0084) or an arm's moves (proposal 0085)."""
    if os.path.dirname(MATRIX) not in sys.path:
        sys.path.insert(0, os.path.dirname(MATRIX))
    import cells                                  # Simulation/physics/cells.py (no MuJoCo needed)
    return cells.moves(rb)


def schedule_moves(robot, moves=(), variants=(), note="", by="Claude", whatif=None):
    """Add a move check to the queue: these library moves (none: every one), in the physics
    simulation (Simulation/physics/matrix.py), on these variants (none: every one of the robot's,
    each on the weights its add-ons give). whatif ({"name", "addons"}): measure that what if's mapper moves instead,
    on the weights its add-ons give (proposal 0089). Nothing runs until someone starts the queue."""
    opts = next((r for r in move_options()["robots"] if r["robot"] == robot), None)
    if opts is None:
        raise ValueError(f"no robot with moves to check called {robot}")
    moves, variants = list(moves or []), list(variants or [])
    by_v = {v["key"]: v for v in opts["variants"]}
    bad = [m for m in moves if m not in opts["moves"]] + [v for v in variants if v not in by_v]
    if bad:
        raise ValueError(f"not one of {robot}'s moves or variants: {', '.join(map(str, bad))}")
    named = [by_v[v]["name"] for v in variants] if variants else [v["name"] for v in opts["variants"]]
    variants = variants or [v["key"] for v in opts["variants"]]
    n_moves, n_variants = len(moves) or len(opts["moves"]), len(variants)
    label = (f"physics: {robot}, " + (f"{n_moves} move{'s' if n_moves > 1 else ''}" if moves else "every move")
             + " on " + ", ".join(named))
    item = {"kind": "moves", "experiment": label, "robot": robot, "moves": moves, "variants": variants,
            "note": note, "by": by, "scheduled": time.strftime("%Y-%m-%d %H:%M"), "runs": n_moves * n_variants}
    if whatif:
        if os.path.dirname(MATRIX) not in sys.path:
            sys.path.insert(0, os.path.dirname(MATRIX))
        import measure                                # what a what if's move check measures: its mapper moves
        n = len(measure.measured_moves(robots.robot(robot)))
        item.update(experiment=f"physics: {robot}, what if {whatif['name']}: its mapper moves measured", moves=[], variants=[],
                    whatif={"name": whatif["name"], "addons": whatif["addons"]}, runs=n)
    q = queue()
    q.append(item)
    save(QUEUE, q)
    return q


def run_moves(item):
    """A move check from the queue: matrix.py for that robot, its progress (a line per move) on
    the page. Raises if it fails."""
    import subprocess
    robot = robots.robot(item["robot"])
    total = len(item["moves"]) or len(_check_moves(robot))
    status_update(running=True, experiment=item["experiment"], total=total, done=0, cached=0,
                  started=time.strftime("%H:%M:%S"), pid=os.getpid())
    cmd = [sys.executable, "-I", MATRIX, *item["moves"]] + (["--variant", ",".join(item["variants"])] if item.get("variants") else []) \
        + (["--whatif", json.dumps(item["whatif"])] if item.get("whatif") else [])
    t0, done, tail = time.time(), 0, []
    p = subprocess.Popen(cmd, cwd=os.path.dirname(MATRIX), env={**os.environ, "ROBOT": robot.name},
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout:
        tail = (tail + [line.rstrip()])[-5:]
        if line.strip() and ":" in line and not line.startswith(" ") and "variants in" not in line:
            done += 1
            status_update(done=min(done, total))
    if p.wait() != 0:
        raise RuntimeError(" / ".join(t for t in tail if t))
    secs = round(time.time() - t0, 1)
    status_update(running=False, done=total, last=item["experiment"], last_seconds=secs)
    return secs


PHYSICS = os.path.join(os.path.dirname(MATRIX), "physics.py")


def physics_replay(robot, move, variant):
    """One move on one variant of a robot in the physics simulation, recorded to watch (physics.py
    --record): the torso's place and turn and every joint, 30 times a second, and how it
    ended. Kept in out/batch/physics/ under a fingerprint of everything that decides it (the
    simulator, the robot's settings, model, moves and the variant's weights), so a second look is instant."""
    opts = next((r for r in move_options()["robots"] if r["robot"] == robot), None)
    if opts is None:
        raise ValueError(f"no robot with moves to check called {robot}")
    if move not in opts["moves"] or variant not in [v["key"] for v in opts["variants"]]:
        raise ValueError(f"not one of {robot}'s moves or variants: {move}, {variant}")
    rb = robots.robot(robot)
    if rb.has("flights") or rb.has("drives") or rb.has("arm_moves"):
        what = "flight" if rb.has("flights") else "drive" if rb.has("drives") else "arm move"
        raise ValueError(f"{robot}: watching a {what} in the model viewer isn't built yet (its verdict is in the table)")
    if os.path.dirname(MATRIX) not in sys.path:
        sys.path.insert(0, os.path.dirname(MATRIX))
    import cells                                  # Simulation/physics/cells.py (no MuJoCo needed)
    mv = next(m for m in load(rb.path("library"))["moves"] if m["name"] == move)
    import weights                                # Simulation/physics/weights.py: what the variant can do
    can = weights.validity(rb, variant, mv)
    if not can["valid"]:
        raise ValueError(f"{move} isn't valid for {variant}: " + "; ".join(can["why"]))
    h = hashlib.sha256(f"{move}|{variant}|{cells.stands(rb, variant)}".encode())
    for f in (PHYSICS, rb.path("library"), rb.path("urdf"), rb.path("joint_map"),
              os.path.join(rb.dir, "robot.json"), *([rb.path("balance_check")] if rb.has("balance_check") else [])):
        h.update(file_bytes(f))                  # without comments (Software/fingerprint.py)
    path = os.path.join(OUT, "physics", f"{robot}-{move}-{variant}-{h.hexdigest()[:16]}.json")
    if not os.path.isfile(path):
        import subprocess
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        p = subprocess.run([sys.executable, "-I", PHYSICS, move, "--variant", variant, "--start", "auto", "--record", tmp],
                           cwd=os.path.dirname(PHYSICS), env={**os.environ, "ROBOT": robot},
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        if p.returncode != 0 or not os.path.isfile(tmp):
            raise RuntimeError("the physics simulation failed: " + (p.stdout + p.stderr).strip()[-300:])
        _retry(lambda: os.replace(tmp, path))
    return load(path)


def start(workers=None):
    """Run everything in the queue, in order; each leaves the queue when it's done."""
    request_stop(False)
    status_update(running=True, queue_started=time.strftime("%Y-%m-%d %H:%M:%S"), error="")
    tried = set()
    while queue() and not stop_requested():
        item = queue()[0]
        if checks_ahead(item, tried):             # its move checks first (proposal 0089), then it
            continue
        try:
            if item.get("kind") == "moves":
                run_moves(item)
            elif item.get("kind") == "player":
                run_player(item)
            elif item.get("kind") == "check":
                run_check(item)
            elif item.get("kind") == "spec":
                run_spec(item["spec"], workers, label=item["experiment"])
            else:
                run(item["experiment"], workers, seeds=item.get("seeds"))
        except Exception as ex:
            status_update(error=f"{item['experiment']}: {type(ex).__name__}: {ex}")
        q = queue()
        if item in q:                             # the one it ran, even if the queue changed meanwhile
            q.remove(item)
            save(QUEUE, q)
    request_stop(False)
    status_update(running=False, finished=time.strftime("%Y-%m-%d %H:%M:%S"))


def checks_ahead(item, tried=None):
    """Before an arena experiment runs (proposal 0089): if a move check it needs hasn't run, put it first in the queue
    (moved up if it's queued, else added) and say so; the queue then runs it, then the experiment. tried: the move
    checks already put first this time round (one that ran and still leaves it needing one isn't put first again: the
    experiment runs, and those runs are skipped with why). Returns whether it changed the queue."""
    if item.get("kind") in ("moves", "player", "check"):           # an arena experiment: a set of options, or a named one
        return False
    try:
        spec = item["spec"] if item.get("kind") == "spec" else experiment(item["experiment"])
        _, first = physics_plan(spec)
    except (ValueError, OSError, KeyError):
        return False
    tried = set() if tried is None else tried
    first = [(f, w) for f, w in first if (f, json.dumps(w, sort_keys=True)) not in tried]
    if not first:
        return False
    q = queue()
    ahead = []
    for folder, w in first:
        tried.add((folder, json.dumps(w, sort_keys=True)))
        hit = next((i for i in q if i.get("kind") == "moves" and i.get("robot") == folder and i.get("whatif") == w), None)
        if hit:
            q.remove(hit)
            ahead.append(hit)
        else:
            schedule_moves(folder, note="needed first by an experiment (proposal 0089)", by="the queue", whatif=w)
            q = queue()
            ahead.append(q.pop())
    save(QUEUE, ahead + q)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("list", "run", "schedule", "unschedule", "queue", "start", "status", "tables"))
    ap.add_argument("name", nargs="?", help="an experiment (experiments/<name>.json), or a queue position")
    ap.add_argument("--note", default="")
    ap.add_argument("--by", default="Claude")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--seeds", type=int, help="run or schedule a named experiment: a quick look at seeds 1 to N only "
                    "(to out/batch/quick/); schedule with no name: the times each combination runs (default 30)")
    for part in ("arenas", "modes"):
        ap.add_argument("--" + part, help=f"schedule with no name: the {part}, comma-separated, or all")
    ap.add_argument("--variants", help="schedule with no name: each robot with one of its variants, "
                    "comma-separated (robonova1/stock,car-example/good), or all")
    ap.add_argument("--moves", type=int, default=800, help="schedule with no name: the move limit per run")
    a = ap.parse_args()
    if a.command == "list":
        for n in experiments():
            e = experiment(n)
            print(f"{n:28s} {len(jobs(e)):5d} runs  {e.get('about', '')[:70]}")
    elif a.command == "run":
        run(a.name, a.workers, seeds=a.seeds)
    elif a.command == "schedule" and not a.name:
        opts = options()
        picked = {p: [o["key"] for o in opts[p]] if v == "all" else [x.strip() for x in v.split(",") if x.strip()]
                  for p, v in (("arenas", a.arenas), ("modes", a.modes or "map")) if v}
        if a.variants:
            picked["variants"] = [v["key"] for v in opts["variants"]] if a.variants == "all" else                 [x.strip() for x in a.variants.split(",") if x.strip()]
        try:
            q = schedule_spec({**picked, "seeds": a.seeds or FULL_SEEDS, "max_moves": a.moves}, a.note, a.by)
        except ValueError as ex:
            sys.exit(f"not scheduled: {ex}")
        print(f"scheduled {q[-1]['experiment']} ({q[-1]['runs']} runs): {len(q)} in the queue; "
              "nothing runs until someone starts it")
    elif a.command == "schedule":
        q = schedule(a.name, a.note, a.by, a.seeds)
        print(f"scheduled {a.name}: {len(q)} in the queue; nothing runs until someone starts it")
    elif a.command == "unschedule":
        unschedule(int(a.name))
    elif a.command == "queue":
        for i, item in enumerate(queue()):
            quick = f", quick: {item['seeds']} seeds" if item.get("seeds") else ""
            print(f"{i}. {item['experiment']} ({item['runs']} runs{quick}) by {item['by']} at {item['scheduled']}  {item['note']}")
    elif a.command == "start":
        start(a.workers)
    elif a.command == "status":
        print(json.dumps(load(STATUS) if os.path.isfile(STATUS) else {}, indent=1))
    elif a.command == "tables":
        names = write_tables()
        print(f"rewrote {len(names)} tables from their saved results (nothing run): {', '.join(names)}")


if __name__ == "__main__":
    main()

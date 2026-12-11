"""The arena tests' robot (proposal 0089): the test RoboNova (test_nova/), registered for a test only.

    import testbots
    testbots.use()                      # registers it (its runs know it as "testnova"), writes its physics results
    testbots.use(whatifs=[w])           # and measured what ifs ({"robot": "testnova", "name", "addons"})

The RoboNova itself is refused in the arena (its get-ups fail in the physics), so the tests that run small arena
experiments use this robot: the RoboNova's profile, variants, add-ons and model, with physics results of its own
(test_nova/measured.json: every mapper move passing, on every variant), stamped as made from what it's made from
now, so it goes through the real physics check (physics_ready.py) with no way round it. Its results go in
out/test_nova/ (never in git).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import profiles   # noqa: E402,F401  (puts Software/ on the path)
import robots     # noqa: E402
import physics_ready   # noqa: E402
import cells      # noqa: E402  (Simulation/physics/cells.py, through physics_ready)

FOLDER = "Software/Testbots/test_nova"   # the test robots (proposal 0099)
# One frozen test robot per kind (proposal 0099): what a test opens in place of a real or demo robot
import kinds      # noqa: E402  (Software/kinds.py: each kind's test robot and physics engine, proposal 0119)
KINDS = {k: kinds.get(k)["testbot"] for k in kinds.names()}
ROBOT = "Software/Testbots/test_robot"
NOMODEL = "Software/Mapping/out/test_nomodel"   # made by nomodel() when a test needs it (never in git)


def register(*folders):
    """Register test robots (in this process and the workers it starts): all of them when none are named. Returns
    the folders. A test opens them by these names, never a <Kind>/<Name>/ robot (proposal 0099)."""
    want = list(folders) or [*KINDS.values(), FOLDER]    # test_robot only where a test names it (its profile breaks rules on purpose)
    have = [f for f in os.environ.get(robots.TEST_ROBOTS, "").split(os.pathsep) if f]
    os.environ[robots.TEST_ROBOTS] = os.pathsep.join(have + [f for f in want if f not in have])
    os.environ["ROBOT"] = FOLDER                 # the default robot (robots.robot()): the test RoboNova
    for kind in kinds.names():                   # the engines' own defaults (each kind's "engine" but the walker's)
        mod = kinds.get(kind)["engine"]
        if mod != "physics" and mod in sys.modules:
            sys.modules[mod].DEFAULT = KINDS[kind]
    return want
NAME = "testnova"


def use(whatifs=(), variants=None):
    """Register the test RoboNova (in this process and the workers it starts) and write its physics results: every
    mapper move measured as passing on each of its variants (or those named), and on each what if given."""
    have = [f for f in os.environ.get(robots.TEST_ROBOTS, "").split(os.pathsep) if f]
    if FOLDER not in have:
        os.environ[robots.TEST_ROBOTS] = os.pathsep.join(have + [FOLDER])
    rb = robots.robot(FOLDER)
    with open(os.path.join(rb.dir, "measured.json"), encoding="utf-8") as f:
        each = json.load(f)["measured"]
    vs = list(variants or rb.variants())
    import jsonc
    prof = jsonc.load(rb.path("profile"))
    for m, r in each.items():                       # measured on the library moves as they are now
        r["checks_hash"] = cells.checks_hash(rb, prof["moves"][m]["physics"])
    res = {"about": "The test RoboNova's physics results, written by testbots.py for the tests (proposal 0089).",
           "kind": "moves", "written": "test", "made_from": cells.made_from(rb),
           "measured": {m: {v: dict(r) for v in vs} for m, r in each.items()},
           "measured_whatifs": {physics_ready.whatif_key(w): {m: dict(r) for m, r in each.items()} for w in whatifs}}
    out = rb.path("physics_results")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f)
    try:
        import simrun
        simrun.forget_fits()
    except ImportError:
        pass
    return rb


def _tree_hash(folder):
    """A hash of every file under a folder, by its path there and its bytes (__pycache__ left out)."""
    import hashlib
    paths = []
    for base, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        paths += [os.path.join(base, f) for f in files]
    h = hashlib.sha256()
    for p in sorted(paths, key=lambda p: os.path.relpath(p, folder).replace(os.sep, "/")):
        h.update(os.path.relpath(p, folder).replace(os.sep, "/").encode() + b"\0")
        with open(p, "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:16]


def nomodel(at=NOMODEL, register_it=True):
    """A robot with no physics model, for the tests of what's refused without one (proposal 0089): the test hexapod
    with its URDF taken away, made in out/ (never in git) and registered. Its profile is "test-nomodel". It's made
    again from scratch whenever the test hexapod's files differ from those it was copied from ("test_made_from", a
    hash of them; "at" another folder for a test of this, not registered): a copy left by another branch, in another format, would otherwise be read as this one's (on
    2026-12-11 the variant folders made one that the branch before them couldn't read, and back again)."""
    import shutil
    import jsonc
    src, dst = (os.path.join(robots.ROOT, *f.split("/")) for f in (KINDS["hexapod"], at))
    made_from = _tree_hash(src)
    manifest = os.path.join(dst, "robot.json")
    if os.path.isfile(manifest):
        try:
            had = jsonc.load(manifest)
        except ValueError:
            had = {}
        if had.get("test_profile") == "test-nomodel" and had.get("test_made_from") == made_from:
            if register_it:                      # made already (a worker process imports the test again: leave it be)
                register(at)
            return at
    if os.path.isdir(dst):
        shutil.rmtree(dst)                       # a test's own copy, never in git: made again whole, nothing stale left
    shutil.copytree(src, dst)
    data = jsonc.load(manifest)
    data["paths"].pop("urdf", None)
    data.update(name="Test robot with no physics model", test_profile="test-nomodel", test_made_from=made_from)
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    if register_it:
        register(at)
    return at

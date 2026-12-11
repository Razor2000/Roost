#!/usr/bin/env python3
"""Each robot's checks (proposal 0099): what passes and fails on a robot as it is now, since when, and what it holds back.

    .venv/Scripts/python.exe Software/checks.py Humanoid/RoboNova1           # run its fast checks, print them all
    .venv/Scripts/python.exe Software/checks.py Humanoid/RoboNova1 --queue   # and put its slow ones on the queue
    .venv/Scripts/python.exe Software/checks.py --all                        # every robot's fast checks

The developers' check (Development/check_all.py) tests the software on frozen test robots only (Software/Testbots/),
so a change made to a robot in the Control Room can never make it fail. What was tested on a particular robot is that
robot's **checks**, here, shown by the Control Room (its project page and its Checks tab, the mark on the Roost):

- **Which checks a robot has** follows from what it has (a move library gets the library's checks, physics results get
  the physics check's, a profile gets results up to date), plus its own: a module in its folder (robot.json
  paths.checks, a CHECKS list of Check) and its own code's tests (robot.json "tests": files in its folder, each run as
  a check). Some run once for each variant (per_variant).
- **Fast or slow.** The fast ones run when its page opens, after each save in the app, and when a file in its folder
  changes; the slow ones (a simulator run, a test that takes seconds) only go on the Experiments queue (batch.py
  schedule_check), never run straight away (Decision 0019): the maintainer presses Start.
- **What each holds back** (stops): stages (by key, Software/stages.json), moves mapping leaves out, arena tables and
  physics results out of date, programs that can't be made; each check names its own, and a result can add more.
- **The record**, out of git (out/checks/<Kind>--<Name>.json): each check's state (passed, failed, not run yet), why,
  when it last ran, since when it fails, and the change since its last pass: the files in the robot's folder that
  changed (from a snapshot of them taken at each pass), or what was saved in the app.

A check's run(rb, variant) returns (ok, lines) or a dict {"ok", "why": [...], "note": [...], "stops": {...},
"rerun": [{"kind", "name"}]} (rerun: saved results freshness.rerun() can queue again). Standard library, and the
project's own engines.
"""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "Mapping"), os.path.join(HERE, "Simulation", "physics")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import jsonc    # noqa: E402  (Software/jsonc.py)
import robots   # noqa: E402  (Software/robots.py)

REPO = robots.ROOT
OUT = os.path.join(REPO, "out", "checks")      # the record (never in git); a test points it at its own folder
STATES = ("passed", "failed", "not run yet")
STOP_KINDS = ("stages", "moves", "tables", "programs")
SKIP = {"Third-Party", "Private", "out", "data", "__pycache__", "Video", "node_modules"}
BIG = 2 << 20                                  # files bigger than this are compared by size and time, not content
SLOW_S = 5                                     # a robot's own test taking longer than this goes on the queue


class Check:
    """One check: key (unique for the robot), name (what it checks, in words), run(rb, variant), applies(rb), slow
    (queued, never run straight away), per_variant (once for each variant), stops (what failing holds back:
    {"stages": [stage keys], "moves", "tables", "programs"}), about (why it matters)."""

    def __init__(self, key, name, run, applies=None, slow=False, per_variant=False, stops=None, about=""):
        self.key, self.name, self.run, self.slow, self.per_variant = key, name, run, slow, per_variant
        self.applies = applies or (lambda rb: True)
        self.stops, self.about = stops or {}, about

    def __repr__(self):
        return f"Check({self.key!r})"


def _result(got):
    """A run's (ok, lines) or dict, as a dict."""
    if isinstance(got, dict):
        return {"ok": bool(got.get("ok")), "why": list(got.get("why", [])), "note": list(got.get("note", [])),
                "stops": got.get("stops", {}), "rerun": got.get("rerun", [])}
    ok, lines = got
    return {"ok": bool(ok), "why": [] if ok else list(lines), "note": list(lines) if ok else [], "stops": {}, "rerun": []}


# ---------------------------------------------------------------- the shared checks (any robot, by what it has)
def _library(rb):
    with open(rb.path("library"), encoding="utf-8") as f:
        return json.load(f)


def _has_library(rb):
    return rb.has("library") and os.path.isfile(rb.path("library"))


def variants_sound(rb, variant=None):
    """Its variants sound (robots.problems: stock first, add-ons real, fitting it and its controller, notes on real
    stages with the status words), and its own add-on files in the format."""
    import addons
    bad = robots.problems(rb)
    for a in addons.in_folder(os.path.join(rb.dir, "Addons")).values():
        bad += addons.problems(a)
    return not bad, bad or [f"{len(rb.variants())} variants and their add-ons sound"]


def body_sound(rb, variant=None):
    """Every drawing it has is sound and gives exactly its wiring and joint map (Software/body.py); a demo robot has one
    (the template a new robot of its kind starts from)."""
    import body
    if not rb.has("body"):
        return False, ['a demo robot needs a body diagram ("paths": "body", Software/body.py)']
    try:
        bad, n = body.robot_problems(rb)
    except (OSError, ValueError, KeyError) as e:
        return False, [f"a body drawing can't be read ({e})"]
    return not bad, bad or [f"{n} body drawings sound, giving its wiring exactly"]


def moves_know_variants(rb, variant=None):
    """Every move in its library says which of its variants can do it, as weights.validity works it out now from the
    variants' add-ons (build_library.py and basic_moves.py write it)."""
    import weights
    lib, ids = _library(rb), list(rb.variants())
    short = [m["name"] for m in lib["moves"] if set(m.get("variants", {})) != set(ids)]
    if short:
        return {"ok": False, "why": [f"moves without every variant (make the library again): {', '.join(short[:8])}"],
                "stops": {"moves": short}}
    off = [(m["name"], v) for m in lib["moves"] for v in ids
           if {k: m["variants"][v][k] for k in ("valid", "why", "warn")}
           != {k: weights.validity(rb, v, m)[k] for k in ("valid", "why", "warn")}]
    if off:
        return {"ok": False, "why": ["what a variant can do isn't what its add-ons give (make the library again): "
                                     + ", ".join(f"{m} on {v}" for m, v in off[:6])],
                "stops": {"moves": sorted({m for m, _ in off})}}
    return True, ["valid moves per variant: " + ", ".join(f"{v} {sum(m['variants'][v]['valid'] for m in lib['moves'])}"
                                                          for v in ids)]


def _checked_library(rb):
    return _has_library(rb) and all("check" in m and "status" in m for m in _library(rb)["moves"][:1])


def library_status(rb, variant=None):
    """Without a robot test, a move's status follows its balance check exactly (or a stated review reason)."""
    lib = _library(rb)
    bad = [m for m in lib["moves"] if not m.get("robot_tested")
           and (m["check"]["result"] in ("TIPS", "check") or bool(m.get("review_reason"))) != (m["status"] == "needs review")]
    if bad:
        return {"ok": False, "why": ["status doesn't match the balance check (make the library again): "
                                     + ", ".join(f"{m['name']} ({m['check']['result']}, '{m['status']}')" for m in bad)],
                "stops": {"moves": [m["name"] for m in bad]}}
    return True, [f"{len(lib['moves'])} moves; every status matches its balance check (or a robot test)"]


def _maps(rb):
    if not (rb.has("profile") and rb.has("urdf") and rb.has("physics_results")):
        return False
    try:
        return jsonc.load(rb.path("profile")).get("maps") is not False
    except (OSError, ValueError):
        return False


def physics_moves(rb, variant):
    """Physics before the arena (Decision 0047): the moves mapping may use on this variant, and those it leaves out."""
    import physics_ready
    r = physics_ready.check(rb, variant)
    if r["refused"]:
        return {"ok": False, "why": [f"the arena refuses it: {r['refused']}"],
                "stops": {"moves": sorted(r["left_out"])}}
    if r["needs_check"]:
        return {"ok": False, "why": [f"its move check is missing or out of date for {len(r['needs_check'])} moves: "
                                     + ", ".join(r["needs_check"][:6])],
                "stops": {"moves": r["needs_check"]}, "rerun": [{"kind": "moves", "name": rb.name}]}
    left = r["left_out"]
    return {"ok": True, "note": [f"{len(r['moves'])} moves pass the physics check"
                                 + (f"; left out: {', '.join(f'{m} ({w})' for m, w in sorted(left.items())[:6])}" if left else "")],
            "stops": {"moves": sorted(left)}}


_FRESH: dict = {}


def _freshness():
    """freshness.everything(), worked out once for a few seconds (it takes several, and a page asks for each robot)."""
    if _FRESH.get("at", 0) > time.monotonic() - 20:
        return _FRESH["items"]
    import freshness
    _FRESH.update(at=time.monotonic(), items=freshness.everything()["items"])
    return _FRESH["items"]


def _profile_names(rb):
    """The mapper profile names that are this robot's (the arena tables' rows name a robot by its profile)."""
    import profiles
    return {e["file"][:-5] for e in profiles.entries() if e.get("robot") == rb.name}


def results_current(rb, variant=None):
    """The saved results this robot is in (its physics results, its player data, the arena tables' rows of it, the
    experiments that run it) were made from the code and files as they are now; Rerun queues them (never runs them)."""
    mine = _profile_names(rb)
    out, rerun, tables = [], [], []
    for i in _freshness():
        if i["kind"] in ("moves", "player"):
            if i["name"] != rb.name:
                continue
        elif i["kind"] == "arena":
            rows = [x.split("|")[0] for x in i.get("stale_rows", [])]
            if i["state"] == "stale" and not set(rows) & mine:
                continue
            if i["state"] != "stale" and not set(i.get("robots", [])) & mine:
                continue
        elif not set(i.get("robots", [])) & mine:
            continue
        if i["state"] in ("stale", "untracked"):
            out.append(f"{i['label']}: {i['state']} ({'; '.join(i['reasons'])})" + (" - queued" if i.get("queued") else ""))
            tables.append(i["label"])
            if not i.get("queued"):
                rerun.append({"kind": i["kind"], "name": i["name"]})
    if out:
        return {"ok": False, "why": out, "stops": {"tables": tables}, "rerun": rerun}
    return True, ["every saved result it's in is up to date (or never run)"]


def sensors_simulated(rb, variant=None):
    """Every sensing add-on it has is modelled by the simulator (proposal 0091): a gap is noted, never a failure."""
    import addons
    gaps = sorted(k for k, a in rb.addons().items() if addons.not_simulated(a))
    return True, ([f"{len(gaps)} sensing add-ons have no model in Software/sensors.json yet: {', '.join(gaps)}"]
                  if gaps else ["every sensing add-on it has is simulated"])


def firmware_sound(rb, variant=None):
    """Its firmware record (firmware.json) is sound: its controllers, builds and add-ons, and the files it names."""
    sys.path.insert(0, os.path.join(HERE, "Programming"))
    import firmware
    data, _ = firmware.load(rb.name)
    bad = firmware.problems(data, rb.dir)
    return not bad, bad or [f"{len(data['controllers'])} controllers, {len(data['addons'])} add-ons recorded soundly"]


def programs_sound(rb, variant=None):
    """Its own programs (the Program tab, Software/Programming/programs.py): each says what it's for, and none uses a
    word of its language as a name."""
    sys.path.insert(0, os.path.join(HERE, "Programming"))
    import programs
    ov = programs.Programs(rb.name).overview()
    bad = [f"{s['name']}: says nothing about what it's for (its opening comment)" for s in ov["programs"] if not s["summary"]]
    bad += [f"{s['name']} line {c['line']}: {c['text']}" for s in ov["programs"] for c in s["checks"] if c["level"] == "error"]
    if bad:
        return {"ok": False, "why": bad, "stops": {"programs": sorted({b.split(":")[0].split(" line")[0] for b in bad})}}
    return True, [f"{len(ov['programs'])} programs, each saying what it's for, none using a keyword as a name"]


def commands_sound(rb, variant=None):
    """Its commands list (proposal 0080, step E2): each command a letter and/or a remote key, none twice, each a
    library move or a "does"."""
    sys.path.insert(0, os.path.join(HERE, "Programming", "robobasic"))
    import maker
    cmds = maker.commands(rb)
    bad = maker.commands_problems(cmds, set(maker._library(rb)) if rb.has("library") else None)
    if bad:
        return {"ok": False, "why": bad, "stops": {"programs": []}}
    return True, [f"{len(cmds)} commands, each with its letter or remote key, none taken twice"]


ARM_BASIC = {"zero", "ready", "reach_forward", "turn_left", "turn_right", "wave", "gripper_open", "gripper_close"}


def arm_moves_sound(rb, variant=None):
    """An arm's basic moves (Software/Arm/arm_moves.py): all there, each within its joint limits and margin, none called
    robot-tested before it's run, zero setting every joint and the gripper."""
    sys.path.insert(0, os.path.join(HERE, "Arm"))
    import arm_moves as am
    try:
        arm, lib = am.load(rb.name)
    except ValueError as e:                              # a joint with no limits drawn, or no G-code addressing
        return [str(e)] + am.drawing_problems(rb)
    bad = am.problems(arm, lib)
    names = {m["name"] for m in lib["moves"]}
    bad += [f"no {n} move (one of the basic moves)" for n in sorted(ARM_BASIC - names)]
    bad += [f"{m['name']}: called robot-tested, with no robot test" for m in lib["moves"]
            if m.get("robot_tested") is None and m.get("status") == "robot-tested"]
    zero = next((m for m in lib["moves"] if m["name"] == "zero"), None)
    if zero and set(zero["frames"][0]) != set(am.zero_pose(arm)):
        bad.append("zero doesn't set every joint and the gripper")
    bad += am.drawing_problems(rb) if rb.has("body") else []
    if bad:
        return {"ok": False, "why": bad, "stops": {"moves": sorted({b.split(" ")[0].rstrip(":") for b in bad} & names)}}
    return True, [f"{len(lib['moves'])} moves within their limits"]


SHARED = [
    Check("arm-moves", "Arm moves within their limits", arm_moves_sound,
          applies=lambda rb: "arm" in rb.data and rb.has("arm_moves"),
          about="a move past a joint's limit, or a basic move missing"),
    Check("firmware", "Firmware record sound", firmware_sound, applies=lambda rb: rb.has("firmware"),
          about="what's on its controllers, and what each add-on needs flashed"),
    Check("commands", "Its commands list sound", commands_sound, applies=lambda rb: rb.has("commands"),
          about="a letter or remote key taken twice, or a move not in its library: its programs' commands"),
    Check("programs", "Its programs sound", programs_sound, applies=lambda rb: bool(rb.data.get("programming")),
          about="a program that won't compile, or that says nothing of what it's for"),
    Check("variants", "Variants and add-ons sound", variants_sound,
          about="a variant that doesn't fit its controller, or an add-on out of its settings, can't be built or simulated"),
    Check("body", "Body drawings sound", body_sound, applies=lambda rb: rb.has("body") or bool(rb.data.get("example")),
          about="the drawing gives the model, the wiring and the joint map: its Sim readiness"),
    Check("variant-moves", "Moves know which variants can do them", moves_know_variants, applies=_has_library,
          about="a variant would be given moves its add-ons can't do"),
    Check("library-status", "Move library status", library_status, applies=_checked_library,
          about="a move that tips must say it needs review"),
    Check("physics", "Moves mapping may use (physics before the arena)", physics_moves, applies=_maps, per_variant=True,
          about="Decision 0047: only moves the physics check passed map"),
    Check("results", "Saved simulation results up to date", results_current, applies=lambda rb: rb.has("profile"),
          about="the tables and physics results shown were made from older files"),
    Check("sensors", "Sensing add-ons the simulator models", sensors_simulated,
          applies=lambda rb: any(True for _ in rb.addons()), about="a sensor with no model isn't in its simulations"),
]


def _blocked_by():
    """Each shared check's stages it holds up, from Software/stages.json ("blocked_by" on each stage, in stage order:
    proposal 0119 part B). A robot's own checks say theirs in their own module."""
    import robots                                         # Software/robots.py: the stages, in order
    out = {}
    for st in robots.stages():
        for key in st.get("blocked_by", []):
            out.setdefault(key, []).append(st["key"])
    return out


_HELD = _blocked_by()
for _c in SHARED:
    if _c.key in _HELD:
        _c.stops = {**_c.stops, "stages": _HELD[_c.key]}


# ---------------------------------------------------------------- a robot's own checks and tests
def _test_check(rb, rel, slow):
    """One of its own code's tests (robot.json "tests"), run as a check: passed when the test exits 0."""
    def run(rb, variant=None):
        p = subprocess.run([sys.executable, "-I", os.path.join(rb.dir, *rel.split("/"))], cwd=REPO, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=900,
                           env={k: v for k, v in os.environ.items() if k != robots.GUARD})
        lines = p.stdout.strip().splitlines()
        last = lines[-1] if lines else (p.stderr.strip().splitlines() or ["(no output)"])[-1]
        if p.returncode == 0:
            return True, [last]
        return False, [l for l in lines if l.startswith("FAIL")][:10] + [last]
    name = os.path.basename(rel)
    return Check(f"test:{rel}", f"Its own code: {name}", run, slow=slow, about=f"{rel} in its folder (its own code's tests)")


def _own_module(rb):
    """Its own checks module (robot.json paths.checks), loaded under a name of its own."""
    path = rb.path("checks")
    spec = importlib.util.spec_from_file_location("robot_checks_" + hashlib.sha1(rb.name.encode()).hexdigest()[:8], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def checks_of(rb):
    """Every check this robot has: the shared ones that apply, its own module's, and its own tests."""
    out = []
    for c in SHARED:
        try:
            if c.applies(rb):
                out.append(c)
        except (OSError, ValueError, KeyError):
            out.append(c)                          # can't tell: run it, and let it say what's wrong
    if rb.has("checks"):
        out += [c for c in _own_module(rb).CHECKS if c.applies(rb)]
    for t in rb.data.get("tests", []):
        t = t if isinstance(t, dict) else {"file": t}
        out.append(_test_check(rb, t["file"], bool(t.get("slow"))))
    return out


def items(rb):
    """Every (check, variant) to run: a per-variant check once for each variant, the others once (variant None)."""
    vs = list(rb.variants())
    return [(c, v) for c in checks_of(rb) for v in (vs if c.per_variant else [None])]


def item_id(check, variant):
    return check.key + (f"@{variant}" if variant else "")


# ---------------------------------------------------------------- the record (out/checks/, never in git)
def record_path(robot):
    return os.path.join(OUT, robot.replace("/", "--") + ".json")


def load_record(robot):
    try:
        with open(record_path(robot), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"robot": robot, "checks": {}, "snapshots": {}}


def save_record(rec):
    os.makedirs(OUT, exist_ok=True)
    path = record_path(rec["robot"])
    used = {c.get("last_pass_snapshot") for c in rec["checks"].values()}
    rec["snapshots"] = {k: v for k, v in rec.get("snapshots", {}).items() if k in used}   # only the ones still compared
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    for _ in range(50):                              # Windows refuses a replace while the page is reading it
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.05)
    os.replace(tmp, path)


def _files(rb):
    """The files in its folder (not Third-Party/, Private/, out/ or data): {relative path: (size, mtime)}."""
    out = {}
    for root, dirs, names in os.walk(rb.dir):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for n in names:
            p = os.path.join(root, n)
            try:
                st = os.stat(p)
            except OSError:
                continue
            out[os.path.relpath(p, rb.dir).replace(os.sep, "/")] = (st.st_size, int(st.st_mtime))
    return out


def stamp(rb):
    """A quick stamp of its folder (names, sizes and times): changes when any file in it does (by hand, git or the app)."""
    return hashlib.sha1(json.dumps(sorted(_files(rb).items())).encode()).hexdigest()[:16]


def snapshot(rb):
    """What each file in its folder means ({relative path: hash}): comments don't count (Software/fingerprint.py);
    a big file is its size."""
    import fingerprint
    out = {}
    for rel, (size, _) in _files(rb).items():
        p = os.path.join(rb.dir, *rel.split("/"))
        if size > BIG:
            out[rel] = f"size {size}"
            continue
        try:
            with open(p, "rb") as f:
                out[rel] = hashlib.sha1(fingerprint.meaning(rel, f.read())).hexdigest()[:16]
        except OSError:
            pass
    return out


def changed_files(before, now):
    """The files that differ between two snapshots, in words."""
    if before is None:
        return []
    diff = sorted(f for f in set(before) | set(now) if before.get(f) != now.get(f))
    return [f + (" (new)" if f not in before else " (gone)" if f not in now else "") for f in diff]


def run(robot, slow=False, because=None, only=None):
    """Run a robot's fast checks (and its slow ones too with slow=True: only the queue does that, batch.run_check) and
    record them. because: what was just done (a save in the app), kept as the change if one starts failing. only: the
    item ids to run (default: all of that speed). Returns state(robot)."""
    rb = robots.robot(robot)
    rec = load_record(robot)
    snap, digest = None, None
    today = time.strftime("%Y-%m-%d %H:%M")
    for c, v in items(rb):
        iid = item_id(c, v)
        if (c.slow and not slow) or (only is not None and iid not in only):
            continue
        try:
            res = _result(c.run(rb, v))
        except Exception as e:                       # a check that crashes has failed, saying how
            res = _result((False, [f"the check crashed: {type(e).__name__}: {e}"]))
        old = rec["checks"].get(iid, {})
        entry = {"key": c.key, "variant": v, "state": "passed" if res["ok"] else "failed", "ran": today, **res,
                 "since": old.get("since"), "last_pass": old.get("last_pass"), "change": old.get("change", []),
                 "last_pass_snapshot": old.get("last_pass_snapshot")}
        if snap is None:
            snap = snapshot(rb)
            digest = hashlib.sha1(json.dumps(snap, sort_keys=True).encode()).hexdigest()[:16]
        if res["ok"]:
            entry.update(since=None, change=[], last_pass=today, last_pass_snapshot=digest)
            rec.setdefault("snapshots", {})[digest] = snap
        elif old.get("state") != "failed":           # it starts failing now: say since when, and what changed
            files = changed_files(rec.get("snapshots", {}).get(old.get("last_pass_snapshot")), snap)
            entry["since"] = today
            entry["change"] = ([f"saved in the app: {because}"] if because else []) + (
                [f"changed in its folder: {', '.join(files[:6])}" + (f" and {len(files) - 6} more" if len(files) > 6 else "")]
                if files else [] if old.get("last_pass") is None else
                ["nothing in its folder changed since it passed: the shared software did"])
        rec["checks"][iid] = entry
    rec["stamp"] = stamp(rb)
    rec["ran"] = today
    save_record(rec)
    return state(robot, rb=rb, rec=rec)


def state(robot, rb=None, rec=None):
    """What its page shows, from the record (nothing run): each check with its state, the summary and what fails holds
    back. A check in the record that the robot no longer has is left out; one it has with no result is "not run yet"."""
    rb = rb or robots.robot(robot)
    rec = rec or load_record(robot)
    import batch
    queued = {(i.get("robot"), i.get("check"), i.get("variant")) for i in batch.queue() if i.get("kind") == "check"}
    out, named = [], {s["key"]: f"{s['n']}. {s['name']}" for s in robots.stages()}
    for c, v in items(rb):
        got = rec["checks"].get(item_id(c, v), {})
        stops = {k: sorted(set(c.stops.get(k, [])) | set(got.get("stops", {}).get(k, []))) for k in STOP_KINDS}
        out.append({"id": item_id(c, v), "key": c.key, "name": c.name, "about": c.about, "variant": v, "slow": c.slow,
                    "state": got.get("state", "not run yet"), "why": got.get("why", []), "note": got.get("note", []),
                    "ran": got.get("ran"), "since": got.get("since"), "last_pass": got.get("last_pass"),
                    "change": got.get("change", []), "rerun": got.get("rerun", []), "stops": stops,
                    "stages_named": [named.get(k, k) for k in stops["stages"]],
                    "queued": (rb.name, c.key, v) in queued})
    return {"robot": rb.name, "checks": out, "summary": summary(out), "impact": impact(out), "ran": rec.get("ran"),
            "stale": rec.get("stamp") != stamp(rb)}


def summary(checks):
    n = {s: sum(c["state"] == s for c in checks) for s in STATES}
    return {**n, "total": len(checks), "failing": [c["name"] + (f" ({c['variant']})" if c["variant"] else "")
                                                   for c in checks if c["state"] == "failed"]}


def impact(checks):
    """What the failing checks hold back, all together: stages ({"n", "key", "name", "by": [check names]}), moves,
    tables, programs; and each stage what it waits on."""
    failing = [c for c in checks if c["state"] == "failed"]
    by_stage = {}
    for c in failing:
        for k in c["stops"]["stages"]:
            by_stage.setdefault(k, []).append(c["name"] + (f" ({c['variant']})" if c["variant"] else ""))
    stages = [{"n": s["n"], "key": s["key"], "name": s["name"], "by": by_stage[s["key"]]}
              for s in robots.stages() if s["key"] in by_stage]
    return {"stages": stages, **{k: sorted({x for c in failing for x in c["stops"][k]}) for k in ("moves", "tables", "programs")}}


def changed_since(robot):
    """Has a file in its folder changed since its checks last ran (by hand, by git, or the app)?"""
    return load_record(robot).get("stamp") != stamp(robots.robot(robot))


def queue_slow(robot, only=None, by="you", note="a slow check (proposal 0099)"):
    """Put its slow checks (or those of only: item ids) on the Experiments queue, unless queued already. Nothing runs
    until the maintainer presses Start (Decision 0019). Returns the ids queued."""
    import batch
    rb = robots.robot(robot)
    done = []
    for c, v in items(rb):
        iid = item_id(c, v)
        if c.slow and (only is None or iid in only) and batch.schedule_check(rb.name, c.key, v, note=note, by=by):
            done.append(iid)
    return done


def run_queued(robot, key, variant=None):
    """One slow check, from the queue (batch.start, after the maintainer's Start): run and recorded."""
    rb = robots.robot(robot)
    found = [item_id(c, v) for c, v in items(rb) if c.key == key and v == variant]
    if not found:
        raise ValueError(f"{robot} has no check {key}" + (f" for {variant}" if variant else ""))
    return run(robot, slow=True, only=found)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("robot", nargs="?")
    ap.add_argument("--all", action="store_true", help="every robot")
    ap.add_argument("--queue", action="store_true", help="also put its slow checks on the queue (nothing runs until Start)")
    a = ap.parse_args(argv)
    names = robots.names() if a.all else [a.robot or robots.default_name()]
    bad = 0
    for n in names:
        st = run(n)
        if a.queue:
            queue_slow(n, by="checks.py")
            st = state(n)
        print(f"{n}: {st['summary']['passed']} passed, {st['summary']['failed']} failed, {st['summary']['not run yet']} not run yet")
        for c in st["checks"]:
            mark = {"passed": "PASS", "failed": "FAIL", "not run yet": "----"}[c["state"]]
            print(f"  {mark}  {c['name']}" + (f" ({c['variant']})" if c["variant"] else "")
                  + (" [slow: queued]" if c["queued"] else " [slow]" if c["slow"] and c["state"] == "not run yet" else ""))
            for l in (c["why"] if c["state"] == "failed" else [])[:4]:
                print(f"        {l}")
            if c["since"]:
                print(f"        failing since {c['since']}" + (f": {'; '.join(c['change'])}" if c["change"] else ""))
        bad += st["summary"]["failed"]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Test the Control Room's Python side (app.py) on the PC, as the browser will run it.

    python test_app.py

Runs a whole demo mapping session the way index.html drives it: the header and a first scan,
then explore letter by letter, feeding every line back. Checks the map gets made and the
robot comes home.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAPPING = os.path.normpath(os.path.join(HERE, "..", "Mapping"))
sys.path.insert(0, MAPPING)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))   # Software/: jsonc.py (app.py imports it; the browser copies it in beside)
import app   # noqa: E402
import jsonc   # noqa: E402  (JSON files with // comments, Decision 0029)
import profiles   # noqa: E402  (a robot's profile, wherever it lives)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 2, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def drive(s, letter):
    out = s.demo_send(letter)
    for line in out.splitlines():
        s.feed(line)
    return out


def main():
    import make_fits                     # the test robots' fits, never fits.json's (the real robots', proposal 0099)
    app._FITS = make_fits.build()
    prof = open(profiles.path("testnova"), encoding="utf-8").read()
    arena = open(os.path.join(MAPPING, "arenas", "arena_e.json"), encoding="utf-8").read()
    r = []
    # what the demo robot can be fitted with: the robot's variants, from fits.json (proposal 0091, step 3c)
    cfg = json.loads(app.variants_json("testnova.json", "humanoid"))
    byid = {v["id"]: v for v in cfg["variants"]}
    r.append(check("the demo robot's menu: the RoboNova's variants; a sonar one speaks, touch only and a LiDAR one don't",
                   list(byid) == ["stock", "current", "gyros-head"] and byid["current"]["demo"] and byid["gyros-head"]["demo"]
                   and not byid["stock"]["demo"] and "touch" in byid["stock"]["why"], str({k: v["demo"] for k, v in byid.items()})))
    r.append(check("...a sensor the robot program can't read is skipped and named: Current runs on its MaxSonar, the LED pair not read (proposal 0094)",
                   [x["part"] for x in byid["current"]["sensors"]] == ["maxsonar-ez1"] and len(byid["current"]["not_read"]) == 1
                   and "LED pair" in byid["current"]["not_read"][0], str(byid["current"]["not_read"])))
    r.append(check("...each with its sensors, heading and fix (Gyros: the IR head and the chest sonar, a compass)",
                   [x["part"] for x in byid["gyros-head"]["sensors"]] == ["sharp-gp2y0a02", "maxsonar-ez1"]
                   and byid["gyros-head"]["heading"] == "compass" and byid["current"]["fix"] is None and cfg["fixes"]["none"] is None
                   and byid["gyros-head"]["sensors"][0]["readings"] == 7))
    ex = {v["id"]: v for v in json.loads(app.variants_json("test-humanoid.json", "humanoid"))["variants"]}
    r.append(check("a LiDAR variant is refused, saying what the robot program reads",
                   not ex["good"]["demo"] and "LD06" in ex["good"]["why"] and ex["ok"]["demo"], ex["good"]["why"]))
    mine = json.loads(app.variants_json("my-own-robot.json", "humanoid"))
    r.append(check("a profile with no robot folder runs its kind's demo robot's variants",
                   mine["profile"] == "test-humanoid" and [v["id"] for v in mine["variants"]] == ["stock", "ok", "good"]
                   and app.fit_json("my-own-robot.json", "humanoid", "ok") == app.fit_json("test-humanoid.json", "humanoid", "ok")))
    r.append(check("a robot with no variants to run (an arm) has none", json.loads(app.variants_json("test-arm.json", "arm"))["variants"] == []
                   and app.fit_json("test-arm.json", "arm", "stock") == ""))
    gyros = app.fit_json("testnova.json", "humanoid", "gyros-head")

    s = app.Session(prof, arena, gyros)
    s.start_demo(1)
    head = drive(s, "?")
    r.append(check("header: each sensor by its part's name (the chest sonar's S2 EZ1, the IR head's S GP2Y0A02)",
                   head.splitlines()[:2] == ["S2 EZ1", "S GP2Y0A02"], head.replace(chr(10), " | ")))
    scan = drive(s, "R")
    r.append(check("first scan ends with D", scan.splitlines()[-1] == "D"))
    moves = json.loads(s.moves_json())
    r.append(check("Direct control gets the profile's letters", moves["moves"]["forward_walk"]["code"] == "W"))

    n = 0
    while n < 300:
        letter = s.next_letter()
        if not letter:
            break
        drive(s, letter)
        n += 1
    st = json.loads(s.status())
    r.append(check("explores and finishes", st["done"], f"{n} moves"))
    r.append(check("maps most of the arena", st["score"]["coverage"] > 0.8,
                   f"coverage {st['score']['coverage']:.0%}"))
    r.append(check("comes home", st["score"]["return_cm"] < 30, f"{st['score']['return_cm']:.0f} cm"))
    png = s.png()
    r.append(check("draws a PNG map", png[:8] == b"\x89PNG\r\n\x1a\n", f"{len(png)} bytes"))
    key = [what for _, what in json.loads(s.key())]
    r.append(check("its key: the map's shades, the walls, both paths and where it is, nothing else",
                   len(key) == 7 and key[3].startswith("blue") and key[4].startswith("green") and key[6].startswith("red ring"), str(key)))
    from rnmap.png import key as map_key
    fresh = app.Session(prof, arena, gyros)
    r.append(check("a new map, nothing seen and no path yet: only grey and where it is (no walls asked for)",
                   [w.split(":")[0] for _, w in map_key(fresh.mapper)] == ["grey", "red ring"],
                   str(map_key(fresh.mapper))))

    v = json.loads(app.validate_profile(prof))
    r.append(check("a real profile validates", v["ok"], v.get("summary", "")))
    broken = jsonc.loads(prof)
    broken["moves"]["left_turn"]["code"] = "W"           # the same letter twice
    v = json.loads(app.validate_profile(json.dumps(broken)))
    r.append(check("a profile with a repeated letter is refused", not v["ok"], "; ".join(v["errors"])[:80]))
    r.append(check("broken JSON is refused", not json.loads(app.validate_profile("{nope"))["ok"]))
    # robots that don't map ("maps": false: the arms, the Baja King) are listed, but never mapped
    arm = open(profiles.path("test-arm"), encoding="utf-8").read()   # an arm doesn't map (the test arm)
    r.append(check("an arm's profile (no moves, \"maps\": false) validates", json.loads(app.validate_profile(arm))["ok"]))
    try:
        app.Session(arm, open(os.path.join(MAPPING, "arenas", "arena_e.json"), encoding="utf-8").read())
        refused = False
    except ValueError:
        refused = True
    r.append(check("a robot that doesn't map gets no mapping session", refused))
    r.append(check("a profile that maps needs moves",
                   not json.loads(app.validate_profile(json.dumps({"name": "x", "moves": {}})))["ok"]))
    sys.path.insert(0, MAPPING)
    import batch
    keys = [o["key"] for o in batch.options()["robots"]]
    r.append(check("experiments offer only robots that map", "testnova" in keys and not {"test-arm"} & set(keys),
                   ", ".join(keys)))
    v = json.loads(app.validate_arena(arena))
    r.append(check("a real arena validates", v["ok"], v.get("summary", "")))
    bad_arena = jsonc.loads(arena)
    bad_arena["start"] = [0.62, 0.72, 90]                 # inside a box
    r.append(check("an arena whose start is inside a box is refused",
                   not json.loads(app.validate_arena(json.dumps(bad_arena)))["ok"]))
    routed = jsonc.loads(arena)                            # the route editor's checks
    routed["route"] = [[0.3, 0.3], [0.62, 0.72]]          # the second inside a box: noted, still OK
    v = json.loads(app.validate_arena(json.dumps(routed)))
    r.append(check("a route waypoint inside a box is noted, not refused",
                   v["ok"] and "waypoint 2" in v["summary"] and "2 waypoints" in v["summary"], v.get("summary", "")[-80:]))
    routed["route"] = [[0.3, 0.3], [9.0, 0.3]]            # outside the map
    v = json.loads(app.validate_arena(json.dumps(routed)))
    r.append(check("a route waypoint outside the map is refused", not v["ok"] and "waypoint 2" in " ".join(v["errors"])))
    routed["route"] = [[0.3], "x"]
    r.append(check("a route that isn't [x, y] pairs is refused", not json.loads(app.validate_arena(json.dumps(routed)))["ok"]))
    course = open(os.path.join(MAPPING, "arenas", "arena_a.json"), encoding="utf-8").read()
    quad = open(profiles.path("test-quadcopter"), encoding="utf-8").read()

    # heights (Course 1 has them): what fits, what each sensor sees
    from rnmap.sim import Arena
    from rnmap.profile import Profile
    a1, nova = Arena(jsonc.loads(course)), Profile(json.loads(prof))
    r.append(check("heights: the RoboNova (31 cm) fits under the bench seat (40 cm gap, measured); a 42 cm robot doesn't",
                   not a1.collides(2.9, 1.0, 0.09, 0, nova.height) and a1.collides(2.9, 1.0, 0.09, 0, 0.42)))
    case_left = 2.20                                       # the 12 cm case on the rug, from the left
    see = lambda z: a1.raycast(1.9, 1.0, 0.0, 1.5, z)
    r.append(check("heights: the head-height IR (27 cm) looks over the 12 cm case; a sensor at 5 cm sees it",
                   (see(0.27) or 9) > 0.5 and abs((see(0.05) or 9) - (case_left - 1.9)) < 0.01,
                   f"27 cm: {see(0.27)}, 5 cm: {see(0.05)}"))
    r.append(check("heights: the robot steps over the cables (1.5 cm), but not over the 12 cm case",
                   not a1.collides(1.68, 1.6, 0.09, 0, 0.31, nova.step) and a1.collides(1.68, 1.6, 0.09, 0, 0.31) and a1.collides(2.25, 1.0, 0.09, 0, 0.31, nova.step)))

    from rnmap.sim import SimRobot
    low = {"name": "a 2.5 cm block", "walls": [], "boxes": [[0.35, -0.3, 0.1, 0.6]], "box_heights": [0.025],
           "start": [0.2, 0.0, 0], "interior": [0, -1, 1, 1], "map_bounds": [-1, -1, 1, 1], "explore_bounds": [0, -1, 1, 1]}
    hop = []
    for mv in ("forward_walk", "jump_forward"):
        sr = SimRobot(Arena(low), nova, json.loads(gyros), 1)
        sr.walk_scale, sr.curve = 1.0, 0.0
        sr.odo = {k: dict(v, sx=0.0, sth=0.0) for k, v in nova.moves.items()}
        hop.append("B" in sr.execute(mv))
    r.append(check("heights: a walk bumps into a 2.5 cm block; a jump (clears 3 cm) goes over it", hop == [True, False]))

    import addons                              # head-low: the IR head with the two low Sharps (a variant of the RoboNova's own would be made like this)
    import robots
    from rnmap.fit import fit as fit_of
    rb = robots.robot(testbots.FOLDER)
    known = rb.addons()
    rb.fitted = lambda variant=None: [(known[i], addons.settings(known[i], st)) for i, st in
                                      (("scanning-head", {"sensor": "ir"}), ("cmps-compass", None), ("low-sharps", None))]
    low_fit = fit_of(rb, "stock")
    del rb.fitted
    lo = app.Session(prof, course, low_fit)
    lo.start_demo(1)
    head = drive(lo, "?")
    scan = drive(lo, "R")
    r.append(check("an IR head with two low Sharps: the demo robot sends S2 GP2Y0A41 and K readings, and the mapper takes them",
                   head.splitlines()[0] == "S2 GP2Y0A41" and sum(l.startswith("K ") for l in scan.splitlines()) == 2
                   and lo.mapper.sensor2 is not None, head.replace(chr(10), " | ")))

    # route and find mode: the quadcopter (it sees what it needs to on Course 1; the RoboNova's
    # head-height sensors look over the low blocks, so it bumps into them: needs a low sensor)
    ok_fit = app.fit_json("test-quadcopter.json", "quadcopter", "ok")   # an IR scanner on a pan servo
    c = app.Session(quad, course, ok_fit, mode="route")   # route mode, not just map it
    qinfo = json.loads(c.moves_json())
    c.start_demo(1)
    drive(c, "?")
    drive(c, qinfo["takeoff"])
    drive(c, "R")
    n = 0
    while n < 800:
        letter = c.next_letter()
        if not letter:
            break
        drive(c, letter)
        n += 1
    furthest = max(p[0] for p in c.demo.robot.path)
    st = json.loads(c.status())
    r.append(check("route mode: the quadcopter under the bridge to Course 1's final section, and home",
                   furthest > 3.6 and st["done"] and st["score"]["return_cm"] < 50,   # a quad on IR only drifts
                   f"{n} moves, furthest {furthest:.2f} m, route {st['route'].count('reached')} reached / "
                   f"{st['route'].count('skipped')} skipped, home {st['score']['return_cm']:.0f} cm"))

    f = app.Session(quad, course, ok_fit, mode="find")     # find mode: only the finish is known
    f.start_demo(2)
    drive(f, "?")
    drive(f, qinfo["takeoff"])
    drive(f, "R")
    n = 0
    while n < 800:
        letter = f.next_letter()
        if not letter:
            break
        drive(f, letter)
        n += 1
    st = json.loads(f.status())
    furthest = max(p[0] for p in f.demo.robot.path)
    r.append(check("find mode: the quadcopter to Course 1's finish, then home",
                   st["route"] == ["reached"] and st["done"] and st["score"]["return_cm"] < 50,
                   f"{n} moves, furthest {furthest:.2f} m, home {st['score']['return_cm']:.0f} cm"))
    try:
        app.Session(prof, arena, gyros, mode="find")
        r.append(check("route and find mode need the arena's finish or route", False))
    except ValueError as e:
        r.append(check("route and find mode need the arena's finish or route", True, str(e)))

    q = app.Session(quad, arena, ok_fit)                 # a flying robot
    info = json.loads(q.moves_json())
    q.start_demo(1)                                     # the demo speaks the robot program: IR on a pan
    drive(q, "?")
    drive(q, info["takeoff"])
    drive(q, "R")
    n = 0
    while n < 400:
        letter = q.next_letter()
        if not letter:
            break
        drive(q, letter)
        n += 1
    drive(q, info["land"])
    st = json.loads(q.status())
    r.append(check("a quadcopter: takes off, maps arena E, lands back near the start",
                   info["flies"] and st["done"] and st["score"]["coverage"] > 0.8 and st["score"]["return_cm"] < 30,
                   f"{n} moves, coverage {st['score']['coverage']:.0%}, {st['score']['return_cm']:.0f} cm from the start"))

    run = json.loads(app.simulate_run(quad, course, ok_fit, 1))
    r.append(check("the 3D fly-through's run: Course 1 by its route, every pose, back home",
                   run["mode"] == "route" and len(run["steps"]) > 100 and run["status"]["done"]
                   and max(st["x"] for st in run["steps"]) > 3.6, f"{len(run['steps'])} poses"))
    qrun = json.loads(app.simulate_run(quad, arena, ok_fit, 1))
    r.append(check("...and a quadcopter's run is in the air between takeoff and land",
                   not qrun["steps"][0]["air"] and qrun["steps"][2]["air"] and not qrun["steps"][-1]["air"]))

    real = app.Session(prof, arena)                     # a real robot: no truth to draw
    real.feed("S EZ1")
    real.feed("A 0 40")
    real.feed("D")
    r.append(check("a real session maps from lines alone", real.png()[:4] == b"\x89PNG"))
    r.append(check("before connecting, the map can show the arena's walls as described",
                   real.png(True) != real.png() and real.png(True)[:4] == b"\x89PNG"))

    # the mode changed while connected: the map so far kept, the route from here on
    m = app.Session(prof, course, gyros)
    m.start_demo(1)
    drive(m, "?")
    drive(m, "R")
    for _ in range(5):
        drive(m, m.next_letter())
    moves_before = json.loads(m.status())["moves"]
    m.set_mode("route")
    st = json.loads(m.status())
    to_route = st["phase"] == "route" and st["route_left"] > 0 and st["moves"] == moves_before
    m.set_mode(None)
    st = json.loads(m.status())
    r.append(check("the mode changes mid-run: to route mode and back to map mode, the map kept",
                   to_route and st["phase"] == "explore" and st["route_left"] == 0 and st["moves"] == moves_before
                   and m.next_letter() != "", f"{moves_before} moves before"))

    r.append(check("app.py loads with only the files the browser gets (js/python.js)", browser_files_load()))

    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


def browser_files_load():
    """The Control Room copies a fixed list of files into Pyodide (js/util.js RNMAP_FILES, then
    MAPPING_FILES and app.py): import app.py with exactly those, in a separate Python, so a new
    import the browser doesn't have fails here and not only in the browser."""
    import re
    import shutil
    import subprocess
    import tempfile
    util = open(os.path.join(HERE, "js", "util.js"), encoding="utf-8").read()
    names = json.loads(re.search(r"RNMAP_FILES = (\[.*?\]);", util).group(1))
    beside = json.loads(re.search(r"MAPPING_FILES = (\[.*?\]);", util).group(1))
    shared = json.loads(re.search(r"SHARED_FILES = (\[.*?\]);", util).group(1))
    linked = json.loads(re.search(r"LINKS_FILES = (\[.*?\]);", util).group(1))
    with tempfile.TemporaryDirectory() as top:
        tmp = os.path.join(top, "app")                     # /app in the page; Software/Links/ goes to /Links
        os.makedirs(os.path.join(tmp, "rnmap"))
        for n in linked:
            os.makedirs(os.path.dirname(os.path.join(top, "Links", n)), exist_ok=True)
            shutil.copy(os.path.join(MAPPING, "..", "Links", n), os.path.join(top, "Links", n))
        for n in names:
            shutil.copy(os.path.join(MAPPING, "rnmap", n), os.path.join(tmp, "rnmap", n))
        for n in beside:
            shutil.copy(os.path.join(MAPPING, n), tmp)
        for n in shared:                                  # Software/ (jsonc.py)
            shutil.copy(os.path.join(MAPPING, "..", n), tmp)
        shutil.copy(os.path.join(HERE, "app.py"), tmp)
        res = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, '.'); import app"],
                             cwd=tmp, capture_output=True, text=True)
    if res.returncode:
        print(res.stderr.strip().splitlines()[-1])
    return res.returncode == 0


if __name__ == "__main__":
    main()

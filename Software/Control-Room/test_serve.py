#!/usr/bin/env python3
"""Test the Control Room server's one write: saving edited robots and arenas (serve.save_config).

    python test_serve.py

Works in a temporary copy of the two folders, so the project isn't touched.
"""

import json
import os
import shutil
import sys
import time
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import serve   # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # Software/: jsonc.py
import jsonc   # noqa: E402  (JSON files with // comments, Decision 0029)
sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()


def vfile(root, robot):
    """A robot's variants as one file, in a test's copy of the repository (Software/robots.py file(), proposal 0115)."""
    return serve.robots_module.Robot.at(robot, root).file()


def vtext(root, robot):
    """The text of a robot's robot.json and every variant.json, in a test's copy: to tell that nothing was written."""
    d = os.path.join(root, *robot.split("/"))
    out = [open(os.path.join(d, "robot.json"), encoding="utf-8").read()]
    for top, _, files in sorted(os.walk(os.path.join(d, "Variants"))):
        out += [open(os.path.join(top, f), encoding="utf-8").read() for f in sorted(files)]
    return "\n".join(out)


def copy_in(src, to):
    """A file, or a folder (a robot's Variants/), into a test's copy."""
    os.makedirs(os.path.dirname(to), exist_ok=True)
    if os.path.isdir(src):
        shutil.copytree(src, to, dirs_exist_ok=True)
    else:
        shutil.copy(src, to)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def refused(*args, root):
    try:
        serve.save_config(*args, repo=root)
        return False
    except ValueError:
        return True


def raises(fn):
    """Does fn() raise ValueError (a request the server refuses, saying why)?"""
    try:
        fn()
        return False
    except ValueError:
        return True


def variant_refused_edit(root, vid, body):
    return raises(lambda: serve.save_variant(testbots.KINDS["arm"], json.dumps(body), repo=root, dry=True, edit=vid))


def body_checks():
    """The Measure dialog's save (proposal 0059): into a copy of the RoboNova's two drawings."""
    r = []
    with tempfile.TemporaryDirectory() as root:
        rn = os.path.join(*testbots.FOLDER.split("/"))
        for f in ("robot.json", "Variants", "body.json"):
            copy_in(os.path.join(REPO, rn, f), os.path.join(root, rn, f))
        for f in robots_files():
            to = os.path.join(root, f)
            if not os.path.exists(to):
                os.makedirs(os.path.dirname(to), exist_ok=True)
                shutil.copy(os.path.join(REPO, f), to)
        stock, cur = os.path.join(root, rn, "body.json"), os.path.join(root, rn, "Variants", "Current", "body.json")
        before = {f: open(f, encoding="utf-8", newline="").read() for f in (stock, cur)}
        was = {f: json.loads(before[f]) for f in before}             # the old values: whatever the drawings hold now
        old_roll = [was[f]["parts"]["left shoulder roll"]["length_mm"] for f in (cur, stock)]
        roll = {"variants": ["current", "stock"], "part": "left shoulder roll", "field": "length_mm", "value": 9,
                "how": "measured", "source": "ruler, 2026-11-26"}
        weight = {"variants": ["current"], "part": None, "field": "mass_g", "value": 1480, "how": "measured", "source": "kitchen scale, 2026-11-26"}
        send = {"changes": [roll, weight]}
        dry = serve.save_body(testbots.FOLDER, json.dumps(send), repo=root, dry=True)
        r.append(check("Measure, checked first: each change with its old value, nothing written",
                       dry["written"] == [] and [c["old"] for c in dry["changes"]] == [*old_roll, was[cur].get("mass_g")]
                       and all(open(f, encoding="utf-8", newline="").read() == before[f] for f in before), str(dry["changes"])))
        out = serve.save_body(testbots.FOLDER, json.dumps(send), repo=root)
        after = {f: open(f, encoding="utf-8", newline="").read() for f in (stock, cur)}
        a, b = json.loads(after[cur]), json.loads(after[stock])
        r.append(check("...then written: the part's length and where it came from, in both drawings; the weight in current's,"
                       " its other measured values kept",
                       sorted(out["written"]) == [testbots.FOLDER + "/Variants/Current/body.json", testbots.FOLDER + "/body.json"]
                       and a["parts"]["left shoulder roll"]["length_mm"] == 9 == b["parts"]["left shoulder roll"]["length_mm"]
                       and a["parts"]["left shoulder roll"]["measured"] == {"length_mm": "ruler, 2026-11-26"}
                       and a["mass_g"] == 1480 and a["measured"] == {**was[cur].get("measured", {}), "mass_g": "kitchen scale, 2026-11-26"}
                       and "mass_g" not in b, str(out)))
        old_lines, new_lines = before[stock].splitlines(), after[stock].splitlines()
        changed = [i for i, (x, y) in enumerate(zip(old_lines, new_lines)) if x != y]
        r.append(check("only the part's own line rewritten, the rest of the typed file kept",
                       len(changed) == 1 and len(old_lines) == len(new_lines), str(changed)))
        hip = {"variants": ["stock"], "part": "left hip pitch", "field": "length_mm", "value": 41, "how": "measured", "source": "calipers"}
        serve.save_body(testbots.FOLDER, json.dumps({"changes": [hip]}), repo=root)
        p = json.loads(open(stock, encoding="utf-8").read())["parts"]["left hip pitch"]
        r.append(check("measuring a documented value: measured now, the document's entry for it dropped",
                       p["measured"] == {"length_mm": "calipers"} and "documented" not in p, str(p)))
        # proposal 0061: the overall size, the power and a joint's zero, the whole robot's on one line
        size = {"variants": ["current"], "part": None, "field": "size_mm", "value": [300, 180, 110], "how": "measured", "source": "tape, 2026-11-27"}
        power = {"variants": ["current"], "part": None, "field": "power", "how": "measured", "source": "readings, 2026-11-28",
                 "value": {"hold_a": 0.9, "max_a": 6.2, "max_step": 7, "volts_at_max": 5.6}}
        zero = {"variants": ["current"], "part": "left knee", "field": "zero", "value": 98, "how": "measured", "source": "Zero-Check.bas, by eye, 2026-11-28"}
        serve.save_body(testbots.FOLDER, json.dumps({"changes": [size, power, zero]}), repo=root)
        a = json.loads(open(cur, encoding="utf-8").read())
        top = [ln for ln in open(cur, encoding="utf-8").read().splitlines() if ln.startswith(('  "mass_g"', '  "size_mm"', '  "power"', '  "measured"'))]
        r.append(check("the overall size and power join the weight: one line, one measured map, each value's source",
                       a["size_mm"] == [300, 180, 110] and a["power"]["max_a"] == 6.2 and a["mass_g"] == 1480
                       and a["measured"] == {"mass_g": "kitchen scale, 2026-11-26", "size_mm": "tape, 2026-11-27", "power": "readings, 2026-11-28"}
                       and len(top) == 1, str(top)))
        r.append(check("a joint's zero on its own line, with its source", a["parts"]["left knee"]["zero"] == 98
                       and a["parts"]["left knee"]["measured"].get("zero") == "Zero-Check.bas, by eye, 2026-11-28", str(a["parts"]["left knee"])))
        sign = {"variants": ["current"], "part": None, "field": "channels", "value": True, "how": "measured", "source": "probe, 2026-11-28"}
        serve.save_body(testbots.FOLDER, json.dumps({"changes": [sign]}), repo=root)
        a = json.loads(open(cur, encoding="utf-8").read())
        r.append(check("the drawing's sign-off: in its measured map beside the whole robot's values, with no value of its own",
                       a["measured"].get("channels") == "probe, 2026-11-28" and "channels" not in a and bool(a["measured"].get("mass_g")), str(a.get("measured"))))
        for what, c in {"a sign-off from a document": {**sign, "how": "documented"}, "a sign-off with no date": {**sign, "source": "probe"},
                        "a sign-off on a part": {**sign, "part": "left knee"}, "a sign-off with a value": {**sign, "value": 3}}.items():
            r.append(check(f"Measure refuses {what}", raises(lambda c=c: serve.save_body(testbots.FOLDER, json.dumps({"changes": [c]}), repo=root))))
        for what, c in {"an overall size of two numbers": {**size, "value": [300, 180]}, "a power with no max_step": {**power, "value": {"hold_a": 1, "max_a": 2, "volts_at_max": 6}},
                        "a zero outside the servo's values": {**zero, "value": 400}, "a zero for the whole robot": {**zero, "part": None},
                        "a size on a part": {**size, "part": "left knee"}}.items():
            r.append(check(f"Measure refuses {what}", raises(lambda c=c: serve.save_body(testbots.FOLDER, json.dumps({"changes": [c]}), repo=root))))
        for what, c in {"a length of 0": {**roll, "value": 0}, "no source": {**roll, "source": " "},
                        "a field it can't measure": {**roll, "field": "range_deg"}, "a part it hasn't got": {**roll, "part": "tail"},
                        "a variant it hasn't got": {**roll, "variants": ["warp"]}, "a weight on a part": {**weight, "part": "left knee"},
                        "a variant with no drawing": {**roll, "variants": ["gyros-head"]}}.items():
            r.append(check(f"Measure refuses {what}", raises(lambda c=c: serve.save_body(testbots.FOLDER, json.dumps({"changes": [c]}), repo=root))))
    return r


def robots_files():
    """Every robot's robot.json, relative to the repository (the Robot list a test's copy needs)."""
    import robots
    return [os.path.relpath(os.path.join(robots.robot(n).dir, "robot.json"), REPO) for n in robots.names()]

def command_checks():
    """POST /api/command (proposal 0078): a command's bytes for one variant's channels, nothing written."""
    r = []
    ask = lambda **k: serve.command(json.dumps({"robot": testbots.FOLDER, "controller": "probe", **k}))   # noqa: E731

    def refused(**k):
        try:
            ask(**k)
            return False
        except ValueError:
            return True
    jog = ask(variant="current", do="jog", channel=9, value=120)
    r.append(check("a jog for a channel the variant has: its bytes, and the variant's channels",
                   jog["bytes"] == [74, 9, 120] and 9 in jog["channels"] and 15 in jog["channels"]))
    r.append(check("refused: the same channel on a variant without it (the grip's ch 9 on stock), an unknown do",
                   refused(variant="stock", do="jog", channel=9, value=120) and refused(variant="stock", do="dance")))
    mv = ask(variant="stock", do="move", move="pushup")
    r.append(check("a library move cut to the variant: pushup's ch 10 never sent to stock",
                   mv["frames"] and all(fr[i + 1] != 10 for fr in mv["frames"] for i in range(0, len(fr), 3))))
    r.append(check("the probe finding channels may reach one the variant hasn't got",
                   ask(variant="stock", do="jog", channel=10, value=100, probe=True)["bytes"] == [74, 10, 100]))
    alone = serve.command(json.dumps({"controller": "ssc32", "do": "ask", "what": "position", "channel": 3, "probe": True}))
    r.append(check("the probe on its own (no robot named) gets its bytes; without probe, a robot is needed",
                   alone["bytes"] == list(b"QP 3\r") and alone["channels"] == []
                   and refused_any(lambda: serve.command(json.dumps({"controller": "probe", "do": "jog", "channel": 2, "value": 100})))))
    alone = lambda **k: serve.command(json.dumps({"controller": "probe", "probe": True, **k}))["bytes"]   # noqa: E731
    r.append(check("a filmed check and its Next (RoboNova proposal 0116): & and the number, N and the step; a test robot with none in its program refuses one",
                   alone(do="check", value=2) == [38, 2] and alone(do="next", value=3) == [78, 3]
                   and refused(variant="current", do="check", value=1) and ask(variant="current", do="next", value=1)["bytes"] == [78, 1]))
    return r


def refused_any(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


def port_checks():
    """serve.py refuses a port another program is listening on (on Windows Python would otherwise share it)."""
    first = serve.make_server(0)
    port = first.server_address[1]
    try:
        try:
            serve.make_server(port).server_close()
            why = ""
        except OSError as e:
            why = str(e)
    finally:
        first.server_close()
    again = serve.make_server(port)
    again.server_close()
    return [check("a second server on a port in use is refused, saying what to do; the port is free again once the first closes",
                  "already in use" in why and f"serve.py {port + 1}" in why, why)]


def record_checks():
    """A stage record (proposal 0106), into a copy of the test RoboNova's variants: one that's sound is written
    into its notes on that stage, the rest of them kept; a key that isn't a record, or a wrong field, is refused and
    nothing is written."""
    r = []
    with tempfile.TemporaryDirectory() as root:
        rn = os.path.join(*testbots.FOLDER.split("/"))
        os.makedirs(os.path.join(root, rn), exist_ok=True)
        for f in ("robot.json", "Variants"):
            copy_in(os.path.join(REPO, rn, f), os.path.join(root, rn, f))
        for f in robots_files():
            to = os.path.join(root, f)
            if not os.path.exists(to):
                os.makedirs(os.path.dirname(to), exist_ok=True)
                shutil.copy(os.path.join(REPO, f), to)
        main = vfile(root, testbots.FOLDER).get("main", "stock")
        before_notes = vfile(root, testbots.FOLDER)["variants"][main].get("notes", {})
        stop = {"date": "2026-12-03 14:02", "how": "ALL OFF button", "sent": "the stop letter", "all_limp": True}

        def refused(text):
            was = vtext(root, testbots.FOLDER)
            try:
                serve.save_stage_record(testbots.FOLDER, main, text, repo=root)
            except ValueError:
                return vtext(root, testbots.FOLDER) == was
            return False
        r.append(check("a stage record with a key that isn't one, a wrong field or no such stage is refused, nothing written",
                       refused('{"stage": "talks", "key": "status", "value": "robot-tested"}')
                       and refused(json.dumps({"stage": "talks", "key": "stop", "value": {**stop, "all_limp": "yes"}}))
                       and refused(json.dumps({"stage": "nostage", "key": "stop", "value": stop}))))
        serve.save_stage_record(testbots.FOLDER, main, json.dumps({"stage": "talks", "key": "stop", "value": stop}), repo=root)
        after = vfile(root, testbots.FOLDER)["variants"][main]["notes"]
        r.append(check("...a sound one is written into the stage's notes, the other notes as they were, no status given",
                       after.get("talks", {}).get("stop") == stop and "status" not in after["talks"]
                       and {k: v for k, v in after.items() if k != "talks"} == {k: v for k, v in before_notes.items() if k != "talks"}))
        # a run record (proposal 0117): what was run on a stage, when, how it went; checked like any record
        run = {"date": "2026-12-05", "status": "robot-tested", "note": "it danced to the end", "how": "the Control Room"}
        r.append(check("a run record without its date, or with a status that isn't one of the project's, is refused",
                       refused(json.dumps({"stage": "dance", "key": "run", "value": {"status": "robot-tested"}}))
                       and refused(json.dumps({"stage": "dance", "key": "run", "value": {**run, "status": "done"}}))))
        serve.save_stage_record(testbots.FOLDER, main, json.dumps({"stage": "dance", "key": "run", "value": run}), repo=root)
        r.append(check("...a sound one is written; Dance (it leaves nothing) is then robot-tested from it, worked out",
                       vfile(root, testbots.FOLDER)["variants"][main]["notes"]["dance"]["run"] == run
                       and serve.robots_module.stage_status(next(x for x in serve.robots_module.stages() if x["key"] == "dance"),
                                                            vfile(root, testbots.FOLDER)["variants"][main]["notes"]["dance"]) == ("robot-tested", "2026-12-05")))

        # proposal 0107: the probe's findings saved, and a stage that marks itself from its records
        findings = {"about": "x", "robot": "T", "saved": "2026-12-03T14:02:00Z", "channels": [{"ch": 2, "found": True, "pos": 140}], "ad": [{"port": 3, "last": 61}]}
        where = serve.save_probe_findings(testbots.FOLDER, main, json.dumps(findings), repo=root)
        r.append(check("the probe's findings are written to the robot's Media/Probe/, by variant",
                       where == f"{testbots.FOLDER}/Media/Probe/{main}-findings.json" and serve.save_probe_findings(testbots.FOLDER, "", json.dumps(findings), repo=root) == where and json.load(open(os.path.join(root, where), encoding="utf-8")) == findings, where))
        r.append(check("...findings that aren't findings, or for no such robot, are refused",
                       refused_any(lambda: serve.save_probe_findings(testbots.FOLDER, main, '{"channels": 3}', repo=root))
                       and refused_any(lambda: serve.save_probe_findings("Humanoid/Nobody", main, json.dumps(findings), repo=root))))
        # the probe's debug log (the maintainer, 2026-12-10): by date, time, kind and variant, out of git
        import datetime
        at = datetime.datetime(2026, 12, 10, 14, 2, 5)
        logged = serve.save_probe_log(testbots.FOLDER, main, "power-ramp", "line 1\nline 2\n", repo=root, now=at)
        r.append(check("a debug log from the probe is written to Media/Probe/Logs/<date>/<time>-<kind>-<variant>.log; a kind that isn't a word, or no such robot, refused",
                       logged == f"{testbots.FOLDER}/Media/Probe/Logs/2026-12-10/140205-power-ramp-{main}.log" and open(os.path.join(root, logged), encoding="utf-8").read() == "line 1\nline 2\n"
                       and refused_any(lambda: serve.save_probe_log(testbots.FOLDER, main, "../x", "y", repo=root))
                       and refused_any(lambda: serve.save_probe_log("Humanoid/Nobody", main, "power-ramp", "y", repo=root)), logged))
        talker = next((v for v in vfile(root, testbots.FOLDER)["variants"] if serve.robots_module.robot(testbots.FOLDER).talks_back(v)[0]), None)
        if talker is None:
            r.append(check("the test robot has a variant that talks back (for the stage whose records make it robot-tested)", False))
            return r
        servos = {"date": "2026-12-03 14:03", "found": [0], "missing": [], "extra": []}
        nudge = {"date": "2026-12-03 14:05", "by": 5, "moved": ["a"], "failed": [], "unconfirmed": []}
        sensors = {"date": "2026-12-03 14:06", "read": [], "missing": []}
        put = lambda key, value: serve.save_stage_record(testbots.FOLDER, talker, json.dumps({"stage": "language", "key": key, "value": value}), repo=root)   # noqa: E731
        lang = next(x for x in serve.robots_module.stages() if x["key"] == "language")
        signed = {"parts": {"knee": {"type": "servo", "channel": 0}}, "measured": {"channels": "probe, 2026-12-03"}}
        status = lambda: serve.robots_module.stage_status(lang, vfile(root, testbots.FOLDER)["variants"][talker]["notes"].get("language", {}), signed)   # noqa: E731
        link = {"date": "2026-12-03 14:01", "minutes": 5, "sent": 300, "answered": 300, "round_trip_ms": {"median": 40, "p95": 80, "max": 200}, "dropouts": 0,
                "link": "a wireless link"}
        put("stop", stop), put("link", link), put("servos", servos), put("sensors", sensors), put("nudge", {**nudge, "unconfirmed": ["a"]})
        put("layout", {"date": "2026-12-03 14:03", "name": "T pose, on its front", "tolerance": 20, "off": []})
        r.append(check("stage 2 over the link isn't robot-tested while one record isn't good (a joint not confirmed): no route marks it (/api/stage-done is gone)",
                       status()[0] != "robot-tested" and "/api/stage-done" not in serve.POST_ROUTES and not hasattr(serve, "mark_stage_done")))
        put("nudge", nudge)
        note = vfile(root, testbots.FOLDER)["variants"][talker]["notes"]["language"]
        r.append(check("...with every record good and its drawing signed off it's robot-tested, worked out, dated by the latest record; its records kept, no status written",
                       status() == ("robot-tested", "2026-12-03") and note.get("nudge") == nudge and note.get("stop") == stop and "status" not in note))
    return r


def main():
    r = port_checks()
    with tempfile.TemporaryDirectory() as root:
        for rel in serve.KINDS.values():
            shutil.copytree(os.path.join(REPO, rel), os.path.join(root, rel))
        sys.path.insert(0, os.path.join(REPO, "Software"))
        import robots
        for n in robots.names():                       # each robot folder's robot.json, profile and wiring
            rb = robots.robot(n)
            own = [f for f in (serve.body_module.own_file(rb, v) for v in rb.variants() if v != "stock") if f]   # each variant's own drawing
            for f in [os.path.join(rb.dir, "robot.json")] + [rb.path(k) for k in ("profile", "wiring", "variants", "body") if rb.has(k)] + own:
                copy_in(f, os.path.join(root, os.path.relpath(f, REPO)))
        arena = open(os.path.join(REPO, serve.KINDS["arenas"], "arena_e.json"), encoding="utf-8").read()
        d = jsonc.loads(arena)
        d["name"] = "My course"
        where = serve.save_config("arenas", "my-course.json", json.dumps(d), repo=root)
        saved = json.load(open(os.path.join(root, where), encoding="utf-8"))
        index = json.load(open(os.path.join(root, serve.KINDS["arenas"], "index.json"), encoding="utf-8"))
        r.append(check("saves a new arena and lists it in index.json",
                       saved["name"] == "My course" and any(i["file"] == "my-course.json" for i in index["files"]), where))
        d["name"] = "My course, v2"
        serve.save_config("arenas", "my-course.json", json.dumps(d), repo=root)
        index = json.load(open(os.path.join(root, serve.KINDS["arenas"], "index.json"), encoding="utf-8"))
        r.append(check("saving again updates the entry, no duplicate",
                       [i["name"] for i in index["files"] if i["file"] == "my-course.json"] == ["My course, v2"]))
        r.append(check("refuses another folder", refused("roboBasic", "x.json", arena, root=root)))
        r.append(check("refuses path tricks in the name", refused("arenas", "../../evil.json", arena, root=root)))
        r.append(check("refuses non-JSON names", refused("arenas", "x.bas", arena, root=root)))
        r.append(check("refuses overwriting index.json", refused("arenas", "index.json", arena, root=root)))
        r.append(check("refuses broken JSON", refused("arenas", "y.json", "{nope", root=root)))
        r.append(check("refuses JSON without a name", refused("robots", "z.json", "[1, 2]", root=root)))
        # a robot's wiring: to the file its robot.json names; checked first
        wiring = {"servos": {"steering": 5, "drive motor": 6}, "sensors": {"front distance sensor": 2}}
        where = serve.save_wiring("test-car.json", json.dumps(wiring), repo=root)
        car_body = json.load(open(os.path.join(root, *testbots.KINDS["car"].split("/"), "body.json"), encoding="utf-8"))["parts"]
        r.append(check("an example's wiring is saved into its drawing (proposal 0105), and its wiring.json made from it again",
                       where == testbots.KINDS["car"] + "/wiring.json" and car_body["steering"]["channel"] == 5
                       and car_body["back distance sensor"]["port"] is None
                       and json.load(open(os.path.join(root, where), encoding="utf-8"))["servos"]["steering"] == 5
                       and "back distance sensor" not in json.load(open(os.path.join(root, where), encoding="utf-8"))["sensors"], where))

        def wiring_refused(profile, w):
            try:
                serve.save_wiring(profile, w if isinstance(w, str) else json.dumps(w), repo=root)
                return False
            except ValueError:
                return True
        r.append(check("refuses wiring with a channel used twice, out of range, or not a number",
                       wiring_refused("test-car.json", {"servos": {"a": 1, "b": 1}})
                       and wiring_refused("test-car.json", {"servos": {"a": 40}})
                       and wiring_refused("test-car.json", {"sensors": {"a": "2"}})
                       and wiring_refused("test-car.json", "{nope")))
        r.append(check("refuses wiring for a profile that isn't in the project", wiring_refused("nobody.json", wiring)))
        r.append(check("refuses wiring a part that isn't on the drawing (draw it first)", wiring_refused("test-car.json", {"servos": {"tail rotor": 7}})))
        # a profile of your own (no robot folder): kept in robots/, the generated list written again
        idx_path = os.path.join(root, serve.KINDS["robots"], "index.json")
        mine = jsonc.load(os.path.join(REPO, *testbots.KINDS["car"].split("/"), "car-example.json"))
        mine["name"] = "My car"
        where = serve.save_config("robots", "my-car.json", json.dumps(mine), repo=root)
        idx = json.load(open(idx_path, encoding="utf-8"))
        r.append(check("a new profile of your own is saved in robots/ and listed",
                       where == "Software/Mapping/robots/my-car.json"
                       and {"file": "my-car.json", "name": "My car"} in idx["files"], where))
        where = serve.save_wiring("my-car.json", json.dumps(wiring), repo=root)
        idx = json.load(open(idx_path, encoding="utf-8"))
        r.append(check("...its wiring goes in robots/wiring/ and the list names it",
                       where == "Software/Mapping/robots/wiring/my-car.json"
                       and next(e for e in idx["files"] if e["file"] == "my-car.json").get("wiring") == "wiring/my-car.json"))
        r.append(check("...and the list is what profiles.py makes", serve.profiles.index_current(root)))
        wirings = [robots.robot(n).path("wiring") for n in robots.names() if robots.robot(n).has("wiring")]
        r.append(check("serve.py and outlines.js check wiring the same way (every wiring file passes)",
                       len(wirings) >= 4 and all(not serve.check_wiring(json.load(open(w, encoding="utf-8"))) for w in wirings),
                       f"{len(wirings)} files"))
        # a robot's own profile and wiring live in its folder, where its robot.json says: saved there
        rn = os.path.join(root, *testbots.FOLDER.split("/"))
        nova_now = json.load(open(os.path.join(rn, "wiring.json"), encoding="utf-8"))
        nova_w = {"servos": {**nova_now["servos"], "left grip": 10}, "sensors": nova_now["sensors"]}   # its left grip moved to ch 10
        where = serve.save_wiring("testnova.json", json.dumps(nova_w), repo=root)
        cur = json.load(open(os.path.join(rn, "Variants", "Current", "body.json"), encoding="utf-8"))["parts"]
        r.append(check("a robot's wiring goes into its main variant's own drawing, and the file its robot.json names is made again",
                       where == testbots.FOLDER + "/wiring.json" and cur["left grip"]["channel"] == 10
                       and json.load(open(os.path.join(root, where), encoding="utf-8"))["servos"] == nova_w["servos"], where))
        rbj = jsonc.load(os.path.join(rn, "robot.json"))
        del rbj["paths"]["wiring"]
        json.dump(rbj, open(os.path.join(rn, "robot.json"), "w", encoding="utf-8"))
        r.append(check("...and refused if its robot.json names none (robot.json is never rewritten)",
                       wiring_refused("testnova.json", wiring)))
        shutil.copy(os.path.join(REPO, *testbots.FOLDER.split("/"), "robot.json"), rn)
        prof = jsonc.load(os.path.join(rn, "profile.json"))
        prof["about"] = "edited in the test"
        where = serve.save_config("robots", "testnova.json", json.dumps(prof), repo=root)
        r.append(check("a robot's own profile is saved in its folder, not the shared one",
                       where == testbots.FOLDER + "/profile.json"
                       and json.load(open(os.path.join(rn, "profile.json"), encoding="utf-8"))["about"] == "edited in the test"
                       and not os.path.exists(os.path.join(root, serve.KINDS["robots"], "testnova.json")), where))
        rbj = jsonc.load(os.path.join(rn, "robot.json"))
        rbj["paths"]["profile"] = "../../../../outside.json"  # a robot.json pointing out of the repository
        json.dump(rbj, open(os.path.join(rn, "robot.json"), "w", encoding="utf-8"))
        r.append(check("refuses a robot.json whose profile is outside the repository",
                       refused("robots", "testnova.json", json.dumps(prof), root=root)))
        # a variant's notes, edited in the robot's ✎ dialog: checked, written into its variant.json (proposal 0115),
        # the other variants, the about and the opening comments kept
        arm = testbots.KINDS["arm"]
        stock_file = os.path.join(root, *arm.split("/"), "Variants", "Stock", "variant.json")
        before, b = open(stock_file, encoding="utf-8").read(), vfile(root, arm)
        st = dict(b["variants"]["stock"]["notes"])
        st["bringup"] = {**st.get("bringup", {}), "run": {"date": "2026-12-01", "status": "robot-tested", "how": "a test"}}
        where = serve.save_stages(arm, json.dumps({"variant": "stock", "notes": st}), repo=root)
        after, a = open(stock_file, encoding="utf-8").read(), vfile(root, arm)
        r.append(check("a variant's notes are saved in its variant.json (Variants/Stock/); the rest kept",
                       where == arm + "/Variants/Stock/variant.json" and a["variants"]["stock"]["notes"]["bringup"]["run"]["date"] == "2026-12-01"
                       and after.startswith(before.split("{", 1)[0]) and a["about"] == b["about"]
                       and {k: v for k, v in a["variants"].items() if k != "stock"} == {k: v for k, v in b["variants"].items() if k != "stock"}, where))
        try:
            serve.save_stages(testbots.KINDS["arm"], json.dumps({"variant": "warp", "notes": {}}), repo=root)
            r.append(check("refuses a variant the robot hasn't got", False))
        except ValueError:
            r.append(check("refuses a variant the robot hasn't got", True))
        # a new variant (its project page's ＋ New variant): checked, what it redoes said, then written
        new = {"id": "two-sonars", "name": "Two sonars", "from": "stock",
               "addons": [{"addon": "distance", "settings": {"sensors": [{"direction_deg": 30}]}}]}   # one: the test arm is light (two would be over 5%)
        dry = serve.save_variant(testbots.KINDS["arm"], json.dumps(new), repo=root, dry=True)
        r.append(check("a new variant, checked first: what it redoes, nothing written",
                       dry["written"] == "" and (dry["variant"]["redo"] == "all" or "map" in dry["variant"]["redo_stages"])   # the light test arm: any sensor is a big change
                       and "two-sonars" not in vfile(root, arm)["variants"]
                       and not os.path.exists(os.path.join(root, *arm.split("/"), "Variants", "Two-Sonars")), str(dry)))
        out = serve.save_variant(testbots.KINDS["arm"], json.dumps(new), repo=root)
        saved = vfile(root, arm)["variants"]
        r.append(check("...then written into a folder of its own (Variants/Two-Sonars/), made from the one it names, no notes of its own yet",
                       out["written"] == arm + "/Variants/Two-Sonars/variant.json" and saved["two-sonars"]["from"] == "stock"
                       and saved["two-sonars"]["notes"] == {} and "stock" in saved and list(saved)[-1] == "two-sonars", out["written"]))

        try:                                             # its How it talks card's pick (proposal 0080, D5): checked like the rest
            serve.save_variant(testbots.KINDS["arm"], json.dumps({"sign": "beeps"}), repo=root, dry=True, edit="two-sonars")
            why = ""
        except ValueError as e:
            why = str(e)
        r.append(check("a variant's sign is saved through the same check: one it hasn't got (no buzzer) is refused",
                       "isn't one it has" in why, why))

        # a gamepad's choices (proposal 0100): checked, ALL OFF never also a move; saved only where robot.json names a file
        ok = {"up": "W", "down": "S", "left": "A", "right": "D", "buttons": {"4": "Q"}, "allOff": 11}
        r.append(check("a pad's choices: sound ones pass; ALL OFF given a move, a bad button or no ALL OFF refused",
                       serve.gamepad_problems(ok) == [] and bool(serve.gamepad_problems({**ok, "buttons": {"11": "X"}}))
                       and bool(serve.gamepad_problems({**ok, "buttons": {"x": "Q"}})) and bool(serve.gamepad_problems({"up": "W"}))))
        try:
            serve.save_gamepad(testbots.KINDS["arm"], "any", json.dumps(ok), repo=root)
            why = ""
        except ValueError as e:
            why = str(e)
        r.append(check("...and not saved for a robot whose robot.json names no gamepad file", "names no gamepad file" in why, why))
        r.append(check("the RoboNova's gamepad file, named by its robot.json", serve.gamepad(testbots.FOLDER)["file"] == testbots.FOLDER + "/gamepad.json"))

        def variant_refused(body):
            try:
                serve.save_variant(testbots.KINDS["arm"], json.dumps(body), repo=root, dry=True)
                return False
            except ValueError:
                return True
        r.append(check("refuses a new variant with an id it has, from one it hasn't, an add-on that isn't there, or too many sensors",
                       variant_refused({**new}) and variant_refused({**new, "id": "x", "from": "warp"})
                       and variant_refused({**new, "id": "y", "addons": [{"addon": "warp-drive"}]})
                       and variant_refused({**new, "id": "z", "addons": [{"addon": "distance", "settings": {"sensors": [{}] * 9}}]})))
        # a variant changed (proposal 0052): its name, about and add-ons; its id, from and notes kept
        saved["two-sonars"]["notes"] = {"bringup": {"run": {"status": "PC-tested"}}}
        serve.robots_module.Robot.at(arm, root).save_file({**vfile(root, arm), "variants": saved})
        one = [{"addon": "distance", "settings": {"sensors": [{"direction_deg": 0}]}}]
        out = serve.save_variant(testbots.KINDS["arm"], json.dumps({"name": "One sonar", "about": "", "addons": one}), repo=root, edit="two-sonars")
        v = vfile(root, arm)["variants"]["two-sonars"]
        r.append(check("a variant changed: its name and add-ons; its id, what it came from and its notes kept",
                       out["written"] and v["name"] == "One sonar" and v["addons"] == one and v["from"] == "stock"
                       and v["notes"] == {"bringup": {"run": {"status": "PC-tested"}}} and "about" not in v, str(v)))
        r.append(check("...stock's add-ons can change too (proposal 0087; 0080's D3: the dialog warns and queues the reruns); a variant it hasn't got is refused",
                       not variant_refused_edit(root, "stock", {"addons": one}) and variant_refused_edit(root, "warp", {"name": "x"})
                       and not variant_refused_edit(root, "stock", {"name": "Stock, as built"})))
        r.append(check("make a variant main, written into its robot.json (\"variants\" \"main\"); not one it hasn't got",
                       serve.set_main(testbots.KINDS["arm"], "two-sonars", repo=root) == arm + "/robot.json"
                       and vfile(root, arm)["main"] == "two-sonars"
                       and raises(lambda: serve.set_main(testbots.KINDS["arm"], "warp", repo=root))))
        serve.set_main(testbots.KINDS["arm"], "stock", repo=root)
        # out of the Roost and back (roost.json; nothing deleted)
        before = vtext(root, arm)
        serve.roost_post({"robot": testbots.KINDS["arm"], "variant": "two-sonars", "removed": True}, repo=root)
        serve.roost_post({"robot": testbots.KINDS["arm"], "removed": True}, repo=root)
        rst = jsonc.loads(open(os.path.join(root, "roost.json"), encoding="utf-8").read())
        r.append(check("a variant and a robot taken out of the Roost: listed in roost.json, its variants untouched",
                       "two-sonars" in rst["variants_removed"][testbots.KINDS["arm"]] and testbots.KINDS["arm"] in rst["robots_removed"]
                       and vtext(root, arm) == before, str(rst)))
        r.append(check("...a variant out of the Roost can't be made main; stock can't be taken out",
                       raises(lambda: serve.set_main(testbots.KINDS["arm"], "two-sonars", repo=root))
                       and raises(lambda: serve.roost_post({"robot": testbots.KINDS["arm"], "variant": "stock", "removed": True}, repo=root))
                       and raises(lambda: serve.roost_post({"robot": testbots.KINDS["arm"]}, repo=root))))
        serve.roost_post({"robot": testbots.KINDS["arm"], "variant": "two-sonars", "removed": False}, repo=root)
        serve.roost_post({"robot": testbots.KINDS["arm"], "removed": False}, repo=root)
        rst = jsonc.loads(open(os.path.join(root, "roost.json"), encoding="utf-8").read())
        r.append(check("...and put back", rst["robots_removed"] == {} and rst["variants_removed"] == {}, str(rst)))
        page = serve.robot_summary(testbots.FOLDER)
        got = serve.GET_ROUTES["/api/robot/variants"](None, {"name": testbots.FOLDER})
        r.append(check("/api/robot/variants: a robot's variants as one file, made from its folders (proposal 0115)",
                       got[0] == 200 and got[1] == serve.robots_module.robot(testbots.FOLDER).file()
                       and list(got[1]["variants"]) == ["stock", "current", "gyros-head"] and raises(lambda: serve.robot_variants("Humanoid/Nobody"))))
        code, greyed = serve.get_greyed(None, {})
        cd = {v: serve.robot_summary(testbots.FOLDER, v)["can_do"] for v in ("stock", "current", "gyros-head")}
        r.append(check("What it can do (proposal 0080, E7): Current senses distance on AD3 (read by its programs), told by its link and the "
                       "remote; Stock senses nothing and is told by the remote alone",
                       any(s["give"] == "distance" and s["pin"] == "AD3" and s["read"] for s in cd["current"]["senses"])
                       and cd["current"]["told_by"] == ["its link", "the IR remote"] and cd["current"]["commands"] > 0
                       and cd["stock"]["senses"] == [] and cd["stock"]["told_by"] == ["the IR remote"], str(cd["stock"])))
        r.append(check("...gyros-head's compass is sensed but not read by its programs, and the card says why",
                       any(s["give"] == "heading" and s["read"] is False for s in cd["gyros-head"]["senses"])
                       and any("heading" in w for w in cd["gyros-head"]["left_out"])))
        r.append(check("...and which of its programs each runs: Current's Mapping-Robot has all it needs",
                       any(p["name"] == "Mapping-Robot" and not p["missing"] for p in cd["current"]["programs"])))
        r.append(check("GET /api/greyed: each robot's stages its main variant can't do, saying what each needs (proposal 0093)",
                       code == 200 and testbots.FOLDER in greyed and all(isinstance(w, str) and w.startswith("needs ") for g in greyed.values() for w in g.values())
                       and set(greyed[testbots.FOLDER]) == {st["key"] for st in page["steps"] if st.get("cant")}, str(greyed.get(testbots.FOLDER))))
        r.append(check("a robot's project page: its variants, and 18 steps each with its actions",
                       "stock" in page["variants"] and len(page["steps"]) == 18 and all(st["actions"] for st in page["steps"])
                       and not any(v["part_not_chosen"] for v in page["variants"].values())))
        r.append(check("...each variant with where it's now, whether it's out of the Roost and why it can't be",
                       all("now" in v and "removed" in v and "cant" in v for v in page["variants"].values())
                       and page["variants"]["stock"]["cant"] != "" and page["removed"] == ""))
        # the fit (GET /api/variant/fit, proposal 0087 step D1): a variant's budget, problems and what it redoes
        rn1 = testbots.FOLDER
        fit = serve.variant_fit(rn1, "current")
        r.append(check("the fit of a variant that fits: uart 1 of 1, no problems, what it redoes said",
                       fit["used"]["ports"].get("uart") == 1 and fit["have"]["ports"]["uart"] == 1 and fit["problems"] == []
                       and fit["redo"] in ("all", "some") and fit["variant"] == "current" and "why" in fit, str(fit["problems"])))
        two = [{"addon": "bluetooth"}, {"addon": "bluetooth"}]
        over = serve.variant_fit(rn1, "current", two)
        r.append(check("...as it would be, asked before saving: two Bluetooth modules are over its one uart, the problems say so",
                       over["used"]["ports"]["uart"] == 2 and any("uart" in p for p in over["problems"]), str(over["problems"]))
                 and check("...and asking writes nothing, the variant's own fit unchanged",
                           serve.variant_fit(rn1, "current")["problems"] == [] and fit["used"] == serve.variant_fit(rn1, "current")["used"]))
        code, body = serve.get_variant_fit(None, {"robot": rn1, "variant": "current", "addons": json.dumps(two)})
        r.append(check("the route: the same answer from the query", code == 200 and body["problems"] == over["problems"]
                       and serve.variant_fit(rn1)["variant"] == page["main"]))
        r.append(check("...refused for a variant or add-on it hasn't got, or addons that aren't JSON",
                       raises(lambda: serve.variant_fit(rn1, "warp")) and raises(lambda: serve.variant_fit(rn1, "current", [{"addon": "warp-drive"}]))
                       and raises(lambda: serve.get_variant_fit(None, {"robot": rn1, "addons": "{"}))
                       and raises(lambda: serve.variant_fit("Nowhere/Nothing"))))

        def stages_refused(robot, notes):
            try:
                serve.save_stages(robot, json.dumps({"notes": notes}), repo=root)
                return False
            except ValueError:
                return True
        r.append(check("refuses notes on a stage that isn't there, a status written into a note (it's worked out: Decision 0056), a robot-tested run without a date, or not a set of notes",
                       stages_refused(testbots.KINDS["arm"], {"flying": {"how": "x"}})
                       and stages_refused(testbots.KINDS["arm"], {"zero": {"status": "robot-tested", "date": "2026-12-01"}})
                       and stages_refused(testbots.KINDS["arm"], {"zero": {"run": {"status": "robot-tested"}}})
                       and stages_refused(testbots.KINDS["arm"], [])))
        r.append(check("refuses a robot that isn't there", stages_refused("Arm/../../evil", st)))
        import io
        vids = os.path.join(root, "videos")

        def vid_refused(name, data=b"abc"):
            try:
                serve.save_video(name, io.BytesIO(data), len(data), folder=vids)
                return False
            except ValueError:
                return True
        serve.save_video("clip-1.webm", io.BytesIO(b"abc"), 3, folder=vids)
        with open(os.path.join(vids, "clip-1.webm"), "rb") as f:
            r.append(check("a recording from the simulation player is saved", f.read() == b"abc"))
        r.append(check("recordings: only .mp4 or .webm, no path tricks, not empty",
                       vid_refused("x.exe") and vid_refused("../x.mp4") and vid_refused("a/b.mp4") and vid_refused("x.mp4", b"")))
    # the Experiments page's + New (proposal 0079): just the options, queued, never run, nothing written
    with tempfile.TemporaryDirectory() as tmp:
        b = serve.batch
        real = (b.EXPERIMENTS, b.QUEUE, b.RESULTS)
        b.EXPERIMENTS, b.QUEUE = os.path.join(tmp, "experiments"), os.path.join(tmp, "queue.json")
        b.RESULTS = os.path.join(tmp, "results")   # no real arena table: they name the real robots (proposal 0099)
        os.makedirs(b.EXPERIMENTS)
        try:
            testbots.use()                       # (proposal 0089)
            opts = {"arenas": ["arena_e"], "variants": ["testnova/stock"], "modes": ["map"], "seeds": 2, "max_moves": 100}
            msg = serve.schedule_options(json.dumps({**opts, "name": "ignored", "about": "ignored"}), note="just ticks")
            q = b.queue()
            r.append(check("+ New's options (each robot with one of its variants) are queued with no name, by their summary, and nothing written",
                           len(q) == 1 and q[0]["kind"] == "spec" and q[0]["runs"] == 2
                           and q[0]["spec"]["variants"] == [{"robot": "testnova", "variant": "stock"}]
                           and q[0]["experiment"] == b.summary(q[0]["spec"]) and q[0]["note"] == "just ticks" and q[0]["by"] == "you"
                           and os.listdir(b.EXPERIMENTS) == [], msg))
            wrong = []
            for why, bad in (("nothing ticked", {**opts, "variants": []}), ("unknown arena", {**opts, "arenas": ["nowhere"]}),
                             ("another robot's variant", {**opts, "variants": ["spider/good"]}),
                             ("0 times", {**opts, "seeds": 0}), ("text times", {**opts, "seeds": "30"}),
                             ("too many runs", {**opts, "seeds": 200, "variants": [o["key"] for o in b.options()["variants"]],
                                                "arenas": [o["key"] for o in b.options()["arenas"]], "modes": ["map", "route", "find"]}),
                             ("a list", [1])):
                try:
                    serve.schedule_options(json.dumps(bad))
                    wrong.append(why)
                except ValueError:
                    pass
            r.append(check("options the form couldn't send are refused, and nothing queued for them",
                           not wrong and len(b.queue()) == 1, ", ".join(wrong)))
            msg = serve.schedule_everything()
            q = b.queue()[1:]
            modelled = [v for v in b.options()["variants"] if v["physics"]["state"] != "refused"]
            r.append(check("+ Everything queues every robot's every variant the physics check doesn't refuse as one set of options, at 30 "
                           "seeds, written nowhere, any move check it needs first (proposal 0089)",
                           [i["kind"] for i in q][-1] == "spec" and all(i["kind"] == "moves" for i in q[:-1])
                           and q[-1]["spec"]["seeds"] == 30 and len(q[-1]["spec"]["variants"]) == len(modelled)
                           and os.listdir(b.EXPERIMENTS) == [], msg))
            st = serve.batch_state()
            r.append(check("the page is told every option (arenas, robots, modes, each robot's variants)",
                           all(st["options"][k] for k in ("arenas", "robots", "modes", "variants"))))
            r.append(check("nothing started: the page isn't told it's starting", st["status"]["starting"] is False))
            class Alive:                         # a runner that has started but not written its status yet
                def poll(self):
                    return None
            was = serve._runner, serve._runner_started
            serve._runner, serve._runner_started = Alive(), time.time() + 60
            try:
                st = serve.batch_state()
                r.append(check("just after Start, before the runner writes its status, the page is told it's starting",
                               st["status"]["starting"] is True and not st["status"].get("running")))
            finally:
                serve._runner, serve._runner_started = was
        finally:
            b.EXPERIMENTS, b.QUEUE, b.RESULTS = real
    m = serve.machine.snapshot()
    r.append(check("the Machine page gets the cores, the processor, memory, graphics cards and the simulation",
                   m["cores"] == os.cpu_count() and (m["cpu"] is None or 0 <= m["cpu"] <= 100)
                   and set(m["memory"]) == {"total_gb", "used_gb"} and isinstance(m["gpus"], list)
                   and m["simulation"]["workers"] >= 1 and isinstance(m["simulation"]["recent"], list)))
    r.append(check("a status saying running with no runner left is shown as stopped",
                   serve.machine.simulation(alive=False)["running"] is False))
    r += body_checks()
    r += api_checks()
    r += command_checks()
    r += addrobot_checks()
    r += addaddon_checks()
    r += drawing_checks()
    r += record_checks()
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


def drawing_checks():
    """A variant's whole drawing saved from the editor (POST /api/body?whole=1, proposal 0049): into a copy
    of the RoboNova's files. Unchanged, it writes the file as it was; a change is said and written; one that
    would break its wiring (a channel the main variant's wiring.json doesn't have) is refused, nothing written."""
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import robots
    r = []
    rb = robots.robot(testbots.FOLDER)
    with tempfile.TemporaryDirectory() as root:
        for f in ["robot.json", rb.data["paths"]["variants"], rb.data["paths"]["body"],
                  rb.data["paths"]["wiring"], rb.data["paths"]["joint_map"]]:
            copy_in(os.path.join(rb.dir, *f.split("/")), os.path.join(root, *testbots.FOLDER.split("/"), *f.split("/")))
        shutil.copytree(os.path.join(rb.dir, "Addons"), os.path.join(root, *testbots.FOLDER.split("/"), "Addons"))   # composed drawings use them
        cur = os.path.join(root, *testbots.FOLDER.split("/"), "Variants", "Current", "body.json")
        before = open(cur, "rb").read()
        drawing = json.loads(before)
        out = serve.save_drawing(testbots.FOLDER, json.dumps({"variant": "current", "drawing": drawing}), repo=root)
        r.append(check("a drawing saved unchanged: nothing said to change, the file as it was",
                       open(cur, "rb").read() == before and not out["added"] and not out["changed"] and not out["gone"], str(out)))
        drift = json.loads(before)
        drift["parts"]["left elbow"]["range_deg"] = [-30, 60]                  # a part stock has too: drifted
        try:
            serve.save_drawing(testbots.FOLDER, json.dumps({"variant": "current", "drawing": drift}), repo=root, dry=True)
            said = ""
        except ValueError as e:
            said = str(e)
        r.append(check("a part stock has too, changed only here: refused as drift, naming it", "left elbow's range_deg" in said, said[:200]))
        drawing["parts"]["left grip"]["range_deg"] = [-30, 60]                 # its add-on's own part
        dry = serve.save_drawing(testbots.FOLDER, json.dumps({"variant": "current", "drawing": drawing}), repo=root, dry=True)
        r.append(check("... a range changed, dry: said (the part and the field), nothing written",
                       dry["changed"] == {"left grip": ["range_deg"]} and not dry["written"] and open(cur, "rb").read() == before, str(dry)))
        serve.save_drawing(testbots.FOLDER, json.dumps({"variant": "current", "drawing": drawing}), repo=root)
        r.append(check("... and saved: the new range there, one part to a line, the rest of the file the same",
                       json.load(open(cur, encoding="utf-8"))["parts"]["left grip"]["range_deg"] == [-30, 60]
                       and len(open(cur, "rb").read().splitlines()) == len(before.splitlines())))
        now = open(cur, "rb").read()
        drawing["parts"]["left elbow"]["channel"] = 30
        r.append(check("a channel that disagrees with stock's drawing and the joint map: refused, nothing written (its wiring.json follows the drawing: proposal 0105)",
                       raises(lambda: serve.save_drawing(testbots.FOLDER, json.dumps({"variant": "current", "drawing": drawing}), repo=root))
                       and open(cur, "rb").read() == now))
    return r


def addrobot_checks():
    """POST /api/addrobot (the Add a robot page, proposal 0049): a check writes nothing and lists the files;
    a create writes exactly them; a second of the same name is refused, writing nothing. In a temporary
    copy (test_addrobot.py's: the stages, the add-ons and the demo robots), never the project."""
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import test_addrobot
    r = []
    root = test_addrobot.make_root()

    def files():
        return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)
    try:
        answers = json.dumps({"kind": "humanoid", "name": "Page Test Biped", "from": "Humanoid/Example-Humanoid", "variant": "stock"})   # the demo place in the test's copy (a test robot there)
        before = files()
        chk = serve.add_robot(answers, repo=root, check=True)
        r.append(check("Add a robot's check: nothing written, the folder and the files it would write",
                       before == files() and chk["problems"] == [] and chk["folder"] == "Humanoid/Page-Test-Biped"
                       and "Humanoid/Page-Test-Biped/robot.json" in chk["files"], str(chk)[:300]))
        out = serve.add_robot(answers, repo=root)
        r.append(check("Add a robot: writes the folder, every file the check listed",
                       set(chk["files"]) <= set(out["files"]) and all(os.path.isfile(os.path.join(root, f)) for f in out["files"]),
                       str(sorted(set(chk["files"]) - set(out["files"])))))
        again = serve.add_robot(answers, repo=root, check=True)
        r.append(check("... the same name again: its check names the clash", any("robot.json" in p for p in again["problems"]),
                       str(again["problems"])))
        r.append(check("... and creating it is refused", raises(lambda: serve.add_robot(answers, repo=root))))
        drawn = json.load(open(os.path.join(root, "Humanoid", "Example-Humanoid", "body.json"), encoding="utf-8"))   # the demo place in the test's copy
        drawn["parts"]["left knee"]["channel"] = 30                        # the page's step 2: a channel changed
        drawn["parts"]["new sensor"] = {"type": "sensor", "parent": "torso", "port": None, "points": "forward", "length_mm": 10,
                                        "at": {v: [220, 140] for v in drawn.get("views", {"main": 1})}}
        serve.add_robot(json.dumps({"kind": "humanoid", "name": "Drawn Biped", "body": drawn}), repo=root)
        made = json.load(open(os.path.join(root, "Humanoid", "Drawn-Biped", "body.json"), encoding="utf-8"))
        r.append(check("Add a robot with its drawing changed on the page: written as drawn (the channel, the added part)",
                       made["parts"]["left knee"]["channel"] == 30 and "new sensor" in made["parts"]))
        none = serve.add_robot(json.dumps({"kind": "humanoid"}), repo=root, check=True)
        r.append(check("a check with no name yet says so, and names no folder", none["folder"] == "" and bool(none["problems"])))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return r


def addaddon_checks():
    """POST /api/addaddon (the Add an add-on page, proposal 0112): a check writes nothing and lists the files; a create
    writes them; the same again is refused. In test_addrobot.py's temporary copy, never the project."""
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import test_addrobot
    r = []
    root = test_addrobot.make_root()
    try:
        start = next(s for s in serve.addaddon.starts(root) if s["addon"]["id"] == "distance")["addon"]
        answers = json.dumps({"robot": "Humanoid/Example-Humanoid", "addon": dict(start, id="page-sonar", name="Page Sonar", part="MaxBotix MB1010")})
        chk = serve.add_addon(answers, repo=root, check=True)
        r.append(check("Add an add-on's check: nothing wrong, nothing written, its two files named",
                       chk["problems"] == [] and not os.path.exists(os.path.join(root, *chk["folder"].split("/"))) and len(chk["files"]) == 2, str(chk)[:300]))
        out = serve.add_addon(answers, repo=root)
        r.append(check("Add an add-on: writes them", all(os.path.isfile(os.path.join(root, f)) for f in out["files"]), str(out)[:300]))
        r.append(check("... the same again is refused", raises(lambda: serve.add_addon(answers, repo=root))))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return r


def api_checks():
    """The API's description (openapi.json) matches the server's route tables both ways, holds
    together, and a real server answers as it says: wrong requests, unknown routes and wrong methods
    included. Nothing here changes anything (only refused or read-only requests are sent)."""
    import http.server
    import threading
    import urllib.error
    import urllib.request
    r = []
    spec = json.load(open(serve.API_SPEC, encoding="utf-8"))
    described = {(m.upper(), p) for p, ops in spec["paths"].items() for m in ops}
    served = {("GET", p) for p in serve.GET_ROUTES} | {("POST", p) for p in serve.POST_ROUTES}
    r.append(check("openapi.json describes exactly the routes serve.py answers", described == served,
                   f"not described: {sorted(served - described)}; not served: {sorted(described - served)}"))
    tags = {t["name"] for t in spec["tags"]}
    ops = [op for p in spec["paths"].values() for op in p.values()]
    r.append(check("every route has a summary, a known tag and its replies",
                   all(op.get("summary") and set(op.get("tags", [])) <= tags and op.get("tags") and op.get("responses") for op in ops)))

    def refs(x):
        if isinstance(x, dict):
            yield from ([x["$ref"]] if "$ref" in x else [])
            for v in x.values():
                yield from refs(v)
        elif isinstance(x, list):
            for v in x:
                yield from refs(v)

    def resolves(ref):
        node = spec
        for part in ref.lstrip("#/").split("/"):
            node = node.get(part) if isinstance(node, dict) else None
        return node is not None
    bad = sorted({ref for ref in refs(spec) if not resolves(ref)})
    r.append(check("every $ref in openapi.json points at something", not bad, ", ".join(bad)))

    class Quiet(serve.Handler):
        def log_message(self, *a):            # no request log in the test output
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)   # port 0: any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    def ask(path, method="GET", body=None):
        """(status, Content-Type, reply text) for a request to the test server."""
        req = urllib.request.Request(base + path, data=body, method=method)
        try:
            with urllib.request.urlopen(req) as res:
                return res.status, res.headers.get("Content-Type", ""), res.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.headers.get("Content-Type", ""), e.read().decode()
    try:
        code, _, text = ask("/api/openapi.json")
        r.append(check("GET /api/openapi.json serves the description", code == 200 and json.loads(text) == spec))
        code, _, text = ask("/api/info")
        r.append(check("GET /api/info: serve.py is here", code == 200 and json.loads(text)["server"] == "serve.py"))
        code, kind, text = ask("/api/no-such-thing")
        r.append(check("an unknown route: 404, in JSON, pointing at the description",
                       code == 404 and "json" in kind and "openapi.json" in json.loads(text)["error"]))
        code, _, _ = ask("/api/save")
        r.append(check("a POST route asked with GET: 405", code == 405))
        code, _, _ = ask("/api/info", "POST", b"")
        r.append(check("a GET route asked with POST: 405", code == 405))
        code, kind, text = ask("/api/batch/unschedule?i=not-a-number", "POST", b"")
        r.append(check("a wrong request: 400 with {error} in JSON", code == 400 and "json" in kind and "error" in json.loads(text)))
        code, kind, text = ask("/api/save?kind=arenas&file=x.json", "POST", b"")
        r.append(check("a save with nothing in it: 400, in plain text as described", code == 400 and kind.startswith("text/plain")))
        code, _, _ = ask("/Software/Control-Room/openapi.json")
        r.append(check("files are still served (the description as a file)", code == 200))
    finally:
        server.shutdown()
    return r


if __name__ == "__main__":
    main()

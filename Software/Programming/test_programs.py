#!/usr/bin/env python3
"""Test the Program tab's engine (programs.py): the checks before compiling, the settings
editor, and the record of what was compiled and what's on the robot.

    python test_programs.py

Reads the test RoboNova's programs (Software/Testbots/test_nova/Software/: frozen copies of a few of the RoboNova's,
proposal 0099); every write goes to a temporary copy. The RoboNova's own programs are checked by its checks, in the
Control Room (Software/checks.py).
"""

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import programs   # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
import testbots   # noqa: E402  (the test robots: Software/Testbots/)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def refused(f, *args):
    try:
        f(*args)
        return False
    except ValueError:
        return True


def main():
    r = []
    testbots.register()
    # ---- the checks before compiling
    bad = "DIM Tilt AS BYTE\nDIM TiltVal AS BYTE\nCONST Mod = 3\nPos:\n\tGOTO Pos\n' DIM Speed AS BYTE\nlong_enough_label:\n"
    found = programs.Programs.check_text(bad)
    errors = sorted(c["line"] for c in found if c["level"] == "error")
    r.append(check("a keyword as a variable, constant or label is an error (Tilt, Mod, Pos)", errors == [1, 3, 4], str(errors)))
    r.append(check("names that only start with a keyword, and comments, are fine (TiltVal, ' Speed)",
                   not any(c["line"] in (2, 6) for c in found if c["level"] == "error")))
    r.append(check("the longest label is reported", any("long_enough_label (17" in c["text"] for c in found)))

    # ---- what a program is for: its opening comment
    d = programs.Programs.describe_text
    r.append(check("the opening comment, up to the divider (a leading divider skipped)",
                   d("'=====\n' Does this.\n'\n' And that.\n'=====\n' not this\nDIM A AS BYTE\n") == "Does this.\n\nAnd that."))
    r.append(check("stops at the first line that isn't a comment", d("' One.\nDIM A AS BYTE\n' Two.\n") == "One."))
    r.append(check("no opening comment: empty", d("DIM A AS BYTE\n' later\n") == "" and d("'=====\n'\n") == ""))

    # ---- the dialect a program speaks (proposal 0080, step A2e)
    sp = programs.Programs.speaks_text
    r.append(check("speaks: its ' Speaks: line, or None", sp("' One.\n' Speaks: letters (the spec)\nDIM A AS BYTE\n") == "letters"
                   and sp("' One.\nDIM A AS BYTE\n") is None))
    odd = programs.Programs.check_text("' One.\n' Speaks: pigeon\nDIM A AS BYTE\n")
    r.append(check("speaks: a dialect that isn't in Software/Links/ is noted, on its line",
                   any(c["line"] == 2 and "pigeon" in c["text"] for c in odd)))

    # ---- the test RoboNova's programs
    p = programs.Programs(testbots.FOLDER)
    ov = p.overview()
    said = {s["name"]: s["speaks"] for s in ov["programs"]}
    r.append(check("speaks: Mapping-Robot letters, Probe probe, the step programs none (status lines only, for now)",
                   said["Mapping-Robot"] == "letters" and said["Probe"] == "probe" and said["Calibration"] is None, str(said)))
    names = [s["name"] for s in ov["programs"]]
    r.append(check("finds the programs, not templates or the move library listing",
                   {"Mapping-Robot", "Routines", "Probe", "Safe-Idle"} <= set(names)
                   and "MoveLibrary" not in names and not any(n.endswith(".template") for n in names), ", ".join(names)))
    r.append(check("every program says what it's for", all(s["summary"] for s in ov["programs"])))
    mr = next(s for s in ov["programs"] if s["name"] == "Mapping-Robot")
    r.append(check("the summary drops the file name at the start",
                   mr["summary"].startswith("The robot side of mapping"), mr["summary"][:40]))
    r.append(check("Mapping-Robot is generated, with its settings from the template",
                   mr["generated"] and any(s["name"] == "HAS_YAW" for s in mr["settings"]) and mr["moves"], f"{len(mr['settings'])} settings"))
    r.append(check("Safe-Idle is by hand, with no settings",
                   next(s for s in ov["programs"] if s["name"] == "Safe-Idle")["settings"] == []))
    clash = [(s["name"], c["text"]) for s in ov["programs"] for c in s["checks"] if c["level"] == "error"]
    r.append(check("no program uses a roboBASIC keyword as a name", not clash, str(clash[:3])))

    # ---- writes, in a temporary copy
    with tempfile.TemporaryDirectory() as d:
        src, tsrc = os.path.dirname(p.path("Mapping-Robot")), os.path.dirname(p.template("Mapping-Robot"))   # Programs/<variant>/, and its sources
        for f in ("Mapping-Robot.bas", "Mapping-Robot.template.bas", "Mapping-Robot.template.moves.txt"):
            shutil.copyfile(os.path.join(src if f.endswith(".bas") and ".template" not in f else tsrc, f), os.path.join(d, f))
        t = programs.Programs(testbots.FOLDER)
        t.folder = d
        t.sources = [d]
        t.record_path = os.path.join(d, "compiled.json")
        t.regenerate = lambda: []          # the real one writes into the project

        r.append(check("not recorded at first", t.state("Mapping-Robot")["status"] in ("not recorded", "never compiled")))
        t.mark("Mapping-Robot", "compiled", "fine", today="2026-11-16")
        r.append(check("marked compiled: compiled", t.state("Mapping-Robot")["status"] == "compiled"))
        t.mark("Mapping-Robot", "downloaded", today="2026-11-16")
        rec = json.load(open(t.record_path, encoding="utf-8"))
        r.append(check("marked downloaded: it's on the robot", rec["on_robot"]["program"] == "Mapping-Robot"
                       and t.state("Mapping-Robot")["on_robot"]))
        with open(os.path.join(d, "Mapping-Robot.bas"), "a", encoding="utf-8") as f:
            f.write("' changed\n")
        st = t.state("Mapping-Robot")
        r.append(check("a change afterwards shows", st["status"] == "changed since compiled" and st["on_robot_changed"]))
        r.append(check("refuses to record anything else", refused(t.mark, "Mapping-Robot", "flashed")))

        tpl = os.path.join(d, "Mapping-Robot.template.bas")
        before = open(tpl, "rb").read()
        was = {s["name"]: s["value"] for s in t.settings("Mapping-Robot")}
        changed, _ = t.set_settings("Mapping-Robot", {"HAS_YAW": 1 - was["HAS_YAW"], "DIST_PORT": was["DIST_PORT"]})
        now = {s["name"]: s["value"] for s in t.settings("Mapping-Robot")}
        after = open(tpl, "rb").read()
        r.append(check("changes only the setting that differs, and its line's comment stays",
                       changed == ["HAS_YAW"] and now["HAS_YAW"] == 1 - was["HAS_YAW"] and now["DIST_PORT"] == was["DIST_PORT"]
                       and b"SwivelHips fitted" in after))
        r.append(check("keeps the template's line endings and everything else",
                       (b"\r\n" in before) == (b"\r\n" in after) and len(before.splitlines()) == len(after.splitlines())))
        r.append(check("nothing to change: nothing written", t.set_settings("Mapping-Robot", {"HAS_YAW": now["HAS_YAW"]}) == ([], [])))
        r.append(check("refuses an unknown setting, a fraction, a negative, too big, true/false",
                       all(refused(t.set_settings, "Mapping-Robot", v) for v in
                           ({"NOPE": 1}, {"HAS_YAW": 0.5}, {"HAS_YAW": -1}, {"HAS_YAW": 70000}, {"HAS_YAW": True}))))
        r.append(check("refuses settings for a program without a template",
                       refused(programs.Programs(testbots.FOLDER).set_settings, "Safe-Idle", {"X": 1})))
    r.append(check("refuses a program that isn't there", refused(p.path, "../../secret")))
    # ---- a variant's own folder (proposal 0060): Programs/<variant>/, the templates in its sources
    r.append(check("a variant's programs are its own folder's, the templates found in its sources",
                   p.variant == "current" and os.path.basename(p.folder) == "current"
                   and p.template("Mapping-Robot").replace(os.sep, "/").endswith("Software/roboBasic/Mapping-Robot.template.bas")))
    r.append(check("refuses a variant it hasn't", refused(programs.Programs, testbots.FOLDER, "no-such-variant")))
    r.append(check("the record is the variant's own: its folder's compiled.json (proposal 0115)",
                   p.record_path.replace(os.sep, "/").endswith("/Variants/Current/compiled.json")))
    with tempfile.TemporaryDirectory() as d:
        t = programs.Programs(testbots.FOLDER)
        t.folder, t.sources, t.record_path = p.folder, p.sources, os.path.join(d, "current.json")
        t.mark("Probe", "downloaded", today="2026-12-02")
        mine = json.load(open(t.record_path, encoding="utf-8"))
        other = programs.Programs(testbots.FOLDER, "current")
        other.variant, other.record_path = "stock", os.path.join(d, "stock.json")
        r.append(check("the record is kept by variant: another variant's program isn't its, nor shown as on the robot",
                       t.state("Probe")["on_robot"] and not other.state("Probe")["on_robot"]
                       and other.state("Probe")["compiled"] is None and set(mine) == {"programs", "on_robot"}))
        other._unit_records = lambda: {t.record_path: json.load(open(t.record_path, encoding="utf-8"))}   # the same robot
        r.append(check("what's on the robot is its unit's: another variant of the same robot sees it, made for that one",
                       other.record()["on_robot"]["variant"] == "current" and not other.state("Probe")["on_robot"]))
        other.mark("Probe", "downloaded", today="2026-12-03")
        r.append(check("...and a download on it clears it from the other's record (one program on a robot)",
                       json.load(open(t.record_path, encoding="utf-8"))["on_robot"] is None
                       and other.state("Probe")["on_robot"] and "Probe" in json.load(open(t.record_path, encoding="utf-8"))["programs"]))

    # ---- made for a variant, now (proposal 0096): make, check, write, remake; a stand-in maker, a temporary folder
    class Maker:
        AUTO = "' Auto.bas: automatic.\nauto_start:\n\tGOSUB mv_dart_fire\n\tMOVE G6C, , , , 100\n\tEND\n"

        @staticmethod
        def for_variants(rb):
            return {v: ["Safe", "Auto"] for v in rb.variants()}

        @staticmethod
        def make_program(name, variant, rb=None):
            if name == "Auto":
                return Maker.AUTO, "a stand-in"
            return "' Safe.bas: servos off.\nMOTOROFF G24\nEND\n", "by hand"

        @staticmethod
        def check_program(name, text, variant):
            return [{"level": "error", "line": 3, "text": "an automatic program calls mv_dart_fire"}] if name == "Auto" and "mv_dart" in text else []

    with tempfile.TemporaryDirectory() as d:
        t = programs.Programs(testbots.FOLDER, "stock")
        t.folder = d
        t._regenerate_module = lambda: Maker
        made = t.make("Safe")
        r.append(check("make: its text, what it was made from, where it goes, not there yet",
                       made["ok"] and made["made_from"] == "by hand" and not made["same"] and made["file"].endswith("Safe.bas")))
        r.append(check("write: CRLF into the variant's folder; made again it's the same, and not written twice",
                       t.write(made) and open(os.path.join(d, "Safe.bas"), "rb").read().startswith(b"' Safe.bas: servos off.\r\n")
                       and t.make("Safe")["same"] and not t.write(t.make("Safe"))))
        auto = t.make("Auto")
        r.append(check("the robot's own rule fails a program (the dart rule), and a failing one isn't written",
                       not auto["ok"] and any("mv_dart_fire" in c["text"] for c in auto["check"]) and refused(t.write, auto)))
        r.append(check("a channel the variant hasn't is a note, not a failure (until proposal 0092)",
                       any(c["level"] == "note" and "channel 15" in c["text"] for c in auto["check"])
                       and programs.Programs.channels_used("MOVE G6C, , , , 100\nSERVO 10, 90\n") == {15, 10}))
        r.append(check("refuses a program that isn't one of the variant's", refused(t.make, "Nope")))
        res = t.remake()
        r.append(check("remake: each of its programs made again; the failing one said, the rest unchanged",
                       res["changed"] == [] and len(res["failed"]) == 1 and res["failed"][0].startswith("Auto"), str(res)))

    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

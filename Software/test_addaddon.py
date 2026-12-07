#!/usr/bin/env python3
"""Test the script that adds an add-on (addaddon.py, proposal 0112 step A1): every add-on in the Roost can be started
from; one started from a generic add-on and given a real part is sound, written as planned and offered to its robot;
and the refusals (a clash with a generic or the robot's own id, a folder that's there, a wrong file), each writing
nothing.

    .venv/Scripts/python.exe Software/test_addaddon.py

Works in test_addrobot.py's temporary copy (the stages, the add-ons and the demo robots), never the repository.
Standard library only.
"""

import copy
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import addaddon        # noqa: E402
import addons          # noqa: E402
import jsonc           # noqa: E402
import test_addrobot   # noqa: E402  (its temporary copy of the repository)

ROBOT = "Humanoid/Example-Humanoid"          # the demo place in the test's copy (a test robot there)
passed = failed = 0


def check(name, ok, detail=""):
    global passed, failed
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok or not detail else "\n   " + str(detail)[:400]))
    if ok:
        passed += 1
    else:
        failed += 1


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


def main():
    root = test_addrobot.make_root()
    try:
        starts = addaddon.starts(root)
        generic = [s for s in starts if s["from"] == "generic"]
        check("every generic add-on can be started from", len(generic) == len(addons.generic(os.path.join(root, "Software", "Addons")))
              and all("_file" not in s["addon"] for s in starts), len(generic))
        start = copy.deepcopy(next(s["addon"] for s in generic if s["addon"]["id"] == "distance"))
        mine = dict(start, id="sharp-gp2y0a21", name="Sharp GP2Y0A21 IR distance sensor", part="Sharp GP2Y0A21YK0F")
        answers = {"robot": ROBOT, "addon": mine, "about": "A Sharp IR sensor, 10 to 80 cm."}
        before = files(root)
        p = addaddon.plan(answers, root)
        check("a plan writes nothing, finds nothing wrong, and names the folder and its two files",
              files(root) == before and p["problems"] == [] and p["folder"] == f"{ROBOT}/Addons/Sharp-GP2Y0A21-IR-Distance-Sensor"
              and len(p["files"]) == 2, p)
        check("... and says what fitting it changes", p["impact"] and p["impact"]["gives"] == ["distance"], p["impact"])
        written = addaddon.create(answers, root)
        made = {k: v for k, v in addons.load(written[0]).items() if k != "_file"}   # (its problems named by id: the copy is elsewhere)
        check("Create writes the two files, the add-on as planned", sorted(os.path.relpath(w, root).replace(os.sep, "/") for w in written)
              == sorted(p["files"]) and made["id"] == "sharp-gp2y0a21" and addons.problems(made) == [], addons.problems(made))
        readme = open(written[1], encoding="utf-8").read()
        check("its README has its name and the text given", readme.startswith("# Sharp GP2Y0A21") and "10 to 80 cm" in readme)
        check("it's one of the robot's add-ons now", "sharp-gp2y0a21" in addons.in_folder(os.path.join(root, *ROBOT.split("/"), "Addons")))
        check("... and can be started from", any(s["addon"]["id"] == "sharp-gp2y0a21" and s["from"] == ROBOT for s in addaddon.starts(root)))
        before = files(root)
        again = addaddon.plan(answers, root)
        check("the same again: the folder and the id both refused", any("there already" in x for x in again["problems"])
              and any("add-ons already" in x for x in again["problems"]), again["problems"])
        refusals = {
            "a generic add-on's id": dict(answers, addon=dict(mine, id="distance"), folder="Other"),
            "a wrong type": dict(answers, addon=dict(mine, id="x2", type="boat"), folder="Other"),
            "a folder with spaces": dict(answers, addon=dict(mine, id="x3"), folder="My Folder"),
            "no such robot": dict(answers, robot="Humanoid/Nobody", addon=dict(mine, id="x4"), folder="Other"),
            "no add-on": {"robot": ROBOT},
        }
        for what, a in refusals.items():
            bad = addaddon.plan(a, root)["problems"]
            refused = False
            try:
                addaddon.create(a, root)
            except ValueError:
                refused = True
            check(f"refused, writing nothing: {what}", bool(bad) and refused and files(root) == before, bad)
        generic_part = addaddon.plan(dict(answers, addon=dict(mine, id="x5", part="generic"), folder="Other"), root)
        check("a \"generic\" part is a warning, not a problem", not generic_part["problems"] and generic_part["warnings"], generic_part)
        check("a folder from a name", addaddon.default_folder("Sharp GP2Y0A21 IR sensor!") == "Sharp-GP2Y0A21-IR-Sensor"
              and addaddon.default_folder("") == "New-Addon")
        head = open(written[0], encoding="utf-8").read().splitlines()[0]
        check("its file says where the format is, from its own folder (four folders down)", "../../../../Software/addons.py" in head
              and os.path.isfile(os.path.join(os.path.dirname(written[0]), "../../../../Software/stages.json")), head)
        check("its file reads as JSON with comments", jsonc.load(written[0])["name"] == mine["name"])
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

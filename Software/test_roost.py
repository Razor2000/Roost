#!/usr/bin/env python3
"""Test the Roost's own settings (roost.py, proposal 0052): taking a robot or a variant out of the
Roost and putting it back lists it in roost.json and touches no other file; what can't be taken out
(stock, the main variant, one a variant still in the Roost was made from) and can't go back (one
whose parent is out); what's here and not in the Roost (not_added); and the check on roost.json.

    .venv/Scripts/python.exe Software/test_roost.py

Uses a made-up repository in a temporary folder, so no robot's files are touched, then checks the
real roost.json. Standard library only.
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roost   # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def refused(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


def robot(root, folder, variants, main="stock", example=False):
    """A made-up robot folder: its robot.json and its variants, a folder each (written by robots.py save_file).
    Returns its stock variant.json's path."""
    d = os.path.join(root, *folder.split("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "robot.json"), "w", encoding="utf-8") as f:
        json.dump({"name": folder.split("/")[1], "kind": folder.split("/")[0].lower(), "example": example,
                   "paths": {"variants": "Variants"}}, f)
    roost.robots.Robot.at(folder, root).save_file({"main": main, "variants": variants})
    return os.path.join(d, "Variants", "Stock", "variant.json")


def main():
    r = []
    vs = {"stock": {"name": "Stock"}, "sonar": {"name": "Sonar", "from": "stock"},
          "compass": {"name": "Sonar and compass", "from": "sonar"}, "grip": {"name": "Grip", "from": "stock"}}
    r.append(check("stock and the main variant can't be taken out",
                   roost.why_not_remove(vs, "stock", {}, "stock") != "" and roost.why_not_remove(vs, "grip", {}, "grip") != ""))
    r.append(check("nor one a variant still in the Roost was made from; it can once that one's out",
                   "Sonar and compass" in roost.why_not_remove(vs, "stock", {}, "sonar")
                   and roost.why_not_remove(vs, "stock", {"compass": "2026-11-24"}, "sonar") == ""
                   and roost.why_not_remove(vs, "stock", {}, "compass") == ""))
    r.append(check("one whose parent is out can't go back until its parent does",
                   roost.why_not_put_back(vs, {"sonar": "d", "compass": "d"}, "compass") != ""
                   and roost.why_not_put_back(vs, {"compass": "d"}, "compass") == ""))

    with tempfile.TemporaryDirectory() as root:
        path = robot(root, "Humanoid/Bot", vs)
        robot(root, "Humanoid/Example-Bot", {"stock": {"name": "Stock"}}, example=True)
        robot(root, "Arm/Arm1", {"stock": {"name": "Stock"}})
        os.makedirs(os.path.join(root, "Hexapod", "Spider"))
        open(os.path.join(root, "Hexapod", "logo.svg"), "w").write("<svg/>")
        before = open(path).read()
        r.append(check("without roost.json, every robot is in the Roost", roost.in_roost(root) == ["Arm/Arm1", "Humanoid/Bot", "Humanoid/Example-Bot"]))
        roost.set_variant("Humanoid/Bot", "compass", True, root, date="2026-11-24")
        roost.set_robot("Arm/Arm1", True, root, date="2026-11-24")
        data = json.load(open(roost.path(root)))
        r.append(check("taken out: listed in roost.json with the date (and its about), the robot's files untouched",
                       data == {"about": roost.ABOUT, "robots_removed": {"Arm/Arm1": "2026-11-24"}, "variants_removed": {"Humanoid/Bot": {"compass": "2026-11-24"}}}
                       and open(path).read() == before and os.path.isdir(os.path.join(root, "Arm", "Arm1")), str(data)))
        r.append(check("...and the Roost leaves it out", roost.in_roost(root) == ["Humanoid/Bot", "Humanoid/Example-Bot"]))
        r.append(check("refused, saying why: stock, the main one, a robot or variant that isn't there, putting back one that's in",
                       refused(lambda: roost.set_variant("Humanoid/Bot", "stock", True, root))
                       and refused(lambda: roost.set_variant("Humanoid/Bot", "warp", True, root))
                       and refused(lambda: roost.set_robot("Car/Nope", True, root))
                       and refused(lambda: roost.set_variant("Humanoid/Bot", "grip", False, root))))
        n = roost.not_added(root)
        r.append(check("what's not in the Roost: the robot taken out, the folder with no robot.json, each kind with its demo robot",
                       [x["robot"] for x in n["removed"]] == ["Arm/Arm1"] and [f["folder"] for f in n["folders"]] == ["Hexapod/Spider"]
                       and {k["kind"]: (k["robots"], k["demo"]) for k in n["kinds"]}
                       == {"Arm": (0, ""), "Hexapod": (0, ""), "Humanoid": (1, "Humanoid/Example-Bot")}, str(n)))
        r.append(check("roost.json as written is sound", roost.problems(root) == [], str(roost.problems(root))))
        roost.set_variant("Humanoid/Bot", "compass", False, root)
        roost.set_robot("Arm/Arm1", False, root)
        r.append(check("put back: off the list", roost.load(root)["robots_removed"] == {} and roost.removed_variants("Humanoid/Bot", root) == {}))
        with open(roost.path(root), "w") as f:
            json.dump({"robots_removed": {"Car/Nope": "d"}, "variants_removed": {"Humanoid/Bot": {"stock": "d", "sonar": "d"}}, "extra": 1}, f)
        bad = roost.problems(root)
        r.append(check("the check on roost.json: an unknown key, a robot not there, stock out, a parent out with its child in",
                       len(bad) == 4, "; ".join(bad)))
    r.append(check("the real roost.json is sound", roost.problems() == [], "; ".join(roost.problems())))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

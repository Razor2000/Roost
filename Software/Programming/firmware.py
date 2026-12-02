#!/usr/bin/env python3
"""Check a robot's firmware record (its firmware.json, found through robot.json's
paths.firmware): the controllers, what's on the robot as recorded, the builds that exist,
and which add-ons need which. Information only: nothing here flashes anything.

    .venv/Scripts/python.exe Software/Programming/firmware.py            # every robot: problems and a summary
    .venv/Scripts/python.exe Software/Programming/firmware.py Humanoid/RoboNova1  # one robot

The Control Room's Program tab (Firmware) reads the same file straight from the robot's folder,
so it works without serve.py. Standard library only.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import robots   # noqa: E402
import jsonc    # noqa: E402  (JSON files with // comments)

FLASHING = {"never", "routine"}
CERTAINTY = {"read", "likely", "unknown", "not fitted", "not built"}
TOP = {"about", "policy", "decision", "controllers", "addons"}
CONTROLLER = {"id", "name", "role", "flashing", "on_robot", "tool", "readme", "builds"}
ON_ROBOT = {"version", "build", "certainty", "recorded", "how", "read_with"}
BUILD = {"id", "name", "by", "official", "ours", "adds", "file", "where", "speaks"}   # speaks: its dialect (proposal 0080)
ADDON = {"name", "controller", "needs", "why", "readme"}


def _dialects():
    """The dialects' names (Software/Links/links.json)."""
    with open(os.path.join(HERE, "..", "Links", "links.json"), encoding="utf-8") as f:
        return set(json.load(f)["dialects"])


def problems(data, folder):
    """Everything wrong with a firmware record (a list of sentences; empty if it's fine).
    folder: the robot's folder, for the files it names. A downloaded build's file may be
    missing (downloads are out of git); our own sketches and the readmes must be there."""
    out = []

    def keys(where, d, allowed, needed):
        if not isinstance(d, dict):
            out.append(f"{where}: should be an object")
            return False
        out.extend(f"{where}: unknown key {k!r}" for k in sorted(set(d) - allowed))
        out.extend(f"{where}: needs {k!r}" for k in needed if k not in d)
        return True

    def there(where, rel):
        if not isinstance(rel, str) or not os.path.exists(os.path.join(folder, rel)):
            out.append(f"{where}: {rel!r} isn't there")

    if not keys("firmware.json", data, TOP, ["about", "policy", "controllers", "addons"]):
        return out
    if "decision" in data:
        there("decision", data["decision"])
    ids, builds = set(), {}
    for i, c in enumerate(data.get("controllers") or []):
        w = f"controllers[{i}]"
        if not keys(w, c, CONTROLLER, ["id", "name", "role", "flashing", "on_robot", "tool", "builds"]):
            continue
        w = f"controller {c.get('id')}"
        if c.get("id") in ids:
            out.append(f"{w}: the id is used twice")
        ids.add(c.get("id"))
        if c.get("flashing") not in FLASHING:
            out.append(f"{w}: flashing must be one of {sorted(FLASHING)}")
        if "readme" in c:
            there(f"{w} readme", c["readme"])
        own = set()
        for j, b in enumerate(c.get("builds") or []):
            bw = f"{w} builds[{j}]"
            if not keys(bw, b, BUILD, ["id", "name", "by", "official", "adds"]):
                continue
            if b["id"] in builds or b["id"] in own:
                out.append(f"{bw}: the build id {b['id']!r} is used twice")
            own.add(b["id"])
            if ("file" in b) == ("where" in b):
                out.append(f"{bw}: give exactly one of file (here) or where (not here)")
            if b.get("ours"):
                there(f"{bw} (our own)", b.get("file"))
            if "speaks" in b and b["speaks"] not in _dialects():
                out.append(f"{bw}: speaks {b['speaks']!r}, not a dialect in Software/Links/dialects/")
        builds.update(dict.fromkeys(own, c["id"]))
        o = c.get("on_robot")
        if keys(f"{w} on_robot", o, ON_ROBOT, ["version", "certainty", "how"]):
            if o["certainty"] not in CERTAINTY:
                out.append(f"{w} on_robot: certainty must be one of {sorted(CERTAINTY)}")
            if o.get("build") is not None and o["build"] not in own:
                out.append(f"{w} on_robot: build {o['build']!r} isn't one of its builds")
            if o["certainty"] in ("read", "likely") and not (o.get("version") and o.get("recorded")):
                out.append(f"{w} on_robot: a read or likely version needs version and recorded (a date)")
    for i, a in enumerate(data.get("addons") or []):
        w = f"addons[{i}]"
        if not keys(w, a, ADDON, ["name", "controller", "needs", "why"]):
            continue
        if a["controller"] not in ids:
            out.append(f"{w} ({a['name']}): no controller {a['controller']!r}")
        for n in a.get("needs") or []:
            if builds.get(n) != a["controller"]:
                out.append(f"{w} ({a['name']}): needs {n!r}, which isn't a build for {a['controller']}")
        if "readme" in a:
            there(f"{w} readme", a["readme"])
    return out


def load(name):
    """A robot's firmware record, or None if it has none."""
    rb = robots.robot(name)
    if not rb.has("firmware"):
        return None, rb
    return jsonc.load(rb.path("firmware")), rb


def summary(data):
    lines = []
    for c in data["controllers"]:
        o = c["on_robot"]
        on = f"{o['version']} ({o['certainty']}{', ' + o['build'] if o.get('build') else ''})" if o.get("version") else o["certainty"]
        lines.append(f"  {c['name']}: flashing {c['flashing']}; on the robot: {on}; {len(c['builds'])} builds")
    return lines


def main(argv):
    names = argv or robots.names()
    bad = 0
    for n in names:
        data, rb = load(n)
        if data is None:
            print(f"{n}: no firmware record")
            continue
        found = problems(data, rb.dir)
        print(f"{n}: {'OK' if not found else str(len(found)) + ' problem(s)'}")
        for p in found:
            print("  " + p)
        if not found:
            print("\n".join(summary(data)))
        bad += len(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

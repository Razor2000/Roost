#!/usr/bin/env python3
"""Test the controller boards (Software/Controllers/, Software/controllers.py, proposal 0119 part D) and the sensor
curves (sensors.json "raw_cm", part D2): every board's file is sound, a robot names a board that has one, the probe program's maker and its dialect take the MR-C3024's
numbers and letters from it (the same ones), and a bad file is caught.

    .venv/Scripts/python.exe Software/test_controllers.py

Reads the test robots only (Software/Testbots/). Standard library only.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "Mapping"))
import controllers   # noqa: E402
import testbots      # noqa: E402
import robots        # noqa: E402


def _load(name, *path):
    """A module by its path (the maker and the dialect are both called probe.py)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


maker = _load("probe_maker", "Programming", "robobasic", "probe.py")   # Get-It-Working.bas's maker
dialect = _load("probe_dialect", "Links", "dialects", "probe.py")      # the PC's side of the same program


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    testbots.register()
    r = []
    bad = controllers.problems()
    r.append(check("every board's file is sound", not bad, "; ".join(bad)))
    rb = robots.robot(testbots.FOLDER)
    r.append(check("the test RoboNova names its board, the MR-C3024: 24 servos, 10 to 190", controllers.of(rb)["servos"] == 24
                   and controllers.of(rb)["values"] == [10, 190]))
    m, d = controllers.load("mr-c3024")["probe"], dialect
    r.append(check("the maker and the dialect read the same letters and limits from the board file",
                   {k: chr(v) for k, v in d.LETTERS.items()} == m["letters"] == maker.LETTERS and d.ARM == maker.ARM == (165, 90)
                   and d.NUDGE == maker.NUDGE_MAX == 10 and d.ROCK[1] == maker.ROCK_MAX == 5 and maker.WALK_MAX == 20
                   and maker.MOVE_MAX == 21 and maker.BAUD == 4800))
    text = maker.text(dirs=((1,) * 6,) * 4)
    r.append(check("the program reads commands at the board's baud", "ERX 4800, Cmd, main_loop" in text))
    p = controllers.problems("broken", {"name": "x", "probe": {**m, "letters": {**m["letters"], "walk": "?"}, "move_max": 20}})
    r.append(check("a bad file is caught: two commands on one letter, a move that isn't whole steps",
                   any("letters" in x for x in p) and any("move_max" in x for x in p), "; ".join(p)))
    import jsonc
    models = jsonc.load(os.path.join(HERE, "sensors.json"))["sensors"]
    rep = {k: m["raw_cm"] for k, m in models.items() if m.get("reports")}
    sound = all(isinstance(c, dict) and isinstance(c.get("no_reading"), int) and 0 <= c["no_reading"] <= 255
                and (set(c) == {"times", "no_reading"} or set(c) == {"over", "scale", "plus", "then", "no_reading"}) for c in rep.values())
    sys.path.insert(0, os.path.join(HERE, "Mapping"))
    from rnmap import protocol
    r.append(check("every sensor a program reports has its curve in sensors.json (D2), and the link reads them: an EZ1 count "
                   "is 5.08 cm, nothing in range 255", sound and set(protocol.SENSORS) == {m["reports"] for m in models.values() if m.get("reports")}
                   and protocol.SENSORS["EZ1"][4](10) == 50.8 and protocol.no_reading("EZ1") == 255 and protocol.raw_from_cm("GP2D12", 30) == 22,
                   str(rep)))
    print(f"\n{sum(r)} passed, {len(r) - sum(r)} failed")
    return all(r)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)

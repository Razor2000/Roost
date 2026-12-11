#!/usr/bin/env python3
"""Test the timeline: timeline.json is valid, and what's written by hand wins.

    python test_timeline.py

Writes nothing: builds the timeline in memory.
"""

import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_timeline as mt   # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 2, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    manual = mt.load(mt.MANUAL)
    found = mt.decisions() + mt.planned()
    ids = {e["id"] for e in found}
    keys = {e["key"] for e in found if e.get("kind") == "variant"}
    problems = mt.check(manual, ids, keys)
    r.append(check("timeline.json is valid", not problems, "; ".join(problems)))
    r.append(check("every decision is found, with a date",
                   all(e["date"] for e in found if e.get("kind") == "decision") and "decision-0001" in ids))

    def refused(change):
        m = copy.deepcopy(manual)
        change(m)
        return bool(mt.check(m, ids, keys))
    r.append(check("a bad track is caught", refused(lambda m: m["entries"][0].update(track="boat"))))
    r.append(check("a bad date is caught", refused(lambda m: m["entries"][0].update(date="15/11/2026"))))
    r.append(check("an id used twice is caught", refused(lambda m: m["entries"].append(dict(m["entries"][0])))))
    r.append(check("an override of nothing is caught", refused(lambda m: m["overrides"].update({"decision-9999": {}}))))
    r.append(check("a variant that doesn't exist is caught", refused(lambda m: m["variants"].update({"jetpack": {}}))))
    r.append(check("robot-tested needs a date", refused(lambda m: m["variants"].update({"stock": {"status": "robot-tested"}}))))

    m = copy.deepcopy(manual)
    m["overrides"]["decision-0001"] = {"title": "Renamed by hand", "date": "2026-11-01", "track": "robot"}
    m["overrides"]["decision-0002"] = {"hide": True}
    m["variants"]["stock"] = {"status": "robot-tested", "date": "2026-12-01"}
    m["metrics"]["2026-11-15"] = {"python_lines": 1}
    t = mt.build(m, {"2026-11-15": {"python_lines": 999, "checks": 16}})
    e = {x["id"]: x for x in t["entries"]}
    b = {x["key"]: x for x in t["variants"]}
    met = {x["date"]: x for x in t["metrics"]}
    r.append(check("an override changes any field, and says so",
                   e["decision-0001"]["title"] == "Renamed by hand" and e["decision-0001"]["track"] == "robot"
                   and e["decision-0001"]["overridden"] == ["date", "title", "track"]))
    r.append(check("hide: true hides it", "decision-0002" not in e))
    r.append(check("a variant's status by hand", b["stock"]["status"] == "robot-tested" and b["stock"]["date"] == "2026-12-01"))
    r.append(check("metrics by hand win over measured, the rest is kept",
                   met["2026-11-15"]["python_lines"] == 1 and met["2026-11-15"]["checks"] == 16))
    r.append(check("entries are in date order", [x["date"] for x in t["entries"]] == sorted(x["date"] for x in t["entries"])))
    md = mt.markdown(t)
    r.append(check("the Markdown has all three parts",
                   all(s in md for s in ("## The robot's variants", "## What happened, and why", "## How big the software is"))))
    meas = mt.measure()
    r.append(check("measuring the code works", meas["python_lines"] > 1000 and meas["checks"] >= 10, str(meas)))

    # a robot-tested stage (a variant's own notes, its status worked out: Decision 0056) shows on the robot track with its
    # date; others don't. Dance leaves nothing, so its run record says it
    real = mt.robots.Robot.variants
    mt.robots.Robot.variants = lambda self: {"stock": {"notes": {"dance": {"run": {"status": "robot-tested", "date": "2026-12-01"}},
                                                                 "language": {"run": {"status": "simulated"}}}}}
    try:
        st = mt.stages()
    finally:
        mt.robots.Robot.variants = real
    r.append(check("a robot-tested stage is on the timeline, dated from its variant's notes",
                   st and all(e["track"] == "robot" and e["date"] == "2026-12-01" and "stage 9" in e["title"] for e in st)
                   and len(st) == len(mt.robots.names()), f"{len(st)} entries"))

    print(f"\n{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Test the firmware records (firmware.py), on the test robots (Software/Testbots/, proposal 0099): the test
RoboNova's record is sound and says what the project decided, and the checker catches mistakes. Each real robot's
record is checked as one of its checks, in the Control Room (Software/checks.py).

    python test_firmware.py
"""

import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import firmware   # noqa: E402
import robots     # noqa: E402  (firmware.py put Software/ on the path)
sys.path.insert(0, os.path.join(HERE, "..", "Mapping"))
import testbots   # noqa: E402  (the test robots: Software/Testbots/)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def main():
    r = []
    testbots.register()
    for n in robots.names():                           # the test robots only (proposal 0099): each real robot's
        data, rb = firmware.load(n)                    # record is its own check in the Control Room (Software/checks.py)
        if data is None:
            continue
        found = [p for p in firmware.problems(data, rb.dir) if not p.endswith("isn't there")]   # a test robot has no sketches
        r.append(check(f"{n}: its firmware record is sound (but for the files a frozen copy leaves out)", not found, "; ".join(found)))

    nova, rb = firmware.load(testbots.FOLDER)
    base = set(firmware.problems(nova, rb.dir))
    r.append(check("a file it names that isn't there is said so", any(p.endswith("isn't there") for p in base)))
    speaks = {b["id"]: b.get("speaks") for c in nova["controllers"] for b in c["builds"]}
    r.append(check("speaks: each build's dialect, or none (proposal 0080, step A2e)",
                   all(v is None or v in firmware._dialects() for v in speaks.values()), str(speaks)))
    mrc = next(c for c in nova["controllers"] if c["id"] == "mr-c3024")
    r.append(check("the MR-C3024 is never flashed (Decision 0004)", mrc["flashing"] == "never"
                   and nova["decision"].endswith("0004-no-firmware-reflash.md")))
    r.append(check("on the robot: 2.7, likely i-Bot's build",
                   (mrc["on_robot"]["version"], mrc["on_robot"]["certainty"], mrc["on_robot"]["build"]) == ("2.7", "likely", "ibot-c3024fi2c")))
    compass = next(a for a in nova["addons"] if a["name"].startswith("Compass"))
    r.append(check("the compass needs no firmware change (hand-driven I2C)", compass["needs"] == []))

    def broken(change):
        d = copy.deepcopy(nova)
        change(d)
        return set(firmware.problems(d, rb.dir)) - base    # what the change adds

    def first(d):
        return d["controllers"][0]

    cases = {
        "a dialect that isn't in Software/Links/": lambda d: first(d)["builds"][0].update(speaks="pigeon"),
        "an unknown key": lambda d: first(d).update(colour="red"),
        "flashing that isn't never or routine": lambda d: first(d).update(flashing="sometimes"),
        "a recorded build that doesn't exist": lambda d: first(d)["on_robot"].update(build="nope"),
        "an add-on needing another controller's build": lambda d: d["addons"][0].update(needs=["bench_test"]),
        "an add-on on a controller that doesn't exist": lambda d: d["addons"][0].update(controller="nope"),
        "a build id used twice": lambda d: first(d)["builds"].append(dict(first(d)["builds"][0])),
        "our own sketch missing": lambda d: d["controllers"][1]["builds"][0].update(file="nope/nope.ino"),
        "a build with both file and where": lambda d: first(d)["builds"][0].update(where="somewhere"),
        "a likely version with no date": lambda d: first(d)["on_robot"].pop("recorded"),
        "a missing readme": lambda d: d["addons"][0].update(readme="Nope/README.md"),
    }
    for what, change in cases.items():
        r.append(check(f"catches {what}", broken(change)))

    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

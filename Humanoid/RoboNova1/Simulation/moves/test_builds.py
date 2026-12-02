#!/usr/bin/env python3
"""Test what each variant of the robot can do with each move in the move library (the library's "variants",
build_library.add_variants, from the variants' add-ons: Software/Simulation/physics/weights.py).

    python test_builds.py

Reads library/moves.json as build_library.py wrote it; make it again after changing an add-on's weight,
what it takes or what a move needs.
"""

import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
SOFTWARE = os.path.join(HERE, "..", "..", "..", "..", "Software")
sys.path.insert(0, SOFTWARE)
sys.path.insert(0, os.path.join(SOFTWARE, "Simulation", "physics"))
import addons    # noqa: E402  (what an add-on takes and gives)
import robots    # noqa: E402
import weights   # noqa: E402  (what a variant can do)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    lib = {m["name"]: m for m in json.load(open(os.path.join(HERE, "library", "moves.json"), encoding="utf-8"))["moves"]}
    rb = robots.robot("Humanoid/RoboNova1")
    ids = list(rb.variants())
    known = rb.addons()
    fit_of = lambda *names: [(known[i], addons.settings(known[i])) for i in names]   # noqa: E731
    r = []
    # the library's own check is the model's (the robot as found, with the dart launcher); Current has
    # been its own variant since the launcher came off (2026-11-29), with its own check
    off = [n for n, m in lib.items() if not m["variants"]["current"]["check"]]
    r.append(check("Current has its own balance check for every move (its weights, not the model's)",
                   not off, ", ".join(off[:5])))
    r.append(check("every move says what each of the robot's variants can do with it",
                   all(set(m["variants"]) == set(ids) for m in lib.values()), ", ".join(ids)))
    r.append(check("dart moves aren't valid without the dart launcher (Stock, Current since 2026-11-29), and are with it",
                   all(not lib[n]["variants"]["stock"]["valid"] and not lib[n]["variants"]["current"]["valid"]
                       and weights.validity_of(rb, fit_of("dart-launcher"), lib[n])["valid"]
                       for n in ("dart_load", "dart_fire", "dart_aim"))))
    r.append(check("the yaw turns need SwivelHips: no variant of the robot has it yet, a made-up fit with it does",
                   all(not lib["yaw_left"]["variants"][v]["valid"] for v in ids)
                   and weights.validity_of(rb, fit_of("swivelhips"), lib["yaw_left"])["valid"]))
    v = weights.validity_of(rb, fit_of("lcd-backpack"), lib["backward_standup"])
    r.append(check("with the LCD backpack: getting up from the back stays valid (with a warning), tumbles don't",
                   v["valid"] and v["warn"] and not weights.validity_of(rb, fit_of("lcd-backpack"), lib["back_tumbling"])["valid"],
                   "; ".join(v["warn"])))
    r.append(check("the dart launcher rules out hand-stands and tumbles (as Owner-Safe-Start does)",
                   not weights.validity_of(rb, fit_of("dart-launcher"), lib["handstanding"])["valid"]
                   and not weights.validity_of(rb, fit_of("dart-launcher"), lib["forward_tumbling"])["valid"]
                   and lib["handstanding"]["variants"]["current"]["valid"]))
    r.append(check("a standing move stays valid on every variant",
                   all(b["valid"] for b in lib["forward_walk"]["variants"].values())))
    r.append(check("every move says what it needs by what an add-on gives (no requires)",
                   all("requires" not in m and "needs" in m for m in lib.values())
                   and {n: m["needs"] for n, m in lib.items() if m["needs"]} == {
                       **{n: ["launches"] for n in ("dart_load", "dart_fire", "dart_aim")},
                       **{n: ["hip_yaw"] for n in ("yaw_left", "yaw_right")},
                       "grab": [{"gives": "grip", "mount": "hand_l"}]}))
    trig = [n for n, m in lib.items() if n not in ("dart_load", "dart_fire")
            and any(f["servos"][16] is not None for f in m["frames"])]
    r.append(check("only the dart moves set the dart trigger (ch 16)", not trig, ", ".join(trig)))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

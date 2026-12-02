#!/usr/bin/env python3
"""Test a variant's weights worked out from its add-ons (weights.py, proposal 0091 step 4a).

    python test_weights.py

Each variant's weights equal what the old list of robot builds gave (kept here as fixed numbers when it went,
proposal 0091 step 4c: the RoboNova's Stock as s1_stock and Current as as_found; each example humanoid's
stock, ok and good), link for link and point for point, but the parts the builds never had: the IR receiver
and the Bluetooth module are in the RoboNova's model (its robot.json model_includes, the maintainer,
2026-11-29), so Stock, which has no Bluetooth module, weighs 5 g less than s1_stock. Current weighed exactly
what as_found did until the dart launcher came off and a right grip went on (2026-11-29): its numbers are its
own now, as Gyros-head's (which had no build) are. Each move's validity on Stock equals the old builds entry's,
on Current its own (valid, why and warn without the add-on's name). Needs no MuJoCo.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import addons    # noqa: E402
import robots    # noqa: E402
import weights   # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 3, "Software", "Mapping"))
import testbots   # noqa: E402  (the test robots: never a robot the app can change, proposal 0099)
testbots.register()

def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


# What each variant weighs: (link, grams, point or None), from the old build list's estimates (s1_stock, as_found
# and the examples' builds), but the Bluetooth module the RoboNova's model has and Stock hasn't (-5 g, inside).
WEIGHTS = {
    # Stock since proposal 0094 (2026-12-01): the model weighs the four as-found sensors by their own add-ons (not the
    # LCD, held off the robot: the torso 20 g lighter), so Stock takes off the tilt sensor and Bluetooth module (10 g,
    # inside), the LED pair and light sensor (10 g, on the left shoulder's strip) and the MaxSonar (4.3 g, at the chest),
    # 0.7 g more than s1_stock's 40 g bundle.
    (testbots.FOLDER, "stock"): [("L_forearm", -65.0, None), ("R_dart", -106.0, None), ("torso", -10.0, None), ("torso", -10.0, (-0.045, 0.0, 0.115)), ("torso", -4.3, (0.0, 0.02, 0.08))],
    (testbots.FOLDER, "current"): [("R_dart", -106.0, None), ("R_forearm", 65.0, None)],
    (testbots.FOLDER, "gyros-head"): [("R_dart", -106.0, None), ("R_forearm", 65.0, None), ("torso", -5.0, (-0.045, 0.0, 0.115)), ("torso", 5.0, (0.0, -0.045, 0.09)), ("torso", 20.0, None), ("torso", 41.0, (0.0, 0.01, 0.135))],
    (testbots.KINDS["humanoid"], "stock"): [],
    (testbots.KINDS["humanoid"], "ok"): [("torso", 5.0, (0, 0, 0.02)), ("torso", 60.0, (0, 0, 0.06))],
    (testbots.KINDS["humanoid"], "good"): [("right_hand", 60.0, None), ("torso", 40.0, (0, -0.04, 0)), ("torso", 190.0, (0, 0, 0.08))],
}
# What each variant can't do with a move, from the old builds' entries: {move: (valid, why, warn)}, the why and warn
# lines without the add-on's name (norm); every other move is valid with no why and no warning.
VALIDITY = {
    (testbots.FOLDER, "stock"): {"grab": (False, ['needs'], []), "dart_aim": (False, ['needs'], []), "dart_load": (False, ['needs'], []), "dart_fire": (False, ['needs'], []), "yaw_left": (False, ['needs'], []), "yaw_right": (False, ['needs'], [])},
    (testbots.FOLDER, "current"): {"dart_aim": (False, ['needs'], []), "dart_load": (False, ['needs'], []), "dart_fire": (False, ['needs'], []), "yaw_left": (False, ['needs'], []), "yaw_right": (False, ['needs'], [])},
    (testbots.KINDS["humanoid"], "stock"): {},
    (testbots.KINDS["humanoid"], "ok"): {},
    (testbots.KINDS["humanoid"], "good"): {},
}


def compare(rb, variant):
    """Its weights against the fixed numbers (WEIGHTS), in grams."""
    key = lambda row: (row[0], row[1], row[2] or ())     # a weight with no point sorts before one with a point
    mine = sorted(((l, round(kg * 1000, 3), tuple(p) if p else None) for l, kg, p in weights.weights(rb, variant)), key=key)
    old = sorted(((l, g, tuple(p) if p else None) for l, g, p in WEIGHTS[(rb.name, variant)]), key=key)
    return mine == old, f"{mine} vs {old}"


def norm(lines):
    """A why or warn line without the add-on's name (the old list's names and the add-ons' differ)."""
    out = []
    for w in lines:
        w = re.sub(r"^(needs): .*$", r"\1", w)
        w = re.sub(r"^.* is in the way \((.*)\)$", r"blocked \1", w)
        w = re.sub(r"^(re-centres): .*$", r"\1", w)
        out.append(w)
    return sorted(out)


def validity_vs_builds(rb, variants):
    """Every library move's validity on each variant equals what its old builds entry said (VALIDITY: valid,
    why and warn, the why and warn lines without the add-on's name). Returns (ok, the first differences)."""
    lib = json.load(open(rb.path("library"), encoding="utf-8"))["moves"]
    off = []
    for variant in variants:
        gone = VALIDITY[(rb.name, variant)]
        for mv in lib:
            old, new = gone.get(mv["name"], (True, [], [])), weights.validity(rb, variant, mv)
            if (old[0], old[1], old[2]) != (new["valid"], norm(new["why"]), norm(new["warn"])):
                off.append(f"{variant}/{mv['name']}: {old} vs {new}")
    return not off, "; ".join(off[:3])


def main():
    r = []
    nova = robots.robot(testbots.FOLDER)
    ok, d = compare(nova, "stock")
    r.append(check("RoboNova Stock weighs what s1_stock did, but the Bluetooth module the model has and Stock hasn't", ok, d))
    ok, d = compare(nova, "current")
    r.append(check("RoboNova Current weighs its model less the launcher, plus a right grip", ok, d))
    st = weights.weights(nova, "stock")
    r.append(check("Stock: the IR receiver is in the model (no weight), the Bluetooth module 5 g off, inside",
                   all(p != (0.0, 0.01, 0.135) for _, _, p in st) and any(kg < 0 and round(kg, 3) in (-0.005, -0.01, -0.045) for _, kg, _ in st), str(st)))
    r.append(check("Neither Stock nor Current has the dart launcher's link (it came off Current on 2026-11-29)",
                   weights.absent(nova, "stock") == ("R_dart",) and weights.absent(nova, "current") == ("R_dart",),
                   f"{weights.absent(nova, 'stock')} {weights.absent(nova, 'current')}"))
    g = weights.weights(nova, "gyros-head")
    r.append(check("Gyros-head gets weights: a grip on the right hand, the launcher off, the scanning head (45 g) less the IR receiver the model has (4 g)",
                   ("R_forearm", 0.065, None) in g and ("R_dart", -0.106, None) in g
                   and ("torso", 0.041, (0.0, 0.01, 0.135)) in g and weights.absent(nova, "gyros-head") == ("R_dart",),
                   str(g)))
    for name in (testbots.KINDS["humanoid"], testbots.KINDS["humanoid"]):
        rb = robots.robot(name)
        for v in ("stock", "ok", "good"):
            ok, d = compare(rb, v)
            r.append(check(f"{name.split('/')[1]} {v} weighs what its build did", ok, d))
    # what a move needs, with the move (step 4b)
    ok, d = validity_vs_builds(nova, ["stock", "current"])
    r.append(check("RoboNova: each move's validity on Stock equals its old builds entry, on Current its own (valid, why, warn)", ok, d))
    for name in (testbots.KINDS["humanoid"], testbots.KINDS["humanoid"]):
        rb = robots.robot(name)
        ok, d = validity_vs_builds(rb, ("stock", "ok", "good"))
        r.append(check(f"{name.split('/')[1]}: each move's validity on stock, ok and good equals its old builds entry", ok, d))
    lib = {m["name"]: m for m in json.load(open(nova.path("library"), encoding="utf-8"))["moves"]}
    known = nova.addons()
    fit_of = lambda *ids: [(known[i], addons.settings(known[i])) for i in ids]   # noqa: E731
    v = weights.validity_of(nova, fit_of("lcd-backpack"), lib["backward_standup"])
    r.append(check("a fitted LCD backpack: backward_standup valid with its warning, back_tumbling not",
                   v["valid"] and v["warn"] and norm(v["warn"]) == ["lies on the LCD backpack: in the physics simulation backward_standup presses it with 8-11 N (about 1 kg) and still gets up"]
                   and not weights.validity_of(nova, fit_of("lcd-backpack"), lib["back_tumbling"])["valid"]))
    v = weights.validity_of(nova, fit_of("scanning-head"), lib["pushup"])
    r.append(check("a fitted scanning head: pushup warns it re-centres", v["valid"] and norm(v["warn"]) == ["re-centres"], str(v)))
    r.append(check("a hip-yaw move is valid with SwivelHips and not without",
                   weights.validity_of(nova, fit_of("swivelhips"), lib["yaw_left"])["valid"]
                   and not weights.validity_of(nova, fit_of("lcd-backpack"), lib["yaw_left"])["valid"]))
    r.append(check("grab needs a grip at the left hand: a left grip yes, the dart launcher (a grip at the right hand) no",
                   weights.validity_of(nova, fit_of("hitec-grip"), lib["grab"])["valid"]
                   and not weights.validity_of(nova, fit_of("dart-launcher"), lib["grab"])["valid"]))
    r.append(check("no move in any library has a requires, and every one has needs",
                   all("requires" not in m and "needs" in m
                       for n in (testbots.FOLDER, testbots.KINDS["humanoid"], testbots.KINDS["humanoid"])
                       for m in json.load(open(robots.robot(n).path("library"), encoding="utf-8"))["moves"])))
    bad = addons.fit(fit_of("low-tof"))["problems"]
    r.append(check("the low ToF without the ESP32 head is refused, naming onboard",
                   len(bad) == 1 and "onboard" in bad[0] and "low-tof" in bad[0], str(bad)))
    r.append(check("the low ToF with the ESP32 head is not",
                   not any("onboard" in p for p in addons.fit(fit_of("low-tof", "esp32-head"))["problems"])))
    # a fitted add-on with weight and no place is an error, naming it
    ex = robots.robot(testbots.KINDS["humanoid"])
    lonely = {"id": "lonely", "impact": {"mass_g": 10}}
    try:
        weights.entries(ex, lonely, addons.settings(lonely))
        r.append(check("an add-on with no \"at\" and no mount is an error, named", False))
    except ValueError as e:
        r.append(check("an add-on with no \"at\" and no mount is an error, named", "lonely" in str(e), str(e)))
    placed = {"id": "elsewhere", "impact": {"mass_g": 10, "mounts": {"shoulder_l": 1}}}
    try:
        weights.entries(ex, placed, addons.settings(placed))
        r.append(check("a mount the robot doesn't place is an error, named", False))
    except ValueError as e:
        r.append(check("a mount the robot doesn't place is an error, named", "elsewhere" in str(e) and "shoulder_l" in str(e), str(e)))
    r.append(check("every robot's mounts_at and model_includes are sound",
                   all(not robots.weights_problems(robots.robot(n)) for n in robots.names()),
                   "; ".join(p for n in robots.names() for p in robots.weights_problems(robots.robot(n)))))
    odd = robots.robot(testbots.KINDS["humanoid"]).with_file(robots.robot(testbots.KINDS["humanoid"]).file())
    odd.data = {**odd.data, "mounts_at": {"head": {"link": "no_such_link"}, "wing": {"link": "torso"}}, "model_includes": ["nothing"]}
    bad = robots.weights_problems(odd)
    r.append(check("a link not in the URDF, a mount not of its kind and an unknown add-on are caught",
                   len(bad) == 3, str(bad)))
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

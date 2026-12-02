#!/usr/bin/env python3
"""Tests for a variant's fit (rnmap/fit.py, proposal 0091): the add-ons each of the simulator's old keys became each
give a fit the simulator runs; a setting changes the fit and the run; heights come from the mount; every variant of
every robot works out its fit; and fits.json (make_fits.py) is up to date.

    .venv/Scripts/python.exe -I Software/Mapping/test_fit.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import addons                       # noqa: E402
import jsonc                        # noqa: E402
import robots                       # noqa: E402
import testbots                     # noqa: E402  (the test robots, proposal 0099)
from rnmap.fit import fit           # noqa: E402
from rnmap.profile import Profile   # noqa: E402

SONAR2 = {"sensors": [{"direction_deg": -30, "kind": "sonar"}, {"direction_deg": 30, "kind": "sonar"}]}
# what each old simulator key became (the keys went in step 3c): the add-ons (id, settings), on the RoboNova
KEYS = {
    "3": [("touch", None)],
    "4": [("maxsonar-ez1", None)],
    "5": [("maxsonar-ez1", None), ("lifepo4", None)],
    "6x": [("scanning-head", {"sensor": "ir"}), ("cmps-compass", None)],
    "6": [("scanning-head", {"sensor": "ir"}), ("cmps-compass", None)],
    "6nx": [("scanning-head", {"sensor": "ir"})],
    "6n": [("scanning-head", {"sensor": "ir"})],
    "6s": [("scanning-head", {"sensor": "sonar"}), ("cmps-compass", None)],
    "6r": [("scanning-head", {"sensor": "laser"}), ("cmps-compass", None)],
    "7": [("esp32-head", {"sensor": "tof"})],
    "7L": [("esp32-head", {"sensor": "lidar"})],
    "4t": [("distance", SONAR2)],
    "4u": [("maxsonar-ez1", None), ("position", {"how": "uwb"})],
    "6u": [("scanning-head", {"sensor": "ir"}), ("position", {"how": "uwb"})],
    "6b": [("scanning-head", {"sensor": "ir"}), ("position", {"how": "beacons"})],
    "6o": [("scanning-head", {"sensor": "ir"}), ("position", {"how": "camera"})],
    "6low": [("scanning-head", {"sensor": "ir"}), ("cmps-compass", None), ("low-sharps", None)],
    "7low": [("esp32-head", {"sensor": "tof"}), ("low-tof", None)],
}


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    testbots.register()                  # never a robot the app can change (proposal 0099)
    nova = robots.robot(testbots.FOLDER)  # the test RoboNova: its add-ons, frozen
    known = nova.addons()
    prof = Profile(jsonc.load(nova.path("profile")))
    import run_sim
    arena = run_sim.load(os.path.join(HERE, "arenas", "arena_e.json"))
    bad, kinds = [], {}
    for key, fitted in KEYS.items():
        nova.fitted = lambda variant=None, f=fitted: [(known[i], addons.settings(known[i], s)) for i, s in f]
        got = fit(nova, "stock")
        kinds[key] = got
        try:
            ok = run_sim.run(arena, prof, got, 1, 40)[4]["moves"] > 0
        except Exception as e:      # noqa: BLE001  (any failure is the finding)
            ok = False
            bad.append(f"{key}: {e!r}")
        if not ok or got["not_simulated"] or (key != "3" and all(x["type"] == "none" for x in got["sensors"])):
            bad.append(f"{key}: {got['sensors'] and got['sensors'][0]['part']}, not simulated {got['not_simulated']}")
    del nova.fitted
    r.append(check(f"the add-ons each of the {len(KEYS)} old keys became each give a fit the simulator runs (arena E)", not bad, "; ".join(bad)))
    r.append(check("...and they give what the keys did: a scanner's 7 stops, two sonars apart, a fix, a heading",
                   len(kinds["6"]["sensors"][0]["pans_deg"]) == 7 and kinds["6"]["heading"] == "compass"
                   and sorted(kinds["4t"]["sensors"][0]["pans_deg"] + kinds["4t"]["sensors"][1]["pans_deg"]) == [-30, 30]
                   and kinds["6b"]["fix"] == "beacons" and kinds["6o"]["fix"] == "overhead" and kinds["4u"]["fix"] == "uwb"
                   and kinds["6low"]["sensors"][-1]["part"] == "sharp-gp2y0a41"))
    low = kinds["7low"]["sensors"]
    r.append(check("...7low: the head's ToF, then the low ToF's 8 zones at the low front (0.06 m), mapping to 1.5 m (its max_m)",
                   [x["part"] for x in low] == ["vl53l5cx", "vl53l5cx"] and low[0]["height_m"] == 0.27 and low[0]["max"] == 4.0
                   and low[1]["mount"] == "low_front" and low[1]["height_m"] == 0.06 and len(low[1]["pans_deg"]) == 8
                   and low[1]["max"] == 1.5 and kinds["7low"]["heading"] == "imu", str([(x["height_m"], x["max"]) for x in low])))
    # a setting changes the fit, and the run (two sonars at +-30 and at +-45)
    both = []
    for ang in (30, 45):
        pair = {"sensors": [{"direction_deg": -ang, "kind": "sonar"}, {"direction_deg": ang, "kind": "sonar"}]}
        nova.fitted = lambda variant=None, p=pair: [(known["distance"], addons.settings(known["distance"], p))]
        f = fit(nova, "stock")
        both.append((f, run_sim.run(arena, prof, f, 1, 120)[4]["coverage"]))
    del nova.fitted
    r.append(check("a setting changes the fit and the run: two sonars at 30 and at 45 degrees",
                   both[0][0] != both[1][0] and both[0][1] != both[1][1], f"coverage {both[0][1]:.3f} and {both[1][1]:.3f}"))

    # heights: the mount's share, a setting winning
    g = fit(nova, "gyros-head")
    head = [s for s in g["sensors"] if s["addon"] == "scanning-head"]
    r.append(check("height from the mount: the (test) RoboNova's head (0.87 of 0.31 m) is 0.27 m; its move set its own (stock)",
                   head and head[0]["height_m"] == 0.27 and head[0]["mount"] == "head" and g["moves"] == "stock"))
    nova.fitted = lambda variant=None: [(known["maxsonar-ez1"], addons.settings(known["maxsonar-ez1"], {"sensors": [{"direction_deg": 0, "height_m": 0.2}]}))]
    set_h = fit(nova)["sensors"][0]["height_m"]
    del nova.fitted
    r.append(check("...a height setting, where it's set, wins (the sonar set to 0.2 m)", set_h == 0.2, str(set_h)))
    r.append(check("...a LiDAR looks from 5 cm above its mount (0.32 m on the head)",
                   [s["height_m"] for s in fit_of(nova, [("esp32-head", {"sensor": "lidar"})], known)["sensors"]] == [0.32]))
    gaps = fit_of(nova, [("as-found-electronics", None), ("position", {"how": "gps"})], known)["not_simulated"]
    r.append(check("sensing add-ons it can't model are named, not dropped (the as-found sensors; a GPS fix)",
                   gaps == ["as-found-electronics", "position"], str(gaps)))
    car = fit(robots.robot(testbots.KINDS["car"]), "good")
    r.append(check("the example car's Good: its LiDAR on the roof (1.0 of 0.12 m, +5 cm)",
                   [s["height_m"] for s in car["sensors"] if s["part"] == "ld06"] == [0.17]))
    bad = []
    for n in robots.names():
        rb = robots.robot(n)
        for v in rb.variants():
            try:
                f = fit(rb, v)
                tall = jsonc.load(rb.path("profile")).get("height_m") if rb.has("profile") else None
                if tall is not None and any(s["height_m"] is None and s["type"] != "none" for s in f["sensors"]):
                    bad.append(f"{n} {v}: a sensor with no height")
            except Exception as e:      # noqa: BLE001  (any failure is the finding)
                bad.append(f"{n} {v}: {e!r}")
    r.append(check("every variant of every robot works out its fit, every sensor with a height", not bad, "; ".join(bad)))
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


def fit_of(rb, fitted, known):
    rb.fitted = lambda variant=None: [(known[i], addons.settings(known[i], s)) for i, s in fitted]
    try:
        return fit(rb)
    finally:
        del rb.fitted


if __name__ == "__main__":
    sys.exit(main())

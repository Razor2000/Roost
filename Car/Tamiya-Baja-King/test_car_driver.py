#!/usr/bin/env python3
"""Test the Baja King's on-car driver (Programs/stock/car_driver/car_driver.ino) against its profile
and the mapper, on the PC. There's no compiler here, so this reads the sketch's text: the
letters, each move's direction, the safety pieces, and that the lines it sends map.

    python test_car_driver.py
"""

import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
from rnmap.mapper import Mapper    # noqa: E402
from rnmap.profile import Profile  # noqa: E402
from rnmap.sim import MODELS       # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Software"))   # Software/: jsonc.py
import jsonc   # noqa: E402  (JSON files with // comments, Decision 0029)

SKETCH = os.path.join(HERE, "Programs", "stock", "car_driver", "car_driver.ino")   # proposal 0060: a sketch keeps its own folder


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def sign(v):
    return (v > 0) - (v < 0)


def main():
    src = open(SKETCH, encoding="utf-8").read()
    prof_d = jsonc.load(os.path.join(HERE, "baja-king.json"))
    prof = Profile(prof_d)
    r = []

    moves = {m[0]: (float(m[1]), float(m[2]), int(m[3]))
             for m in re.findall(r"\{'(\w)',\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(\d+)\}", src)}
    r.append(check("the sketch's move letters are the profile's", set(moves) == set(prof.move_of),
                   f"sketch {''.join(sorted(moves))}, profile {''.join(sorted(prof.move_of))}"))
    cmds = dict(re.findall(r"(SCAN|STOP|HEADER) = '(.)'", src))
    r.append(check("scan, stop and header letters match the profile",
                   (cmds.get("SCAN"), cmds.get("STOP"), cmds.get("HEADER"))
                   == (prof.commands["scan"], prof.commands["stop"], prof.commands["header"]), str(cmds)))

    wrong = []
    for letter, (steer, throttle, _) in moves.items():
        m = prof.moves.get(prof.move_of.get(letter, ""), {})
        if sign(throttle) != sign(m.get("dx", 0)):
            wrong.append(f"{letter}: throttle {throttle} but dx {m.get('dx')}")
        # steering left (+) turns it left going forward, right going backward
        if sign(m.get("dth", 0)) != sign(steer) * sign(throttle):
            wrong.append(f"{letter}: steer {steer}, throttle {throttle} but dth {m.get('dth')}")
        if m.get("role") == "rest" and throttle != 0:
            wrong.append(f"{letter}: a rest move with throttle")
    r.append(check("every move goes the way the profile says (forward/back, left/right)", not wrong, "; ".join(wrong)))

    cap = int(re.search(r"THROTTLE_SPAN_US = (\d+)", src).group(1))
    r.append(check("throttle is capped to a crawl (at most 150 us from neutral)", 0 < cap <= 150, f"{cap} us"))
    r.append(check("a task watchdog restarts it if it hangs", "esp_task_wdt_add" in src and "esp_task_wdt_reset" in src))
    r.append(check("moves are refused in hand mode (channel 3)", "if (!computerDrives())" in src))
    r.append(check("every move ends at throttle neutral", re.search(r"setThrottle\(0\); waitMs\(300\)", src) is not None))
    r.append(check("forward moves look first and stop for something close", "STOP_CM" in src and "EMERGENCY_CM" in src))

    tof = MODELS["sensors"]["vl53l5cx"]          # the simulator's part (Software/sensors.json)
    zones = tof["zones"]
    head = re.search(r'println\("S (ray) (\d+) (\d+) (\d+)"\)', src)
    r.append(check("its header is the simulator's VL53L5CX (a row of 8)",
                   head and (head.group(1), int(head.group(2)), int(head.group(3)), int(head.group(4)))
                   == (tof["type"], tof["half"], round(tof["min"] * 100), round(tof["max"] * 100)),
                   head.group(0) if head else "no S line"))
    angles = [-22.5 + 45.0 * i / 7 for i in range(8)]
    r.append(check("its zone angles are the VL53L5CX's", "return -22.5 + 45.0 * i / 7" in src and zones["n"] == 8
                   and all(abs(a - (zones["from"] + zones["span"] * i / (zones["n"] - 1))) < 1e-9 for i, a in enumerate(angles))))

    # the lines the sketch sends, fed to the mapper: a forward move with a wall 1 m ahead
    mp = Mapper([-2, -2, 2, 2], (0, 0, 0), prof)
    lines = ["S ray 0 5 400", "M F", "H 0.0"] + [f"R {a:g} {100 if abs(a) < 10 else -1}" for a in angles] + ["V 184", "D"]
    for line in lines:
        mp.feed(line)
    a = math.radians(angles[4])                    # the zone just left of straight ahead (+3.2 deg)
    ahead = mp.state(*mp.cell_of(mp.x + 1.0 * math.cos(a), mp.y + 1.0 * math.sin(a)))
    r.append(check("its lines map: the forward move counted, a wall 1 m ahead marked",
                   math.isclose(mp.x, prof.moves["forward"]["dx"]) and mp.moves == 1 and ahead == "occ",
                   f"x {mp.x:.2f} m, cell ahead {ahead}"))
    r.append(check("the profile loads, and doesn't map until it's measured", not prof.maps))

    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

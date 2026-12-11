"""The robot link's sensor curves: a raw AD reading to centimetres, for each distance sensor model.

The letters the PC sends and the report lines the robot answers with are the letters dialect,
written down once in Software/Links/dialects/letters.md (version 1; proposals 0041 and 0080). Each
robot's own letters are in its profile (rnmap/profile.py).

Each model's beam and range, and its curve (its "raw_cm": a raw count to centimetres, and what it sends when
nothing is in range), are its entry in Software/sensors.json (proposal 0119 part D), by the name it reports
("reports": EZ1, GP2D12, ...): only those with a curve are here.
"""

import json
import os
from collections.abc import Callable
from typing import Any

AD_MAX = 255     # an 8-bit AD count: what a raw reading can be
NO_CM = 999.0    # a curve's answer where it has none (past its far end)

# found beside this package in the repository (Software/), or one folder up in the page's Python (/app/), as sim.py
_HERE = os.path.dirname(os.path.abspath(__file__))
_AT = next(p for p in (os.path.join(_HERE, "..", "..", "sensors.json"), os.path.join(_HERE, "..", "sensors.json"))
           if os.path.isfile(p))
with open(_AT, encoding="utf-8") as _f:
    CURVES: dict[str, dict[str, Any]] = {m["reports"]: m for m in json.load(_f)["sensors"].values()
                                         if m.get("reports") and m.get("raw_cm")}


def _to_cm(c: dict[str, Any]) -> Callable[[float], float]:
    """A curve's raw -> cm: raw x times, or over / (scale x raw + plus) + then (NO_CM where that's 0 or less)."""
    if "times" in c:
        return lambda raw: raw * c["times"]

    def cm(raw: float) -> float:
        a = c["scale"] * raw + c["plus"]
        return c["over"] / a + c["then"] if a > 0 else NO_CM
    return cm


# model: (beam type, half-angle deg, min m, max m, raw -> cm)
SENSORS = {name: (m["type"], m["half"], m["min"], m["max"], _to_cm(m["raw_cm"])) for name, m in CURVES.items()}


def raw_from_cm(model: str, cm: float) -> int:
    """The inverse, for the simulator speaking robot language: the raw count nearest cm (0 to AD_MAX)."""
    c = CURVES[model]["raw_cm"]
    raw = cm / c["times"] if "times" in c else (c["over"] / (cm - c["then"]) - c["plus"]) / c["scale"]
    return max(0, min(AD_MAX, round(raw)))


def no_reading(model: str) -> int:
    """The raw count the robot sends when nothing is in range (an EZ1 its top count, a Sharp 0)."""
    return CURVES[model]["raw_cm"]["no_reading"]

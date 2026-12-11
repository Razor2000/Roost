"""A variant's fit: what the simulator needs, worked out from its add-ons (proposal 0091, step 2).

    from rnmap.fit import fit
    f = fit(robots.robot("Humanoid/RoboNova1"), "gyros-head")
    f["sensors"]     # [{"addon", "part", "type", "half", "min", "max", "sigma", "rel", "pans_deg", "height_m", "mount", "scan_s"}],
                     #   the main one first, the low ones (a "low_front" mount) after
    f["heading"]     # "compass", "imu" or None (Software/sensors.json's headings)
    f["fix"]         # "uwb", "beacons", "overhead" or None
    f["moves"]       # the robot's own move set (its mapping profile's default variant: never a variant's, 0078)
    f["not_simulated"]   # the sensing add-ons it fits that the simulator doesn't model (named, not dropped)

Each add-on's "simulate" (Software/addons.py) names its part, or one chosen by a setting; with "per",
one sensor for each listed item, pointed at the item's direction_deg. **Where a sensor sits:** an
add-on's own height setting where it's set; otherwise its mount's share of the robot's height
(Software/Addons/mounts.json "heights", times the mapping profile's height_m), plus the part's
"above_mount_m" (a LiDAR spins on top), to the centimetre. **How far it reads:** the part's range, cut
to the add-on's "max_m" setting where it has one (a low ToF sees the floor beyond 1.5 m). The simulator (rnmap/sim.py SimRobot) takes a fit. Reads
the robot's files, so PC only: the page's Python gets every variant's fit from Software/Mapping/fits.json instead
(make_fits.py writes it).
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SOFTWARE = os.path.normpath(os.path.join(_HERE, "..", ".."))
if _SOFTWARE not in sys.path:
    sys.path.insert(0, _SOFTWARE)
import addons   # type: ignore[import-not-found]  # noqa: E402  (Software/addons.py: mypy checks rnmap alone)
import jsonc    # type: ignore[import-not-found]  # noqa: E402

LOW = ("low_front",)      # mounts whose sensors are extras, after the main one (what the main one looks over)
_heights = None


def mount_heights():
    """Each kind's mounts' heights, as a share of the robot's height: {kind: {mount: share}}."""
    global _heights
    if _heights is None:
        _heights = jsonc.load(os.path.join(_SOFTWARE, "Addons", "mounts.json")).get("heights", {})
    return _heights


def _choose(v, *scopes):
    """A simulate value: as it is, or chosen by a setting ({"setting", "choose"}) from the first scope
    that has that setting (the listed item first, then the add-on's own settings)."""
    if not isinstance(v, dict):
        return v
    for sc in scopes:
        if isinstance(sc, dict) and v["setting"] in sc:
            return v["choose"].get(str(sc[v["setting"]]) if not isinstance(sc[v["setting"]], str) else sc[v["setting"]])
    return None


def _mount_of(a, im, item):
    """The mount a sensor sits on: its item's (mounts_each), else the add-on's first."""
    if item is not None:
        for field, table in a.get("impact", {}).get("mounts_each", {}).items():
            m = table.get(str(item.get(field))) or {}
            if m:
                return next(iter(m))
    return next(iter(im["mounts"]), None)


def fit(rb, variant=None):
    """The fit of a robot's variant (its main one if not named); see the module's docstring."""
    kind = rb.data.get("kind", "")
    profile = jsonc.load(rb.path("profile")) if rb.has("profile") else {}
    tall = profile.get("height_m")
    shares = mount_heights().get(kind, {})
    models = addons.models()
    sensors, heading, fix, gaps = [], None, None, []
    for a, s in rb.fitted(variant):
        sim = a.get("simulate")
        if not sim:
            if addons.not_simulated(a):
                gaps.append(a["id"])
            continue
        im = addons.impact(a, s, kind)
        for k in ("heading", "fix"):
            if k in sim and _choose(sim[k], s) is None:      # a choice the simulator doesn't model (a GPS fix)
                gaps.append(a["id"])
        heading = heading or _choose(sim.get("heading"), s)
        fix = fix or _choose(sim.get("fix"), s)
        if "sensor" not in sim:
            continue
        items = (s.get(sim["per"]) or []) if sim.get("per") else [None]
        for item in items:
            part = _choose(sim["sensor"], item, s)
            if part is None:                     # a choice the simulator doesn't model (a GPS)
                gaps.append(a["id"])
                continue
            m = models["sensors"][part]
            zones = m.get("zones")
            servo = _choose(sim.get("pans_deg"), item, s)          # a pan servo's stops, if it's on one
            pans = servo or (
                [zones["from"] + zones["span"] * i / (zones["n"] - 1) for i in range(zones["n"])] if zones else [0])
            direction = (item or {}).get("direction_deg") or 0
            mount = _mount_of(a, im, item)
            own = (item or {}).get("height_m", s.get("height_m"))
            if own is not None:
                height = float(own)
            elif tall is not None and mount in shares:
                height = round(shares[mount] * tall + m.get("above_mount_m", 0.0), 2)
            else:
                height = None                    # it sees at every height
            reach = (item or {}).get("max_m", s.get("max_m"))      # an add-on's range setting, where it's set (a low ToF sees the floor beyond it)
            sensors.append({"addon": a["id"], "part": part,
                            **{k: v for k, v in m.items() if k not in ("name", "reports", "raw_cm", "note", "zones", "above_mount_m", "read_s", "robobasic")},
                            **({"max": min(float(reach), m["max"])} if reach is not None else {}),
                            "pans_deg": [direction + p for p in pans], "height_m": height, "mount": mount,
                            "scan_s": round(models["pan_stop_s"] * len(servo) if servo else m.get("read_s", 0.0), 4)})
    sensors.sort(key=lambda x: (x["mount"] in LOW, -len(x["pans_deg"])))   # the main one first (the one pointed most ways: a scanner, a LiDAR), the low ones after
    moves = next(iter(profile.get("variants", {})), None) if isinstance(profile.get("variants"), dict) else None
    return {"robot": rb.name, "variant": variant or rb.main(), "sensors": sensors, "heading": heading,
            "fix": fix, "moves": profile.get("default_variant", moves), "not_simulated": sorted(set(gaps))}

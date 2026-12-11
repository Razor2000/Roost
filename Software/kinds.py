"""The kinds of robot (proposal 0119, part A): Software/kinds.json, read here for every engine.

    import kinds
    kinds.names()                      # ["humanoid", "arm", "car", "hexapod", "quadcopter"]
    kinds.get("car")["folder"]         # "Car"
    kinds.folders()                    # {"humanoid": "Humanoid", ...}
    kinds.size_m("humanoid", profile)  # a demo's size in metres: its height (profile "height_m")
    kinds.measured_as(rb)              # "walker", "car" or "quadcopter" (ValueError for a kind that doesn't map)

A kind not in the file is a ValueError, never a default. problems() is what check_all.py says about the file.
Standard library only.
"""

import os

import jsonc   # JSON with // comments (Software/jsonc.py, beside this file)

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "kinds.json")
KEYS = ("folder", "size", "measured_as", "must", "engine", "block_sim", "testbot", "gamepad", "figure")
MEASURED_AS = ("walker", "car", "quadcopter")     # measure.py's three ways of measuring a mapping move
ENGINES = ("physics", "flight", "drive", "arm_physics")
GAMEPAD = ("yes", "later", "never")
_data = None


def data():
    """The whole file, read once."""
    global _data
    if _data is None:
        _data = jsonc.load(FILE)
    return _data


def names():
    """The kinds, in the file's order (the Roost's)."""
    return list(data()["kinds"])


def get(kind):
    """One kind's entry. ValueError if there's no such kind."""
    k = data()["kinds"].get(kind)
    if k is None:
        raise ValueError(f"kind {kind!r} isn't one of {', '.join(names())} (Software/kinds.json)")
    return k


def folders():
    """{kind: its top-level folder}."""
    return {k: v["folder"] for k, v in data()["kinds"].items()}


def size_m(kind, profile):
    """A demo robot's size in metres, as its kind measures it: a key of its mapping profile (times "times"), or the
    kind's fixed "demo_m"."""
    s = get(kind)["size"]
    if "demo_m" in s:
        return s["demo_m"]
    return profile[s["from"]] * s.get("times", 1)


def measured_as(rb_or_kind):
    """How the physics measures a robot's mapping moves: walker, car or quadcopter. ValueError for a kind that
    doesn't map (an arm) or isn't known."""
    kind = rb_or_kind if isinstance(rb_or_kind, str) else rb_or_kind.data.get("kind", "")
    m = get(kind)["measured_as"]
    if m is None:
        raise ValueError(f"a {kind} doesn't map: its mapping moves aren't measured (Software/kinds.json)")
    return m


def problems(d=None):
    """What's wrong with the file (check_all.py)."""
    d = data() if d is None else d
    bad = []
    ks = d.get("kinds")
    if not isinstance(ks, dict) or not ks:
        return ["kinds.json: \"kinds\" should be {kind: its entry}"]
    seen = {}
    for name, k in ks.items():
        at = f"kinds.json {name}"
        for key in KEYS:
            if key not in k:
                bad.append(f"{at}: needs {key!r}")
        for key in k:
            if key not in KEYS:
                bad.append(f"{at}: {key!r} isn't one of {', '.join(KEYS)}")
        f = k.get("folder")
        if not isinstance(f, str) or not f:
            bad.append(f"{at}: folder should be a folder's name")
        elif f in seen:
            bad.append(f"{at}: folder {f!r} is {seen[f]}'s too")
        else:
            seen[f] = name
        s = k.get("size") or {}
        if not isinstance(s.get("is"), str) or (("demo_m" in s) == ("from" in s)):
            bad.append(f"{at}: size should be {{\"is\": words, and \"from\" (a profile key) or \"demo_m\"}}")
        if k.get("measured_as") not in MEASURED_AS + (None,):
            bad.append(f"{at}: measured_as should be one of {', '.join(MEASURED_AS)}, or null")
        if (k.get("measured_as") is None) != (k.get("must") is None) or (
                k.get("must") is not None and not (isinstance(k["must"], list) and all(isinstance(r, str) for r in k["must"]))):
            bad.append(f"{at}: must should be the roles it can't map without (null with measured_as null)")
        if k.get("engine") not in ENGINES:
            bad.append(f"{at}: engine should be one of {', '.join(ENGINES)}")
        if not isinstance(k.get("block_sim"), bool):
            bad.append(f"{at}: block_sim should be true or false")
        if not isinstance(k.get("testbot"), str) or not os.path.isfile(os.path.join(HERE, "..", *k["testbot"].split("/"), "robot.json")):
            bad.append(f"{at}: testbot should be a test robot's folder (with a robot.json)")
        if k.get("gamepad") not in GAMEPAD:
            bad.append(f"{at}: gamepad should be one of {', '.join(GAMEPAD)}")
        fig = k.get("figure") or {}
        if not (isinstance(fig.get("draw"), str) and isinstance(fig.get("says"), str) and isinstance(fig.get("eye_m"), (int, float))
                and isinstance(fig.get("colour"), list) and len(fig["colour"]) == 3):
            bad.append(f"{at}: figure should be {{draw, colour: [r, g, b], says, eye_m, flies?}}")
    return bad

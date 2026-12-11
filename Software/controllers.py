"""The controller boards (proposal 0119 part D): one file per board in Software/Controllers/ (mr-c3024.json), what
the board is and what the programs made for it may do. A robot names its board in its robot.json "controller":
"board"; what depends on the firmware it runs, and its own channels and ports, stay in that section.

    import controllers
    controllers.names()                  # ["mr-c3024"]
    controllers.load("mr-c3024")["servos"]   # 24
    controllers.of(rb)                   # its robot.json's board's file, or None if it names none

problems() is what check_all.py says about the files. Standard library only.
"""

import os

import jsonc   # JSON with // comments (Software/jsonc.py, beside this file)

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "Controllers")
KEYS = ("name", "about", "servos", "reads", "values", "centre", "unit", "zero_range", "erx_baud", "probe")
PROBE_KEYS = ("letters", "arm", "pace_ms", "pace_range", "walk_max", "nudge_max", "rock_max", "move_units", "move_max",
              "run_range", "check_range", "step_range", "zerotest")


def names():
    """The boards with a file, by file name."""
    return sorted(f[:-5] for f in os.listdir(FOLDER) if f.endswith(".json"))


def load(board):
    """A board's file, read each time (small; and so the hosted copy's list of what a maker reads finds it for every
    robot: Software/Programming/maker_files.py). ValueError if there's none."""
    path = os.path.join(FOLDER, f"{board}.json")
    if not os.path.isfile(path):
        raise ValueError(f"no controller file for board {board!r} (Software/Controllers/: {', '.join(names())})")
    return jsonc.load(path)


def of(rb):
    """The board file a robot's robot.json "controller" names ("board"), or None if it names none."""
    board = (rb.data.get("controller") or {}).get("board")
    return load(board) if board else None


def _whole(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _pair(x):
    return isinstance(x, list) and len(x) == 2 and all(_whole(v) for v in x) and x[0] <= x[1]


def problems(board=None, d=None):
    """What's wrong with one board's file (or d, a board's file as read), or every board's."""
    if board is None:
        return [p for b in names() for p in problems(b)]
    if d is None:
        try:
            d = load(board)
        except ValueError as e:
            return [str(e)]
    at, bad = f"Controllers/{board}.json", []
    bad += [f"{at}: {k!r} isn't one of {', '.join(KEYS)}" for k in d if k not in KEYS]
    if not isinstance(d.get("name"), str) or not d["name"]:
        bad.append(f"{at}: needs a name")
    for k in ("servos", "reads", "centre", "erx_baud"):
        if k in d and not (_whole(d[k]) and d[k] > 0):
            bad.append(f"{at}: {k} should be a whole number above 0")
    for k in ("values", "zero_range"):
        if k in d and not _pair(d[k]):
            bad.append(f"{at}: {k} should be [low, high], whole numbers")
    if _pair(d.get("values")) and _whole(d.get("centre")) and not d["values"][0] <= d["centre"] <= d["values"][1]:
        bad.append(f"{at}: its centre should be within its values")
    p = d.get("probe")
    if p is not None:
        if not isinstance(p, dict) or set(p) != set(PROBE_KEYS):
            return bad + [f"{at}: its probe should be {{{', '.join(PROBE_KEYS)}}}"]
        L = p["letters"]
        if not (isinstance(L, dict) and all(isinstance(v, str) and len(v) == 1 for v in L.values())
                and len(set(L.values())) == len(L)):
            bad.append(f"{at}: the probe's letters should be one character each, no two the same")
        for k in ("pace_ms", "walk_max", "nudge_max", "rock_max", "move_units", "move_max"):
            if not (_whole(p[k]) and p[k] > 0):
                bad.append(f"{at}: the probe's {k} should be a whole number above 0")
        for k in ("pace_range", "run_range", "check_range", "step_range"):
            if not _pair(p[k]):
                bad.append(f"{at}: the probe's {k} should be [low, high], whole numbers")
        if not (isinstance(p["arm"], list) and len(p["arm"]) == 2 and all(_whole(v) and 0 <= v <= 255 for v in p["arm"])):
            bad.append(f"{at}: the probe's arm should be its two arming bytes")
        if _whole(p["move_max"]) and _whole(p["move_units"]) and p["move_units"] and p["move_max"] % p["move_units"]:
            bad.append(f"{at}: the probe's move_max should be a whole number of move_units steps")
    return bad

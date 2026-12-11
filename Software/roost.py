"""The Roost's own settings (roost.json, at the top of the repository): what the Roost shows, over
what's in the folders (proposal 0052, Decision 0038).

**Nothing is ever deleted.** Taking a robot or a variant out of the Roost lists it in roost.json; its
files stay as they are, the engines and check_all.py still read and check them, and putting it back
takes it off the list. The Control Room does both (serve.py /api/roost), and its Roost's **＋ Add a
robot** box lists what's here and not in the Roost yet (not_added): robots taken out, folders under a
kind with no robot.json yet, and every kind with how many robots it has.

    import roost
    roost.in_roost()                         # every robot folder the Roost shows
    roost.removed_variants("Humanoid/RoboNova1")
    roost.set_variant("Arm/Thor", "two-sonars", removed=True)   # out of the Roost (its notes kept)
    roost.why_not_remove(variants, main, removed, "sonar")      # "" or why it can't be taken out

roost.json (saved by serve.py, so no // comments: its "about" says what it is; may be typed):

    {"about": "...",
     "robots_removed": {"Arm/Thor": "2026-11-24"},                       # a robot: the date it was taken out
     "variants_removed": {"Humanoid/RoboNova1": {"sonar": "2026-11-24"}}} # a robot's variants, the same

Without the file, every robot and every variant is in the Roost. Standard library only.
"""

import datetime
import json
import os

import jsonc   # JSON with // comments (Software/jsonc.py, beside this file)
import robots  # every robot folder (Software/robots.py names)
import kinds as kindsfile   # each kind's folder (Software/kinds.json, proposal 0119)

ROOT = robots.ROOT
NAME = "roost.json"
KEYS = ("about", "default", "robots_removed", "variants_removed")   # default: the robot opened when none is named
ABOUT = ("The Roost's own settings (Software/roost.py, proposal 0052, Decision 0038): what the Roost shows, over "
         "what's in the folders. Nothing is deleted: a robot (its folder) or a variant (its Variants/ folder) taken "
         "out of the Roost is listed here with the date, its files kept; putting it back takes it off. Saved by the "
         "Control Room (serve.py /api/roost), so no // comments; may be typed.")


def path(root=ROOT):
    return os.path.join(root, NAME)


def load(root=ROOT):
    """roost.json as it is, with both lists there (empty without the file)."""
    p = path(root)
    data = jsonc.load(p) if os.path.isfile(p) else {}
    return {**data, "robots_removed": dict(data.get("robots_removed") or {}),
            "variants_removed": {k: dict(v) for k, v in (data.get("variants_removed") or {}).items()}}


def save(data, root=ROOT):
    """Write roost.json: its about, then its two lists (a robot with no variant out left out), a line each."""
    p = path(root)
    out = {"about": data.get("about") or ABOUT, **({"default": data["default"]} if data.get("default") else {}),
           **{k: v for k, v in data.items() if k not in KEYS}}
    out["robots_removed"] = dict(sorted(data.get("robots_removed", {}).items()))
    out["variants_removed"] = {r: dict(sorted(v.items())) for r, v in sorted(data.get("variants_removed", {}).items()) if v}
    lines = ["{"]
    items = list(out.items())
    for i, (k, v) in enumerate(items):
        lines.append(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" + ("," if i < len(items) - 1 else ""))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines + ["}"]) + "\n")
    return NAME


def removed_robots(root=ROOT):
    """{robot folder: the date it was taken out of the Roost}."""
    return load(root)["robots_removed"]


def removed_variants(robot, root=ROOT):
    """{variant id: the date it was taken out of the Roost}, for one robot."""
    return load(root)["variants_removed"].get(robot, {})


def in_roost(root=ROOT):
    """Every robot folder the Roost shows: each with a robot.json, less those taken out."""
    gone = removed_robots(root)
    return [n for n in robots.names(root) if n not in gone]


def variants_file(robot, root=ROOT):
    """A robot's variants as one dict (Software/robots.py file(): robot.json's "variants" and its Variants/ folders)."""
    return robots.Robot.at(robot, root).file()


def why_not_remove(variants, main, removed, vid):
    """Why a variant can't be taken out of the Roost ("" if it can): stock is the robot as it came;
    the main one is what the Roost shows (make another main first); one a variant still in the Roost
    was made from (take that one out first, so no variant is left without the one it came from)."""
    if vid not in variants:
        return f"there's no variant called {vid!r}"
    if vid == "stock" or not variants[vid].get("from"):
        return "stock is the robot as bought or first built: it stays"
    if vid == main:
        return "it's the main variant: make another one main first"
    kids = [k for k, v in variants.items() if v.get("from") == vid and k not in removed and k != vid]
    if kids:
        return f"{', '.join(variants[k].get('name', k) for k in kids)} {'was' if len(kids) == 1 else 'were'} made from it: take {'it' if len(kids) == 1 else 'them'} out first"
    return ""


def why_not_put_back(variants, removed, vid):
    """Why a variant taken out can't go back ("" if it can): the one it was made from is out too."""
    parent = variants.get(vid, {}).get("from")
    if parent and parent in removed:
        return f"it was made from {variants[parent].get('name', parent)}, which is out of the Roost too: put that back first"
    return ""


def today():
    return datetime.date.today().isoformat()


def set_robot(robot, removed, root=ROOT, date=None):
    """Take a robot out of the Roost (removed=True) or put it back. Its folder is never touched."""
    if robot not in robots.names(root):
        raise ValueError(f"no robot folder called {robot!r}")
    data = load(root)
    if removed:
        data["robots_removed"][robot] = date or today()
    elif robot not in data["robots_removed"]:
        raise ValueError(f"{robot} is in the Roost already")
    else:
        del data["robots_removed"][robot]
    return save(data, root)


def set_variant(robot, vid, removed, root=ROOT, date=None):
    """Take one of a robot's variants out of the Roost (removed=True) or put it back; refused, saying
    why, as why_not_remove and why_not_put_back. Its variants file is never touched."""
    if robot not in robots.names(root):
        raise ValueError(f"no robot folder called {robot!r}")
    f = variants_file(robot, root)
    vs, data = f["variants"], load(root)
    gone = data["variants_removed"].setdefault(robot, {})
    if vid not in vs:
        raise ValueError(f"{robot} has no variant called {vid!r}")
    if removed:
        why = why_not_remove(vs, f.get("main", "stock"), gone, vid)
        if why:
            raise ValueError(f"{vs[vid].get('name', vid)} can't be taken out: {why}")
        gone[vid] = date or today()
    else:
        if vid not in gone:
            raise ValueError(f"{vs[vid].get('name', vid)} is in the Roost already")
        why = why_not_put_back(vs, gone, vid)
        if why:
            raise ValueError(f"{vs[vid].get('name', vid)} can't go back: {why}")
        del gone[vid]
    return save(data, root)


def kinds(root=ROOT):
    """The kinds of robot: each top-level folder with a logo.svg or a robot folder in it (Humanoid,
    Arm, Car, Flying, Hexapod)."""
    out = {n.split("/")[0] for n in robots.names(root)} | {f for f in kindsfile.folders().values() if os.path.isdir(os.path.join(root, f))}
    for k in os.listdir(root):
        if not k.startswith((".", "_")) and os.path.isfile(os.path.join(root, k, "logo.svg")):
            out.add(k)
    return sorted(out)


def not_added(root=ROOT):
    """What's here and not in the Roost (the ＋ Add a robot box): {"removed": robots taken out
    [{robot, name, kind, example, date}], "folders": folders under a kind with no robot.json yet
    [{folder, kind, readme}], "kinds": [{kind, robots (in the Roost, not demo), demo (its demo
    robot's folder, to start from)}]}."""
    names, gone = robots.names(root), removed_robots(root)
    removed = []
    for n in names:
        if n in gone:
            rbj = jsonc.load(os.path.join(root, *n.split("/"), "robot.json"))
            removed.append({"robot": n, "name": rbj.get("name", n), "kind": rbj.get("kind", ""),
                            "example": bool(rbj.get("example")), "date": gone[n]})
    folders, out_kinds = [], []
    for k in kinds(root):
        top = os.path.join(root, k)
        for d in sorted(os.listdir(top)):
            full = os.path.join(top, d)
            if (os.path.isdir(full) and not d.startswith((".", "_")) and f"{k}/{d}" not in names
                    and d not in ("Third-Party", "Private")):
                folders.append({"folder": f"{k}/{d}", "kind": k,
                                "readme": f"{k}/{d}/README.md" if os.path.isfile(os.path.join(full, "README.md")) else ""})
        mine = [n for n in names if n.startswith(k + "/")]
        demo, real = None, 0
        for n in mine:
            ex = bool(jsonc.load(os.path.join(root, *n.split("/"), "robot.json")).get("example"))
            if ex and demo is None:
                demo = n
            if not ex and n not in gone:
                real += 1
        out_kinds.append({"kind": k, "robots": real, "demo": demo or ""})
    return {"removed": removed, "folders": folders, "kinds": out_kinds}


def problems(root=ROOT):
    """What's wrong with roost.json (check_all.py): its two lists; each robot named has a folder; each
    variant named is one of its robot's; none that can't be taken out (stock, the main one, or one a
    variant still in the Roost was made from)."""
    p = path(root)
    if not os.path.isfile(p):
        return []
    try:
        raw = jsonc.load(p)
    except ValueError as e:
        return [f"{NAME}: can't be read ({e})"]
    bad = [f"{NAME}: {k!r} isn't one of {', '.join(KEYS)}" for k in raw if k not in KEYS]
    names, data = robots.names(root), load(root)
    if "default" in raw and not os.path.isfile(os.path.join(root, *str(raw["default"]).split("/"), "robot.json")):
        bad.append(f"{NAME}: default {raw['default']!r} isn't a robot folder")
    for r in data["robots_removed"]:
        if r not in names:
            bad.append(f"{NAME}: no robot folder called {r!r}")
    for r, gone in data["variants_removed"].items():
        if r not in names:
            bad.append(f"{NAME}: no robot folder called {r!r}")
            continue
        f = variants_file(r, root)
        for vid in gone:
            if vid not in f["variants"]:
                bad.append(f"{NAME}: {r} has no variant called {vid!r}")
                continue
            why = why_not_remove(f["variants"], f.get("main", "stock"), gone, vid)
            if why:
                bad.append(f"{NAME}: {r} variant {vid} is out of the Roost, but {why}")
    return bad

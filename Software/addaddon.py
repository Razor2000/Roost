#!/usr/bin/env python3
"""A new add-on for a robot, from the Add an add-on page (proposal 0112, step A1).

An add-on is one file, `<Kind>/<Name>/Addons/<Folder>/addon.json` (the format: addons.py), with a README beside
it. The page starts from an add-on already in the Roost (a generic one, or any robot's own: starts()), changes
what it needs to, and asks plan() what would be written and what's wrong, as it's typed; Create calls create(),
which writes nothing if anything is wrong.

    import addaddon
    addaddon.starts()                                  # [{"from": "generic" or a robot, "folder", "addon"}, ...]
    answers = {"robot": "Humanoid/RoboNova1", "addon": {...}, "folder": "Sharp-GP2Y0A21", "about": "..."}
    addaddon.plan(answers)       # {"problems": [...], "warnings": [...], "folder": "Humanoid/RoboNova1/Addons/...",
                                 #  "files": [...], "impact": {...}}
    addaddon.create(answers)     # the files written (absolute paths); ValueError naming every problem

    .venv/Scripts/python.exe Software/addaddon.py answers.json     # the same, from a file (the hosted copy's)

"folder" left out is made from the add-on's name. "about" is the README's text under its title. Standard
library only.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import addons   # noqa: E402  (Software/addons.py: the format and its problems)
import jsonc    # noqa: E402  (Software/jsonc.py)
import robots   # noqa: E402  (Software/robots.py: the robot folders)

FOLDER = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*")
HEAD = ("// One of {name}'s add-ons, a real part it can take (the format: {up}Software/addons.py).\n"
        "// Made on the Add an add-on page: its numbers are guesses until weighed and measured.\n")


def _robot_dir(robot, root):
    return os.path.join(root, *robot.split("/"))


def _kind(robot, root):
    return jsonc.load(os.path.join(_robot_dir(robot, root), "robot.json")).get("kind", "")


def starts(root=ROOT):
    """Every add-on a new one can start from: the generic ones, then each robot's own, in the Roost's order.
    [{"from": "generic" or "<Kind>/<Name>", "folder": its folder ("" for a generic one), "addon": its file}]."""
    out = [{"from": "generic", "folder": "", "addon": _clean(a)}
           for a in addons.generic(os.path.join(root, "Software", "Addons")).values()]
    for name in robots.names(root):
        top = os.path.join(_robot_dir(name, root), "Addons")
        for a in addons.in_folder(top).values():
            out.append({"from": name, "folder": os.path.basename(os.path.dirname(a["_file"])), "addon": _clean(a)})
    return out


def _clean(a):
    return {k: v for k, v in a.items() if not k.startswith("_")}


def default_folder(name):
    """A folder name from an add-on's name: its words, capitalised, joined by dashes ("Sharp IR sensor" ->
    "Sharp-IR-Sensor"), letters, digits and dashes only."""
    words = re.findall(r"[A-Za-z0-9]+", name or "")
    return "-".join(w[:1].upper() + w[1:] for w in words)[:60] or "New-Addon"


def _readme(a, about):
    lines = [f"# {a.get('name', a.get('id', 'An add-on'))}", ""]
    lines.append(f"**Part:** {a.get('part', '?')}. **Type:** {a.get('type', '?')}. Its file: [addon.json](addon.json) "
                 "(the format: `Software/addons.py`).")
    lines.append("")
    lines.append((about or "").strip() or "What it is, where to get it, and how it's fitted: still to write.")
    lines.append("")
    lines.append("Made on the Add an add-on page: its weight, power and mounting are guesses until weighed and measured.")
    return "\n".join(lines) + "\n"


def plan(answers, root=ROOT):
    """What create() would write, and what's wrong: {"problems", "warnings", "folder", "files", "impact"}.
    Problems stop Create; warnings don't."""
    bad, warn = [], []
    robot = answers.get("robot") or ""
    a = answers.get("addon")
    if robot not in robots.names(root):
        bad.append(f"robot: no robot folder called {robot!r}")
    if not isinstance(a, dict):
        return {"problems": bad + ["addon: should be the add-on's file (an object)"], "warnings": [], "folder": "",
                "files": [], "impact": None}
    a = _clean(a)
    folder = answers.get("folder") or default_folder(a.get("name", ""))
    if not FOLDER.fullmatch(folder):
        bad.append(f"folder: {folder!r} should be letters, digits and dashes")
    rel = f"{robot}/Addons/{folder}"
    bad += addons.problems(a)
    kind = ""
    if robot in robots.names(root):
        kind = _kind(robot, root)
        if os.path.exists(os.path.join(root, *rel.split("/"))):
            bad.append(f"folder: {rel} is there already: choose another name")
        generic = addons.generic(os.path.join(root, "Software", "Addons"))
        own = addons.in_folder(os.path.join(_robot_dir(robot, root), "Addons"))
        if a.get("id") in generic:
            bad.append(f"id: {a['id']!r} is a generic add-on's: choose another")
        elif a.get("id") in own:
            bad.append(f"id: {a['id']!r} is one of {robot}'s add-ons already: choose another")
        kinds = (a.get("fits") or {}).get("kinds", "all")
        if kinds != "all" and isinstance(kinds, list) and kind and kind not in kinds:
            warn.append(f"fits: its kinds ({', '.join(kinds)}) leave out {robot}'s kind, {kind}")
    if a.get("part") == "generic":
        warn.append("part: \"generic\" is for Software/Addons/; a robot's add-on is a real part: name it")
    impact = None
    if not bad:
        try:
            impact = addons.impact(a, None, kind or None)
        except (KeyError, TypeError, ValueError) as e:
            bad.append(f"impact: can't be worked out ({e})")
        if impact is not None and addons.not_simulated(a):
            warn.append("simulate: it senses, but nothing says how the simulator models it (listed as not simulated)")
    files = [f"{rel}/addon.json", f"{rel}/README.md"]
    return {"problems": bad, "warnings": warn, "folder": rel, "files": files,
            "impact": {k: v for k, v in (impact or {}).items() if not k.startswith("_")} or None}


def texts(answers, root=ROOT):
    """The files create() writes: {path in the repository: text}. ValueError naming every problem."""
    p = plan(answers, root)
    if p["problems"]:
        raise ValueError("; ".join(p["problems"]))
    a = _clean(answers["addon"])
    name = jsonc.load(os.path.join(_robot_dir(answers["robot"], root), "robot.json")).get("name", answers["robot"])
    up = "../" * (p["folder"].count("/") + 1)
    return {p["files"][0]: HEAD.format(name=name, up=up) + json.dumps(a, indent=2, ensure_ascii=False) + "\n",
            p["files"][1]: _readme(a, answers.get("about", ""))}


def create(answers, root=ROOT):
    """Write the add-on's folder; the files written (absolute paths). Refused before anything is written."""
    written = []
    for rel, text in texts(answers, root).items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "x", encoding="utf-8", newline="\n") as f:
            f.write(text)
        written.append(path)
    return written


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    with open(argv[0], encoding="utf-8") as f:
        answers = json.load(f)
    try:
        for w in create(answers):
            print("wrote", os.path.relpath(w, ROOT).replace(os.sep, "/"))
    except ValueError as e:
        print("not written:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

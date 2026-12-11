#!/usr/bin/env python3
"""Make a roboBASIC template into a variant's program (proposal 0080, group E): the say_, hear_ and read_ routines
it asks for, written for the variant's ports and add-ons, and its commands from the robot's list.

    import maker
    text, moves = maker.make(template_text, robot, "current")      # robot: a Software/robots.py Robot
    maker.plan(robot, "stock")                                       # what it answers by, hears, reads
    maker.missing(robot, "stock", ["live", "distance"])              # what a program needs that it hasn't

A template says what it means and never names a port, a sensor or a threshold:

    ' Needs: live, distance           what it needs (words below); a variant without one isn't made one
    '@DECLARE@                        where the routines' DIMs and the variant's header go (after its own DIMs)
    SayStep = 3 : SayCount = 1 : GOSUB say_step      a step (counted in beeps only where SayCount = 1)
    SayTag = 84 : SayVal = TiltRaw : GOSUB say_reading
    GOSUB hear_command : GOSUB do_command            the next command (Cmd, 0 for none), and doing it
    GOSUB read_distance                              Dist (the first sensor's raw reading), Blocked (any says so)
    GOSUB read_tilt                                  TiltRaw, Tilted (1 if it's lying down)
    GOSUB read_light                                 Light
    '@ROUTINES@                       where the routines go (before '@LIBRARY_MOVES@)

**Answering** (the variant's talks(): Software/robots.py): a live link -> routines/say-uart.bas, its baud from the
port; signs only -> the picked sign's (beeps: say-buzzer.bas; lcd: say-display.bas); nothing -> say-none.bas.
**Hearing:** the live link (hear-uart.bas) and the IR remote, where an add-on hears it ("program": {"robobasic":
{"hears": "ir"}}: hear-ir.bas, its keys from the commands list). **Reading:** each fitted add-on that gives distance,
tilt or light and says how a program reads it (its "program" section, else its sensor model's "robobasic" in
Software/sensors.json), on the pin its place gives; a threshold the variant's body drawing has measured (its part's
"blocked") wins over the model's. What can't be read (no way written yet, no pin placed) is left out, and the made
program's header says what and why.

Needs words: live (a live link), answers (any way of answering), commands (a way to hear them), and what add-ons
give that a read_ routine is made for (distance, tilt, light). Standard library only.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTINES = os.path.join(HERE, "routines")
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import addons   # noqa: E402  (Software/addons.py)
import body     # noqa: E402  (Software/body.py: the variant's drawing, its measured thresholds)
import jsonc    # noqa: E402

SENSORS = os.path.normpath(os.path.join(HERE, "..", "..", "sensors.json"))
SAY_FILES = {"live": "say-uart.bas", "beeps": "say-buzzer.bas", "lcd": "say-display.bas", None: "say-none.bas"}
# The beeps' pitches: PROVISIONAL until they're picked from a recording at the robot (proposal 0080, step F1)
TONES = {"tens": "C", "units": "G"}
# The variables the maker declares: a template uses them, never DIMs them itself
DECLARED = ("SayStep", "SayCount", "SayTag", "SayVal", "Cmd", "RdA", "RdB", "Dist", "Blocked", "TiltRaw", "Tilted", "Light")
# What a read_ routine is made for, by what an add-on gives, and what a program would read but has no routine for yet
# (Software/Addons/types.json "program": "reads" or "not yet", proposal 0119 part C)
READS = tuple(g for g, d in addons.WORDS["gives"].items() if d.get("program") == "reads")
NOT_YET = tuple(g for g, d in addons.WORDS["gives"].items() if d.get("program") == "not yet")
NEEDS_RE = re.compile(r"^'\s*Needs:\s*(.+)$", re.M)
DIM_RE = re.compile(r"^\s*DIM\s+([A-Za-z_]\w*)", re.M | re.I)
LABEL_RE = re.compile(r"^([A-Za-z_]\w*):", re.M)
DECLARE, ROUTINES_MARK = "'@DECLARE@", "'@ROUTINES@"


class NeedsError(ValueError):
    """A variant hasn't what a program needs."""


def _sensors():
    return jsonc.load(SENSORS).get("sensors", {})


def _section(text, name):
    """A routine file's '@declare or '@routines part."""
    m = re.search(r"^'@" + name + r"\s*$(.*?)(?=^'@\w+\s*$|\Z)", text, re.S | re.M)
    return m.group(1).strip("\n") if m else ""


def _routine_file(name, **fill):
    with open(os.path.join(ROUTINES, name), encoding="utf-8") as f:
        text = f.read()
    for k, v in fill.items():
        text = text.replace("{" + k + "}", str(v))
    return _section(text, "declare"), _section(text, "routines")


def _pin(pins):
    """The AD pin's number ("AD3" -> 3), or None."""
    for p in pins or []:
        m = re.fullmatch(r"AD(\d+)", str(p))
        if m:
            return int(m.group(1))
    return None


def _measured(rb, variant, addon_id):
    """A threshold the variant's body drawing has measured for this add-on's part ("blocked": {"below"|"above": n})."""
    try:
        b = body.drawing(rb, variant)
    except (OSError, ValueError, KeyError):
        return None
    for p in body.parts(b or {}).values():
        if p.get("addon") == addon_id and isinstance(p.get("blocked"), dict):
            return {k: v for k, v in p["blocked"].items() if k in ("below", "above")} or None
    return None


def _read_how(a, settings, sensors):
    """How a program reads this add-on (its program section, else its sensor model's), and the part's name."""
    own = (a.get("program") or {}).get("robobasic")
    if own and own.get("read"):
        return own, a.get("name", a["id"])
    sim = (a.get("simulate") or {}).get("sensor")
    if isinstance(sim, dict):                      # chosen by a setting
        sim = sim.get("choose", {}).get((settings or {}).get(sim.get("setting"), ""))
    model = sensors.get(sim) if isinstance(sim, str) else None
    if model and model.get("robobasic"):
        return model["robobasic"], model.get("name", sim)
    return None, a.get("name", a["id"])


def plan(rb, variant=None):
    """What a variant's programs answer by, hear and read: {"answers", "baud", "hears", "ir_keys", "reads": {give:
    [{"addon", "part", "pin", "samples", "blocked", "fallen", "absent_above", "measured"}]}, "left_out": [why]}."""
    variant = variant or rb.main()
    t = rb.talks(variant)
    answers = "live" if t["how"] == "live" else (t.get("sign") if t["how"] == "signs" else None)
    baud = None
    for e in (rb.ports() or {}).values():
        if isinstance(e, dict) and e.get("pc") in ("serial", "ble-nus") and "commands" in e.get("carries", []):
            baud = e.get("baud")
    fitted = rb.fitted(variant)
    for a, s in fitted:                            # a link add-on's own speed
        im = addons.impact(a, s)
        if im.get("pc") == "serial" and im.get("baud"):
            baud = im["baud"]
    hears = (["uart"] if answers == "live" else [])
    sensors, reads, left = _sensors(), {}, []
    if answers is None:
        left.append("it can't answer: no live link and no sign")
    elif answers == "beeps":
        left.append("readings: a number can't be beeped")
    for a, s in fitted:
        im = addons.impact(a, s)
        prog = (a.get("program") or {}).get("robobasic") or {}
        if prog.get("hears") == "ir" and "ir" not in hears:
            hears.append("ir")
        for give in [g for g in im["gives"] if g in READS]:
            how, part = _read_how(a, s, sensors)
            pin = _pin(im.get("pins"))
            name = a.get("name", a["id"])
            if not how:
                left.append(f"{give} from {name}: no way to read it written yet")
                continue
            if pin is None:
                left.append(f"{give} from {name}: its pin isn't placed")
                continue
            measured = _measured(rb, variant, a["id"])
            reads.setdefault(give, []).append({
                "addon": a["id"], "part": part, "pin": pin, "samples": how.get("samples", 1),
                "blocked": measured or how.get("blocked"), "measured": bool(measured),
                "fallen": how.get("fallen"), "absent_above": how.get("absent_above")})
    for a, s in fitted:                            # what's given and never read: heading, scan, ...
        for g in addons.impact(a, s)["gives"]:
            if g in NOT_YET and not any(g in x for x in left):
                left.append(f"{g} from {a.get('name', a['id'])}: no way to read it written yet")
    for srcs in reads.values():                  # one with a threshold first: its reading is Dist (TiltRaw)
        srcs.sort(key=lambda s: not (s["blocked"] or s["fallen"]))
    if answers == "live" and not baud:
        left.append("its link's speed: neither its port nor its link add-on says it (\"baud\"), so it can't answer live")
    return {"answers": answers, "baud": baud, "hears": hears, "reads": reads, "left_out": left}


def needs_of(text):
    """The needs a template or program says ("' Needs: live, distance (why)"), as a list of words."""
    m = NEEDS_RE.search(text)
    return [w.strip() for w in m.group(1).split("(")[0].split(",") if w.strip()] if m else []   # a note in brackets after


def missing(rb, variant, needs, p=None):
    """The needs a variant hasn't, each in words ("distance: Stock has no distance sensor a program can read")."""
    p = p or plan(rb, variant)
    name = rb.variants().get(variant, {}).get("name", variant)
    out = []
    for n in needs:
        if n == "live" and p["answers"] != "live":
            out.append(f"live: {name} has no live link")
        elif n == "answers" and not p["answers"]:
            out.append(f"answers: {name} has no way to answer")
        elif n == "commands" and not p["hears"]:
            out.append(f"commands: {name} can't be told anything (no link, no remote)")
        elif n in READS and n not in p["reads"]:
            out.append(f"{n}: {name} has nothing a program can read it from")
        elif n not in ("live", "answers", "commands") + READS:
            out.append(f"{n}: not a need the maker knows (live, answers, commands, {', '.join(READS)})")
    return out


def commands(rb):
    """The robot's commands list ({name: {"letter", "ir", "move" | "does"}}), or {} without one."""
    try:
        path = rb.path("commands")
    except (KeyError, ValueError):
        return {}
    return jsonc.load(path).get("commands", {}) if path and os.path.isfile(path) else {}


def commands_problems(cmds, moves=None):
    """What's wrong with a commands list (check_all.py): a letter or key twice, a move not in the library,
    neither a move nor a "does", or both."""
    bad, letters, keys = [], {}, {}
    for name, c in cmds.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            bad.append(f"{name}: a command's name is lower case, letters, digits and _ (its routine is cmd_<name>)")
        if ("move" in c) == ("does" in c):
            bad.append(f"{name}: either a move or a does, not both or neither")
        if "letter" not in c and "ir" not in c:
            bad.append(f"{name}: no letter and no remote key")
        if "letter" in c:
            if not (isinstance(c["letter"], str) and len(c["letter"]) == 1 and 33 <= ord(c["letter"]) <= 126):
                bad.append(f"{name}: letter is one printable character")
            elif c["letter"] in letters:
                bad.append(f"{name}: letter {c['letter']!r} is {letters[c['letter']]}'s too")
            else:
                letters[c["letter"]] = name
        if "ir" in c:
            if not (isinstance(c["ir"], int) and not isinstance(c["ir"], bool) and 1 <= c["ir"] <= 255):
                bad.append(f"{name}: ir is the remote key's number, 1 to 255")
            elif c["ir"] in keys:
                bad.append(f"{name}: remote key {c['ir']} is {keys[c['ir']]}'s too")
            else:
                keys[c["ir"]] = name
        if moves is not None and "move" in c and c["move"] not in moves:
            bad.append(f"{name}: move {c['move']!r} isn't in the move library")
        unknown = set(c) - {"letter", "ir", "move", "does", "note"}
        if unknown:
            bad.append(f"{name}: {', '.join(sorted(unknown))} isn't a command's field (letter, ir, move, does, note)")
    return bad


def _library(rb):
    try:
        with open(rb.path("library"), encoding="utf-8") as f:
            return {m["name"]: m for m in json.load(f)["moves"]}
    except (OSError, KeyError, ValueError):
        return {}


def _read_routine(give, sources):
    """read_<give>: each source read on its pin (two samples averaged where it says), its rule applied."""
    out = [f"read_{give}:"]
    if give == "distance":
        out += ["\tBlocked = 0"]
    elif give == "tilt":
        out += ["\tTilted = 0"]
    for i, src in enumerate(sources):
        out.append(f"\t' {src['part']} on AD{src['pin']}" + (" (its threshold measured)" if src["measured"] else ""))
        out.append(f"\tRdA = AD({src['pin']})")
        if src["samples"] == 2:
            out += ["\tDELAY 20", f"\tRdB = AD({src['pin']})", "\tRdA = RdA / 2", "\tRdB = RdB / 2", "\tRdA = RdA + RdB"]
        if give == "distance":
            if i == 0:
                out.append("\tDist = RdA")
            for side, n in (src["blocked"] or {}).items():
                out.append(f"\tIF RdA {'<' if side == 'below' else '>'} {n} THEN Blocked = 1")
        elif give == "tilt":
            if i == 0:
                out.append("\tTiltRaw = RdA")
            skip = f"read_{give}_{i}_done"
            if src.get("absent_above") is not None:
                out.append(f"\tIF RdA > {src['absent_above']} THEN GOTO {skip}")
            for side, n in (src["fallen"] or {}).items():
                out.append(f"\tIF RdA {'<' if side == 'below' else '>'} {n} THEN Tilted = 1")
            if src.get("absent_above") is not None:
                out.append(f"{skip}:")
        elif give == "light" and i == 0:
            out.append("\tLight = RdA")
    out.append("\tRETURN")
    return out


def make(text, rb, variant=None, name="the program"):
    """The template made into the variant's program: (text, [library moves its commands use]). A template
    without '@ROUTINES@ is returned as it is (it's not made this way yet). NeedsError if the variant hasn't
    what it needs."""
    if ROUTINES_MARK not in text:
        return text, []
    if DECLARE not in text:
        raise ValueError(f"{name}: it has {ROUTINES_MARK} but no {DECLARE} (where its routines' DIMs go)")
    variant = variant or rb.main()
    nl = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")
    p = plan(rb, variant)
    if p["answers"] == "live" and not p["baud"]:
        raise ValueError(f"{name}: {variant} answers live, but its port and its link add-on don't say the speed (\"baud\")")
    lacking = missing(rb, variant, needs_of(text), p)
    if lacking:
        raise NeedsError(f"{name} can't be made for {variant}: " + "; ".join(lacking))
    clash = sorted(set(DIM_RE.findall(text)) & set(DECLARED + ("SayD", "SayT", "SayU", "SayK", "HearKey")))
    if clash:
        raise ValueError(f"{name} declares {', '.join(clash)} itself: the maker declares those")
    labels = set(LABEL_RE.findall(text))
    vname = rb.variants().get(variant, {}).get("name", variant)

    # the header and the declarations
    said = {"live": f"over its live link ({p['baud']} baud)", "beeps": "by beeps (counted steps only)",
            "lcd": "on its LCD", None: "nothing (it has no way to answer)"}[p["answers"]]
    head = [f"' Made for {rb.data.get('name', rb.name)}'s {vname} ({variant}) by Software/Programming/robobasic/maker.py:",
            f"'   answers {said}; hears " + (", ".join({"uart": "its link", "ir": "the IR remote"}[h] for h in p["hears"]) or "nothing") + ";",
            "'   reads " + ("; ".join(f"{g} ({', '.join(src['part'] + ' AD' + str(src['pin']) for src in srcs)})"
                                     for g, srcs in p["reads"].items()) or "nothing") + "."]
    head += [f"'   Left out: {why}." for why in p["left_out"]]
    if p["answers"] == "beeps":
        head.append("'   The beeps' pitches are provisional until they're picked at the robot (proposal 0080, step F1).")
    dims = [f"DIM {v} AS BYTE" for v in DECLARED]
    say_dims, say_body = _routine_file(SAY_FILES[p["answers"]], baud=p["baud"], **TONES)
    dims += [d for d in say_dims.splitlines() if d.startswith("DIM")]
    body_lines = ["'================================================", "' Made for this variant (don't edit them here: the maker writes them)", say_body, ""]

    # hearing and doing commands (step E2)
    cmds, lib = commands(rb), _library(rb)
    usable, left_cmds, used_moves = {}, [], []
    for cname, c in cmds.items():
        if "move" in c:
            ok = (lib.get(c["move"], {}).get("variants", {}).get(variant, {}).get("valid", bool(lib.get(c["move"]))))
            if not ok:
                left_cmds.append(f"{cname} ({c['move']}: not a move {vname} can do)")
                continue
        elif f"cmd_{cname}" not in labels:
            continue                                # the template has no routine for it: not this program's
        usable[cname] = c
    if "ir" in p["hears"]:
        d, b = _routine_file("hear-ir.bas", ir_keys="\n".join(
            f"\tIF HearKey = {c['ir']} THEN Cmd = {ord(c['letter']) if 'letter' in c else 200 + i}"
            for i, (cname, c) in enumerate(usable.items()) if "ir" in c))
        dims += [x for x in d.splitlines() if x.startswith("DIM")]
        body_lines += [b, ""]
    if "uart" in p["hears"]:
        _, b = _routine_file("hear-uart.bas", baud=p["baud"])
        body_lines += [b, ""]
    hear = ["' hear_command: Cmd = the next command's code (its letter's, or a remote key's), 0 for none", "hear_command:", "\tCmd = 0"]
    hear += [f"\tGOSUB hear_{h}" + ("" if i == len(p["hears"]) - 1 else "\n\tIF Cmd > 0 THEN RETURN") for i, h in enumerate(p["hears"])]
    hear.append("\tRETURN")
    body_lines += hear + [""]
    do = ["' do_command: Cmd's command, from the robot's commands list (its commands.json)", "do_command:"]
    tail = []
    for i, (cname, c) in enumerate(usable.items()):
        code = ord(c["letter"]) if "letter" in c else 200 + i
        do.append(f"\tIF Cmd = {code} THEN GOTO dc_{cname}")
        tail += [f"dc_{cname}:", f"\tGOSUB mv_{c['move']}" if "move" in c else f"\tGOSUB cmd_{cname}", "\tRETURN"]
        if "move" in c:
            used_moves.append(c["move"])
    do.append("\tRETURN")
    body_lines += do + tail + [""]
    if left_cmds:
        head.append("'   Commands left out: " + "; ".join(left_cmds) + ".")

    # reading (step E5)
    for give in READS:
        if give in p["reads"]:
            body_lines += _read_routine(give, p["reads"][give]) + [""]
        else:
            body_lines += [f"read_{give}:\t\t\t' nothing to read it from on this variant", "\tRETURN", ""]

    text = text.replace(DECLARE, "\n".join(head + dims), 1)
    text = text.replace(ROUTINES_MARK, "\n".join(body_lines).rstrip("\n"), 1)
    return text.replace("\n", nl), used_moves

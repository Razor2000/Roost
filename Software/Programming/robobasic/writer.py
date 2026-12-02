#!/usr/bin/env python3
"""Write a robot's move library as roboBASIC subroutines, and prove they read back as it: the shared roboBASIC writer
(proposal 0104), for any robot programmed in roboBASIC. Nothing here reads a robot's folder: its library's path, its
reader setup (reader.setup()) and its listing's header come in.

    import writer
    text, moves, n_move_lines = writer.make("library/moves.json", reader.setup(robot), only=["bow"], into_text=template)

Each move becomes a subroutine called mv_<name> (GOSUB mv_bow_pose ... RETURN). Only the servos a move sets are
written; blank fields leave the others alone. A move whose speed comes from the caller has no SPEED line, as in the
original routine. Standard library only.
"""

import json
import os
import tempfile

import reader   # the shared roboBASIC reader, beside this file

GROUP_ORDER = [("G6A", 0), ("G6D", 18), ("G6B", 6), ("G6C", 12)]   # legs first, as Hitec does


def label(name):
    return "mv_" + name


def move_lines(mv):
    out = [f"{label(mv['name'])}:"]
    high = False
    speed = None
    for fr in mv["frames"]:
        if fr["speed"] is not None and fr["speed"] != speed:
            out.append(f"\tSPEED {fr['speed']}")
            speed = fr["speed"]
        hs = fr.get("highspeed", False)
        if hs != high:
            out.append("\tHIGHSPEED SETON" if hs else "\tHIGHSPEED SETOFF")
            high = hs
        s = fr["servos"]
        moved = False
        for g, base in GROUP_ORDER:
            vals = s[base:base + 6]
            if any(v is not None for v in vals):
                out.append(f"\tMOVE {g}," + ",".join("" if v is None else f"{v:4d}" for v in vals))
                moved = True
        if moved:
            out.append("\tWAIT")
        if fr.get("hold_ms"):
            out.append(f"\tDELAY {fr['hold_ms']}")
    if high:
        out.append("\tHIGHSPEED SETOFF")
    out.append("\tRETURN")
    return out


def check_round_trip(path, lib, robot):
    """The library's moves that don't read back from the file as their frames (robot: reader.setup())."""
    prog = reader.Program(path, robot=robot)
    bad = []
    for mv in lib["moves"]:
        frames, _ = prog.run(label(mv["name"]))
        want = [(fr["servos"], fr["speed"], fr.get("highspeed", False), fr.get("hold_ms", 0))
                for fr in mv["frames"]]
        got = [([f["raw"][c] if c in f["set"] else None for c in range(24)],
                None if f["speed_inherited"] else f["speed"], f["highspeed"],
                int(round(f["hold_s"] * 1000))) for f in frames]
        if want != got:
            bad.append(mv["name"])
    return bad


class GenError(ValueError):
    """A program that can't be made: a move not in the library, a template without its marker, a failed round trip."""


def make(lib_path, robot, only=None, into_text=None, header=None):
    """The moves (all, or the names in only) as roboBASIC subroutines: the MoveLibrary.bas listing, or, with
    into_text (a template's text), the template with its '@LIBRARY_MOVES@ line replaced by them. Returns
    (text with "\n" line ends, the moves written, how many MOVE lines). Proves every mv_ subroutine reads back as
    the library's frames (GenError if not). A function, not a process, so the Control Room and the hosted
    copy's Python (proposal 0096, Decision 0052) make programs in one go. robot: reader.setup() of the
    robot it's for; header(lib): the listing's opening lines, the robot's own words."""
    lib = json.load(open(lib_path, encoding="utf-8"))
    if only:
        want = [n.strip().lower() for n in (only.split(",") if isinstance(only, str) else only) if n.strip()]
        names = {m["name"] for m in lib["moves"]}
        missing = [n for n in want if n not in names]
        if missing:
            raise GenError("Not in the library: " + ", ".join(missing))
        lib["moves"] = [m for m in lib["moves"] if m["name"] in want]
    lines = [] if into_text is not None else (header(lib) if header else [])
    for mv in lib["moves"]:
        c = mv["check"]
        lines += ["'================================================",
                  f"' {mv['name']}: {mv['origin']}; {mv['status']}; balance check {c['result']} "
                  f"{c['worst_margin_mm']:+.0f} mm" + ("; goes to the floor" if mv["floor"] else "")
                  + ("; MOVES THE DART TRIGGER (ch 16)" if mv["sets_trigger"] else "")]
        lines += move_lines(mv)
    if into_text is not None:
        tpl = into_text.replace("\r\n", "\n").split("\n")
        marks = [i for i, l in enumerate(tpl) if l.strip() == "'@LIBRARY_MOVES@"]
        if len(marks) != 1:
            raise GenError("The template needs exactly one '@LIBRARY_MOVES@ line")
        lines = tpl[:marks[0]] + lines + tpl[marks[0] + 1:]
        while lines and not lines[-1].strip():
            lines.pop()
    text = "\n".join(lines) + "\n"
    with tempfile.TemporaryDirectory() as d:       # the round trip reads a file (the interpreter's way)
        path = os.path.join(d, "check.bas")
        with open(path, "w", encoding="latin-1", newline="\r\n") as f:
            f.write(text)
        bad = check_round_trip(path, lib, robot)
    if bad:
        raise GenError("Round trip FAILED for: " + ", ".join(bad))
    return text, [m["name"] for m in lib["moves"]], sum(1 for l in lines if l.strip().upper().startswith("MOVE"))

#!/usr/bin/env python3
"""Make the RoboNova's programs, the same way every time, for each variant (proposals 0060, 0096).

    .venv/Scripts/python.exe Software/roboBasic/regenerate_all.py              # in place
    .venv/Scripts/python.exe Software/roboBasic/regenerate_all.py --out-dir D  # elsewhere (checks)

    import regenerate_all
    text, made_from = regenerate_all.make_program("Zero-Check", "stock")   # one program for one variant

The rule (Development/Coding-Standards.md): a made program is never edited by hand.
  - MoveLibrary.bas           <- Simulation/moves/library/moves.json (gen_bas.py): a listing, kept here
  - <Name>.bas                <- <Name>.template.bas + the moves in <Name>.template.moves.txt (and, where the
                                 template asks, the say_/hear_/read_ routines for the variant: the shared
                                 maker, Software/Programming/robobasic/maker.py, proposal 0080 group E)
  - Routines.bas              <- Simulation/moves/routines.json (make_routines.py; its template kept here)
  - Get-It-Working.bas        <- make_probe.py (it was Probe.bas until 2026-12-02: proposal 0107)
  - Safe-Idle.bas, the factory program: by hand, kept here and copied in
  - Mission/sessions-built.json    <- Mission/sessions.json + the programs (../../Software/Filming/make_sessions.py)
What's downloaded goes in Programs/<variant>/ (proposal 0060): the programs robot.json's "programming":
{"for_variants"} gives each variant ("every"; "talks_back" only one that talks back). Every program is made by
a function call, never a separate process, so the Control Room makes one for a variant on the PC, and the
hosted copy makes it in the page with the same Python (Pyodide: proposal 0096, Decision 0052). Only the
filming sessions' timelines are still made by running make_sessions.py. Which programs each variant holds and
writing them are the shared part, Software/Programming/robobasic/regenerate.py (proposal 0119 part F); this keeps
the RoboNova's own: its templates, listings and the dart rule.
"""

import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))          # the robot's folder (Humanoid/RoboNova1)
TOP = os.path.normpath(os.path.join(REPO, "..", ".."))           # the repository: <Kind>/<Name>/
MOVES = os.path.join(REPO, "Simulation", "moves")
PY = sys.executable
CHANGED = []                      # in place: the files regenerate() wrote because their text changed

sys.path.insert(0, os.path.join(TOP, "Software"))
sys.path.insert(0, os.path.join(TOP, "Software", "Programming", "robobasic"))
sys.path.insert(0, MOVES)
sys.path.insert(0, HERE)
import robots          # noqa: E402  (Software/robots.py: its variants, and which talk back)
import maker           # noqa: E402  (the shared roboBASIC maker: a template's say_/hear_/read_ routines for a variant)
import gen_bas         # noqa: E402  (the library's moves into a program)
import make_routines   # noqa: E402  (the course routines' template)
import make_probe      # noqa: E402  (Get-It-Working.bas)
import regenerate as shared   # noqa: E402  (the shared part of every roboBASIC robot's maker)


def _robot():
    return robots.Robot(os.path.relpath(REPO, TOP).replace(os.sep, "/"))


def programs():
    """[(name, template, move list file)] for every template with a move list."""
    out = []
    for tpl in sorted(glob.glob(os.path.join(HERE, "*.template.bas"))):
        name = os.path.basename(tpl)[:-len(".template.bas")]
        moves = tpl[:-len(".bas")] + ".moves.txt"
        if name != "Routines" and os.path.isfile(moves):
            out.append((name, tpl, moves))
    return out


for_variants = shared.for_variants


def _read(path):
    with open(path, encoding="latin-1") as f:
        return f.read().replace("\r\n", "\n")


def make_program(name, variant, rb=None):
    """One program, made for one variant: (its text, "\n" line ends; what it was made from, in words).
    ValueError if it can't be (a template asking for what the variant hasn't, a move not in the library)."""
    rb = rb or _robot()
    if name == make_probe.NAME:
        return make_probe.text(), "make_probe.py"
    if name == "Routines":
        tpl, order = make_routines.make()
        return gen_bas.make(only=order, into_text=tpl)[0], f"routines.json (make_routines.py) + {len(order)} library moves"
    tpl = os.path.join(HERE, name + ".template.bas")
    moves = tpl[:-len(".bas")] + ".moves.txt"
    if os.path.isfile(tpl) and os.path.isfile(moves):
        text = _read(tpl)
        only = [x.strip() for x in _read(moves).replace("\n", ",").split(",") if x.strip()]
        how = f"{name}.template.bas"
        if maker.ROUTINES_MARK in text:
            text, used = maker.make(text, rb, variant, name)
            only = list(dict.fromkeys(only + used))
            how += f" + its routines for {variant} (maker.py)"
        made, written, _ = gen_bas.make(only=only, into_text=text)
        return made, f"{how} + {len(written)} library moves"
    hand = os.path.join(HERE, name + ".bas")
    if os.path.isfile(hand):
        return _read(hand), f"{name}.bas, written by hand"
    raise ValueError(f"{name}: no template, no generator and no hand-written copy here")


# Hazard G1 (Development/Hazard-Log.md): the dart moves only behind a deliberate key, never in an automatic program.
# One list, read by its checks too (Software/robot_checks.py).
AUTOMATIC = ["Mapping-Robot", "Calibration", "Routines", "Power-Test", "Zero-Check", "Calibration-Simple", "Speed-Test"]
DART_MOVES = ("mv_dart_load", "mv_dart_fire")


def check_program(name, text, variant):
    """The RoboNova's own rules for a made program (Software/Programming/programs.py check_made calls this):
    an automatic program never calls a dart move (hazard G1). [{level, line, text}]."""
    if name not in AUTOMATIC:
        return []
    low = text.lower()
    return [{"level": "error", "line": low[:low.index(m)].count("\n") + 1,
             "text": f"an automatic program calls {m}: the dart moves only behind a deliberate key (hazard G1)"}
            for m in DART_MOVES if m in low]


def listings():
    """The files kept with the sources: {file name: text}."""
    routines_tpl, _ = make_routines.make()
    return {"MoveLibrary.bas": gen_bas.make()[0], "Routines.template.bas": routines_tpl}


def _once(name):
    """A program the same for every variant: one whose template doesn't ask for its routines (made once)."""
    tpl = os.path.join(HERE, name + ".template.bas")
    return not (os.path.isfile(tpl) and maker.ROUTINES_MARK in _read(tpl))


def regenerate(out_dir=None):
    """Write every made program, into out_dir (default: where each lives). Returns [(written path, where the
    kept copy lives)]."""
    rb = _robot()
    made = shared.regenerate(rb, make_program, out_dir, CHANGED, once=_once,
                             listings=[(name, os.path.join(HERE, name), text) for name, text in listings().items()])
    sessions_home = os.path.join(REPO, "Mission", "sessions-built.json")   # filming sessions' timelines
    sessions_out = os.path.join(out_dir, "sessions-built.json") if out_dir else sessions_home
    r = subprocess.run([PY, "-I", os.path.join(TOP, "Software", "Filming", "make_sessions.py"), "--robot",
                        os.path.relpath(REPO, TOP).replace(os.sep, "/"), "--out", sessions_out], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: make_sessions.py\n{r.stdout}{r.stderr}")
    made.append((sessions_out, sessions_home))
    return made


if __name__ == "__main__":
    shared.main(regenerate, CHANGED, REPO)                     # the sessions' timeline: written each time, its own line
    if "--out-dir" not in sys.argv:
        print("wrote", os.path.relpath(os.path.join(REPO, "Mission", "sessions-built.json"), REPO))

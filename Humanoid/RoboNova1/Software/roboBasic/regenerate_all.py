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
filming sessions' timelines are still made by running make_sessions.py.
"""

import glob
import os
import subprocess
import sys
import tempfile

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


def for_variants(rb):
    """{variant: [program names]}: what each variant's folder holds (robot.json "programming": "for_variants": "every"
    variant's, then "talks_back" for one that talks back, or "no_link" for one that doesn't)."""
    rule = rb.data["programming"]["for_variants"]
    return {v: list(rule.get("every", [])) + list(rule.get("talks_back" if rb.talks_back(v)[0] else "no_link", []))
            for v in rb.variants()}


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


def _crlf(text):
    return text.replace("\n", "\r\n").encode("latin-1")         # CRLF, like every .bas file


def regenerate(out_dir=None):
    """Write every made program, into out_dir (default: where each lives). Returns [(written path, where the
    kept copy lives)]."""
    rb = _robot()
    programs_dir = os.path.join(REPO, rb.data["programming"]["programs"])
    files = [(name, os.path.join(HERE, name), text) for name, text in listings().items()]
    same = {}                                                   # a program that doesn't ask for its routines: made once
    for v, names in for_variants(rb).items():
        for name in names:
            tpl = os.path.join(HERE, name + ".template.bas")
            per_variant = os.path.isfile(tpl) and maker.ROUTINES_MARK in _read(tpl)
            try:
                if per_variant:
                    text = make_program(name, v, rb)[0]
                else:
                    if name not in same:
                        same[name] = make_program(name, v, rb)[0]
                    text = same[name]
            except ValueError as e:
                sys.exit(f"FAILED: {e}")
            files.append((os.path.join(v, name + ".bas"), os.path.join(programs_dir, v, name + ".bas"), text))
    made = []
    for rel, home, text in files:
        data = _crlf(text)
        if out_dir:
            out = os.path.join(out_dir, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)
            made.append((out, home))
        else:
            if not os.path.isfile(home) or open(home, "rb").read() != data:
                os.makedirs(os.path.dirname(home), exist_ok=True)
                with open(home, "wb") as f:
                    f.write(data)
                CHANGED.append(home)
            made.append((home, home))
    sessions_home = os.path.join(REPO, "Mission", "sessions-built.json")   # filming sessions' timelines
    sessions_out = os.path.join(out_dir, "sessions-built.json") if out_dir else sessions_home
    r = subprocess.run([PY, "-I", os.path.join(TOP, "Software", "Filming", "make_sessions.py"), "--robot",
                        os.path.relpath(REPO, TOP).replace(os.sep, "/"), "--out", sessions_out], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: make_sessions.py\n{r.stdout}{r.stderr}")
    made.append((sessions_out, sessions_home))
    return made


if __name__ == "__main__":
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else None
    with tempfile.TemporaryDirectory():
        made = regenerate(out_dir)
    for path in ([p for p, _ in made] if out_dir else CHANGED + [made[-1][1]]):
        print("wrote", path if out_dir else os.path.relpath(path, REPO))
    if not out_dir:
        print(f"{len(made) - 1} programs and listings, {len(CHANGED)} changed")

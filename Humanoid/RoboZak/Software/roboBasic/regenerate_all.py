#!/usr/bin/env python3
"""Make the RoboZak's programs, the same way every time, for each variant (proposals 0060, 0096).

    .venv/Scripts/python.exe Humanoid/RoboZak/Software/roboBasic/regenerate_all.py              # in place
    .venv/Scripts/python.exe Humanoid/RoboZak/Software/roboBasic/regenerate_all.py --out-dir D  # elsewhere (checks)

    import regenerate_all
    text, made_from = regenerate_all.make_program("Get-It-Working", "stock")   # one program for one variant

So far one program: Get-It-Working.bas, the controller's side of stages 2 to 4 over the link (proposal 0107), made by
the shared maker (Software/Programming/robobasic/probe.py) with the RoboZak's servo directions. What's downloaded
goes in Programs/<variant>/ (proposal 0060): the programs robot.json's "programming": {"for_variants"} gives each
variant ("talks_back": only one that talks back: its Bluetooth module). A made program is never edited by hand.
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))          # the robot's folder (Humanoid/RoboZak)
TOP = os.path.normpath(os.path.join(REPO, "..", ".."))           # the repository
CHANGED = []                      # in place: the files regenerate() wrote because their text changed

sys.path.insert(0, os.path.join(TOP, "Software"))
sys.path.insert(0, os.path.join(TOP, "Software", "Programming", "robobasic"))
import robots          # noqa: E402  (Software/robots.py: its variants, and which talk back)
import addons          # noqa: E402  (Software/addons.py: its add-ons, and the channels they keep out)
import jsonc           # noqa: E402
import probe           # noqa: E402  (the shared maker of Get-It-Working.bas)

# The RoboZak's servo directions (robot.json "programming": "dirs"): the DIR lines of every program on its CDs
# (Third-Party/README.md: the 20-joint remote program and the others agree). They differ from the RoboNova's on ch 4
# and ch 22, the hip rolls.
DIRS = probe.dirs_of(jsonc.load(os.path.join(REPO, "robot.json")))
NEVER = addons.never_grouped(addons.in_folder(os.path.join(REPO, "Addons")))   # none: the RoboZak has no dart trigger
MADE_BY = "Humanoid/RoboZak/Software/roboBasic/regenerate_all.py"


def _robot():
    return robots.Robot(os.path.relpath(REPO, TOP).replace(os.sep, "/"))


def for_variants(rb):
    """{variant: [program names]}: what each variant's folder holds (robot.json "programming": "for_variants": "every"
    variant's, then "talks_back" for one that talks back, or "no_link" for one that doesn't)."""
    rule = rb.data["programming"]["for_variants"]
    return {v: list(rule.get("every", [])) + list(rule.get("talks_back" if rb.talks_back(v)[0] else "no_link", []))
            for v in rb.variants()}


def make_program(name, variant, rb=None):
    """One program, made for one variant: (its text, "\n" line ends; what it was made from, in words).
    ValueError if it can't be."""
    if name == probe.NAME:
        return probe.text(never=NEVER, dirs=DIRS, made_by=MADE_BY), "probe.py, with the RoboZak's servo directions"
    raise ValueError(f"{name}: the RoboZak has no maker for it yet (only {probe.NAME})")


def check_program(name, text, variant):
    """The RoboZak's own rules for a made program (programs.py check_made calls this): none yet."""
    return []


def _crlf(text):
    return text.replace("\n", "\r\n").encode("latin-1")         # CRLF, like every .bas file


def regenerate(out_dir=None):
    """Write every made program, into out_dir (default: where each lives). Returns [(written path, where the
    kept copy lives)]."""
    rb = _robot()
    programs_dir = os.path.join(REPO, rb.data["programming"]["programs"])
    made = []
    for v, names in for_variants(rb).items():
        for name in names:
            try:
                text = make_program(name, v, rb)[0]
            except ValueError as e:
                sys.exit(f"FAILED: {e}")
            rel, home = os.path.join(v, name + ".bas"), os.path.join(programs_dir, v, name + ".bas")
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
    return made


if __name__ == "__main__":
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else None
    with tempfile.TemporaryDirectory():
        made = regenerate(out_dir)
    for path in ([p for p, _ in made] if out_dir else CHANGED):
        print("wrote", path if out_dir else os.path.relpath(path, REPO))
    if not out_dir:
        print(f"{len(made)} programs, {len(CHANGED)} changed")

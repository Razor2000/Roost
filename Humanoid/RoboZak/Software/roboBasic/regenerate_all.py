#!/usr/bin/env python3
"""Make the RoboZak's programs, the same way every time, for each variant (proposals 0060, 0096).

    .venv/Scripts/python.exe Humanoid/RoboZak/Software/roboBasic/regenerate_all.py              # in place
    .venv/Scripts/python.exe Humanoid/RoboZak/Software/roboBasic/regenerate_all.py --out-dir D  # elsewhere (checks)

    import regenerate_all
    text, made_from = regenerate_all.make_program("Get-It-Working", "stock")   # one program for one variant

So far one program: Get-It-Working.bas, the controller's side of stages 2 to 4 over the link (proposal 0107), made by
the shared maker from the RoboZak's own files: its servo directions (robot.json "programming": "dirs": the DIR lines
of every program on its CDs, Third-Party/README.md; they differ from the RoboNova's on ch 4 and ch 22, the hip rolls)
and its add-ons (none keeps a channel out: it has no dart trigger). Everything but which programs it has is the
shared part, Software/Programming/robobasic/regenerate.py (proposal 0119 part F). What's downloaded goes in
Programs/<variant>/ (proposal 0060). A made program is never edited by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))          # the robot's folder (Humanoid/RoboZak)
TOP = os.path.normpath(os.path.join(REPO, "..", ".."))           # the repository
CHANGED = []                      # in place: the files regenerate() wrote because their text changed

sys.path.insert(0, os.path.join(TOP, "Software"))
sys.path.insert(0, os.path.join(TOP, "Software", "Programming", "robobasic"))
import robots          # noqa: E402  (Software/robots.py: its variants, and which talk back)
import probe           # noqa: E402  (the shared maker of Get-It-Working.bas)
import regenerate as shared   # noqa: E402  (the shared part of every roboBASIC robot's maker)

MADE_BY = "Humanoid/RoboZak/Software/roboBasic/regenerate_all.py"
for_variants = shared.for_variants


def _robot():
    return robots.Robot(os.path.relpath(REPO, TOP).replace(os.sep, "/"))


def make_program(name, variant, rb=None):
    """One program, made for one variant: (its text, "\n" line ends; what it was made from, in words).
    ValueError if it can't be."""
    if name == probe.NAME:
        return shared.probe_program(rb or _robot(), MADE_BY)
    raise ValueError(f"{name}: the RoboZak has no maker for it yet (only {probe.NAME})")


def check_program(name, text, variant):
    """The RoboZak's own rules for a made program (programs.py check_made calls this): none yet."""
    return []


def regenerate(out_dir=None):
    """Write every made program, into out_dir (default: where each lives). Returns [(written path, where the
    kept copy lives)]."""
    return shared.regenerate(_robot(), make_program, out_dir, CHANGED)


if __name__ == "__main__":
    shared.main(regenerate, CHANGED, REPO)

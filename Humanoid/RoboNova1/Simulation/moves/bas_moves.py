#!/usr/bin/env python3
"""The RoboNova's roboBASIC reader: the shared one (Software/Programming/robobasic/reader.py, proposal 0104), set up
with the RoboNova (its standing pose, its servos' top speed). Kept so its scripts and tests import it as before.

    from bas_moves import Program
    frames, notes = Program("Owner-Safe-Start.bas").run("bow_pose")
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "..", "..", "..", "Software"))
sys.path.insert(0, os.path.join(_HERE, "..", "..", "..", "..", "Software", "Programming", "robobasic"))
import jsonc    # noqa: E402  (JSON files with // comments, Decision 0029)
import reader   # noqa: E402  (the shared roboBASIC reader)
from reader import GROUPS, END_LABELS, Unknown, strip_comment   # noqa: E402,F401  (as before, for its scripts)

_ROBOT_DIR = os.path.normpath(os.path.join(_HERE, "..", ".."))
_ROBOT = jsonc.load(os.path.join(_ROBOT_DIR, "robot.json"))
SETUP = reader.setup(_ROBOT)
# its main variant's programs, as downloaded (proposal 0060: Programs/<variant>/): what the program tests run. Not read
# from robot.json's paths, so its sections stay ROBOT_SECTIONS below (the player's data is fingerprinted by them). Its
# main variant is robot.json "variants" "main" (proposal 0115), read apart as variants.json was, outside those sections
with open(os.path.join(_ROBOT_DIR, "robot.json"), encoding="utf-8") as _f:
    PROGRAMS = os.path.join(_ROBOT_DIR, "Programs", (jsonc.loads(_f.read()).get("variants") or {}).get("main", "stock"))
# The robot.json sections read here: the player's data (export_sim.py) is fingerprinted by them
# (Decision 0031), so a new one read here goes in this list too (test_freshness.py checks).
ROBOT_SECTIONS = reader.SECTIONS
SERVO_TOP_DEG_S = SETUP["top_deg_s"]
STANDARD_POSE = SETUP["standard_pose"]


class Program(reader.Program):
    """A roboBASIC program read for the RoboNova."""

    def __init__(self, path, settings=None, max_steps=200000):
        super().__init__(path, settings, max_steps, robot=SETUP)

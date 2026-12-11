"""The probe's dialect: Get-It-Working.bas (Probe.bas until 2026-12-02) on a RoboNova's MR-C3024
(Software/Programming/robobasic/probe.py writes the program, for each robot; the RoboNova's make_probe.py says each letter in full). One letter, then its numbers as bytes; each answer ends with a "D"
line. A controller dialect (Software/Links/README.md): commands.py checks a command against the
variant's channels and this controller's range before asking for its bytes. Its numbers and letters are the MR-C3024's
file (Software/Controllers/mr-c3024.json, proposal 0119 part D), the same the program's maker reads. Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))   # Software/
import controllers   # noqa: E402  (Software/controllers.py: the board files)

_BOARD = controllers.load("mr-c3024")
_PROBE = _BOARD["probe"]

NAME = "probe"
LABEL = "Get-It-Working.bas on a RoboNova MR-C3024"
CHANNELS = _BOARD["reads"]
MIN, MAX, CENTRE = *_BOARD["values"], _BOARD["centre"]
UNIT = _BOARD["unit"]
MOVES = True                 # library moves are in its units, so it plays them
DRIVES = "targets"           # how it's driven: a step at a time, each answered (proposal 0109, section B)
STOP = "between steps"       # all_off() is read before the next command, about 2 s a command on the RoboNova
VERSION = 7                  # 7 (RoboNova proposal 0116): a program with filmed checks runs one by number, pausing for Next.
                             # 6: a program with the zero write test (a quick test, proposal 0110) does its steps.
                             # 5 (proposal 0110): a program with stored moves runs one by number; one with none still says 4.
                             # 4: the whole nudge in one command. Since 2 (proposal 0107): pace, walk, and, once armed, rock, target and go; 3: every
                             # command short (a walk 20 units, a rock 5 each way, a go 21 units and asked again)

# its letters: who, list the channels, read the ports, hold, jog, off, all off; since version 2 pace, walk, arm, rock,
# target, go; 4 nudge; 5 run (a stored move); 6 zerotest; 7 check and next (the board file says why none is a letter
# a Bluetooth module sends by itself)
LETTERS = {k: ord(v) for k, v in _PROBE["letters"].items()}
ARM = tuple(_PROBE["arm"])   # after "arm": the two bytes that arm rock, target and go (anything else disarms)
PACE = tuple(_PROBE["pace_range"])   # ms a unit of a slow move
ROCK = (1, _PROBE["rock_max"])   # units each way
NUDGE = _PROBE["nudge_max"]  # units a nudge goes at most, either way
RUN = tuple(_PROBE["run_range"])   # a stored move's number
ZEROTEST = dict(_PROBE["zerotest"])   # the zero write test's steps
CHECK = tuple(_PROBE["check_range"])   # a filmed check's number
STEP = tuple(_PROBE["step_range"])   # a check's step number
ASKS = ("who", "list", "ad", "hold")      # "hold" takes a channel


def jog(ch, v):
    return bytes([LETTERS["jog"], ch, v])


def walk(ch, v):
    """One servo from where it is to v, a unit at a time at the pace: the slow jog."""
    return bytes([LETTERS["walk"], ch, v])


def nudge(ch, by):
    """One servo switched on where it reads, by units out (+ or -), back, and off again, in one command (each
    command waits about 2 s to be read on the robot): it answers "P <ch> <start> <out> <back>"."""
    if not isinstance(by, int) or isinstance(by, bool) or by == 0 or abs(by) > NUDGE:
        raise ValueError(f"a nudge is 1 to {NUDGE} units, one way or the other")
    return bytes([LETTERS["nudge"], ch, 100 + by])


def pace(ms):
    """How long each unit of a slow move takes (ms)."""
    if not PACE[0] <= ms <= PACE[1]:
        raise ValueError(f"a pace is {PACE[0]} to {PACE[1]} ms a unit")
    return bytes([LETTERS["pace"], ms])


def arm(on=True):
    """Arm (or disarm) the moves of every held servo: rock, target, go."""
    return bytes([LETTERS["arm"], *(ARM if on else (0, 0))])


def rock(amount):
    """Every held servo together: amount units up, back, down and back (the power ramp's load). Armed only."""
    if not ROCK[0] <= amount <= ROCK[1]:
        raise ValueError(f"a rock is {ROCK[0]} to {ROCK[1]} units each way")
    return bytes([LETTERS["rock"], amount])


def target(ch, v):
    """Where a held servo is to go when "go" is sent (nothing moves). Armed only."""
    return bytes([LETTERS["target"], ch, v])


def zerotest(step):
    """A step of the zero write test (a quick test, to be replaced by the full write of a robot's zeros): "write"
    its test servo's stored zero shifted, "measure" where SERVO and MOVE then put that servo, or write its zeros
    "back" (its robot.json says which servo and what zeros). Armed only; each ends with every servo off. It answers
    "T <step>", the measure with three readings after it."""
    if step not in ZEROTEST:
        raise ValueError("the zero write test's steps are " + ", ".join(ZEROTEST))
    return bytes([LETTERS["zerotest"], ZEROTEST[step]])


def run(n):
    """Run stored move n (the robot's own, kept in its program: its robot.json says which) to its end, from its
    standing pose. Armed only, and only with every servo the moves drive held; nothing stops one part-way but the
    robot's switch. It answers "R <n>" when the move is over."""
    if not isinstance(n, int) or isinstance(n, bool) or not RUN[0] <= n <= RUN[1]:
        raise ValueError(f"a stored move's number is {RUN[0]} to {RUN[1]}")
    return bytes([LETTERS["run"], n])


def check(n):
    """Run filmed check n (the robot's own, kept in its program: its robot.json "checks" says which) from its start.
    Armed only. It answers "& <n>", then its steps' lines; at each pause "P <k>" (send next_step(k) to go on, or
    all_off() to stop: "Z"); at its end every servo is off and it says "D"."""
    if not isinstance(n, int) or isinstance(n, bool) or not CHECK[0] <= n <= CHECK[1]:
        raise ValueError(f"a filmed check's number is {CHECK[0]} to {CHECK[1]}")
    return bytes([LETTERS["check"], n])


def next_step(k):
    """At a filmed check's pause ("P <k>"): go on to step k. Its number must match the pause's, so a stray N (as in
    the Bluetooth module's own CONNECT line) isn't taken for it."""
    if not isinstance(k, int) or isinstance(k, bool) or not STEP[0] <= k <= STEP[1]:
        raise ValueError(f"a check's step is {STEP[0]} to {STEP[1]}")
    return bytes([LETTERS["next"], k])


def go():
    """Every held servo to its target, together, 3 units a step, 21 a command (the zero pose). Armed only."""
    return bytes([LETTERS["go"]])


def off(ch):
    return bytes([LETTERS["off"], ch])


def all_off():
    return bytes([LETTERS["all_off"]])


def ask(what, ch=None):
    if what == "hold":
        return bytes([LETTERS["hold"], ch])
    if what not in ASKS:
        raise ValueError(f"nothing to ask called {what!r} ({', '.join(ASKS)})")
    return bytes([LETTERS[what]])

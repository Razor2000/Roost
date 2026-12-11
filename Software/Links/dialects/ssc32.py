"""The SSC-32's dialect: a Lynxmotion SSC-32 or SSC-32U servo controller, in text: "#<ch>P<us>T<ms>" and a
return to move, "QP <ch>" to ask where a channel is (one byte back: microseconds / 10), "VER" for its
version. A controller dialect (Software/Links/README.md). Standard library only.
"""

NAME = "ssc32"
LABEL = "Lynxmotion SSC-32 / SSC-32U"
CHANNELS = 32
MIN, MAX, CENTRE = 600, 2400, 1500
UNIT = "microseconds"
MOVES = False                # library moves are in roboBASIC units: no conversion yet
VERSION = 1
DRIVES = "targets"           # how it's driven: a joint's target at a time (proposal 0109, section B)
STOP = "at once"             # the board acts on each command as it arrives: all_off() turns every channel off
MOVE_MS = 300                # how long a jog takes
ASKS = ("who", "position")   # "position" takes a channel


def jog(ch, v):
    return f"#{ch}P{v}T{MOVE_MS}\r".encode()


def off(ch):
    return f"#{ch}P0\r".encode()


def all_off():
    return b"".join(off(ch) for ch in range(CHANNELS))


def ask(what, ch=None):
    if what == "position":
        return f"QP {ch}\r".encode()
    if what == "who":
        return b"VER\r"
    raise ValueError(f"the {LABEL} can't be asked {what!r}")

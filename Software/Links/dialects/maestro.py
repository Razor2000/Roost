"""The Maestro's dialect: a Pololu Maestro servo controller, its compact protocol: 0x84, the channel and the
target in quarter-microseconds as two 7-bit bytes to move (a target of 0 switches it off); 0x90 and the
channel to ask its position (two bytes back). A controller dialect (Software/Links/README.md). Standard
library only.
"""

NAME = "maestro"
LABEL = "Pololu Maestro (compact protocol)"
CHANNELS = 24
MIN, MAX, CENTRE = 600, 2400, 1500
UNIT = "microseconds"
MOVES = False                # library moves are in roboBASIC units: no conversion yet
VERSION = 1
DRIVES = "targets"           # how it's driven: a joint's target at a time (proposal 0109, section B)
STOP = "at once"             # the board acts on each command as it arrives: all_off() turns every channel off
ASKS = ("position",)         # takes a channel


def jog(ch, v):
    q = v * 4
    return bytes([0x84, ch, q & 0x7F, (q >> 7) & 0x7F])


def off(ch):
    return bytes([0x84, ch, 0, 0])


def all_off():
    return b"".join(off(ch) for ch in range(CHANNELS))


def ask(what, ch=None):
    if what == "position":
        return bytes([0x90, ch])
    raise ValueError(f"the {LABEL} can't be asked {what!r}")

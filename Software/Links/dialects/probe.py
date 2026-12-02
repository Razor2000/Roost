"""The probe's dialect: Probe.bas on a RoboNova's MR-C3024 (Humanoid/RoboNova1/Software/roboBasic/
make_probe.py writes the program). One letter, then its numbers as bytes; each answer ends with a "D"
line. A controller dialect (Software/Links/README.md): commands.py checks a command against the
variant's channels and this controller's range before asking for its bytes. Standard library only.
"""

NAME = "probe"
LABEL = "Probe.bas on a RoboNova MR-C3024"
CHANNELS = 32
MIN, MAX, CENTRE = 10, 190, 100
UNIT = "roboBASIC units (about 1 degree)"
MOVES = True                 # library moves are in its units, so it plays them
VERSION = 1

# its letters: who, list the channels, read the ports, hold, jog, off, all off
LETTERS = {"who": ord("?"), "list": ord("L"), "ad": ord("G"), "hold": ord("H"), "jog": ord("J"), "off": ord("O"),
           "all_off": ord("Z")}
ASKS = ("who", "list", "ad", "hold")      # "hold" takes a channel


def jog(ch, v):
    return bytes([LETTERS["jog"], ch, v])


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

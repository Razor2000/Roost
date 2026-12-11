"""The letters dialect, the PC's side (proposals 0041 and 0080): one letter out, report lines back up to "D"
(or, for the header letter, the "S <sensor>" line). The spec is letters.md beside this file (version 1:
a robot whose "?" answer gives no version). Moved here from Software/Mapping/run_robot.py's exchange()
(step A2d); its other half is letters.js, the page's.

    import letters
    out = letters.exchange(transport, "W", header="?", timeout_ms=8000, on_line=mapper.feed)
    out["ok"], out["lines"], out["why"]      # finished?  the lines read  why not ("" if it finished)

on_raw(line) is called first for every line read (to log it); then a wrong program on the header stops it;
then on_line(line) (feed the mapper), and returning text from on_line stops the exchange there, with that
reason (the page uses this for a sensor its mapping code doesn't know).
A transport is anything with send() and readLine(timeout_ms) (Software/Links/transports/).
Standard library only.
"""

import re

NAME = "letters"
LABEL = "Letters: one letter in, report lines out, D when done"
VERSION = 1
DRIVES = "stored"            # how it's driven: a move's name, the move kept in its program (proposal 0109, section B)
STOP = "between moves"       # the stop letter is read when the program next looks for a letter
HEADER = "?"                  # the RoboNova's; each robot's is in its profile ("commands": "header")
_SENSOR = re.compile(r"^S2? (\S+)$")


def is_end(line, letter, header=HEADER):
    """Does this line end the exchange? "D", or the "S" line when the letter was the header."""
    return line == "D" or (letter == header and line.startswith("S "))


def wrong_program(line, letter, header=HEADER):
    """Why mapping can't go on, if the header was answered by another program (an "I ..." line); else ""."""
    if letter == header and line.startswith("I "):
        return (f'the robot answered "{line}": it\'s running another program, not Mapping-Robot.bas'
                + (" (this one is Get-It-Working.bas: use the Probe tab)" if line.startswith("I PROBE") else ""))
    return ""


def sensor_of(line):
    """The sensor model an "S" or "S2" line names, else None."""
    m = _SENSOR.match(line)
    return m.group(1) if m else None


def exchange(transport, letter, header=HEADER, timeout_ms=8000, on_line=None, on_raw=None):
    """Send one letter and read its lines up to the end (is_end). Returns {"ok", "lines", "why"}: not ok on
    no reply within timeout_ms, another program answering the header, or on_line giving a reason."""
    transport.send(letter)
    lines = []
    while True:
        line = transport.readLine(timeout_ms)
        if line is None:
            return {"ok": False, "lines": lines, "why": f"no reply to '{letter}' within {timeout_ms / 1000:g} s"}
        if on_raw:
            on_raw(line)
        why = wrong_program(line, letter, header)
        if why:
            return {"ok": False, "lines": lines + [line], "why": why}
        stop = on_line(line) if on_line else None
        lines.append(line)
        if stop:
            return {"ok": False, "lines": lines, "why": stop}
        if is_end(line, letter, header):
            return {"ok": True, "lines": lines, "why": ""}

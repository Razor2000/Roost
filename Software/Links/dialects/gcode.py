"""The G-code dialect: an arm's controller (Marlin, Grbl, Asgard) takes G-code a line at a time and answers
each with "ok" once it has taken it (proposals 0041, 0025). A move is many lines, so they're sent one by
one, each only after the arm's "ok" for the last: the dialect queues, the transport only sends bytes and
reads lines (the maintainer, 2026-11-28; Software/Links/README.md).

    import gcode, arm_moves
    lines = arm_moves.gcode(arm, move, rb.channels(variant), arm_moves.joint_channels(rb))   # cut to the variant
    gcode.send_lines(transport, lines)        # each after "ok"; GcodeError on an error, an alarm or silence

What the arm answers, and what it does here:
- "ok" (Marlin may add numbers: "ok T:20.0 /0.0"): the line was taken, send the next;
- "error..." (Grbl's "error:22", Marlin's "Error:Unknown command"), "ALARM..." (Grbl), "!!" (Marlin's
  kill): the move stops there and GcodeError says which line and what it said;
- anything else ("echo:busy: processing", a temperature report, Grbl's "[MSG:...]"): kept with the line's
  replies, and the wait for "ok" starts again (so a long move that says "busy" is still waited for);
- nothing before the timeout: the move stops (GcodeError): a link that drops mid-move is noticed,
  never waited on for ever (0041's contract).
Comments (";" to the end of a line, or "(...)") and blank lines are never sent: the arm needn't see them.

A transport is anything with send(bytes) and readLine(timeout_ms) -> str or None (Software/Links/
transports/, step A2c). Standard library only.
"""

import re

NAME = "gcode"
LABEL = "G-code, a line at a time, each after the arm's ok"
VERSION = 1
DRIVES = "targets"            # how it's driven: a line at a time, each after its ok (proposal 0109, section B)
STOP = "between steps"        # nothing here sends an immediate stop (Grbl's "!", Marlin's M112) yet: lines stop
TIMEOUT_MS = 10000            # how long one line may take before its "ok" (a slow move is still "busy")


class GcodeError(Exception):
    """The arm stopped a move (an error, an alarm) or stopped answering."""


def clean(line):
    """The line as it's sent: its comments and spaces at either end taken off ("" if nothing is left)."""
    line = re.sub(r"\([^)]*\)", "", line.split(";", 1)[0])
    return line.strip()


def _stops(reply):
    low = reply.strip().lower()
    return low.startswith(("error", "alarm")) or low.startswith("!!")


def send_lines(transport, lines, timeout_ms=TIMEOUT_MS):
    """Send each line, waiting for the arm's "ok" before the next. Returns [(line sent, [its other
    replies])]. GcodeError, naming the line, on an error, an alarm, or no answer within timeout_ms."""
    out = []
    for raw in lines:
        line = clean(raw)
        if not line:
            continue
        transport.send((line + "\n").encode())
        replies = []
        while True:
            reply = transport.readLine(timeout_ms)
            if reply is None:
                raise GcodeError(f"no 'ok' for {line!r} within {timeout_ms / 1000:g} s: is the arm still connected?")
            reply = reply.strip()
            if reply.lower().startswith("ok"):
                break
            if _stops(reply):
                raise GcodeError(f"the arm stopped at {line!r}: {reply}")
            replies.append(reply)
        out.append((line, replies))
    return out

#!/usr/bin/env python3
"""Every live command for a robot's controller, only for the channels its variant has (proposal 0078,
Decision 0045), its bytes from the controller's dialect (Software/Links/dialects/, proposals 0041 and
0080).

A command is the bytes a controller takes: a jog of one channel, a channel switched off, every channel
switched off, a library move's frames, a question (who are you, which channels, what do the ports read).
This module checks each one against the variant's channels and the controller's range, then asks the
controller's dialect for the bytes. It never opens a port: the page keeps the link (Web Serial must be
opened by the browser), sends what it's given and passes the replies back. It takes plain data (the
controller's name and the variant's channels), never a robot's files. serve.py serves it
(/api/command, the channels from robots.Robot.channels); the probe's page asks it for every command.

    import commands
    commands.jog("probe", 2, 120, channels=[0, 1, 2])        # b'J\\x02x' : Get-It-Working.bas, channel 2 to 120
    commands.jog("probe", 10, 100, channels=[0, 1, 2])       # refused: the variant has no channel 10
    commands.jog("probe", 10, 100, channels=[], probe=True)  # the probe may reach any channel (stage 2)
    commands.move("probe", frames, channels, start)          # [bytes, ...] one per frame, blanks left out

The controllers (CONTROLLERS) are the controller dialects in dialects/, found by looking in the folder:
a module there with a jog() is one (probe.py: Get-It-Working.bas on the MR-C3024; ssc32.py; maestro.py). A new
controller is a new file there. An arm's G-code and a car's commands are other dialects.

Stopping: all_off switches off every channel the controller has, not only the variant's: a channel
switched off is limp, so it can't move anything, and a stop must reach whatever is there.

Standard library only.
"""

import importlib.util
import os

DIALECTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dialects")


def _load():
    """The controller dialects: {name: module}, each a dialects/*.py with a jog()."""
    out = {}
    for f in sorted(os.listdir(DIALECTS)):
        if f.endswith(".py") and not f.startswith(("_", "test_")):
            spec = importlib.util.spec_from_file_location("dialect_" + f[:-3], os.path.join(DIALECTS, f))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            if hasattr(m, "jog"):
                out[m.NAME] = m
    return out


_DIALECT = _load()
CONTROLLERS = {n: {"label": m.LABEL, "channels": m.CHANNELS, "min": m.MIN, "max": m.MAX, "centre": m.CENTRE,
                   "unit": m.UNIT, "moves": m.MOVES} for n, m in _DIALECT.items()}


class Refused(ValueError):
    """A command that would reach a channel the variant hasn't got, or a value the controller can't take."""


def _controller(name):
    if name not in CONTROLLERS:
        raise Refused(f"no controller called {name!r} (one of: {', '.join(CONTROLLERS)})")
    return CONTROLLERS[name]


def _channel(name, ch, channels, probe):
    """Check a channel: on the controller, and the variant's (unless it's the probe finding channels)."""
    c = _controller(name)
    if not isinstance(ch, int) or isinstance(ch, bool) or not 0 <= ch < c["channels"]:
        raise Refused(f"channel {ch!r} isn't one of the {c['label']}'s (0 to {c['channels'] - 1})")
    if not probe and ch not in channels:
        raise Refused(f"channel {ch} isn't one of this variant's ({', '.join(map(str, sorted(channels))) or 'none'}): "
                      "every command only for the channels it has (Decision 0045)")


def _value(name, v):
    c = _controller(name)
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not c["min"] <= v <= c["max"]:
        raise Refused(f"{v!r} is outside the {c['label']}'s {c['min']} to {c['max']} ({c['unit']})")
    return int(round(v))


def jog(name, ch, value, channels=(), probe=False):
    """Move one channel to a value (in the controller's units): the bytes. probe=True lets the probe reach a
    channel the robot isn't known to have (stage 2 is how channels are found; its page says so)."""
    _channel(name, ch, channels, probe)
    return _DIALECT[name].jog(ch, _value(name, value))


def walk(name, ch, value, channels=(), probe=False):
    """Move one channel to a value slowly, from where it is (a controller whose dialect has a slow move: the
    probe's "walk", proposal 0107): the bytes. Checked as jog() is."""
    _channel(name, ch, channels, probe)
    if not hasattr(_DIALECT[name], "walk"):
        raise Refused(f"the {_controller(name)['label']} has no slow move: jog it")
    return _DIALECT[name].walk(ch, _value(name, value))


def nudge(name, ch, by, channels=(), probe=False):
    """Nudge one channel by units and back, switched on and off again by the controller, in one command (a
    controller whose dialect has it: the probe's, proposal 0107): the bytes."""
    _channel(name, ch, channels, probe)
    if not hasattr(_DIALECT[name], "nudge"):
        raise Refused(f"the {_controller(name)['label']} has no nudge of its own: hold it and walk it")
    try:
        return _DIALECT[name].nudge(ch, by)
    except ValueError as e:
        raise Refused(str(e)) from None


def arm(name, on=True):
    """Arm (or disarm) a controller's moves of every held servo (the probe's rock, proposal 0107): the bytes."""
    if not hasattr(_DIALECT[name], "arm"):
        raise Refused(f"the {_controller(name)['label']} has no moves of every held servo to arm")
    return _DIALECT[name].arm(bool(on))


def rock(name, amount):
    """Every held servo together, a few units each way and back (the power ramp's load; armed first): the bytes."""
    if not hasattr(_DIALECT[name], "rock"):
        raise Refused(f"the {_controller(name)['label']} can't rock every held servo")
    try:
        return _DIALECT[name].rock(amount)
    except (ValueError, TypeError) as e:
        raise Refused(str(e)) from None


def target(name, ch, value, channels=(), probe=False):
    """Where a held servo is to go when "go" is sent (nothing moves; armed first): the bytes. Checked as jog() is."""
    _channel(name, ch, channels, probe)
    if not hasattr(_DIALECT[name], "target"):
        raise Refused(f"the {_controller(name)['label']} has no targets for its held servos")
    return _DIALECT[name].target(ch, _value(name, value))


def go(name):
    """Every held servo towards its target, together, slowly (the zero pose; armed first): the bytes."""
    if not hasattr(_DIALECT[name], "go"):
        raise Refused(f"the {_controller(name)['label']} can't move its held servos together")
    return _DIALECT[name].go()


def zerotest(name, step, has=True):
    """A step of the zero write test ("write", "measure" or "back": the probe's, a quick test): the bytes. has:
    whether the robot's program has the test in it (its robot.json "programming": "zero_test" with "now")."""
    if not hasattr(_DIALECT[name], "zerotest"):
        raise Refused(f"the {_controller(name)['label']} has no zero write test")
    if not has:
        raise Refused("this robot's program has no zero write test (its robot.json wants the zeros its controller holds now)")
    try:
        return _DIALECT[name].zerotest(step)
    except (ValueError, TypeError) as e:
        raise Refused(str(e)) from None


def run(name, n, stored=None):
    """Run a stored move, by number from 1 (a controller whose program keeps some: the probe's, proposal 0110): the
    bytes. stored: how many the robot's program has (its robot.json "programming": "stored_moves"), when known."""
    if not hasattr(_DIALECT[name], "run"):
        raise Refused(f"the {_controller(name)['label']} keeps no stored moves to run")
    if stored is not None and not (isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= stored):
        raise Refused(f"stored move {n!r} isn't one of this robot's ({stored} in its program)" if stored else "this robot's program keeps no stored moves")
    try:
        return _DIALECT[name].run(n)
    except ValueError as e:
        raise Refused(str(e)) from None


def check(name, n, count=None):
    """Run a filmed check, by number from 1 (a controller whose program keeps some: the probe's, RoboNova proposal
    0116): the bytes. count: how many the robot's program has (its robot.json "programming": "checks"), when known."""
    if not hasattr(_DIALECT[name], "check"):
        raise Refused(f"the {_controller(name)['label']} keeps no filmed checks to run")
    if count is not None and not (isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= count):
        raise Refused(f"check {n!r} isn't one of this robot's ({count} in its program)" if count else "this robot's program keeps no filmed checks")
    try:
        return _DIALECT[name].check(n)
    except ValueError as e:
        raise Refused(str(e)) from None


def next_step(name, k):
    """At a filmed check's pause: go on to step k (the probe's, RoboNova proposal 0116): the bytes."""
    if not hasattr(_DIALECT[name], "next_step"):
        raise Refused(f"the {_controller(name)['label']} has no filmed checks to pause")
    try:
        return _DIALECT[name].next_step(k)
    except ValueError as e:
        raise Refused(str(e)) from None


def off(name, ch, channels=(), probe=False):
    """Switch one channel off (limp): the bytes."""
    _channel(name, ch, channels, probe)
    return _DIALECT[name].off(ch)


def all_off(name):
    """Switch every channel the controller has off: the bytes (a stop reaches everything: see the top)."""
    _controller(name)
    return _DIALECT[name].all_off()


def ask(name, what, ch=None):
    """A question that moves nothing, as the controller's dialect allows (its ASKS: Get-It-Working.bas "who",
    "list", "ad", "hold"; the SSC-32 "who", "position"; the Maestro "position"). "hold" and "position"
    take a channel, any the controller has."""
    _controller(name)
    if what in ("hold", "position"):
        _channel(name, ch, (), True)
    try:
        return _DIALECT[name].ask(what, ch)
    except ValueError as e:
        raise Refused(str(e)) from None


def cut(frames, channels, start):
    """A library move's frames cut to the variant's channels: [{channel: value}] per frame, a channel the
    move leaves blank (null) or the variant hasn't got left out, and a frame that sets none of them
    dropped. start: the pose before it (24 values), so only what changes is sent."""
    out, prev = [], list(start)
    for fr in frames:
        servos = fr.get("servos", fr) if isinstance(fr, dict) else fr
        step = {}
        for ch, v in enumerate(servos):
            if v is None or ch not in channels:
                continue
            if ch >= len(prev) or prev[ch] != v:
                step[ch] = v
        prev = [p if v is None else v for p, v in zip(prev, servos)] + list(servos[len(prev):])
        if step:
            out.append(step)
    return out


def move(name, frames, channels, start):
    """A library move as the controller's bytes, one entry per frame, only the variant's channels (cut()).
    Library moves are in roboBASIC units, so only a controller that takes them (Get-It-Working.bas) plays them."""
    c = _controller(name)
    if not c["moves"]:
        raise Refused(f"library moves are in roboBASIC units and the {c['label']} takes {c['unit']}: "
                      "no conversion between them yet")
    return [b"".join(jog(name, ch, v, channels) for ch, v in sorted(step.items())) for step in cut(frames, channels, start)]

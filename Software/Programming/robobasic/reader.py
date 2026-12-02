#!/usr/bin/env python3
"""Read the moves in a roboBASIC program as servo keyframes: the shared roboBASIC reader (proposal 0104), for any robot
programmed in roboBASIC (the MR-C3024 family), told what it needs of the robot by setup().

    import reader
    prog = reader.Program("Owner-Safe-Start.bas", robot=reader.setup(robot_json_data))
    frames, notes = prog.run("bow_pose")

Each frame is a dict:
    line      source line of the WAIT / DELAY / RETURN that ended it
    raw       24 servo values (roboBASIC numbers, 100 = centre) the robot moves to
    speed     SPEED in force (1-15), highspeed  HIGHSPEED SETON in force
    move_s    estimated time to get there, hold_s  DELAY after it (seconds)

It is a small interpreter, not a full roboBASIC: it follows MOVE / MOVE24 / SERVO /
SPEED / HIGHSPEED / WAIT / DELAY / GOSUB / RETURN / GOTO / FOR..NEXT / IF..ELSEIF..ELSE..ENDIF
and variable assignments, and skips everything else (LCD, music, serial, motor power).
Values it can't know (sensor readings, remote keys) are "unknown": a condition that uses
one counts as false, and a MOVE value that uses one leaves that servo where it is. The
program's own settings (DartFitted = 1 and so on) are read from the lines before MAIN:, and
can be overridden with Program(..., settings={"DartFitted": 0}).

Timing is an estimate: roboBASIC's manual gives SPEED 1-15 but no rate. Here SPEED 15 = the
robot's servos' top speed (robot.json "servo": {"top_deg_s"}), scaling down linearly, with all
servos in a MOVE arriving together (PTP ALLON). One roboBASIC unit = about 1 degree. Nothing here
reads a robot's folder: the robot's settings come in through setup(). Standard library only.
"""

import re

GROUPS = {"G6A": 0, "G6B": 6, "G6C": 12, "G6D": 18}
# The labels that end a program's own moves (Hitec's templates' main loop and its handlers): a robot's
# robot.json "programming": {"end_labels"} replaces them where its programs use others
END_LABELS = {"main", "main1", "main_exit", "ir_check", "action_proc", "auto"}


def setup(robot):
    """What the reader needs of a robot, from its robot.json's data: {"standard_pose", "top_deg_s", "end_labels",
    "encoding"}: the last two from its optional "robobasic" section ({"end_labels": [...], "encoding": "shift_jis"},
    for a robot whose programs end elsewhere or are written in another encoding). The sections it reads are SECTIONS
    (a result made with the reader is fingerprinted by them)."""
    prog = robot.get("robobasic") or {}
    return {"standard_pose": list(robot["standard_pose"]), "top_deg_s": float(robot["servo"]["top_deg_s"]),
            "end_labels": set(prog.get("end_labels") or END_LABELS), "encoding": prog.get("encoding") or "latin-1"}


# The robot.json sections setup() reads (a result made with the reader is fingerprinted by them: Decision 0031)
SECTIONS = ("servo", "standard_pose", "robobasic")


def strip_comment(text):
    out, quoted = [], False
    for ch in text:
        if ch == '"':
            quoted = not quoted
        if ch == "'" and not quoted:
            break
        out.append(ch)
    return "".join(out).strip()


class _Waiting(Exception):
    """The pretend remote has no more key readings: the program would be waiting."""


class Unknown(Exception):
    pass


class Program:
    def __init__(self, path, settings=None, max_steps=200000, robot=None, encoding=None):
        """path: the program; settings: its own settings overridden ({"DartFitted": 0}); robot: what the reader needs
        of the robot it's for (setup(): its standing pose, its servos' top speed, its programs' end labels);
        encoding: how its file is written (the robot's "programming": "encoding"; else Latin-1)."""
        robot = robot or {}
        if "standard_pose" not in robot or "top_deg_s" not in robot:
            raise ValueError("Program needs its robot: setup(robot.json's data) gives its standing pose and servo speed")
        self.pose = list(robot["standard_pose"])
        self.top_deg_s = float(robot["top_deg_s"])
        self.end_labels = set(robot.get("end_labels") or END_LABELS)
        with open(path, encoding=encoding or robot.get("encoding") or "latin-1") as f:
            raw_lines = f.read().replace("\r", "").split("\n")
        self.lines = [strip_comment(t) for t in raw_lines]   # index = line number - 1
        self.labels = {}
        for i, t in enumerate(self.lines):
            m = re.match(r"^([A-Za-z_]\w*):\s*$", t)
            if m:
                self.labels[m.group(1).lower()] = i
        self.max_steps = max_steps
        self._index_blocks()
        self.base_vars = self._read_settings()
        self.base_vars.update(dict((settings or {}).items()))

    # ---------------------------------------------------------- structure
    def _index_blocks(self):
        """Match multi-line IF / ELSEIF / ELSE / ENDIF."""
        self.if_parts = {}     # line of IF/ELSEIF/ELSE -> next part line (ELSEIF/ELSE/ENDIF)
        self.if_end = {}       # any part line -> ENDIF line
        stack = []
        for i, t in enumerate(self.lines):
            u = t.upper()
            if re.match(r"^IF\b.*\bTHEN\s*$", u):
                stack.append([i])
            elif re.match(r"^(ELSEIF\b|ELSE\s*$|ELSE\s+IF\b)", u) and stack:
                stack[-1].append(i)
            elif re.match(r"^END\s*IF\b|^ENDIF\b", u) and stack:
                parts = stack.pop() + [i]
                for a, b in zip(parts, parts[1:]):
                    self.if_parts[a] = b
                for p in parts:
                    self.if_end[p] = i

    def _read_settings(self):
        """CONST and plain assignments before MAIN: (outside IF blocks): the program's settings."""
        vars_ = {}
        stop = self.labels.get("main", len(self.lines))
        depth = 0
        for i in range(stop):
            t, u = self.lines[i], self.lines[i].upper()
            if re.match(r"^IF\b.*\bTHEN\s*$", u):
                depth += 1
            elif re.match(r"^END\s*IF\b|^ENDIF\b", u):
                depth = max(0, depth - 1)
            if depth:
                continue
            m = re.match(r"^(?:CONST\s+)?([A-Za-z_]\w*)\s*=\s*(.+)$", t, re.I)
            if m and m.group(1).upper() not in ("IF", "FOR"):
                try:
                    vars_[m.group(1).lower()] = self.eval(m.group(2), vars_)
                except Unknown:
                    vars_[m.group(1).lower()] = None
        return vars_

    # ---------------------------------------------------------- expressions
    TOKEN = re.compile(r"\s*(&H[0-9A-Fa-f]+|\d+|<>|<=|>=|[A-Za-z_]\w*|[-+*/()=<>,])")

    def eval(self, expr, vars_):
        toks, pos, out = [], 0, []
        expr = expr.strip()
        while pos < len(expr):
            m = self.TOKEN.match(expr, pos)
            if not m:
                raise Unknown(expr)
            toks.append(m.group(1))
            pos = m.end()
        i = 0
        while i < len(toks):
            t = toks[i]
            tu = t.upper()
            if tu.startswith("&H"):
                out.append(str(int(t[2:], 16)))
            elif t.isdigit():
                out.append(t)
            elif tu in ("AND", "OR", "NOT"):
                out.append(" " + tu.lower() + " ")
            elif tu == "MOD":
                out.append("%")
            elif re.match(r"[A-Za-z_]", t):
                if i + 1 < len(toks) and toks[i + 1] == "(":
                    raise Unknown(t)                  # AD(), REMOCON(), ... : a reading
                v = vars_.get(t.lower())
                if v is None:
                    raise Unknown(t)
                out.append(str(v))
            elif t == "=":
                out.append("==")
            elif t == "<>":
                out.append("!=")
            elif t == "/":
                out.append("//")
            else:
                out.append(t)
            i += 1
        try:
            v = eval("".join(out), {"__builtins__": {}}, {})
        except Exception:
            raise Unknown(expr) from None
        return int(v) if not isinstance(v, bool) else v

    def cond(self, expr, vars_, notes):
        try:
            return bool(self.eval(expr, vars_))
        except Unknown:
            notes.add(f"unknown in condition, taken as false: {expr.strip()}")
            return False

    # ---------------------------------------------------------- running
    def _io_subst(self, t, vars_, io):
        """With io: put the pretend sensor readings in place of AD(n) and REMOCON(n)."""
        def ad(m):
            n = m.group(1)
            port = int(n) if n.isdigit() else vars_.get(n.lower())
            v = io["ad"].get(port, 0)
            return str(v(io) if callable(v) else v)
        t = re.sub(r"\bAD\s*\(\s*(\w+)\s*\)", ad, t, flags=re.I)
        # MOTORIN of a channel with nothing on it reads 0 (roboBASIC manual)
        def motorin(m):
            n = m.group(1)
            ch = int(n) if n.isdigit() else vars_.get(n.lower())
            return str(io.get("motorin", {}).get(ch, 0))
        t = re.sub(r"\bMOTORIN\s*\(\s*(\w+)\s*\)", motorin, t, flags=re.I)
        def remocon(m):
            v = io.get("remocon", 0)
            if isinstance(v, list):                 # a sequence of key readings, one per read
                if not v:
                    raise _Waiting()                # none left: the robot would be waiting
                v = v.pop(0)
            return str(v)
        return re.sub(r"\bREMOCON\s*\(\s*\w+\s*\)", remocon, t, flags=re.I)

    def run(self, label, start_pose=None, io=None):
        """io (optional, for testing a program's logic): {"rx": [bytes the robot will receive],
        "tx": [] (gets every byte it sends), "ad": {port: value or function(io)}, "remocon": key}.
        With io, ERX takes the next rx byte (the run stops when there are none left: the robot
        would be waiting), ETX appends to tx, and AD() / REMOCON() / MOTORIN() read the pretend
        values ("motorin": {channel: value}). With "events": [] as well, it records when each
        byte was sent and each key taken: (frames finished so far, "tx", byte, seconds so far) or
        (..., "key", byte, seconds), so a program's timeline can be worked out (Software/Filming/make_sessions.py)."""
        if label.lower() not in self.labels:
            raise KeyError(label)
        vars_ = dict(self.base_vars)
        pos = list(start_pose or self.pose)           # where the servos are
        target = list(pos)                             # MOVE targets not yet waited for
        speed, highspeed = 3, False                    # roboBASIC's default SPEED is 3
        frames, notes = [], set()
        stack, loops = [], []
        pc = self.labels[label.lower()] + 1
        steps = 0

        pending = set()             # channels given a new target since the last frame
        pend = {}                   # SPEED / HIGHSPEED when that move started
        own = {"speed": False}      # has this routine set SPEED yet? (if not, it uses the caller's)
        self.last_branches = []     # lines of the IFs this run went through (moves with logic)

        def emit(line, hold=0.0):
            nonlocal pos
            if target == pos and hold and frames and not pending:
                frames[-1]["hold_s"] = round(frames[-1]["hold_s"] + hold, 3)   # just waiting
            elif target != pos or hold or pending:          # a MOVE to where it already is still counts
                s, hs = pend.get("speed", speed), pend.get("highspeed", highspeed)
                delta = max(abs(a - b) for a, b in zip(target, pos))
                rate = self.top_deg_s * (1.0 if hs else max(1, s) / 15.0)
                frames.append({"line": line + 1, "raw": list(target), "speed": s,
                               "highspeed": hs, "move_s": round(delta / rate, 3),
                               "hold_s": hold, "set": sorted(pending),
                               "speed_inherited": pend.get("inherited", not own["speed"])})
                pos = list(target)
            pending.clear()
            pend.clear()

        def set_target(ch, value, line):
            # The controller finishes a servo's move before starting its next one, so a
            # second MOVE to a servo that is still moving starts a new frame (walks are
            # runs of MOVE24 with no WAIT between them).
            if ch in pending:
                emit(line)
            if not pend:
                pend.update(speed=speed, highspeed=highspeed, inherited=not own["speed"])
            pending.add(ch)
            target[ch] = value

        while 0 <= pc < len(self.lines):
            steps += 1
            if steps > self.max_steps or len(frames) > 2000:
                notes.add("stopped: endless loop (it waits for a key or sensor)")
                break
            t = self.lines[pc]
            if io is not None and t:
                try:
                    t = self._io_subst(t, vars_, io)
                except _Waiting:
                    break                               # out of pretend key presses: stop here
            u = t.upper()
            nxt = pc + 1
            if not t or re.match(r"^[A-Za-z_]\w*:\s*$", t):
                if t and not stack and not any(n.startswith("continues into") for n in notes):
                    notes.add(f"continues into {t[:-1].strip()} (no RETURN before it)")
                pc = nxt
                continue

            # single-line IF ... THEN statement
            if u.startswith("IF"):
                self.last_branches.append(pc + 1)
            m = re.match(r"^IF\s+(.+?)\s+THEN\s+(.+)$", t, re.I)
            if m:
                if self.cond(m.group(1), vars_, notes):
                    t, u = m.group(2).strip(), m.group(2).strip().upper()
                else:
                    pc = nxt
                    continue

            if re.match(r"^IF\b.*\bTHEN\s*$", u):
                m = re.match(r"^IF\s+(.+?)\s+THEN\s*$", t, re.I)
                if not self.cond(m.group(1), vars_, notes):
                    p = self.if_parts.get(pc)
                    while p is not None:                       # find a branch that runs
                        pu = self.lines[p].upper()
                        if pu.startswith("ELSEIF") or pu.startswith("ELSE IF"):
                            c = re.sub(r"^ELSE\s*IF\s+|\s+THEN\s*$", "", self.lines[p], flags=re.I)
                            if self.cond(c, vars_, notes):
                                break
                            p = self.if_parts.get(p)
                        elif pu.startswith("ELSE"):
                            break
                        else:
                            break                              # ENDIF
                    nxt = (p if p is not None else pc) + 1
                pc = nxt
                continue
            if re.match(r"^(ELSEIF\b|ELSE\b)", u):                 # end of a branch that ran
                pc = self.if_end.get(pc, pc) + 1
                continue
            if re.match(r"^END\s*IF\b|^ENDIF\b", u):
                pc = nxt
                continue

            m = re.match(r"^MOVE\s*(G6[A-D])\s*,?(.*)$", t, re.I)
            if m:
                base = GROUPS[m.group(1).upper()]
                for k, v in enumerate(m.group(2).split(",")[:6]):
                    if v.strip():
                        try:
                            set_target(base + k, self.eval(v, vars_), pc)
                        except Unknown:
                            notes.add(f"unknown MOVE value kept: {v.strip()}")
                pc = nxt
                continue
            m = re.match(r"^MOVE24\s+(.*)$", t, re.I)
            if m:
                if pending:
                    emit(pc)
                for k, v in enumerate(m.group(1).split(",")[:24]):
                    if v.strip():
                        try:
                            set_target(k, self.eval(v, vars_), pc)
                        except Unknown:
                            notes.add(f"unknown MOVE24 value kept: {v.strip()}")
                pc = nxt
                continue
            m = re.match(r"^SERVO\s+(.+?)\s*,\s*(.+)$", t, re.I)
            if m:
                try:
                    ch = self.eval(m.group(1), vars_)
                    if not 0 <= ch < 24:
                        raise Unknown(t)
                    set_target(ch, self.eval(m.group(2), vars_), pc)
                except Unknown:
                    notes.add(f"unknown SERVO kept: {t}")
                pc = nxt
                continue
            m = re.match(r"^SPEED\s+(.+)$", t, re.I)
            if m:
                try:
                    speed = self.eval(m.group(1), vars_)
                    own["speed"] = True
                except Unknown:
                    notes.add(f"unknown SPEED kept: {t}")
                pc = nxt
                continue
            if re.match(r"^HIGHSPEED\s+SETON", u):
                highspeed = True
            elif re.match(r"^HIGHSPEED\s+SETOFF", u):
                highspeed = False
            elif re.match(r"^WAIT\b", u):
                emit(pc)
            elif re.match(r"^DELAY\b", u):
                try:
                    ms = self.eval(t[5:], vars_)
                except Unknown:
                    ms = 0
                    notes.add(f"unknown DELAY: {t}")
                emit(pc, hold=ms / 1000.0)
            elif re.match(r"^GOSUB\s+\w+", u):
                name = t.split()[1].lower()
                if name in self.labels:
                    stack.append(nxt)
                    nxt = self.labels[name] + 1
                else:
                    notes.add(f"GOSUB to missing label {name}")
            elif re.match(r"^RETURN\b", u):
                if not stack:
                    break
                nxt = stack.pop()
            elif re.match(r"^GOTO\s+\w+", u):
                name = t.split()[1].lower()
                if name in self.end_labels or name not in self.labels:
                    break
                nxt = self.labels[name] + 1
            elif io is not None and re.match(r"^ETX\b", u):
                io["tx"].append(self.eval(t.split(",", 1)[1], vars_) & 255)
                if "events" in io:                          # when: after this many frames
                    emit(pc)                                # (moves before it are finished)
                    io["events"].append((len(frames), "tx", io["tx"][-1],
                                         sum(f["move_s"] + f["hold_s"] for f in frames)))
            elif io is not None and re.match(r"^ERX\b", u):
                m = re.match(r"^ERX\s+\w+\s*,\s*(\w+)\s*,\s*(\w+)", t, re.I)
                if not io["rx"]:
                    break                                   # waiting for input: stop here
                vars_[m.group(1).lower()] = io["rx"].pop(0)
                if "events" in io:
                    emit(pc)
                    io["events"].append((len(frames), "key", vars_[m.group(1).lower()],
                                         sum(f["move_s"] + f["hold_s"] for f in frames)))
            elif re.match(r"^(END|STOP)\s*$", u):
                break
            elif re.match(r"^FOR\s+", u):
                m = re.match(r"^FOR\s+(\w+)\s*=\s*(.+?)\s+TO\s+(.+?)(?:\s+STEP\s+(.+))?$", t, re.I)
                try:
                    a, b = self.eval(m.group(2), vars_), self.eval(m.group(3), vars_)
                    st = self.eval(m.group(4), vars_) if m.group(4) else 1
                except Unknown:
                    a, b, st = 1, 1, 1
                    notes.add(f"unknown FOR range, ran once: {t}")
                vars_[m.group(1).lower()] = a
                loops.append((m.group(1).lower(), b, st, nxt))
            elif re.match(r"^NEXT\b", u):
                if loops:
                    var, b, st, body = loops[-1]
                    vars_[var] = vars_[var] + st
                    if (st > 0 and vars_[var] <= b) or (st < 0 and vars_[var] >= b):
                        nxt = body
                    else:
                        loops.pop()
            else:
                m = re.match(r"^(?:LET\s+)?([A-Za-z_]\w*)\s*=\s*(.+)$", t, re.I)
                if m:
                    try:
                        vars_[m.group(1).lower()] = self.eval(m.group(2), vars_)
                    except Unknown:
                        vars_[m.group(1).lower()] = None
            pc = nxt

        emit(pc if pc < len(self.lines) else len(self.lines) - 1)   # MOVEs never waited for
        return frames, sorted(notes)

    def routines(self):
        """Labels that look like motion routines (not key handlers or sensor code)."""
        return [name for name, i in sorted(self.labels.items(), key=lambda kv: kv[1])
                if not re.match(r"^k\d+$", name) and name not in self.end_labels]

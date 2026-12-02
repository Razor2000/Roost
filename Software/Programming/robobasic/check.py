#!/usr/bin/env python3
"""Check that a roboBASIC program only uses moves from its robot's library: the shared roboBASIC check (proposal 0104).
Nothing here reads a robot's folder: the program (reader.Program), the library, the robot's body channels, its
programs' logic routines (not moves) and a channel that may move on its own (the RoboNova's dart trigger) come in.

    import check
    lines, failing = check.report(prog, lib, body={0, 1, 2}, logic={"self_test"}, alone=16, name="Its.bas")

It reports:
  1. MOVE / MOVE24 / SERVO lines that are NOT inside a library subroutine (mv_<name>), and for each such routine,
     whether its motion is identical to a library move (so it can simply be replaced by GOSUB mv_<name>) or is not
     in the library at all;
  2. mv_ subroutines whose contents differ from the library (edited by hand, or out of date);
  3. the library moves the program calls, with their status (needs review, goes to the floor, moves the channel
     that may move alone);
  4. moves called one after another where the first doesn't end in the standard pose and the second assumes it
     does, with no standard pose between them.
A MOVE that sets only the channel allowed alone, or a SERVO on a channel that isn't the body's, is allowed outside
the library. Standard library only.
"""

import json
import re

import reader   # the shared roboBASIC reader, beside this file


def call_graph(prog):
    """callers[label] = labels that GOSUB / GOTO / fall through into it."""
    owner, cur = [], None
    for t in prog.lines:
        m = re.match(r"^([A-Za-z_]\w*):\s*$", t)
        if m:
            cur = m.group(1).lower()
        owner.append(cur)
    callers = {}
    last_stmt = {}
    for i, t in enumerate(prog.lines):
        for kw, name in re.findall(r"\b(GOSUB|GOTO)\s+([A-Za-z_]\w*)", t, re.I):
            callers.setdefault(name.lower(), set()).add((owner[i], kw.upper()))
        m = re.match(r"^ON\s+\w+\s+GOTO\s+(.+)$", t, re.I)
        if m:
            for name in m.group(1).split(","):
                callers.setdefault(name.strip().lower(), set()).add((owner[i], "GOTO"))
        if t and not re.match(r"^[A-Za-z_]\w*:\s*$", t):
            last_stmt[owner[i]] = t.upper()
    names = sorted(prog.labels, key=prog.labels.get)
    for a, b in zip(names, names[1:]):          # fall-through: no RETURN / GOTO at the end
        s = last_stmt.get(a, "")
        if not re.match(r"^(RETURN|GOTO|END)\b", s):
            callers.setdefault(b, set()).add((a, "falls into"))
    return callers, owner


def moves_only(line, ch):
    """Does this MOVE line set channel ch and no other?"""
    m = re.match(r"(?i)^MOVE\s+(G6[A-D])\s*,(.*)$", line)
    if not m:
        return False
    base = reader.GROUPS[m.group(1).upper()]
    given = [base + i for i, v in enumerate(m.group(2).split(",")) if v.strip()]
    return given == [ch]


def without(frames, ch):
    """Frames without channel ch (the one that may move alone), as the library stores them."""
    if ch is None:
        return frames
    out = []
    for f in frames:
        if ch in f["set"]:
            f = dict(f, set=[c for c in f["set"] if c != ch])
            if not f["set"] and not f["hold_s"]:
                continue
        out.append(f)
    return out


def frames_key(frames):
    return [([f["raw"][c] if c in f["set"] else None for c in range(24)],
             None if f["speed_inherited"] else f["speed"], f["highspeed"],
             int(round(f["hold_s"] * 1000))) for f in frames]


def lib_key(mv):
    return [(fr["servos"], fr["speed"], fr.get("highspeed", False), fr.get("hold_ms", 0))
            for fr in mv["frames"]]


def report(prog, lib, body, logic=(), alone=None, name="the program", writer_name="its writer"):
    """The check's report: (its lines, whether anything breaks the rules). lib: {name: move}; body: the robot's
    body channels; logic: its programs' routines that aren't moves; alone: a channel that may move on its own."""
    out = []
    p = out.append
    by_motion = {json.dumps(lib_key(m)): n for n, m in lib.items()}
    callers, owner = call_graph(prog)
    names_of = {n: n for n in lib}
    for n, m in lib.items():
        for al in m["aliases"]:
            names_of[al] = n

    def parent_move(lab, depth=0):
        """The library move a sub-step belongs to (following GOSUB / fall-through upwards)."""
        if depth > 8:
            return None
        for c, _ in sorted(callers.get(lab, ()), key=lambda x: (x[0] or "", x[1])):   # sorted: the same every run
            if c in names_of:
                return names_of[c]
            pm = parent_move(c, depth + 1) if c else None
            if pm:
                return pm
        return None

    # 1. motion outside the library
    outside = {}

    def other_servo(t):
        """SERVO on a channel that isn't part of the body (a sensor pan servo, a launcher's trigger)."""
        m = re.match(r"^SERVO\s+([^,]+),", t, re.I)
        if not m:
            return False
        try:
            return prog.eval(m.group(1), prog.base_vars) not in body
        except Exception:
            return False

    for i, t in enumerate(prog.lines):
        if re.match(r"^(MOVE|MOVE24|SERVO)\b", t, re.I) and not (alone is not None and moves_only(t, alone)) \
                and not other_servo(t):
            lab = owner[i] or "(top)"
            if not (lab.startswith("mv_") and lab[3:] in lib):
                outside.setdefault(lab, []).append(i + 1)
    p(f"Program: {name}")
    p(f"\n1. Moves written out in the program instead of called from the library: "
      f"{sum(len(v) for v in outside.values())} MOVE lines in {len(outside)} routines")
    replaceable = 0
    for lab, lines in sorted(outside.items(), key=lambda kv: kv[1][0]):
        same, trig = None, False
        if lab in prog.labels and lab not in logic:
            frames, _ = prog.run(lab)
            same = by_motion.get(json.dumps(frames_key(frames)))
            if not same:
                same = by_motion.get(json.dumps(frames_key(without(frames, alone))))
                trig = bool(same)
        if same:
            replaceable += 1
        parent = None if same else parent_move(lab)
        how = (f"identical to mv_{same} apart from the dart trigger: GOSUB mv_{same}, then keep "
               f"the trigger MOVE" if trig else
               f"identical to mv_{same}: replace with GOSUB mv_{same}" if same
               else f"a step of mv_{parent} (goes when that one is replaced)" if parent
               else "NOT in the library")
        p(f"   {lab:22s} lines {lines[0]}-{lines[-1]} ({len(lines)}): {how}")

    # 2. mv_ subroutines that differ from the library
    diff = []
    for lab in prog.labels:
        if lab.startswith("mv_"):
            if lab[3:] not in lib:
                diff.append(f"{lab}: not in the library")
            else:
                frames, _ = prog.run(lab)
                if frames_key(frames) != lib_key(lib[lab[3:]]):
                    diff.append(f"{lab}: differs from the library (run {writer_name} and paste again)")
    p(f"\n2. Library subroutines that don't match the library: {len(diff) or 'none'}")
    for d in diff:
        p("   " + d)

    # 3. moves used, and 4. pose handover
    used, warn = {}, []
    for i, t in enumerate(prog.lines):
        m = re.match(r"^(?:IF\b.*\bTHEN\s+)?GOSUB\s+(\w+)", t, re.I)
        if not m:
            continue
        tgt = m.group(1).lower()
        mn = tgt[3:] if tgt.startswith("mv_") else tgt
        if mn in lib:
            used.setdefault(mn, []).append(i + 1)
    p(f"\n3. Library moves this program calls: {len(used)}")
    for mn, lines in sorted(used.items(), key=lambda kv: kv[1][0]):
        mv = lib[mn]
        flags = [mv["status"]]
        if mv["floor"]:
            flags.append("goes to the floor")
        if mv["sets_trigger"]:
            flags.append("moves the dart trigger")
        if mv.get("robot_tested"):
            flags.append(f"robot-tested {mv['robot_tested']}")
        p(f"   {mn:22s} {', '.join(flags)}  (line {', '.join(map(str, lines[:4]))}"
          f"{' ...' if len(lines) > 4 else ''})")

    for lab in prog.labels:
        start = prog.labels[lab] + 1
        seq = []
        for i in range(start, len(prog.lines)):
            t = prog.lines[i]
            if re.match(r"^[A-Za-z_]\w*:\s*$", t):
                break
            m = re.match(r"^(?:IF\b.*\bTHEN\s+)?GOSUB\s+(\w+)", t, re.I)
            if m:
                tgt = m.group(1).lower()
                mn = tgt[3:] if tgt.startswith("mv_") else tgt
                if mn in lib:
                    seq.append((mn, i + 1))
            if re.match(r"^(RETURN|GOTO)\b", t, re.I) or re.match(r"^(ELSE|ELSEIF|ENDIF)\b", t, re.I):
                seq.append((None, i + 1))           # a branch or exit resets the sequence
        for (x, _), (y, line) in zip(seq, seq[1:]):
            if x and y and lib[x]["end"] != "standard" and y != "standard_pose" \
                    and lib[y]["start"] == "standard":
                warn.append(f"{lab}, line {line}: {y} starts from the standard pose, but {x} "
                            f"ends in '{lib[x]['end']}'")
    p(f"\n4. Moves joined without the standard pose between them: {len(warn) or 'none'}")
    for w in warn:
        p("   " + w)

    review = [n for n in used if lib[n]["status"] == "needs review"]
    p(f"\nSummary: {sum(len(v) for v in outside.values())} MOVE lines outside the library "
      f"({replaceable} routines could switch to the library as they are); {len(diff)} "
      f"mismatched library subroutines; {len(review)} moves used that need review; "
      f"{len(warn)} pose handover warnings.")
    return out, bool(outside or diff or warn)

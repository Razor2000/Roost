#!/usr/bin/env python3
"""Switch a roboBASIC program over to its robot's move library: the shared roboBASIC switch (proposal 0104). Told
which robot by use(program class, its logic routines, channels the library centres, its library's path): the robot's
own script does that and keeps the command line (the RoboNova's switch_program.py). Standard library only.

    python switch_program.py --bas OLD.bas --template NEW.template.bas

Every move routine whose motion is identical to a library move, and which holds no program
logic, becomes a two-line wrapper:

    forward_walk:
        GOSUB mv_forward_walk
        RETURN

so the rest of the program (keys, menus, sensor logic) calls it exactly as before. Its
sub-steps (left_shift1, fast_run20...) go too, when nothing else uses them. Routines are KEPT
as written when they:
  - read sensors or make decisions (IF, sensor reads, a fall check in the middle of a walk)
  - declare variables (DIM) or jump out of the routine
  - move the dart trigger, or aren't in the library at all.

Channels 5 and 23 (no servo on a stock robot; the hip yaw with SwivelHips) are set to 100
everywhere, as the library does: the factory moves send them 60 or 70, which would twist
SwivelHips.

The template ends with the '@LIBRARY_MOVES@ line; gen_bas.py --into fills in the moves. The
script then proves the switch: it runs every routine of the old and new programs with the
interpreter and stops if any moves differently (apart from channels 5 and 23).
"""

import argparse
import json
import os
import re

from check import call_graph, frames_key, lib_key   # noqa: F401  (the shared roboBASIC check, beside this file)
from writer import move_lines                         # noqa: F401  (the shared writer)

_SETUP = {"program": None, "logic": set(), "centred": (), "lib": None}


def use(program, logic=(), centred=(), lib=None):
    """The robot it's for: program (a reader.Program set up for it), its programs' routines that aren't moves, the
    channels its library sets to 100 everywhere (the RoboNova's 5 and 23), its library's path."""
    _SETUP.update(program=program, logic=set(logic), centred=tuple(centred), lib=lib)


LABEL = re.compile(r"^([A-Za-z_]\w*):")
LOGIC_WORDS = re.compile(r"^\s*(IF|ELSE|ELSEIF|ENDIF|DIM|ERX|ETX|ON\b|GOTO|SELECT|CASE|PRINT|"
                         r"LCDINIT|MUSIC|OUT\b|GETMOTORSET|MOTOR\b|MOTOROFF)", re.I)
SENSOR_WORDS = re.compile(r"\b(AD|REMOCON|MOTORIN|SONAR|IN)\s*\(", re.I)


def yaw_centre_text(line):
    """Set ch 5 / 23 to 100 in a MOVE G6A / G6D / MOVE24 line (blank fields stay blank)."""
    code, sep, comment = line.partition("'")
    m = re.match(r"^(\s*MOVE\s*G6([AD])\s*,)(.*)$", code, re.I)
    idx = []
    if m:
        head, rest = m.group(1), m.group(3)
        idx = [5]
    else:
        m = re.match(r"^(\s*MOVE24\s+)(.*)$", code, re.I)
        if not m:
            return line
        head, rest = m.group(1), m.group(2)
        idx = [5, 23]
    vals = rest.split(",")
    for i in idx:
        if i < len(vals) and vals[i].strip():
            width = len(vals[i])
            vals[i] = "100".rjust(width) if width >= 3 else "100"
    return head + ",".join(vals) + sep + comment


def norm_yaw(key):
    out = []
    for servos, speed, high, hold in key:
        s = [100 if (c in _SETUP["centred"] and v is not None) else v for c, v in enumerate(servos)]
        out.append((s, speed, high, hold))
    return out


def blocks_of(lines):
    """[(label, start, end)]: each label's lines up to the next label (end exclusive)."""
    starts = [(LABEL.match(l.strip()).group(1).lower(), i) for i, l in enumerate(lines)
              if LABEL.match(l.strip()) and not l.strip().startswith("'")]
    out = []
    for k, (lab, s) in enumerate(starts):
        e = starts[k + 1][1] if k + 1 < len(starts) else len(lines)
        out.append((lab, s, e))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bas", required=True)
    ap.add_argument("--template", required=True)
    ap.add_argument("--lib", default=_SETUP["lib"])
    a = ap.parse_args()

    lib = {m["name"]: m for m in json.load(open(a.lib, encoding="utf-8"))["moves"]}
    by_motion = {json.dumps(norm_yaw(lib_key(m))): n for n, m in lib.items()}
    raw = open(a.bas, encoding="latin-1").read().replace("\r\n", "\n").split("\n")
    prog = _SETUP["program"](a.bas)
    callers, owner = call_graph(prog)
    blocks = blocks_of(raw)
    block_of = {lab: (s, e) for lab, s, e in blocks}

    def run_key(p, lab):
        frames, _ = p.run(lab)
        return norm_yaw(frames_key(frames))

    # which routines are library moves
    routine_move = {}
    for lab in prog.labels:
        if lab in _SETUP["logic"] or lab.startswith("mv_") or re.match(r"^k\d+$", lab):
            continue
        try:
            same = by_motion.get(json.dumps(run_key(prog, lab)))
        except Exception:
            same = None
        if same:
            routine_move[lab] = same

    order = [lab for lab, _, _ in blocks]

    def body(lab):
        s, e = block_of[lab]
        return [l.split("'")[0].strip() for l in raw[s + 1:e]]

    def guard_len(lab):
        """A fall guard at the start of a routine (GOSUB fall_check / IF Fallen = 1 THEN
        RETURN): kept in the wrapper, so it still won't move while the robot is down."""
        code = [c for c in body(lab) if c]
        if len(code) >= 2 and re.match(r"^GOSUB\s+fall_check$", code[0], re.I) \
                and re.match(r"^IF\s+Fallen\s*=\s*1\s+THEN\s+RETURN$", code[1], re.I):
            return 2
        return 0

    def tree_of(lab):
        """lab plus every label it reaches by GOSUB, GOTO or falling through (its guard aside)."""
        seen, todo = [lab], [lab]
        while todo:
            cur = todo.pop()
            if cur not in block_of:
                continue
            code = [c for c in body(cur) if c]
            if cur == lab:
                code = code[guard_len(lab):]
            for c in code:
                g = re.match(r"^(?:IF\b.*\bTHEN\s+)?(?:GOSUB|GOTO)\s+(\w+)$", c, re.I)
                if g and g.group(1).lower() not in seen:
                    seen.append(g.group(1).lower())
                    todo.append(g.group(1).lower())
            if not code or not re.match(r"^(RETURN|GOTO)\b", code[-1], re.I):
                k = order.index(cur)
                if k + 1 < len(order) and order[k + 1] not in seen:      # falls through
                    seen.append(order[k + 1])
                    todo.append(order[k + 1])
        return seen

    replace, guards, drop, kept = {}, {}, set(), {}
    for lab, mv in routine_move.items():
        tree = tree_of(lab)
        why = None
        for t in tree:
            if t in _SETUP["logic"] or t not in block_of:
                why = f"calls program logic ({t}) partway through"
                break
            code = [c for c in body(t) if c][guard_len(t) if t == lab else 0:]
            for c in code:
                if (LOGIC_WORDS.match(c) and not re.match(r"^GOTO\s+(\w+)$", c, re.I)) \
                        or SENSOR_WORDS.search(c):
                    why = f"has program logic in {t}: {c}"
                    break
            if why:
                break
        if not why:
            # the library writes loops out in full: don't let the program outgrow the controller
            own = sum(1 for t in tree for c in body(t) if re.match(r"^MOVE", c, re.I))
            lib_n = sum(1 for l in move_lines(lib[mv]) if l.strip().upper().startswith("MOVE"))
            if lib_n > own:
                why = (f"the library version is longer ({lib_n} MOVE lines vs {own}: loops written "
                       "out, or MOVE24 split into groups); kept to save controller memory")
        if why:
            kept[lab] = (mv, why)
            continue
        replace[lab] = mv
        guards[lab] = guard_len(lab)
        # its steps go, unless something outside it uses them too
        for t in tree[1:]:
            if all(c in tree for c, _ in callers.get(t, ())):
                drop.add(t)

    # a label we replace may itself be a step of another replaced routine: keep it as a wrapper
    drop -= set(replace)
    new = []
    for lab, s, e in [("(top)", 0, blocks[0][1] if blocks else len(raw))] + blocks:
        if lab == "(top)":
            new += [yaw_centre_text(l) for l in raw[s:e]]
        elif lab in drop:
            continue
        elif lab in replace:
            new.append(raw[s].rstrip())
            if guards[lab]:
                new += ["\tGOSUB fall_check\t\t' don't move while lying down",
                        "\tIF Fallen = 1 THEN RETURN"]
            new += [f"\tGOSUB mv_{replace[lab]}\t' library move (switch_program.py)",
                    "\tRETURN", "'================================================"]
        else:
            new += [yaw_centre_text(l) for l in raw[s:e]]
    while new and not new[-1].strip():
        new.pop()
    new = new[:2] + [
        "' GENERATED: this file = Owner-Safe-Start.template.bas + the library moves it uses",
        "' (Simulation/moves/gen_bas.py --into; the --only list is in",
        "' Owner-Safe-Start.template.moves.txt). Edit the template, then regenerate.",
        "' Move routines call the library (GOSUB mv_...) where that loses nothing; see",
        "' Owner-Safe-Start.switch-report.txt for the ones kept as written, and why.",
    ] + new[2:]
    new += ["", "'================================================",
            "' Library moves (generated below this line by gen_bas.py --into: don't edit them here)",
            "'@LIBRARY_MOVES@"]
    with open(a.template, "w", encoding="latin-1", newline="\r\n") as f:
        f.write("\n".join(new) + "\n")

    used = sorted(set(replace.values()))
    print(f"Replaced {len(replace)} routines with library calls ({len(drop)} sub-step labels removed); "
          f"kept {len(kept)} as written:")
    for lab, (mv, why) in sorted(kept.items()):
        print(f"   kept {lab:20s} (= mv_{mv}): {why}")
    not_lib = sorted(l for l in prog.labels if l not in routine_move and l not in _SETUP["logic"]
                     and not l.startswith("mv_") and l not in drop)
    print(f"Library moves used: {','.join(used)}")
    with open(os.path.splitext(a.template)[0] + ".moves.txt", "w") as f:
        f.write(",".join(used) + "\n")
    return used, prog, not_lib


def verify(old_bas, new_bas):
    """Every routine in the old program moves the same in the new one (ch 5 / 23 aside),
    matched by label."""
    old, new = _SETUP["program"](old_bas), _SETUP["program"](new_bas)
    bad, n = [], 0
    for lab in old.labels:
        new_lab = lab
        if new_lab not in new.labels:
            continue
        try:
            a = norm_yaw(frames_key(old.run(lab)[0]))
        except Exception:
            continue
        b = norm_yaw(frames_key(new.run(new_lab)[0]))
        n += 1
        if a != b:
            bad.append(lab)
    return n, bad

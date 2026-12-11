#!/usr/bin/env python3
"""Write Get-It-Working.bas: the MR-C3024 side of the stages done over the link, lying down (proposal 0107):
the robot probe (stage 2), the power ramp (stage 3) and the zero pose held (stage 4), in one program, so the
stages step through with one download. It was Probe.bas until 2026-12-02; its dialect is still "probe".

    python make_probe.py --out F  # -> F (CRLF, like the other .bas files); regenerate_all.py writes each variant's

Generated because roboBASIC's manual only promises constant channel numbers for MOTORIN
(and doesn't say for SERVO / MOTOR), so the program dispatches with one line per channel.

Protocol (4800 baud on ERX/ETX, the Bluetooth port). The PC sends a letter, sometimes
followed by raw bytes; the program answers with text lines and then "D":
    ?             -> I PROBE MR-C3024 3                       who are you (the last number: this protocol's version)
    L             -> C <ch> <pos>  for ch 0-31                 list: position 10-190, 0 = nothing there
                                                               (or a servo that can't report: non-Hitec)
    G             -> G <port> <raw> for ports 0-7              all AD inputs
    H <ch>        -> H <ch> <pos>                              hold: switch on WHERE IT IS (no jump)
    J <ch> <val>  -> J <ch> <val> <pos>                        jog: move to val (10-190) at once, read back
    O <ch>        -> O <ch>                                    off: that servo goes limp
    Z             -> Z                                         every servo off, and disarmed
  Since version 2:
    V <ms>        -> V <ms>                                    the pace of the slow moves: ms a unit (0-100; 40 at first)
    W <ch> <val>  -> W <ch> <got to> <pos>                     walk: one servo towards val, a unit at a time at the
                                                               pace (the manual's own slow move: SERVO in a loop with
                                                               DELAY, p.91), from where it was last sent (or, not yet
                                                               held, from where it reads); at most 20 units a command;
                                                               pos 0 = nothing there, not moved
    Y <165> <90>  -> Y 1                                       arm the three below (any other two bytes: Y 0, disarmed)
    U <amount>    -> U <how many held>                         rock: EVERY HELD servo together, amount (1-5) up, back,
                                                               down and back, a unit at a time (the power ramp's load)
    Q <ch> <val>  -> Q <ch> <val>                              a held servo's target (nothing moves)
    M             -> M <steps> <more>                          every held servo towards its target, together, 3 units
                                                               a step, at most 21 units a command (the zero pose): the PC
                                                               sends M again while more is 1; then the targets are forgotten
    U, Q or M when not armed, or Q for a servo that isn't held -> X
  Version 5 (proposal 0110, part B: stage 5's walks and turns, with no other program to download):
    # <n>         -> R <n>                                     run stored move n (robot.json "programming":
                                                               "stored_moves", in that order, from 1) to its end, from
                                                               its standing pose; then each held servo's place is read
                                                               back. Refused (X) when not armed, for a number it hasn't,
                                                               or while any servo those moves drive isn't held
  Version 6 (proposal 0110: the zero write test, a quick test to be replaced by the full write of its zeros; only
  in the program once robot.json "programming": "zero_test" has "now", the six zeros the controller holds today):
    ! 1           -> T 1                                       everything off; the test servo's stored zero written
                                                               shifted (ZERO, with its group's other five as "now")
    ! 2           -> T 2 <lay> <after SERVO> <after MOVE>      everything off; the test servo alone on where it reads,
                                                               to 100 by SERVO, read, then by MOVE, read; off again
    ! 3           -> T 3                                       everything off; the group's zeros written back as "now"
    Each refused (X) when not armed; each leaves it disarmed, every servo off.
  A stored move is the library's own subroutine (MOVE lines): nothing looks at the link or the remote until it
  ends, so only the robot's switch stops one part-way.
  Version 7 (RoboNova proposal 0116: the filmed checks, with no other program to download):
    & <n>         -> & <n>                                     run filmed check n (robot.json "programming": "checks",
                                                               by their filming session, in that order, from 1) from
                                                               its start, as its own program does: its lines
                                                               (N <step>, V <raw>, J <ch> <pos>) as that one sends them,
                     P <k>                                     at each pause: waiting before step k
    N <k>         (at a pause)                                 go on to step k (anything else is ignored: the Bluetooth
                                                               module's CONNECT has an N, then a letter, never a step)
    Z             (at a pause) -> Z                            stop: every servo off, disarmed
                  at its end   -> D                            every servo off, disarmed
    Refused (X) when not armed, or for a number it hasn't. The IR remote: any key is Next, the Power key Stop,
    at a pause only. During a step nothing reads the link or the remote, as in its own program.
  Each check is its program's template between its '@CHECK_BEGIN and '@CHECK_END lines (checks() below), so a
  change to a check reaches both its own program (Stock's, which has no link) and this one.
Nothing moves until the PC asks, and only a servo that is HELD (H, J or W: it answered with a position) is ever
rocked or moved by U and M. Channel 16 is never one of them (the dart launcher's trigger, hazard G1).

Stopping: every command is short (a walk at most 20 units, a rock at most 5 each way, a move 5 units), and the PC's Z
is obeyed as soon as the one under way ends; the IR remote's Power key stops a slow move part-way. Version 2 looked
for Z on the link at every unit of a slow move: on the robot (2026-12-02) each look took about 2 s (ERX waits that
long for a byte before it gives up), so 5 units took 10 s. Version 3 doesn't look in the middle.

Why arming, and these letters: the Bluetooth module sends its own lines when a link opens or drops ("CONNECT",
"DISCONNECT", "OK", "ERROR", an address in hex: RoboNova proposal 0097). None of the letters V W Y U Q M is in
them, and the arming bytes (165, 90) aren't text at all, so a stray line can't start a move of every servo.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "Software", "Programming", "robobasic")))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "Software")))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "Simulation", "moves")))
import re      # noqa: E402
import jsonc   # noqa: E402
import addons  # noqa: E402  (Software/addons.py: its add-ons, and the channels they keep out)
import probe   # noqa: E402  (the shared maker: Software/Programming/robobasic/probe.py, since 2026-12-03)
from probe import NAME, N, SERVOS, VERSION, WALK_MAX, NUDGE_MAX, ROCK_MAX, MOVE_MAX, ARM, PACE_MS   # noqa: E402, F401

# Never rocked or moved together: its add-ons' "never_grouped", every add-on it has, fitted or not (the dart
# launcher's trigger, ch 16: Development/Hazard-Log.md, G1; Addons/Dart-Launcher/addon.json)
NEVER = addons.never_grouped(addons.in_folder(os.path.join(HERE, "..", "..", "Addons")))
GROUP = [c for c in range(SERVOS) if c not in NEVER]
DIRS = probe.dirs_of(jsonc.load(os.path.join(HERE, "..", "..", "robot.json")))   # its servo directions: robot.json "programming"


def stored_moves():
    """The moves kept in the program for stage 5 (robot.json "programming": "stored_moves"), by name, in the order
    "#" counts them from 1."""
    return list(jsonc.load(os.path.join(HERE, "..", "..", "robot.json")).get("programming", {}).get("stored_moves", []))


def needs(moves):
    """The servo channels those moves drive (every channel a frame of one sets), so the program can refuse to run
    one while any is limp."""
    import json
    import gen_bas     # the library, and where it is
    with open(gen_bas.LIB, encoding="utf-8") as f:
        lib = {m["name"]: m for m in json.load(f)["moves"]}
    used = set()
    for name in moves:
        for fr in lib[name]["frames"]:
            servos = fr.get("servos", fr) if isinstance(fr, dict) else fr
            used |= {ch for ch, v in enumerate(servos) if v is not None}
    return sorted(used - set(NEVER))


def zero_test():
    """The zero write test (robot.json "programming": "zero_test"), or None while "now" isn't six numbers: writing
    one servo's zero rewrites its whole group's, so the test stays out of the program until the zeros the
    controller holds today are written down there (roboBASIC's Set Zero Point reads them; nothing of ours can)."""
    z = jsonc.load(os.path.join(HERE, "..", "..", "robot.json")).get("programming", {}).get("zero_test") or {}
    now = z.get("now")
    return z if isinstance(now, list) and len(now) == 6 else None


BEGIN, END = "'@CHECK_BEGIN", "'@CHECK_END"   # a check template's own lines, between these


def _code_sub(line, fn):
    """fn applied to a line's code: not inside its strings ("..."), not in its comment (from a ' outside one)."""
    out, code, q = [], "", False
    for i, ch in enumerate(line):
        if ch == '"':
            if not q:
                out.append(fn(code))
                code = ""
            out.append(ch)
            q = not q
        elif q:
            out.append(ch)
        elif ch == "'":
            return "".join(out) + fn(code) + line[i:]
        else:
            code += ch
    return "".join(out) + fn(code)


def checks():
    """The filmed checks for Get-It-Working.bas (robot.json "programming": "checks", by filming session): for each,
    {"title", "start", "lines", "dims", "consts", "moves"}, its template's own lines with its labels prefixed (c<n>_),
    its pauses the link's, its end the probe's (probe.py text's checks)."""
    robot = jsonc.load(os.path.join(HERE, "..", "..", "robot.json"))
    ids = robot.get("programming", {}).get("checks", [])
    if not ids:
        return []
    sessions = {x["id"]: x for x in jsonc.load(os.path.join(HERE, "..", "..", "Mission", "sessions.json"))["sessions"]}
    out = []
    for n, sid in enumerate(ids, 1):
        sess = sessions[sid]
        with open(os.path.join(HERE, sess["program"] + ".template.bas"), encoding="latin-1") as f:
            tpl = f.read().replace("\r\n", "\n")
        lines = tpl.split("\n")
        a = next(i for i, l in enumerate(lines) if l.startswith(BEGIN))
        b = next(i for i, l in enumerate(lines) if l.startswith(END))
        own = lines[a + 1:b]
        while own and own[0].startswith("'"):           # the marker's own comment
            own.pop(0)
        labels = {m.group(1) for l in own for m in [re.match(r"^(\w+):", l)] if m}
        pre = f"c{n}_"
        word = re.compile(r"\b(" + "|".join(sorted(labels, key=len, reverse=True)) + r")\b")
        body = []
        for line in own:
            code = line.split("'", 1)[0]
            if re.match(r"^\s*GOSUB\s+wait_key\b", code):
                ind = re.match(r"^\s*", line).group(0)
                body += [f"{ind}GOSUB {probe.CHECK_WAIT}", f"{ind}IF {probe.CHECK_FLAG} = 1 THEN GOTO {probe.CHECK_STOP}"]
                continue
            line = _code_sub(line, lambda c, w=word, p=pre: re.sub(r"\bcheck_end\b", probe.CHECK_END, w.sub(lambda x: p + x.group(1), c)))
            body.append(line.replace('PRINT "Done: switch off"', 'PRINT "Done: servos off"'))
        if any(re.search(r"\b(wait_key|check_end)\b", l.split("'", 1)[0]) for l in body):
            raise ValueError(f"{sess['program']}: a wait_key or check_end left that isn't a GOSUB or GOTO line")
        with open(os.path.join(HERE, sess["program"] + ".template.moves.txt"), encoding="utf-8") as f:
            moves = [m.strip() for m in f.read().split(",") if m.strip()]
        out.append({"title": sess["title"].lower(), "start": pre + sess["start"], "lines": body,
                    "dims": re.findall(r"^DIM (\w+) AS BYTE", tpl, re.M),
                    "consts": {k: int(v) for k, v in re.findall(r"^CONST (\w+) = (\d+)", tpl, re.M)},
                    "moves": moves})
    return out


def text():
    """Get-It-Working.bas's text for the RoboNova (one line ending a line), made by the shared maker, with its
    stored moves' subroutines from the library (the same writer every other program's moves come through)."""
    moves, chk = stored_moves(), checks()
    made = probe.text(never=NEVER, dirs=DIRS, made_by="Software/roboBasic/make_probe.py",
                      never_note=f"Channel{'s' if len(NEVER) > 1 else ''} {', '.join(map(str, NEVER))} (the dart trigger) "
                                 f"{'are' if len(NEVER) > 1 else 'is'} never moved with the others." if NEVER else None,
                      moves=moves, needs=needs(moves) if moves else (), zero_test=zero_test(), checks=chk)
    library = list(dict.fromkeys(moves + [m for c in chk for m in c["moves"]]))   # the stored moves, then the checks'
    if library:
        import gen_bas
        made = gen_bas.make(only=library, into_text=made)[0]
    return made


def main():
    if "--out" not in sys.argv:          # each variant's copy is regenerate_all.py's to write (proposal 0060)
        sys.exit("make_probe.py --out FILE; to make every variant's, run regenerate_all.py")
    out = sys.argv[sys.argv.index("--out") + 1]
    made = text()
    with open(out, "w", encoding="latin-1", newline="\r\n") as f:
        f.write(made)
    print(f"Wrote {out}: {made.count(chr(10))} lines")


if __name__ == "__main__":
    main()

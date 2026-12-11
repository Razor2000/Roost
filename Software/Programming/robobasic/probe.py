#!/usr/bin/env python3
"""Get-It-Working.bas for any robot on an MR-C3024 that talks back over its Bluetooth port: the controller's side of the
stages done over the link, lying down (proposal 0107): the robot probe (stage 2), the power ramp (stage 3) and the zero
pose held (stage 4), in one program. Its dialect is "probe" (Software/Links/dialects/probe.py).

    import probe
    probe.text(never=(16,), dirs=[(1,0,0,1,0,0), ...], made_by="Software/roboBasic/make_probe.py", never_note="...")
    probe.dirs_of(robot_json), addons.never_grouped(its_addons)   # where a robot's maker gets those two

What's a robot's is passed in by its own maker (the RoboNova's Software/roboBasic/make_probe.py, the RoboZak's
Software/roboBasic/regenerate_all.py): the channels never moved with the others (its add-ons' "never_grouped",
Software/addons.py), its servo directions (DIR: its robot.json "programming": "dirs") and the file that made it. The protocol, and why each command is the way it is, is in the RoboNova's make_probe.py, which
this came from (2026-12-03: moved here when the RoboZak, the second robot, needed it). The board's numbers, its
baud, the probe's letters and how far each command may move a servo are the MR-C3024's file
(Software/Controllers/mr-c3024.json, proposal 0119 part D), read here; the answers' letters are the protocol's.
Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))   # Software/
import controllers   # noqa: E402  (Software/controllers.py: the board files)

BOARD = controllers.load("mr-c3024")
PROBE = BOARD["probe"]
LETTERS = PROBE["letters"]
BAUD = BOARD["erx_baud"]   # ERX and ETX's speed
NAME = "Get-It-Working"   # the program's name: Get-It-Working.bas (robot.json "programming": "for_variants")
N = BOARD["reads"]        # MOTORIN reads 0 to this less 1
SERVOS = BOARD["servos"]  # the MR-C3024's servo ports: only these are ever held
VERSION = 4
VERSION_MOVES = 5   # with stored moves in it (the "#" command): what a program given moves says it is
RUN = LETTERS["run"]       # runs a stored move: not a letter in the lines a Bluetooth module sends by itself (as V W Y U Q M P)
VERSION_ZERO = 6    # with the zero write test in it (the "!" command): a quick test, to be replaced by the full write
ZTEST = LETTERS["zerotest"]     # the zero write test's steps (as "#": not a letter a Bluetooth module sends by itself)
VERSION_CHECKS = 7  # with filmed checks in it (the "&" command, RoboNova proposal 0116)
CHECK = LETTERS["check"]     # runs a filmed check (as "#": not a letter a Bluetooth module sends by itself)
NEXT = LETTERS["next"]      # at a check's pause, "N <k>": go on to step k. N alone is in "CONNECT", so the step's number must follow
CHECK_WAIT, CHECK_STOP, CHECK_END = "ck_wait", "ck_stop", "ck_end"   # what a check's text calls: its pause (then
CHECK_FLAG = "CkStop"                                                 # IF CkStop = 1 THEN GOTO ck_stop), and its end
CHECK_STEP = "StepNo"   # the step a check is on: its pause says the next one
ZERO_RANGE = tuple(BOARD["zero_range"])   # what a ZERO line's values may be (roboBASIC's command manual, ZERO, for the MR-C3024)
LIBRARY_MARK = "'@LIBRARY_MOVES@"   # where the robot's maker puts the stored moves' subroutines (writer.py make)
WALK_MAX = PROBE["walk_max"]   # units a walk goes in one command
NUDGE_MAX = PROBE["nudge_max"]  # units a nudge goes, out and back
ROCK_MAX = PROBE["rock_max"]    # units a rock goes each way
MOVE_UNITS = PROBE["move_units"]  # units a move (M) takes each servo in one step (the maintainer, 2026-12-10: 1 was painfully slow)
MOVE_MAX = PROBE["move_max"]   # units a move (M) goes in one command: 7 steps, then the PC sends M again (let go: it stops within one)
ARM = tuple(PROBE["arm"])  # the two bytes after Y that arm U, Q and M
PACE_MS = PROBE["pace_ms"]     # ms a unit at first: 5 units in 0.2 s


def dirs_of(robot_json):
    """A robot's servo directions, the four DIR lines (G6A to G6D, six 0s or 1s each): its robot.json "programming":
    "dirs", as its own programs set them. ValueError if it has none, or they aren't four rows of six."""
    d = (robot_json.get("programming") or {}).get("dirs")
    if not (isinstance(d, list) and len(d) == 4 and all(
            isinstance(r, list) and len(r) == 6 and all(v in (0, 1) and not isinstance(v, bool) for v in r) for r in d)):
        raise ValueError('robot.json "programming": "dirs" should be its four DIR lines (G6A to G6D), six 0s or 1s each')
    return tuple(tuple(r) for r in d)


def text(never=(), dirs=None, made_by="Software/Programming/robobasic/probe.py", never_note=None, moves=(), needs=(),
         zero_test=None, checks=()):
    """Get-It-Working.bas's text (one "\n" per line): a function, so the Control Room makes it in one go (proposal 0096).
    never: the servo channels never rocked or moved together (the RoboNova's dart trigger, 16); dirs: the four DIR
    lines' values (G6A to G6D: the robot's servo directions, as its own programs set them); made_by: the file that
    calls this, named in the program's first lines; never_note: the comment line about the channels never moved.
    moves (proposal 0110, part B): a robot's own walks and turns, by name, each a "mv_<name>" subroutine its maker
    puts at the LIBRARY_MARK line this then ends with; "# <n>" runs the n-th from its standing pose, only once armed
    and only with every servo in needs held (the channels those moves drive), so none of them is limp or switched
    on with a jump. A program given none is as it was, version and all.
    zero_test (proposal 0110: a quick test, to be replaced by the full write of a robot's zeros): {"channel": the
    servo tested, "by": how far its stored zero is shifted, "now": its group's six zeros as the controller holds
    them today (read in roboBASIC: nothing here can read them)}. "! 1" writes the group's zeros with that one
    shifted (ZERO, kept in the controller's EEPROM), "! 3" writes them back as "now" says, and "! 2" measures:
    that servo alone, on where it reads, to its centre by SERVO, read, then by MOVE, read. Armed only; each ends
    with every servo off.
    checks (RoboNova proposal 0116): a robot's filmed checks, each {"title", "start": its first label, "lines": its
    text, "dims": the BYTE variables it uses, "consts": {name: value}}, made by the robot's maker with every label
    its own (prefixed), its pauses "GOSUB ck_wait" then "IF CkStop = 1 THEN GOTO ck_stop", its end "GOTO ck_end",
    and its step counter StepNo (its "N <n>" lines). "& <n>" runs the n-th from its start, armed only; at each pause
    it says "P <k>" and goes on at "N <k>" (k: the step about to start) or a remote key, and stops at Z or the
    remote's Power key, every servo off. Its end: every servo off, disarmed, "D"."""
    if dirs is None:
        raise ValueError("a robot's servo directions are its own: pass dirs (dirs_of its robot.json)")
    group = [c for c in range(SERVOS) if c not in never]
    moves, needs = list(moves), [c for c in needs if c in group]
    checks = list(checks)
    version = VERSION_CHECKS if checks else VERSION_ZERO if zero_test else VERSION_MOVES if moves else VERSION
    consts = {}
    for c in checks:
        for k, v in c.get("consts", {}).items():
            if consts.setdefault(k, v) != v:
                raise ValueError(f"two checks give the constant {k} different values")
    if zero_test:
        zc, zby, znow = zero_test["channel"], zero_test["by"], list(zero_test["now"])
        zshift = [v + (zby if 6 * (zc // 6) + k == zc else 0) for k, v in enumerate(znow)]
        if zc not in group or zc >= 24 or len(znow) != 6 or not all(
                isinstance(v, int) and ZERO_RANGE[0] <= v <= ZERO_RANGE[1] for v in znow + zshift):
            raise ValueError(f"the zero write test wants a servo moved with the others, and its group's six zeros, "
                             f"each {ZERO_RANGE[0]} to {ZERO_RANGE[1]} with the shift too")
        zg = "G6" + "ABCD"[zc // 6]
    L = []
    a = L.append
    a(f"' {NAME}.bas: the stages done over the link, lying down (made by {made_by}).")
    a(f"' GENERATED by {made_by.rsplit('/', 1)[-1]}: edit that, not this. Not yet compiled or run on the robot.")
    a("' Speaks: probe (Software/Links/dialects/probe.py: the probe page's bytes)")
    a(f"' Answers the PC over Bluetooth (ERX/ETX, {BAUD} baud): which channels have a servo, where each")
    a("' one is, the AD inputs, moving or freeing one servo at a time (at once, or slowly), and, only")
    a("' once armed, rocking or moving every HELD servo together (the power ramp, the zero pose).")
    if moves:
        a(f"' Stage 5 (proposal 0110): once armed and standing with every servo held, \"{RUN} <n>\" runs one stored")
        a("' move to its end (" + ", ".join(f"{i} {m}" for i, m in enumerate(moves, 1)) + ").")
        a("' A stored move is NOT interrupted by Z or the remote: only its switch stops it part-way.")
    if zero_test:
        a(f"' A quick test (proposal 0110): \"{ZTEST} 1\" writes ch {zc}'s stored zero {zby:+d} (ZERO {zg}, kept in the")
        a(f"' controller), \"{ZTEST} 2\" measures where SERVO and MOVE put it, \"{ZTEST} 3\" writes the zeros back.")
    if checks:
        a(f"' Filmed checks (RoboNova proposal 0116): once armed, \"{CHECK} <n>\" runs one from its start, as its own")
        a("' program does (" + ", ".join(f"{i} {c['title']}" for i, c in enumerate(checks, 1)) + "). At each pause")
        a(f"' it says \"P <k>\" and goes on at \"{NEXT} <k>\" or a remote key; Z or the remote's Power key ends it there.")
    a("' Every servo starts OFF. Z from the PC, or the IR remote's Power key, switches them all off:")
    a("' the Power key in the middle of a slow move too; Z as soon as the command under way ends (each")
    a("' is short)." + (" " + never_note if never_note else ""))
    a("' One operation per line: roboBASIC works left to right with no brackets.")
    a("'================================================")
    dims = ["Cmd", "Ch", "Val", "PosNow", "V", "D", "K", "A",
            "Armed", "StepMs", "Amt", "Tgt", "T1", "Busy", "Cnt", "Key1", "Key2", "N0", "N1"]
    if checks:
        for v in [CHECK_FLAG, CHECK_STEP] + [d for c in checks for d in c.get("dims", [])]:
            if v.lower() not in {d.lower() for d in dims}:
                dims.append(v)
    for v in dims:
        a(f"DIM {v} AS BYTE")
    for c in range(SERVOS):          # where each held servo was last sent (0: not held), and where it's to go (0: nowhere)
        a(f"DIM P{c} AS BYTE")
    for c in group:
        a(f"DIM Q{c} AS BYTE")
    for k, v in consts.items():
        a(f"CONST {k} = {v}")
    a("")
    a("PTP SETON")
    a("PTP ALLON")
    for g, d in zip("ABCD", dirs):
        a(f"DIR G6{g}," + ",".join(str(x) for x in d))
    a("probe_start:")
    a("MOTOROFF G24")
    a("GOSUB clear_all")
    a(f"StepMs = {PACE_MS}")
    a("TEMPO 230")
    a("LCDINIT")
    a("PRINT &HFE,&H01")
    a('PRINT "Get it working"')
    a("PRINT &HFE,&HC0")
    a('PRINT "Servos off"')
    a('MUSIC "CEG"')
    a("")
    a("main_loop:")
    a("\tA = REMOCON(1)")
    a("\tIF A = 16 THEN GOTO all_off")
    a(f"\tERX {BAUD}, Cmd, main_loop")
    for letter, label in tuple((LETTERS[k], label) for k, label in (
            ("who", "c_who"), ("list", "c_list"), ("ad", "c_ad"), ("hold", "c_hold"), ("jog", "c_jog"), ("off", "c_off"),
            ("all_off", "all_off"), ("pace", "c_pace"), ("walk", "c_walk"), ("nudge", "c_nudge"), ("arm", "c_arm"),
            ("rock", "c_rock"), ("target", "c_target"), ("go", "c_move"))) \
            + (((RUN, "c_run"),) if moves else ()) + (((ZTEST, "c_zt"),) if zero_test else ()) \
            + (((CHECK, "c_chk"),) if checks else ()):
        a(f"\tIF Cmd = {ord(letter)} THEN GOTO {label}\t\t' {letter}")
    a("\tGOTO main_loop")
    a("")

    def send_text(text):
        for ch in text:
            a(f"\tETX {BAUD}, {ord(ch)}")

    def reply(letter, *vars_):       # "<letter> <v1> <v2>..." and the end of line
        a(f"\tETX {BAUD}, {ord(letter)}\t\t\t' {letter}")
        for v in vars_:
            a(f"\tETX {BAUD}, 32")
            a(f"\tV = {v}")
            a("\tGOSUB send_num")
        a("\tGOSUB send_eol")

    a("c_who:")
    send_text(f"I PROBE MR-C3024 {version}")
    a("\tGOSUB send_eol")
    a("\tGOTO done")
    a("")
    a("c_list:\t\t\t\t' C <ch> <pos> for every channel")
    for ch in range(N):
        a(f"\tPosNow = MOTORIN({ch})")
        a(f"\tCh = {ch}")
        a("\tGOSUB send_c")
    a("\tGOTO done")
    a("")
    a("c_ad:\t\t\t\t' G <port> <raw> for every AD input")
    for p in range(8):
        a(f"\tV = AD({p})")
        a(f"\tCh = {p}")
        a("\tGOSUB send_g")
    a("\tGOTO done")
    a("")
    a("c_hold:\t\t\t\t' H <ch>: switch on where it is")
    a(f"\tERX {BAUD}, Ch, c_hold")
    a("\tIF Ch > 31 THEN GOTO done")
    a("\tGOSUB read_pos")
    a("\tIF PosNow < 10 THEN GOTO c_hold_none\t' nothing to read: don't switch it on blind")
    a("\tVal = PosNow")
    a("\tGOSUB set_servo")
    a("\tGOSUB motor_on")
    a("\tGOSUB keep_base")
    a("c_hold_none:")
    a(f"\tETX {BAUD}, 72\t\t\t' H")
    a("\tGOSUB send_ch_pos")
    a("\tGOTO done")
    a("")
    a("c_jog:\t\t\t\t' J <ch> <val>: move one servo, at once")
    a(f"\tERX {BAUD}, Ch, c_jog")
    a("c_jog_val:")
    a(f"\tERX {BAUD}, Val, c_jog_val")
    a("\tIF Ch > 31 THEN GOTO done")
    a("\tIF Val < 10 THEN Val = 10")
    a("\tIF Val > 190 THEN Val = 190")
    a("\tGOSUB set_servo")
    a("\tGOSUB motor_on")
    a("\tGOSUB keep_base")
    a("\tDELAY 300")
    a("\tGOSUB read_pos")
    reply("J", "Ch", "Val", "PosNow")
    a("\tGOTO done")
    a("")
    a("c_off:\t\t\t\t' O <ch>")
    a(f"\tERX {BAUD}, Ch, c_off")
    a("\tIF Ch > 31 THEN GOTO done")
    for ch in range(N):
        a(f"\tIF Ch = {ch} THEN MOTOROFF {ch}")
    for ch in range(SERVOS):
        a(f"\tIF Ch = {ch} THEN P{ch} = 0")
    for ch in group:
        a(f"\tIF Ch = {ch} THEN Q{ch} = 0")
    reply("O", "Ch")
    a("\tGOTO done")
    a("")
    a("c_pace:\t\t\t\t' V <ms>: how long each unit of a slow move takes")
    a(f"\tERX {BAUD}, StepMs, c_pace")
    a("\tIF StepMs > 100 THEN StepMs = 100")
    reply("V", "StepMs")
    a("\tGOTO done")
    a("")
    a("c_walk:\t\t\t\t' W <ch> <val>: one servo, slowly")
    a(f"\tERX {BAUD}, Ch, c_walk")
    a("c_walk_val:")
    a(f"\tERX {BAUD}, Tgt, c_walk_val")
    a("\tIF Ch > 23 THEN GOTO done")
    a("\tIF Tgt < 10 THEN Tgt = 10")
    a("\tIF Tgt > 190 THEN Tgt = 190")
    a("\tT1 = 0")
    for c in range(SERVOS):
        a(f"\tIF Ch = {c} THEN T1 = P{c}")
    a("\tPosNow = 0")
    a("\tIF T1 > 0 THEN GOTO c_walk_held\t' held: from where it was last sent")
    a("\tGOSUB read_pos\t\t\t' not held yet: from where it reads, switched on there")
    a("\tIF PosNow < 10 THEN GOTO c_walk_none\t' nothing to read: never moved blind")
    a("\tT1 = PosNow")
    a("\tVal = T1")
    a("\tGOSUB set_servo")
    a("\tGOSUB motor_on")
    a("c_walk_held:")
    a("\tVal = T1")
    a("\tK = 0")
    a("c_walk_step:")
    a("\tIF Val = Tgt THEN GOTO c_walk_end")
    a(f"\tIF K = {WALK_MAX} THEN GOTO c_walk_end")
    a("\tA = REMOCON(1)")
    a("\tIF A = 16 THEN GOTO all_off")
    a("\tK = K + 1")
    a("\tIF Val < Tgt THEN GOTO c_walk_up")
    a("\tVal = Val - 1")
    a("\tGOTO c_walk_set")
    a("c_walk_up:")
    a("\tVal = Val + 1")
    a("c_walk_set:")
    a("\tGOSUB set_servo")
    a("\tDELAY StepMs")
    a("\tGOTO c_walk_step")
    a("c_walk_end:")
    a("\tGOSUB keep_base")
    a("\tDELAY 200")
    a("\tGOSUB read_pos")
    a("c_walk_none:")
    a("\tIF PosNow < 10 THEN Val = Tgt\t' not moved: say what was asked")
    reply("W", "Ch", "Val", "PosNow")
    a("\tGOTO done")
    a("")
    # The whole nudge in one command (version 4). On the robot (2026-12-03) each command waited about 2 s to be
    # read (the main loop's ERX takes that long to find nothing, and the next command arrives just after it starts
    # looking), and a nudge was four of them: hold, out, back, off.
    a("c_nudge:\t\t\t' P <ch> <100+by>: one servo on where it reads, by units out, back, and off")
    a(f"\tERX {BAUD}, Ch, c_nudge")
    a("c_nudge_val:")
    a(f"\tERX {BAUD}, Amt, c_nudge_val")
    a("\tIF Ch > 23 THEN GOTO done")
    a("\tN0 = 0")
    a("\tN1 = 0")
    a("\tGOSUB read_pos")
    a("\tIF PosNow < 10 THEN GOTO c_nudge_said\t' nothing to read: never moved blind")
    a("\tN0 = PosNow")
    a("\tIF Amt < 100 THEN GOTO c_nudge_dn")
    a("\tD = Amt - 100")
    a(f"\tIF D > {NUDGE_MAX} THEN D = {NUDGE_MAX}")
    a("\tTgt = N0 + D")
    a("\tIF Tgt > 190 THEN Tgt = 190")
    a("\tGOTO c_nudge_on")
    a("c_nudge_dn:")
    a("\tD = 100 - Amt")
    a(f"\tIF D > {NUDGE_MAX} THEN D = {NUDGE_MAX}")
    a("\tTgt = N0 - D")
    a("\tIF Tgt < 10 THEN Tgt = 10")
    a("c_nudge_on:")
    a("\tVal = N0")
    a("\tGOSUB set_servo")
    a("\tGOSUB motor_on")
    for leg, nxt in (("out", "c_nudge_at"), ("back", "c_nudge_home")):
        a(f"c_nudge_{leg}:")
        a(f"\tIF Val = Tgt THEN GOTO {nxt}")
        a("\tA = REMOCON(1)")
        a("\tIF A = 16 THEN GOTO all_off")
        a(f"\tIF Val < Tgt THEN GOTO c_nudge_{leg}_up")
        a("\tVal = Val - 1")
        a(f"\tGOTO c_nudge_{leg}_set")
        a(f"c_nudge_{leg}_up:")
        a("\tVal = Val + 1")
        a(f"c_nudge_{leg}_set:")
        a("\tGOSUB set_servo")
        a("\tDELAY StepMs")
        a(f"\tGOTO c_nudge_{leg}")
        if leg == "out":
            a("c_nudge_at:")
            a("\tDELAY 200")
            a("\tGOSUB read_pos")
            a("\tN1 = PosNow")
            a("\tTgt = N0")
    a("c_nudge_home:")
    a("\tDELAY 200")
    a("\tGOSUB read_pos")
    for ch in range(SERVOS):
        a(f"\tIF Ch = {ch} THEN MOTOROFF {ch}")
    for ch in range(SERVOS):
        a(f"\tIF Ch = {ch} THEN P{ch} = 0")
    for ch in group:
        a(f"\tIF Ch = {ch} THEN Q{ch} = 0")
    a("c_nudge_said:")
    reply("P", "Ch", "N0", "N1", "PosNow")
    a("\tGOTO done")
    a("")
    a(f"c_arm:\t\t\t\t' Y <{ARM[0]}> <{ARM[1]}>: arm the moves of every held servo (anything else disarms)")
    a(f"\tERX {BAUD}, Key1, c_arm")
    a("c_arm_2:")
    a(f"\tERX {BAUD}, Key2, c_arm_2")
    a("\tArmed = 0")
    a(f"\tIF Key1 = {ARM[0]} THEN Armed = 1")
    a(f"\tIF Key2 = {ARM[1]} THEN GOTO c_arm_said")
    a("\tArmed = 0")
    a("c_arm_said:")
    reply("Y", "Armed")
    a("\tGOTO done")
    a("")
    a("c_rock:\t\t\t\t' U <amount>: every held servo together: up, back, down, back")
    a(f"\tERX {BAUD}, Amt, c_rock")
    a("\tIF Armed = 0 THEN GOTO refused")
    a("\tIF Amt < 1 THEN Amt = 1")
    a(f"\tIF Amt > {ROCK_MAX} THEN Amt = {ROCK_MAX}")
    a("\tK = 0")
    for label, nxt, edge, step, sub in (("c_rock_out", "c_rock_back", "Amt", "+", "rock_up"), ("c_rock_back", "c_rock_down", "0", "-", "rock_up"),
                                        ("c_rock_down", "c_rock_home", "Amt", "+", "rock_dn"), ("c_rock_home", "c_rock_end", "0", "-", "rock_dn")):
        a(f"{label}:")
        a(f"\tIF K = {edge} THEN GOTO {nxt}")
        a(f"\tK = K {step} 1")
        a(f"\tGOSUB {sub}")
        a("\tA = REMOCON(1)")
        a("\tIF A = 16 THEN GOTO all_off")
        a(f"\tGOTO {label}")
    a("c_rock_end:")
    a("\tCnt = 0")
    for c in group:
        a(f"\tIF P{c} > 0 THEN Cnt = Cnt + 1")
    reply("U", "Cnt")
    a("\tGOTO done")
    a("")
    a("c_target:\t\t\t' Q <ch> <val>: where a held servo is to go (nothing moves)")
    a(f"\tERX {BAUD}, Ch, c_target")
    a("c_target_val:")
    a(f"\tERX {BAUD}, Val, c_target_val")
    a("\tIF Armed = 0 THEN GOTO refused")
    a("\tIF Val < 10 THEN Val = 10")
    a("\tIF Val > 190 THEN Val = 190")
    a("\tT1 = 0")
    for c in group:
        a(f"\tIF Ch = {c} THEN T1 = P{c}")
    a("\tIF T1 = 0 THEN GOTO refused\t\t' not held (or not one of them): no target")
    for c in group:
        a(f"\tIF Ch = {c} THEN Q{c} = Val")
    reply("Q", "Ch", "Val")
    a("\tGOTO done")
    a("")
    a(f"c_move:\t\t\t\t' M: every held servo to its target, together, {MOVE_UNITS} units a step")
    a("\tIF Armed = 0 THEN GOTO refused")
    a("\tCnt = 0")
    a("c_move_step:")
    a("\tBusy = 0")
    for c in group:
        a(f"\tT1 = Q{c}")
        a(f"\tIF T1 = 0 THEN T1 = P{c}")
        a(f"\tIF P{c} < T1 THEN Busy = 1")
        a(f"\tIF P{c} > T1 THEN Busy = 1")
        for _ in range(MOVE_UNITS):          # a unit at a time, so it never goes past its target
            a(f"\tIF P{c} < T1 THEN P{c} = P{c} + 1")
            a(f"\tIF P{c} > T1 THEN P{c} = P{c} - 1")
        a(f"\tIF P{c} > 0 THEN SERVO {c}, P{c}")
    a("\tIF Busy = 0 THEN GOTO c_move_there")
    a("\tDELAY StepMs")
    a("\tCnt = Cnt + 1")
    a("\tA = REMOCON(1)")
    a("\tIF A = 16 THEN GOTO all_off")
    a(f"\tIF Cnt < {MOVE_MAX // MOVE_UNITS} THEN GOTO c_move_step")
    a("\tGOTO c_move_said\t\t' more to go: the PC sends M again")
    a("c_move_there:")
    for c in group:
        a(f"\tQ{c} = 0")
    a("c_move_said:")
    reply("M", "Cnt", "Busy")
    a("\tGOTO done")
    a("")
    if moves:
        # A stored move (version 5): the robot's own walk or turn, as its other programs run it. It must already
        # stand in its standing pose with every servo the moves drive held: a limp leg, or one switched on by the
        # move with a jump, is a fall. Afterwards each held servo's place is read back, so the next slow move
        # starts from where the stored move left it.
        a(f"c_run:\t\t\t\t' {RUN} <n>: run stored move n, from its standing pose, to its end")
        a(f"\tERX {BAUD}, Val, c_run")
        a("\tIF Armed = 0 THEN GOTO refused")
        a("\tIF Val < 1 THEN GOTO refused")
        a(f"\tIF Val > {len(moves)} THEN GOTO refused")
        for c in needs:
            a(f"\tIF P{c} = 0 THEN GOTO refused\t\t' a servo its moves drive isn't held")
        for i, m in enumerate(moves, 1):
            a(f"\tIF Val = {i} THEN GOSUB mv_{m}")
        for c in group:
            a(f"\tIF P{c} > 0 THEN P{c} = MOTORIN({c})")
        for c in group:
            a(f"\tQ{c} = 0")
        reply("R", "Val")
        a("\tGOTO done")
        a("")
    if zero_test:
        # The zero write test (version 6): does a ZERO line's zero shift where SERVO puts a servo, where MOVE does,
        # or what MOTORIN reads, and does it need the power cycled first? One servo, lying down, everything else
        # off. The values are constants (whether ZERO takes a variable isn't known, and a line the compiler refuses
        # would stop the whole program compiling), so the group's other five are written too, as "now" has them.
        a(f"c_zt:\t\t\t\t' {ZTEST} <step>: the zero write test on ch {zc} (1 write, 2 measure, 3 write back)")
        a(f"\tERX {BAUD}, Val, c_zt")
        a("\tIF Armed = 0 THEN GOTO refused")
        a("\tIF Val = 1 THEN GOTO zt_write")
        a("\tIF Val = 2 THEN GOTO zt_measure")
        a("\tIF Val = 3 THEN GOTO zt_back")
        a("\tGOTO refused")
        for label, vals, n in (("zt_write", zshift, 1), ("zt_back", znow, 3)):
            a(f"{label}:")
            a("\tMOTOROFF G24")
            a("\tGOSUB clear_all")
            a(f"\tZERO {zg}," + ",".join(str(v) for v in vals))
            a("\tDELAY 200")
            reply("T", str(n))
            a("\tGOTO done")
        a("zt_measure:\t\t\t\t' T 2 <where it lay> <read after SERVO to the centre> <read after MOVE to the centre>")
        a("\tMOTOROFF G24")
        a("\tGOSUB clear_all")
        a(f"\tPosNow = MOTORIN({zc})")
        a("\tIF PosNow < 10 THEN GOTO refused\t' nothing to read: don't switch it on blind")
        a("\tTgt = PosNow")
        a(f"\tSERVO {zc}, Tgt")
        a(f"\tMOTOR {zc}")
        a("zt_walk:")
        a("\tIF Tgt = 100 THEN GOTO zt_there")
        a("\tIF Tgt < 100 THEN GOTO zt_up")
        a("\tTgt = Tgt - 1")
        a("\tGOTO zt_step")
        a("zt_up:")
        a("\tTgt = Tgt + 1")
        a("zt_step:")
        a(f"\tSERVO {zc}, Tgt")
        a("\tDELAY 20")
        a("\tGOTO zt_walk")
        a("zt_there:")
        a("\tDELAY 500")
        a(f"\tN0 = MOTORIN({zc})")
        a("\tSPEED 3")
        a(f"\tMOVE {zg}," + ",".join(["100"] * 6))
        a("\tWAIT")
        a("\tDELAY 500")
        a(f"\tN1 = MOTORIN({zc})")
        a("\tMOTOROFF G24")
        reply("T", "2", "PosNow", "N0", "N1")
        a("\tGOTO done")
        a("")
    if checks:
        # A filmed check (version 7): its own program's steps, started from the link. Its pauses wait for the PC's
        # "N <k>" (k the step about to start, so the Bluetooth module's CONNECT, with its N, isn't taken for it) or
        # a remote key; Z or the Power key there ends it. Nothing reads the link during a step, as in its program.
        a(f"c_chk:\t\t\t\t' {CHECK} <n>: run filmed check n from its start")
        a(f"\tERX {BAUD}, Val, c_chk")
        a("\tIF Armed = 0 THEN GOTO refused")
        a("\tIF Val < 1 THEN GOTO refused")
        a(f"\tIF Val > {len(checks)} THEN GOTO refused")
        reply(CHECK, "Val")
        a(f"\t{CHECK_FLAG} = 0")
        a(f"\t{CHECK_STEP} = 0")
        for i, c in enumerate(checks, 1):
            a(f"\tIF Val = {i} THEN GOTO {c['start']}\t\t' {c['title']}")
        a("\tGOTO refused")
        a("")
        a(f"{CHECK_WAIT}:\t\t\t\t' a check's pause: P <k>, then N <k> or a remote key goes on; Z or Power stops")
        a(f"\tV = {CHECK_STEP}")
        a("\tV = V + 1")
        a(f"\tETX {BAUD}, 80\t\t\t' P")
        a(f"\tETX {BAUD}, 32")
        a("\tGOSUB send_num")
        a("\tGOSUB send_eol")
        a("\tPRINT &HFE,&HC0")
        a('\tPRINT "Next: PC or key "')
        a(f"{CHECK_WAIT}_loop:")
        a("\tA = REMOCON(1)")
        a(f"\tIF A = 16 THEN GOTO {CHECK_WAIT}_stop\t' the Power key")
        a("\tIF A > 0 THEN RETURN")
        a(f"\tERX {BAUD}, Cmd, {CHECK_WAIT}_loop")
        a(f"\tIF Cmd = 90 THEN GOTO {CHECK_WAIT}_stop\t' Z")
        a(f"\tIF Cmd = {ord(NEXT)} THEN GOTO {CHECK_WAIT}_next\t' {NEXT}")
        a(f"\tGOTO {CHECK_WAIT}_loop")
        a(f"{CHECK_WAIT}_next:")
        a(f"\tERX {BAUD}, Cmd, {CHECK_WAIT}_loop")
        a(f"\tV = {CHECK_STEP}")
        a("\tV = V + 1")
        a("\tIF Cmd = V THEN RETURN")
        a(f"\tGOTO {CHECK_WAIT}_loop\t\t' another step's number, or a letter: not for this pause")
        a(f"{CHECK_WAIT}_stop:")
        a(f"\t{CHECK_FLAG} = 1")
        a("\tRETURN")
        a("")
        a(f"{CHECK_STOP}:\t\t\t\t' stopped at a pause: every servo off, disarmed, Z")
        a("\tGOTO all_off")
        a(f"{CHECK_END}:\t\t\t\t' a check's end: every servo off, disarmed")
        a("\tMOTOROFF G24")
        a("\tGOSUB clear_all")
        a("\tGOTO done")
        a("")
        for i, c in enumerate(checks, 1):
            a(f"'---- filmed check {i}: {c['title']} ----")
            L.extend(c["lines"])
            a("")
    a("refused:\t\t\t\t' not armed, or not held")
    a(f"\tETX {BAUD}, 88\t\t\t' X")
    a("\tGOSUB send_eol")
    a("\tGOTO done")
    a("")
    a("all_off:")
    a("\tMOTOROFF G24")
    a("\tGOSUB clear_all")
    a(f"\tETX {BAUD}, 90\t\t\t' Z")
    a("\tGOSUB send_eol")
    a("done:")
    a(f"\tETX {BAUD}, 68\t\t\t' D")
    a("\tGOSUB send_eol")
    a("\tGOTO main_loop")
    a("")
    a("'================================================")
    a("read_pos:\t\t\t\t' PosNow = MOTORIN(Ch)")
    a("\tPosNow = 0")
    for ch in range(N):
        a(f"\tIF Ch = {ch} THEN PosNow = MOTORIN({ch})")
    a("\tRETURN")
    a("")
    a("set_servo:\t\t\t\t' SERVO Ch, Val")
    for ch in range(N):
        a(f"\tIF Ch = {ch} THEN SERVO {ch}, Val")
    a("\tRETURN")
    a("")
    a("motor_on:\t\t\t\t' MOTOR Ch")
    for ch in range(N):
        a(f"\tIF Ch = {ch} THEN MOTOR {ch}")
    a("\tRETURN")
    a("")
    a("keep_base:\t\t\t\t' this servo is held, at Val")
    for ch in range(SERVOS):
        a(f"\tIF Ch = {ch} THEN P{ch} = Val")
    a("\tRETURN")
    a("")
    a("clear_all:\t\t\t\t' nothing held, no targets, not armed")
    for ch in range(SERVOS):
        a(f"\tP{ch} = 0")
    for ch in group:
        a(f"\tQ{ch} = 0")
    a("\tArmed = 0")
    a("\tRETURN")
    a("")
    for name, sign, edge in (("rock_up", "+", "IF T1 > 190 THEN T1 = 190"), ("rock_dn", "-", "IF T1 < 10 THEN T1 = 10")):
        a(f"{name}:\t\t\t\t' every held servo to its place {sign} K")
        for c in group:
            a(f"\tT1 = P{c} {sign} K")
            a(f"\t{edge}")
            a(f"\tIF P{c} > 0 THEN SERVO {c}, T1")
        a("\tDELAY StepMs")
        a("\tRETURN")
        a("")
    a("send_c:\t\t\t\t\t' C <ch> <pos>")
    a(f"\tETX {BAUD}, 67")
    a("\tGOSUB send_ch_pos")
    a("\tRETURN")
    a("")
    a("send_g:\t\t\t\t\t' G <port> <raw>")
    a(f"\tETX {BAUD}, 71")
    a(f"\tETX {BAUD}, 32")
    a("\tK = V")
    a("\tV = Ch")
    a("\tGOSUB send_num")
    a(f"\tETX {BAUD}, 32")
    a("\tV = K")
    a("\tGOSUB send_num")
    a("\tGOSUB send_eol")
    a("\tRETURN")
    a("")
    a("send_ch_pos:\t\t\t\t' \" <ch> <pos>\" and end of line")
    a(f"\tETX {BAUD}, 32")
    a("\tV = Ch")
    a("\tGOSUB send_num")
    a(f"\tETX {BAUD}, 32")
    a("\tV = PosNow")
    a("\tGOSUB send_num")
    a("\tGOSUB send_eol")
    a("\tRETURN")
    a("")
    a("send_num:\t\t\t\t' V (0-255) as decimal digits")
    a("\tIF V > 99 THEN")
    a("\t\tD = V / 100")
    a("\t\tD = D + 48")
    a(f"\t\tETX {BAUD}, D")
    a("\tENDIF")
    a("\tIF V > 9 THEN")
    a("\t\tD = V / 10")
    a("\t\tD = D MOD 10")
    a("\t\tD = D + 48")
    a(f"\t\tETX {BAUD}, D")
    a("\tENDIF")
    a("\tD = V MOD 10")
    a("\tD = D + 48")
    a(f"\tETX {BAUD}, D")
    a("\tRETURN")
    a("")
    a("send_eol:")
    a(f"\tETX {BAUD}, 13")
    a(f"\tETX {BAUD}, 10")
    a("\tRETURN")
    if moves or checks:
        a("")
        a("'================================================")
        a("' Its stored moves (generated below this line: don't edit them here)")
        a(LIBRARY_MARK)
    return "\n".join(L) + "\n"

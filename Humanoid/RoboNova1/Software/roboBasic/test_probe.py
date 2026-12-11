#!/usr/bin/env python3
"""Test Get-It-Working.bas (Probe.bas until 2026-12-02) on the PC: run its real text with pretend servos and AD inputs.

    python test_probe.py

Uses the move converter's roboBASIC interpreter (Simulation/moves/bas_moves.py).
Checks the text it sends and which servo it moves; it can't check the compiler or timing.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "Simulation", "moves"))
sys.path.insert(0, HERE)   # its maker (run with -I, the folder a script is in isn't looked in)
from bas_moves import Program, PROGRAMS   # noqa: E402

BAS = os.path.join(PROGRAMS, "Get-It-Working.bas")   # its main variant's (proposal 0060)
# a stock RoboNova: Hitec servos on the 16 stock channels and the grips; ch 16 is a Futaba
# (can't report), others empty
SERVOS = dict.fromkeys((0, 1, 2, 3, 4, 6, 7, 8, 9, 12, 13, 14, 15, 18, 19, 20, 21, 22), 100)
SERVOS[2] = 145
AD = {0: 100, 3: 20, 6: 180, 7: 255}


def run(rx, servos=SERVOS, sent=False, bas=None):
    """Run it on these bytes: (the lines it answered, {channel: where it was last sent}); with sent=True, every
    place each channel was sent, in order ({channel: [values]}), for the slow moves."""
    prog = Program(bas or BAS)
    io = {"rx": list(rx), "tx": [], "ad": AD, "remocon": 0, "motorin": servos}
    frames, _ = prog.run("probe_start", io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    if sent:
        seq = {}
        for f in frames:
            for c in f["set"]:
                if not seq.get(c) or seq[c][-1] != f["raw"][c]:
                    seq.setdefault(c, []).append(f["raw"][c])
        return lines, seq
    moved = {c: f["raw"][c] for f in frames for c in f["set"]}
    return lines, moved


ARM = b"Y" + bytes([165, 90])


def check(name, got, want):
    ok = got == want
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("   got: ", got)
        print("   want:", want)
    return ok


def main():
    r = []
    lines, moved = run(b"?")
    sys.path.insert(0, HERE)
    import make_probe
    NOW = 7 if make_probe.checks() else 6 if make_probe.zero_test() else 5   # the program as made today: 7 with filmed checks (proposal 0116)
    r.append(check("? identifies itself", lines, [f"I PROBE MR-C3024 {NOW}", "D"]))
    import addons
    trigger = addons.channel_named(addons.in_folder(os.path.join(REPO, "Addons"))["dart-launcher"], "trigger")
    r.append(check("the dart trigger (hazard G1), named in its add-on, is kept out of every move together",
                   (trigger, make_probe.NEVER), (16, (16,))))
    r.append(check("   ...and moves nothing", moved, {}))

    lines, _ = run(b"L")
    want = [f"C {c} {SERVOS.get(c, 0)}" for c in range(32)] + ["D"]
    r.append(check("L lists all 32 channels (0 = nothing there)", lines, want))

    lines, _ = run(b"G")
    r.append(check("G reads all 8 AD inputs", lines,
                   [f"G {p} {AD.get(p, 0)}" for p in range(8)] + ["D"]))

    lines, moved = run(b"H" + bytes([2]))
    r.append(check("H 2: holds ch 2 where it is (145), no jump", (lines, moved),
                   (["H 2 145", "D"], {2: 145})))

    lines, moved = run(b"H" + bytes([5]))
    r.append(check("H 5: nothing there, so it isn't switched on", (lines, moved), (["H 5 0", "D"], {})))

    lines, moved = run(b"J" + bytes([3, 120]))
    r.append(check("J 3 120: moves ch 3 to 120 and reads back", (lines, moved),
                   (["J 3 120 100", "D"], {3: 120})))

    lines, moved = run(b"J" + bytes([3, 250]))
    r.append(check("J 3 250: clamped to 190", (lines, moved), (["J 3 190 100", "D"], {3: 190})))

    lines, moved = run(b"J" + bytes([40, 120]))
    r.append(check("J 40: no such channel, ignored", (lines, moved), (["D"], {})))

    lines, _ = run(b"O" + bytes([3]) + b"Z")
    r.append(check("O 3 and Z", lines, ["O 3", "D", "Z", "D"]))

    lines, _ = run(b"XLQ"[:1] + b"?")
    r.append(check("unknown letters ignored", lines, [f"I PROBE MR-C3024 {NOW}", "D"]))

    # ---- versions 2 and 3 (proposal 0107): the slow move, and the moves of every held servo, armed first.
    # No command looks at the link part-way (version 3: each look cost about 2 s on the robot), so each is short.
    lines, _ = run(b"V" + bytes([250]) + b"V" + bytes([20]))
    r.append(check("V: the pace of the slow moves, at most 100 ms a unit", lines, ["V 100", "D", "V 20", "D"]))

    lines, seq = run(b"W" + bytes([3, 105]), sent=True)
    r.append(check("W 3 105: ch 3 from where it reads, a unit at a time, and reads back", (lines, seq),
                   (["W 3 105 100", "D"], {3: [100, 101, 102, 103, 104, 105]})))
    lines, seq = run(b"W" + bytes([2, 142]), sent=True)
    r.append(check("W 2 142: downwards too, from 145", (lines, seq), (["W 2 142 145", "D"], {2: [145, 144, 143, 142]})))
    lines, seq = run(b"W" + bytes([5, 120]), sent=True)
    r.append(check("W 5: nothing there, so it isn't moved", (lines, seq), (["W 5 120 0", "D"], {})))
    lines, seq = run(b"W" + bytes([3, 105]) + b"W" + bytes([3, 95]) + b"W" + bytes([3, 100]), sent=True)
    r.append(check("W again on a held servo: from where it was last SENT, not where it reads (no jump back)", (lines, seq),
                   (["W 3 105 100", "D", "W 3 95 100", "D", "W 3 100 100", "D"], {3: [100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 96, 97, 98, 99, 100]})))
    lines, seq = run(b"W" + bytes([3, 190]) + b"Z", sent=True)
    r.append(check("W goes 20 units at most in one command, and says where it got to; Z after it is obeyed", (lines, max(seq[3])),
                   (["W 3 120 100", "D", "Z", "D"], 120)))

    # version 4: the whole nudge in one command
    lines, seq = run(b"P" + bytes([3, 105]), sent=True)
    r.append(check("P 3 105: ch 3 on where it reads, 5 up a unit at a time, back, and off; it says start, out and back", (lines, seq),
                   (["P 3 100 100 100", "D"], {3: [100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100]})))
    lines, seq = run(b"P" + bytes([2, 97]) + b"W" + bytes([2, 146]), sent=True)
    r.append(check("P 2 97: down too; and it's left off, so a walk after it starts from where it reads", (lines, seq[2][:7], seq[2][-1]),
                   (["P 2 145 145 145", "D", "W 2 146 145", "D"], [145, 144, 143, 142, 143, 144, 145], 146)))
    lines, seq = run(b"P" + bytes([3, 200]) + b"P" + bytes([3, 0]), sent=True)
    r.append(check("...10 units at most, either way", (lines, max(seq[3]), min(seq[3])), (["P 3 100 100 100", "D", "P 3 100 100 100", "D"], 110, 90)))
    lines, seq = run(b"P" + bytes([5, 105]) + b"P" + bytes([30, 105]), sent=True)
    r.append(check("...nothing there (or no such servo port): not moved", (lines, seq), (["P 5 0 0 0", "D", "D"], {})))

    hold23 = b"H" + bytes([2]) + b"H" + bytes([3])
    lines, seq = run(hold23 + b"U" + bytes([2]), sent=True)
    r.append(check("U before arming: refused (X), nothing moves but the two holds", (lines[-2:], seq), (["X", "D"], {2: [145], 3: [100]})))
    lines, _ = run(b"Y" + bytes([1, 2]) + b"Y" + bytes([165, 91]) + ARM)
    r.append(check("Y: only its two bytes arm it", lines, ["Y 0", "D", "Y 0", "D", "Y 1", "D"]))
    lines, seq = run(hold23 + ARM + b"U" + bytes([2]), sent=True)
    r.append(check("U 2, armed: every held servo together, up 2, back, down 2, back; no other servo", (lines[-2:], seq),
                   (["U 2", "D"], {2: [145, 146, 147, 146, 145, 144, 143, 144, 145], 3: [100, 101, 102, 101, 100, 99, 98, 99, 100]})))
    lines, seq = run(hold23 + ARM + b"U" + bytes([200]), sent=True)
    r.append(check("...a rock is 5 units at most", (lines[-2:], max(seq[3]), min(seq[3])), (["U 2", "D"], 105, 95)))
    lines, _ = run(hold23 + ARM + b"Z" + b"U" + bytes([1]))
    r.append(check("...and Z disarms: a rock after it is refused", lines[-4:], ["Z", "D", "X", "D"]))

    with16 = {**SERVOS, 16: 100}                    # the dart trigger's channel, as if it could report
    lines, seq = run(b"H" + bytes([16]) + b"H" + bytes([3]) + ARM + b"U" + bytes([1])
                     + b"Q" + bytes([16, 120]), servos=with16, sent=True)
    r.append(check("ch 16 (the dart trigger, hazard G1) is never rocked, counted or given a target", (lines[-4:], seq.get(16)),
                   (["U 1", "D", "X", "D"], [100])))

    lines, seq = run(b"H" + bytes([3]) + b"Q" + bytes([3, 104]) + ARM + b"Q" + bytes([4, 110]) + b"Q" + bytes([3, 104])
                     + b"M", sent=True)
    r.append(check("Q and M: no target before arming, or for a servo that isn't held; then it goes there 3 units a step, never past it",
                   (lines[2:], seq), (["X", "D", "Y 1", "D", "X", "D", "Q 3 104", "D", "M 2 0", "D"], {3: [100, 103, 104]})))
    lines, seq = run(hold23 + ARM + b"Q" + bytes([2, 142]) + b"Q" + bytes([3, 102]) + b"M" + b"M", sent=True)
    r.append(check("...several together, each stopping at its own target; the targets are then forgotten",
                   (lines[-4:], seq), (["M 1 0", "D", "M 0 0", "D"], {2: [145, 142], 3: [100, 102]})))
    lines, seq = run(b"H" + bytes([3]) + ARM + b"Q" + bytes([3, 150]) + b"MMM", sent=True)
    r.append(check("...21 units a command: it says there's more, and the PC sends M again until there isn't",
                   (lines[-6:], seq), (["M 7 1", "D", "M 7 1", "D", "M 3 0", "D"], {3: list(range(100, 150, 3)) + [150]})))

    # version 5 (proposal 0110, part B): a stored move, run by number, only armed and with every servo its moves drive held
    legs_arms = (0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22)
    hold_all = b"".join(b"H" + bytes([c]) for c in legs_arms)
    lines, seq = run(hold_all + b"#" + bytes([2]), sent=True)
    r.append(check("# before arming: refused (X), nothing moves but the holds", (lines[-2:], {len(v) for v in seq.values()}), (["X", "D"], {1})))
    lines, seq = run(hold23 + ARM + b"#" + bytes([2]), sent=True)
    r.append(check("# with a servo its moves drive not held: refused, so no limp leg and no servo switched on with a jump", (lines[-2:], seq), (["X", "D"], {2: [145], 3: [100]})))
    lines, _ = run(hold_all + ARM + b"#" + bytes([0]) + b"#" + bytes([8]))
    r.append(check("# 0, or a number past its last stored move: refused", lines[-4:], ["X", "D", "X", "D"]))
    lines, seq = run(hold_all + ARM + b"#" + bytes([2]), sent=True)
    r.append(check("# 2, armed and all held: the forward walk runs to its end (its legs move, ch 16 never), and it says so",
                   (lines[-2:], len(seq[1]) > 5 and len(seq[19]) > 5, 16 in seq), (["R 2", "D"], True, False)))
    lines, seq = run(hold_all + ARM + b"#" + bytes([1]) + b"Z" + b"#" + bytes([1]), sent=True)
    r.append(check("# 1 is its standing pose; and Z after a stored move still switches everything off and disarms", lines[-6:], ["R 1", "D", "Z", "D", "X", "D"]))
    text5 = open(BAS, encoding="latin-1").read()
    r.append(check("its stored moves are robot.json's, in order, each a library subroutine in the program",
                   [m for m in ("standard_pose", "forward_walk", "backward_walk", "left_turn", "right_turn", "left_shift", "right_shift") if f"GOSUB mv_{m}" in text5 and f"mv_{m}:" in [l.strip() for l in text5.splitlines()]],
                   ["standard_pose", "forward_walk", "backward_walk", "left_turn", "right_turn", "left_shift", "right_shift"]))

    # version 6 (proposal 0110): the zero write test, a quick test; in the program only once robot.json has the
    # controller's present zeros, so here it's made with pretend ones (the interpreter passes over the ZERO lines)
    import tempfile
    import probe
    r.append(check("no zero write test in the program while robot.json's \"now\" isn't six numbers (a ZERO line rewrites a whole group)",
                   (make_probe.zero_test() is None, "ZERO G6" in text5 or "c_zt" in text5) if make_probe.zero_test() is None else (True, False), (True, False)))
    zt = {"channel": 8, "by": 10, "now": [101, 99, 104, 100, 100, 100]}
    text6 = probe.text(never=make_probe.NEVER, dirs=make_probe.DIRS, zero_test=zt)
    with tempfile.TemporaryDirectory() as tmp:
        bas6 = os.path.join(tmp, "Get-It-Working.bas")
        with open(bas6, "w", encoding="latin-1", newline=chr(13) + chr(10)) as f:
            f.write(text6)
        lines, _ = run(b"?", bas=bas6)
        r.append(check("with the test in it, it says version 6", lines, ["I PROBE MR-C3024 6", "D"]))
        lines, seq = run(b"!" + bytes([1]) + b"!" + bytes([2]) + b"!" + bytes([3]), sent=True, bas=bas6)
        r.append(check("! before arming: every step refused, nothing moves", (lines, seq), (["X", "D"] * 3, {})))
        lines, seq = run(ARM + b"!" + bytes([0]) + ARM + b"!" + bytes([4]), sent=True, bas=bas6)
        r.append(check("! with a step it hasn't: refused", ([l for l in lines if l[0] != "Y"], seq), (["D", "X", "D"] * 2, {})))
        lines, seq = run(hold23 + ARM + b"!" + bytes([2]) + b"U" + bytes([1]), sent=True, servos={**SERVOS, 8: 93}, bas=bas6)
        r.append(check("! 2 measures: only ch 8 moves, a unit at a time from where it lay to 100, and it answers what it read; then nothing is held or armed",
                       (lines[-4:], seq[8], [c for c in seq if c not in (2, 3, 6, 7, 8, 9, 10, 11)]),
                       (["T 2 93 93 93", "D", "X", "D"], list(range(93, 101)), [])))
        lines, seq = run(ARM + b"!" + bytes([2]), sent=True, servos={**SERVOS, 8: 0}, bas=bas6)
        r.append(check("! 2 with nothing to read on ch 8: refused, not switched on blind", (lines[-2:], seq), (["X", "D"], {})))
        lines, seq = run(hold23 + ARM + b"!" + bytes([1]) + ARM + b"!" + bytes([3]) + b"U" + bytes([1]), sent=True, bas=bas6)
        r.append(check("! 1 and ! 3 answer, move nothing and leave it disarmed", ([l for l in lines if l[0] in "TX"], seq), (["T 1", "T 3", "X"], {2: [145], 3: [100]})))
    zl = [l.strip() for l in text6.splitlines() if l.strip().startswith("ZERO")]
    r.append(check("the write shifts ch 8's zero only, the write back is the zeros it was given, and both are constants",
                   zl, ["ZERO G6B,101,99,114,100,100,100", "ZERO G6B,101,99,104,100,100,100"]))
    bad = []
    for z in ({**zt, "now": [100] * 5}, {**zt, "now": [100, 100, 115, 100, 100, 100]}, {**zt, "channel": 16, "now": [100] * 6}, {**zt, "now": [100, 100, 79, 100, 100, 100]}):
        try:
            probe.text(never=make_probe.NEVER, dirs=make_probe.DIRS, zero_test=z)
            bad.append(z)
        except ValueError:
            pass
    r.append(check("the maker refuses a group of five, a zero out of 80 to 120 (shifted too), and the dart trigger's channel", bad, []))

    stray = b"CONNECT 0012-6F-AB34CD\r\nDISCONNECT\r\nOK\r\nERROR\r\n"
    lines, seq = run(hold23 + ARM + stray + b"U" + bytes([1]), sent=True)
    r.append(check("the Bluetooth module's own lines (proposal 0097) move nothing, switch nothing on and leave it as it was",
                   ([l for l in lines if l != "D"][-1], seq), ("U 2", {2: [145, 146, 145, 144, 145], 3: [100, 101, 100, 99, 100]})))
    lines, seq = run(stray + stray, sent=True)
    r.append(check("...and on a robot with nothing held they do nothing at all", (set(lines), seq), ({"D"}, {})))
    text = open(BAS, encoding="latin-1").read()
    r.append(check("no slow move reads the link part-way: ERX only in the main loop and where a command takes its bytes",
                   [l.strip() for l in text.split("\n") if l.strip().startswith("ERX") and not any(
                       l.strip().endswith(", " + lab) for lab in ("main_loop", "c_hold", "c_jog", "c_jog_val", "c_off", "c_pace", "c_walk", "c_walk_val",
                                                                    "c_arm", "c_arm_2", "c_rock", "c_target", "c_target_val", "c_nudge", "c_nudge_val", "c_run", "c_zt",
                                                                    "c_chk", "ck_wait_loop"))], []))   # a check's pause: never part-way through a step
    r.append(check("...and the zero write test reads it only for its step",
                   [l.strip() for l in text6.splitlines() if l.strip().startswith("ERX") and l.strip().endswith(", c_zt")], ["ERX 4800, Val, c_zt"]))

    r += filmed_checks(make_probe)

    n = sum(r)
    print(f"\n{n} / {len(r)} passed")
    sys.exit(0 if n == len(r) else 1)


def frames_lines(path, start, rx, servos=SERVOS):
    """Run a program from a label on these bytes: (its lines, the places of every frame that moved something)."""
    io = {"rx": list(rx), "tx": [], "ad": AD, "remocon": 0, "motorin": servos}
    frames, _ = Program(path).run(start, io=io)
    lines = [l for l in bytes(io["tx"]).decode("ascii").split("\r\n") if l]
    return lines, [f["raw"] for f in frames if f["set"]]


def filmed_checks(make_probe):
    """Version 7 (proposal 0116): the filmed checks kept in it, each as its own program (Stock's) runs it."""
    r, chk = [], make_probe.checks()
    if not chk:
        return [check("no filmed checks in robot.json: nothing to test", True, True)]
    stock = os.path.join(os.path.dirname(PROGRAMS), "stock")
    sessions = {x["title"].lower(): x for x in __import__("jsonc").load(os.path.join(REPO, "Mission", "sessions.json"))["sessions"]}
    lines, moved = run(b"&" + bytes([1]))
    r.append(check("& before arming: refused, nothing moves", (lines, moved), (["X", "D"], {})))
    lines, moved = run(ARM + b"&" + bytes([len(chk) + 1]) + ARM + b"&" + bytes([0]))
    r.append(check("& 0, or a number past its last check: refused", ([l for l in lines if l[0] in "X&"], moved), (["X", "X"], {})))
    said = lambda ls: [l for l in ls if l[:2] in ("N ", "V ", "J ")]        # the lines its own program sends too
    for n, c in enumerate(chk, 1):
        sess = sessions[c["title"]]
        last = max(int(k.split("-")[-1]) for k in sess["steps"])
        own, own_moves = frames_lines(os.path.join(stock, sess["program"] + ".bas"), sess["start"], [ord("k")] * 20)
        rx = ARM + b"&" + bytes([n]) + b"".join(b"N" + bytes([k]) for k in range(1, last + 1))   # Next for every step: a pause takes its own
        lines, moves = frames_lines(BAS, "probe_start", rx)
        after = lines[lines.index(f"& {n}"):]
        pauses = [int(l[2:]) for l in after if l.startswith("P ")]
        r.append(check(f"& {n} ({c['title']}): the same steps, readings and moves as {sess['program']}.bas, then D",
                       (said(after), moves, after[-1]), (said(own), own_moves, "D")))
        r.append(check("   ...pausing before step 1 first, and only before a step it then announces", (pauses[:1], all(f"N {k}" in after for k in pauses)), ([1], True)))
    # at a pause: only N and that pause's own step goes on; the Bluetooth module's CONNECT (with its N) and another
    # step's number don't; Z stops it there, everything off, and it's disarmed
    lines, moves = frames_lines(BAS, "probe_start", ARM + b"&" + bytes([1]) + b"CONNECT 0012\r\nN" + bytes([2]) + b"N" + bytes([1]))
    after = lines[lines.index("& 1"):]
    r.append(check("a pause ignores CONNECT and another step's N, and goes on at its own", [l for l in after if l[:2] in ("P ", "N ")][:3], ["P 1", "N 1", "P 2"]))
    lines, _ = frames_lines(BAS, "probe_start", ARM + b"&" + bytes([1]) + b"N" + bytes([1]) + b"Z" + b"&" + bytes([1]))
    after = lines[lines.index("& 1"):]
    r.append(check("Z at a pause: stopped there (Z, D), nothing more announced, and disarmed (& again: X)",
                   ([l for l in after if l[:2] in ("P ", "N ") or l in ("Z", "D", "X")]), ["P 1", "N 1", "P 2", "Z", "D", "X", "D"]))
    text = open(BAS, encoding="latin-1").read()
    r.append(check("a check's text has no wait_key or check_end of its own program, and no dart move",
                   [w for w in ("wait_key", "check_end", "mv_dart_load", "mv_dart_fire") if w in text.lower()], []))
    return r


if __name__ == "__main__":
    main()

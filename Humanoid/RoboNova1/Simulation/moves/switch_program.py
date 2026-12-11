#!/usr/bin/env python3
"""Switch a roboBASIC program over to the move library.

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

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bas_moves import Program   # noqa: E402  (the shared reader, set up for the RoboNova; puts robobasic/ on the path)
from build_library import LOGIC, YAW_CH   # noqa: E402  (its programs' routines that aren't moves; SwivelHips' channels)
import switch   # noqa: E402  (the shared roboBASIC switch)

LIB = os.path.join(HERE, "library", "moves.json")
# YAW_CH: no servo on a stock robot; the hip yaw with SwivelHips (its addon.json "channel_names"): the library sets them to 100
switch.use(Program, LOGIC, YAW_CH, LIB)
main, verify = switch.main, switch.verify


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        n, bad = verify(sys.argv[2], sys.argv[3])
        print(f"Verified {n} routines: " + ("all move the same" if not bad else "DIFFER: " + ", ".join(bad)))
        sys.exit(1 if bad else 0)
    main()

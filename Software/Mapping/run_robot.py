#!/usr/bin/env python3
"""Drive the real robot over Bluetooth and map as it goes (a variant with the Bluetooth link: the RoboNova's sensors variant on).

    python run_robot.py --port COM5                      # the robot (Mapping-Robot.bas)
    python run_robot.py --port COM5 --arena arenas/arena_e.json   # start pose and bounds from an arena
    python run_robot.py --sim gyros-head                 # no robot: a simulated one (a variant of --robot, from its add-ons)

The robot runs `Humanoid/RoboNova1/Programs/current/Mapping-Robot.bas`. This end:
  - sends one letter per move (rnmap/protocol.py)
  - reads the robot's report lines up to "D", and feeds them to the mapper
  - asks the explorer for the next move
  - saves out/live.log (every line) and out/live_map.png (redrawn after each move).
Ctrl-C stops it; the robot just stands where it is.

Serial port: pyserial if it's installed, otherwise Windows' own COM port handling (standard
library only). Pair the robot's Bluetooth module in Windows first: Windows gives it an
"outgoing" COM port; use that number.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rnmap.mapper import Mapper                                   # noqa: E402
from rnmap.explorer import Explorer, goal_points  # noqa: E402
from rnmap.png import render                                      # noqa: E402
from rnmap.profile import Profile                                  # noqa: E402
from rnmap.sim import Arena                      # noqa: E402
from rnmap.score import score                                     # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "Links"))
import links                                                        # noqa: E402  (Software/Links/: the transports, by name)

# The simulated robot speaking Mapping-Robot.bas's protocol (Software/Links/transports/sim.py; the
# Control Room's demo robot uses it too, through app.py)
SimLink = links.transport("sim").Transport
LETTERS = links.dialect("letters")          # one letter out, lines back up to D (Software/Links/dialects/letters.md)




def exchange(link, letter, m, log, timeout, header="?"):
    """Send one letter; read and map lines up to D (or just S for '?'): the letters dialect, every line
    logged and printed, then fed to the mapper. False (and why) on no reply, or another program answering."""
    def raw(line):
        log.write(line + "\n")
        print("  <", line)
    out = LETTERS.exchange(link, letter, header, timeout * 1000, on_line=m.feed, on_raw=raw)
    if not out["ok"]:
        print("  " + out["why"])
    return out["ok"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", help="the robot's serial port: COM5 (Windows), /dev/rfcomm0 or /dev/ttyUSB0 (Linux), "
                                   "/dev/cu.<name> (macOS)")
    ap.add_argument("--baud", type=int, default=4800)
    ap.add_argument("--sim", metavar="VARIANT", help="no robot: simulate this variant of --robot (e.g. gyros-head), speaking the robot's protocol")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--arena", default=os.path.join(HERE, "arenas", "arena_e.json"))
    ap.add_argument("--robot", default=None,
                    help="robot profile: a name in robots/index.json (e.g. robonova1, car-example) or a .json path; its moves and size "
                         "(default: the default robot's, roost.json)")
    ap.add_argument("--variant", help="which of the profile's variants the robot is (default: its default)")
    ap.add_argument("--max-moves", type=int, default=300)
    ap.add_argument("--mode", choices=("map", "route", "find"), default="map",
                    help="map: explore, map, go home; route: the arena's route in order first; "
                         "find: find the way to its finish first (then explore, then home)")
    ap.add_argument("--look", type=int, default=0,
                    help="degrees: sweep the body left and right at each new spot, for a sensor "
                         "that only looks ahead (fewer bumps, a little less coverage)")
    ap.add_argument("--pan-sign", type=int, default=1, choices=(1, -1),
                    help="-1 if the pan servo's angles come out mirrored")
    ap.add_argument("--timeout", type=float, default=60, help="seconds to wait for each reply")
    a = ap.parse_args()
    if not a.port and not a.sim:
        ap.error("give --port COMn for the robot, or --sim VARIANT")

    import profiles                                # here, not at the top: the Control Room runs this file in
    a.robot = a.robot or profiles.default()          # the default robot's (roost.json)
    profile = Profile(profiles.load(a.robot))     # the browser (Pyodide), where there's no profile index
    cmd = profile.commands
    import jsonc                                   # profiles put Software/ on the path: JSON with // comments
    arena_d = jsonc.load(a.arena)
    arena = Arena(arena_d)
    try:
        points = goal_points(arena_d, a.mode)
    except ValueError as e:
        sys.exit(f"{a.arena}: {e} (use --mode map to map it)")
    if a.sim:
        link = SimLink()
        import simrun                              # the variant's fit, from its robot's add-ons (PC only)
        try:
            fit = simrun.fit_of({"robot": os.path.splitext(os.path.basename(profiles.path(a.robot)))[0], "variant": a.sim})
            link.open({"arena": arena, "profile": profile, "fit": fit, "seed": a.seed})
        except ValueError as e:
            sys.exit(f"--sim {e}")
        a.variant = fit["moves"]                   # the robot's own moves
    else:
        link = links.transport("serial").Transport()        # Software/Links/transports/serial.py
        link.open({"port": a.port, "baud": a.baud})
    m = Mapper(arena.map_bounds, arena.start, profile)
    m.pan_sign = a.pan_sign
    # the variant says which moves the robot really has (the RoboNova program: the stock
    # ones; a simulated variant still applies its own accuracy to them)
    ex = Explorer(arena.explore_bounds, profile, a.variant, look=a.look,
                  route=points, drops=arena.drops)
    missing = [n for n in ex.candidates if n not in profile.codes]
    if missing:
        sys.exit(f"These moves have no command letter in {a.robot}: {missing}")
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    png = os.path.join(out, "live_map.png")

    with open(os.path.join(out, "live.log"), "w", encoding="utf-8") as log:
        print("Asking the robot for its sensor and a first scan")
        if not (exchange(link, cmd["header"], m, log, a.timeout, cmd["header"])
                and (not profile.flies or exchange(link, profile.first_of("takeoff"), m, log, a.timeout))
                and exchange(link, cmd["scan"], m, log, a.timeout)):
            sys.exit("No answer: is Mapping-Robot.bas running, and is this its COM port?")
        try:
            while m.moves < a.max_moves:
                mv = ex.next_move(m)
                if mv is None:
                    print("Explored, and back at the start.")
                    break
                print(f"> {mv} ({profile.codes[mv]})")
                log.write(f"# > {mv}\n")
                if not exchange(link, profile.codes[mv], m, log, a.timeout):
                    break
                with open(png, "wb") as f:
                    f.write(render(m, arena.segs if a.sim else None,
                                   link.robot.path if a.sim else None))
        except KeyboardInterrupt:
            print("Stopped.")
        if profile.flies:                                  # down again, however it ended
            print("Landing")
            exchange(link, profile.first_of("land"), m, log, a.timeout)
    print(f"{m.moves} moves. Map: {png}; log: {os.path.join(out, 'live.log')}")
    if a.sim:
        print("Score:", score(m, arena, (link.robot.x, link.robot.y)))


if __name__ == "__main__":
    main()

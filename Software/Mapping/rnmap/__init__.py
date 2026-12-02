"""rnmap: the RoboNova mapping core.

Pure Python (standard library only, no file system or screen), so the same code runs in the
PC tools here and in the Control Room, in the browser under Pyodide (Software/Control-Room/).
Front-ends feed it the robot's report lines and ask it
for the next move.

    sim.py       arena and simulated robot (for practising without the robot)
    mapper.py    position estimate + occupancy grid, from the robot's report lines
    explorer.py  picks the next library move: go to the nearest unexplored edge, then home
    score.py     compares a map with the arena's truth
    png.py       draws the map as a PNG (bytes only; the front-end saves or shows it)
"""

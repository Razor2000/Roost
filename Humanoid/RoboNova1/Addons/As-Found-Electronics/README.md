# The LCD and sensors as found, inside the torso

Docs/Previous-Owner-Robot.md; in the URDF model's own weight.

Its add-on file, for variants (proposal 0048): [`addon.json`](addon.json).

**Split (proposal 0094, 2026-12-01).** This bundle was split into one add-on per part, each on its own
port, so each can be taken off, moved or swapped on its own. It stays here (Decision 0038: nothing is
deleted) but variants no longer fit it. Now:
[`lcd-backpack`](../LCD-Display/) (the 2009 LCD, `on_robot` false: held off the robot),
[`tilt-sensor`](../Tilt-Sensor/) (AD0), [`led-pair`](../LED-Pair/) (AD1),
[`light-sensor`](../Light-Sensor/) (AD2) and [`maxsonar-ez1`](../Sonar-MaxSonar-EZ1/) (AD3).

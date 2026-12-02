# <img src="logo.svg" width="40" alt="" align="top"> Cars

The kind folder for cars: each car has its own folder in here, `Car/<Name>/`, with a
`robot.json` (Decision 0026; `../Software/robots.py` finds it, named by its path:
`Car/Tamiya-Baja-King`).

| Folder | Car | Status |
|---|---|---|
| [`Tamiya-Baja-King/`](Tamiya-Baja-King/README.md) | Tamiya Baja King, a 1/10 4WD off-road truck (TL-01B chassis) | Designed, not built: an ESP32 on the car ([`Computer-Control.md`](Tamiya-Baja-King/Computer-Control.md)) |

The mapper already has an **example** car, [`Example-Car/`](Example-Car/README.md) (its profile can't
turn on the spot); a real car is a folder of its own, copied from it.

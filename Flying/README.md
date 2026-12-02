# <img src="logo.svg" width="40" alt="" align="top"> Flying

The kind folder for things that fly: each one gets its own folder in here, `Flying/<Name>/`
(Decision 0026). A **robot** has a `robot.json` there (as `../Car/Tamiya-Baja-King/` does), so
`../Software/robots.py` finds it, named by its path (`Flying/<Name>`).

| Folder | What | Status |
|---|---|---|
| [`Weather-Balloon/`](Weather-Balloon/README.md) | A weather-balloon project: not a robot the engines drive (no `robot.json`) | Papers only, kept private |
| (a quadcopter) | None yet | The mapper has an example profile (below) |

**Quadcopters: none yet.** The mapper has an **example** indoor quadcopter,
[`Example-Quadcopter/`](Example-Quadcopter/README.md) (with prop guards): it takes off before
its first scan, ALL OFF lands it rather than cutting the motors, and the Control Room's 3D
fly-through flies it round an arena. A real quadcopter's profile, wiring and notes go in its
own folder here. Review `../Development/Hazard-Log.md` before anything here flies.

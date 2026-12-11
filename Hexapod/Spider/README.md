# Spider

**New here?** This is one of [Roost](../../README.md)'s robots. [Open it on the hosted copy](https://razor2000.github.io/Roost/Software/Control-Room/#robot/Hexapod/Spider) (nothing to install) to see its variants, stages and moves and drive its simulation; where it has got to is in the [robot table](../../README.md#the-robots); how robots, variants, add-ons and stages fit together, and how to work on it with the real robot, is in [the guide](../../Product/Guide.md).

A hexapod, made by [`Software/addrobot.py`](../../Software/addrobot.py) from the hexapod demo robot ([`../../Hexapod/Example-Spider/`](../../Hexapod/Example-Spider/README.md)), proposal [0049](../../Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md). Its numbers are the demo robot's, scaled to its size: guesses until the stages measure them.

Controller: unknown yet: drawn and simulated, not yet connected.

**The plan** ([`../../Mission/README.md`](../../Mission/README.md), series 3): a robot learnt from
scratch with the probe (`../../Software/Control-Room/Robot-Probe/`), given a profile, simulated,
filmed and mapped. **It isn't built yet:** everything here is the demo robot's guesses, scaled, made
on 2026-11-24 to try the script on a real folder. When it arrives, find its channels with the probe,
weigh and measure it, and put anything downloaded in a `Third-Party/` folder. Review
`../../Development/Hazard-Log.md` before it moves.

| File | Its job | Written by |
|---|---|---|
| [`robot.json`](robot.json) | The front door: what it is, and where its files are (`"paths"`; [`../../Software/robots.py`](../../Software/robots.py)) | typed |
| [`spider.json`](spider.json) | Its profile: size, moves and command letters, for the mapper (`../../Software/Mapping/rnmap/profile.py`); scaled from the demo robot's, guesses | typed, or saved (✎ Robot) |
| [`wiring.json`](wiring.json) | Which channel and AD port each part is on, for the probe: the drawing's | made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing) |
| [`body.json`](body.json) | Its body diagram (`../../Software/body.py`, proposal 0049): each part, what it hangs from, how it turns and how far; narrow ranges, every value a guess | typed (later saved: the Add a robot page) |
| [`Variants/Stock/variant.json`](Variants/Stock/variant.json) | Its variants, a folder each (stock only to start, Decision 0040) and their notes on the shared stages | typed, or saved (✎ Robot, Stages) |
| [`Proposals/`](Proposals/README.md) | Its own planned work | typed |

Status: every stage not started (the project page lists them); nothing here is robot-tested.

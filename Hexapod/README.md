# <img src="logo.svg" width="40" alt="" align="top"> Hexapods

The kind folder for six-legged walking robots: each one has its own folder in here,
`Hexapod/<Name>/`, with a `robot.json` once it has one (Decision 0026; `../Software/robots.py`
finds it, named by its path). A profile's `"kind": "hexapod"` lives here.

| Folder | Robot | Status |
|---|---|---|
| [`Spider/`](Spider/README.md) | The spider build: series 3, a robot learnt from scratch | Not started: no robot yet |

The mapper already has an **example** hexapod, [`Example-Spider/`](Example-Spider/README.md); a real
spider is a folder of its own, copied from it.

# 0003: The first commit

| | |
|---|---|
| **Status** | Done (2026-12-02) |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Before the first commit") |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | The project (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [x] **Fill in your name** in `LICENSE` and `LICENSE-DOCS.md` (they said `[YOUR NAME]`). Done 2026-12-01: Razor2000.
- [x] **Set git's name and email** (set 2026-12-01; the commit itself waits for phase 0; committed 2026-12-02, after the rest of phase 0) (a GitHub "noreply" address keeps the real one out of the
  history), then `git add -A`, check `git status`, and commit. The 2009 videos
  (`Humanoid/RoboNova1/Media/Previous-Owner-Videos/`, with their sound) are the maintainer's own
  and are included.
- [x] **Make the shell run files executable in git** after `git add -A` (Windows can't set it
  on disk; `check_all.py` says so until it's done):
  `git update-index --chmod=+x Development/setup.sh Development/hooks/pre-commit Software/Control-Room/start-control-room.sh Software/Control-Room/Start-Control-Room.command`
- [x] **Press Start on the queue, once 0001's first step is in** (freshness by section,
  [0001](0001-one-robot-configuration.md), Decision 0031: it re-fingerprints every result once,
  so starting before it would run everything twice). Commit first, then this. Start is on the
  Control Room's Experiments tab, or `batch.py start`. The
  simulator's code and the RoboNova's `robot.json` changed, so every experiment (Everything is
  19,440 runs), the physics test ladder and the player data are queued again. `check_all.py`
  (and so CI) fails on "Saved simulation results up to date" until they've run. Fingerprints
  now ignore comments (`Software/fingerprint.py`, Decision 0029), which changes every saved
  fingerprint once: this same rerun covers it, and after it, adding comments costs no reruns.

2026-12-01: committed (`fc99a31`) and published, then taken down the same day at the maintainer's word: phase 0 of `NEXT-STEPS.md` (the structure) comes first, so the history starts with it. The repository was made private (deleting it needs the maintainer: the GitHub sign-in can't), and `main` taken back to no commits; git's identity, the licences' name and the scripts' run marks stay.

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.
- 2026-11-19, the maintainer: commit now, but hold the queue's Start until 0001's freshness by
  section is built, so every result is run again once.
- 2026-11-19: 0001's freshness by section is built (PC-tested); the queue already holds all ten
  out-of-date results, so one Start now runs everything once.

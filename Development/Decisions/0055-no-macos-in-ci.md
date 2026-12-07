# 0055. No macOS in CI: Windows and Linux only

**Date:** 2026-12-07 · **Status:** Accepted (by the maintainer 2026-12-07)

## Context
CI (`.github/workflows/checks.yml`) ran `check_all.py` on Windows, macOS and Linux, and all
three were required before a pull request could merge into `main`. A macOS run takes 2 to 3
minutes, but on 2026-12-02 and 2026-12-07 it stalled until GitHub's 15-minute limit three
times; the last stalled before checking out the code (no steps, no log), so it was GitHub's
machine, not the project. Each stall blocked a pull request whose other checks had passed.

## Options
- **Keep macOS, required:** every change checked on a Mac, and a stall blocks merging until a rerun passes.
- **Keep macOS, not required:** its result shown but not waited for; it still costs a run on every push.
- **No macOS in CI:** Windows and Linux only; Linux stands in for macOS.

## Decision
No macOS in CI (the maintainer, 2026-12-07). The workflow runs on Windows and Linux, and those
two are main's required checks.

## Consequences
- Pull requests aren't held up by GitHub's macOS machines.
- Linux covers most of what macOS would: the same `.venv/bin` paths, forward slashes and shell
  tools. `check_all.py`'s "Runs on Windows, macOS and Linux" still checks file names that
  differ only in case, on any system.
- Nothing checks the code on a Mac: something only macOS does differently shows only when
  someone runs it there (`Development/Platforms.md` says it hasn't been run).
- Reversing it: put `macos-latest` back in the workflow's list of systems and in main's ruleset
  (GitHub: Settings, Rules, "main locked down", required status checks).

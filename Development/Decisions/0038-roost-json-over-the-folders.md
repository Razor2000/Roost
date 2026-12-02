# 0038. What the Roost shows is a file over the folders; nothing is deleted

**Date:** 2026-11-24 · **Status:** Accepted (with proposal [0052](../Proposals/0052-variant-management.md))

## Context

A robot's project page needed a way to drop a variant, and a robot needed a way out of the Roost
(proposal 0052). A variant lives in its robot's `variants.json`, with its notes on every stage; the
variants made from it keep those notes; a robot is its whole folder. Deleting either loses work
(robot-tested notes, the history of what was tried), and `D:\Robots` isn't all in git yet.

## Options

- **Delete it, the old file to the Recycle Bin:** the file is gone from the project; bringing it back
  means finding the right copy. Needs a Recycle Bin call on each system (or a package).
- **Delete it, git is the way back:** only once everything is committed, and a variant's notes are
  lost from the page with no sign they were there.
- **A file over the folders (chosen):** `roost.json`, at the top of the repository, lists what's taken
  out of the Roost; the robots' files stay exactly as they are. The Roost and the variant picker leave
  out what's listed; putting it back takes it off the list.

## Decision

The maintainer: don't delete any files; have a Roost config file that overrides what's in the folders.
`roost.json` (`Software/roost.py`) has `robots_removed` and `variants_removed`, each with the date.
It's only what the Roost shows: the engines and `check_all.py` still read and check every robot and
variant. Stock, the main variant, and one a variant still in the Roost was made from can't be taken
out (so no variant is left without the one it came from); a variant whose parent is out can't go back
first. The Roost's ＋ box lists what's here and not in the Roost: robots taken out, folders under a
kind with no `robot.json` yet, and every kind.

## Consequences

- Nothing a robot has is ever lost from the page by a click; the way back is a button.
- The folders hold things the Roost doesn't show: `roost.json` is the one place that says so, and
  `check_all.py` checks it names only what's there.
- Truly removing a robot or a variant is still a hand edit (and a commit): deliberate.
- Changing a variant (its name, about, add-ons) or which is main still writes its `variants.json`:
  that's the robot's own data, not what the Roost shows.

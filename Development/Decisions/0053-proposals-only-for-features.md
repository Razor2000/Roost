# 0053. Proposals only for features, big changes and the maintainer's choices

**Date:** 2026-12-02 · **Status:** Accepted (by the maintainer 2026-12-02)

## Context
Every piece of work was a proposal: by 2026-12-02 there were over a hundred, and 52 decision
records, in under three weeks, with no step yet run on a real robot. Each change also meant
ticking the proposal, its line in `NEXT-STEPS.md`, the README, `Product/Features.md`, the
changelog and the assistant's memory note. For a project with one maintainer, a small fix cost
more in bookkeeping than in the fix, and the record-keeping was outpacing the robots.

## Options
- **Keep a proposal for everything:** every piece of work findable in one place, at that cost.
- **Proposals only where talking first pays:** a feature, a big change, or a choice that's the
  maintainer's; a small change is its pull request and a changelog line.
- **No proposals:** issues and pull requests only; loses the agreed design an assistant picks up from.

## Decision
Proposals only where talking first pays (the maintainer, 2026-12-02). A small change (a fix, a
wrong doc, a setting, an afternoon's work the maintainer asked for) needs no proposal and no
`NEXT-STEPS.md` line: its pull request and its changelog line say what and why. With it, the
same day: the real robot first (`NEXT-STEPS.md`, "Now").

## Consequences
- Less bookkeeping per change; the changelog and git history hold the small ones.
- A small change that grows (it needs a decision, or takes days) becomes a proposal then.
- To watch: a "small" change that changes how others work belongs in a proposal all the same.
- Reversing it: make every piece of work a proposal again (`Development/Proposals/README.md`,
  `CLAUDE.md`).

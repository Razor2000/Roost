# 0011. Written standards, minimum testing and one check script

**Date:** 2026-11-14 · **Status:** Accepted

## Context
The project is built by a person and an AI assistant together, across many sessions. An
assistant starts each session without memory, and can change many files quickly.

## Decision
`Development/`: coding standards, minimum testing per kind of change, a definition of done,
a glossary, decision records (this folder), a changelog, a hazard log, and `check_all.py`,
which runs every automatic check. `CLAUDE.md` points AI assistants at them; CI and a
pre-commit hook (`Development/hooks/pre-commit`) run the checks automatically.

## Consequences
- A change isn't done until `check_all.py` passes and the docs say how it was tested.
- The standards change by agreement, in the same commit as the code they affect.

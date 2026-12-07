# 0030: Publish on GitHub, and a hosted copy

| | |
|---|---|
| **Status** | Done 2026-12-02 |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "Next: on the PC") |
| **Robots** | Any |
| **Where** | On the PC |
| **Area** | The project (`../../Product/Features.md`) |
| **Issue** | (none yet) |

A planned piece of work, agreed by the maintainer when it was on the next-steps list. Tick each
step as it's done; when they all are, mark it **Done** (`README.md`, "How a proposal goes").

## The work

- [x] **The repository** (the maintainer, 2026-12-01: public, so its branch rules are enforced on a free
  account): the first commit ([0003](0003-first-commit.md)), a public repository on the maintainer's GitHub
  account, `main` pushed. Checked first for personal details (none found; the only hits were "snapping" and
  the GRBL fork's upstream author in its own history, recorded in `THIRD-PARTY.md`). *The maintainer's OK*
  to create and push it.
  Made and pushed 2026-12-01, then taken down the same day (made private; to be deleted, then made again after
  phase 0 of `NEXT-STEPS.md`). Made again 2026-12-02, public, after the maintainer deleted the old one; `main` pushed
  (the first commit, `3834a28`). Squash merges only, branches deleted after merging, no wiki; Dependabot alerts,
  private vulnerability reporting, secret scanning and push protection on. The workflow's `setup-uv` now names `v10.4.1` (no `v10` tag exists).
- [x] **CI's first run** (2026-12-02: passed on all three the first time, nothing to fix) (`.github/workflows/checks.yml`, Windows, macOS and Linux): whatever only shows on a
  clean machine fixed. It fails until the out-of-date arena tables are run again (the maintainer's Start)
  and committed. *Needs judgement.*
- [x] **`main` locked down** (2026-12-02: the ruleset "main locked down": a pull request, squash merges only, the three `check_all` jobs passing and up to date with `main`, no force-push or deletion, no one bypasses it) (the maintainer, 2026-12-01): a ruleset on `main` requiring a pull request (no
  approvals: the only maintainer can't approve their own), the three `check_all` jobs passing, and no
  force-pushes or deletion. Only once CI passes on `main`, or nothing could merge. *The maintainer's OK.*
- [x] **Once it's on GitHub:** (done 2026-12-02: the address and the issue labels `idea` and `safety`; the
  social preview uploaded by the maintainer) put its address in `REPO_URL` (`Software/Control-Room/js/util.js`,
  the header logo's link), and upload `Media/roost-social-preview.png` as the social preview
  (Settings, General). Put the same address in place of `OWNER/REPO` in
  `.github/ISSUE_TEMPLATE/config.yml` (the "New issue" page's link to the proposals), and make
  the issue labels the forms use: `bug`, `idea`, `safety`.
- [x] **A hosted copy** (GitHub Pages): the simulation player's data (`player/data/*.json`,
  21 MB, out of git) built when the site is published (a workflow running `export_sim.py`), or
  made in the browser. CI itself runs for the first time once the repository is on GitHub.
  2026-12-02: built with the workflow: `.github/workflows/pages.yml` publishes the repository as it is in git, plus
  each robot's player data made by its `player_export` script, on each push to `main` (and by hand); a page at the
  top opens the Control Room. Pages switched on (published by Actions) at https://razor2000.github.io/Roost/.
  PC-tested under a `/Roost/` prefix (the app, and all 11 of the player's sets; the player's balance view had an
  undefined name, fixed). Left: the workflow's first run once it's merged to `main`, and a look at the live site.
  Later the same day: the workflow ran on `main` twice and passed; the live site answers (its front page, the
  Control Room, the simulation player's page).

## Discussion

- 2026-11-19: moved from `NEXT-STEPS.md` as it was written there.

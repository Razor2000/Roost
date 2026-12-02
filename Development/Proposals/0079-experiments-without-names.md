# 0079: Experiments without names, and results in pages

| | |
|---|---|
| **Status** | Done (`CHANGELOG.md` 2026-11-27; PC-tested) |
| **Opened** | 2026-11-27 |
| **Robots** | Any (the Control Room's Experiments tab; nothing changes for a robot) |
| **Area** | Control Room: the Experiments tab (`Software/Control-Room/experiments.html`, `experiments.js`), mapping (`Software/Mapping/batch.py`) |
| **Issue** | (none yet) |

## The problem

The Experiments tab asks for more than an experiment is. An experiment **is** the combination of
what's ticked: the arenas, robots, stages and modes, how many times each is run and the move
limit. But the tab treats it as a named thing you keep:

- **+ New experiment asks for a name and "What it's for"** before it will save. The name has
  rules (lower case, digits, `-` and `_`, not already used) and the form won't schedule until it
  passes them. Both say again what the ticks already say, and nothing after the queue needs them:
  every run is cached by what decides it (`batch.py`: the arena and robot files, the stage, mode,
  seed, move limit and the simulator's code), not by the experiment it came from.
- **The list of saved experiments** ("Experiments you can schedule": each one with ▶ Run now,
  Schedule, Results and Edit or Copy, grouped by where it runs, with its own filter) is a set of
  quick links to combinations someone named once. It's the longest card on the tab, it grows
  with every experiment saved, and what it offers is already elsewhere: **Up to date?** reruns
  what's out of date, and the results' filter finds any combination's rows.
- **The arena results show 100 rows, then *Show 100 more*,** which only ever adds to the bottom.
  With every combination run (`every-arena-every-robot-every-stage`, thousands of rows) there's
  no way to go to a place in the table or back again, and the page gets longer and slower each
  press.

## The idea

**New is just the options; the results come in pages.**

1. **No list of saved experiments.** The "Experiments you can schedule" card goes, with its
   filter, its groups and its per-experiment buttons. What stays on the tab, top to bottom:
   **Up to date?** (as now), **Scheduled** (the queue, ▶ Start, the stops), the buttons
   **+ New**, **+ Move check** and **+ Everything**, then **Results**.
2. **+ New opens the options, and nothing else to fill in.** The arenas, **each robot's own
   variants** (in place of robots × stages: changed 2026-11-27, below), the modes, times to run each combination and the move limit; the optional note
   for the queue stays (it's the *why* the queue already shows). No name and no "What it's for".
   The total (`n runs, c combinations × s times`) and the checks on it (at least one of each,
   the limits, no more than `max_runs`) are as today.
3. **The queue shows a summary in the name's place**, made from the options, the same way the
   list's grey line is made today (`summaryOf` in `experiments.js`):
   *RoboNova, Quadcopter · arena E, E+ · stages 3, 6, 9 · map, route · 30 runs each, up to 800
   moves*. Long lists shorten to a count with the whole list on hover (*12 robots*).
4. **After the queue, there's no name.** The runs go into the cache as now; the results table
   is every cached run that matches the filter, so the combination's rows are found by its
   arena, robot, stage and mode, like any other. The results filter loses its *Experiment* group
   (it filtered by the name) and keeps the others.
5. **Results in pages.** The arena results show one page of rows (50 by default; 25, 50, 100
   or 200 to choose, remembered), with *‹ Prev*, the page numbers (the first, the last and the
   ones near this one: *1 … 6 7 8 … 41*) and *Next ›*, and *rows 351 to 400 of 2,048* beside
   them. Changing the filter or the search goes back to page 1; ▶ Watch, a rerun and a refresh
   keep the page you're on. The physics results (one row per move) get the same pager when
   they're longer than a page.

**+ Move check and + Everything stay:** a move check never had a name, and Everything is every
robot's every variant in every arena and mode, 30 runs each, one set of options the queue names
by its summary like any other (by variants since 2026-11-27: under **Discussion**).

## What happens to the saved experiments

**They're deleted, all but `smoke`** (the tests use it), to the Recycle Bin: the eight in
`Software/Mapping/experiments/` and their tables in `Software/Mapping/results/`. Nothing on the tab
edits or copies one, so nothing is lost by it.

**What + New schedules isn't written to `experiments/`.** The queue holds its options
(`queue.json` grows a `spec` beside `experiment`), and `batch.py start` runs a queued spec the
same way it runs one from a file. `batch.py schedule` takes the options too (`--arenas`,
`--robots`, `--stages`, `--modes`, `--seeds`, `--moves`), so Claude schedules the same way the tab
does (Decision 0019 unchanged).

**The results are one set of tables, by arena, not one per experiment.** The tables named after
an experiment are read today by the docs and the app, and their numbers live there only
(CLAUDE.md, "Say each fact once"), so something has to take their place. After each queue run,
`batch.py` writes **`results/arenas/<arena>.md` and `.json`**: every combination run in that arena
(a row each, its latest full run), with its ranges, as the tables have now; and
`results/arenas/index.json` lists them. Each is a generated file, never hand-edited, and in git,
so the hosted copy (which has no cache) still shows them. A run with fewer than 30 seeds is a quick
look, in `out/batch/quick/`, never in `results/`. (A folder of their own, so while the experiments'
tables are still there, nothing mistakes one kind for the other.) The readers change with it:

| Reads an experiment's table today | Reads instead |
|---|---|
| The stage strip on the arena's page (`js/editors.js`, `arenas-e-robonova-every-stage`) | `results/arenas/arena_e.json`'s RoboNova rows, by stage |
| The arena's results (`js/editors.js`, `results/index.json`) | `results/arenas/index.json` |
| The simulation viewer's "does this run still match its table" (`sim-player.html`, `results/<exp>.json`) | the arena's table, by the run's combination |
| The Experiments tab's results (`experiments.js`) | the arenas' tables (their *Experiment* filter goes) |
| Links in `Mission/Courses.md`, `Humanoid/RoboNova1/Addons/Low-Sensors/README.md`, Decisions 0017 and 0018, the Control Room's README, `index.html`, `Software/Mapping/README.md` | the arena's table, saying which rows (*arena A, the RoboNova, stages ...*) |

The decision records' links are changed to the new table and its rows, with a dated note that
the experiment they cited was folded into it; what they decided doesn't change. Before the
experiments are deleted, the combinations the docs cite are scheduled (as specs), so the new
tables have their rows once the maintainer presses Start.

## Why it's worth it

- **Faster to try an idea:** tick, + Schedule, ▶ Start, with nothing to invent first. The tab is
  shorter by its longest card.
- **One way to find a result:** by what it's of (the arena, robot, stage, mode), not by which
  name someone gave the run that made it.
- **The results stay usable at any size:** a page at a time, with a way back, however many
  combinations have been run.

## What it would change

- **Shared or a robot's?** Shared: the Control Room and `batch.py`. No robot's files change.
- **Files:** `Software/Control-Room/experiments.html` (the list's card goes; the form loses
  Name and What it's for; the pager under the results), `experiments.js` (`renderExperiments`,
  `groupOf`, `GROUPS`, `EXP_SHOW`, the name checks in `total` and `spec` go; `summaryOf` moves to
  the queue; the results page instead of `arenaLimit`), `Software/Control-Room/serve.py` (the
  schedule call takes a spec), `Software/Mapping/batch.py` (a queued spec; `schedule` takes the
  options; the tables by arena; `define`, `EVERYTHING`'s file and the per-experiment tables go),
  `js/editors.js`, `Software/Simulation/player/sim-player.html`, `openapi.json`; deleted: the
  eight experiments but `smoke` and their tables; the links listed above;
  `Software/Mapping/README.md`, the Control Room's README, `js/howto.js`'s entry for the tab,
  `test_batch.py` and `test_serve.py`.
- **Product:** `Product/Features.md` (Scheduled experiments: *define a new one in a form* becomes
  *pick the options*) and `Product/Site-Map.md` (the Experiments row loses *the experiments you
  can schedule*). No new tab, page or dialog.
- **Decisions:** keeps 0019 (scheduled, never run directly: the maintainer still presses Start).
- **Safety:** none (the simulator only).

## How we'd know it works

- **`test_batch.py`:** a queued spec with no name runs, fills the cache, and writes nothing to
  `experiments/`; the arena's table has its rows after the run (and a quick look's don't); the
  summary of a spec.
- **The docs check:** no link left to a deleted table.
- **`test_serve.py`:** scheduling a spec through the server, and the checks on it (empty parts,
  the limits, `max_runs`) refused as now.
- **PC-tested in the app's browser pane:** + New with nothing typed but the ticks, its summary in
  the queue, its rows in the results after Start; the pager at 25 and 200 rows, the filter
  sending it back to page 1, ▶ Watch keeping the page.

## Other ways

- **Keep the name, but fill it in for you** (from the summary, editable). Still a saved file per
  try, and still the list to keep tidy; it only moves the typing.
- **Keep the list, shorter** (collapsed, or only the docs' experiments). Less clutter, but two
  ways to rerun a combination stay where one does.
- **Endless scrolling in place of pages.** Same as *Show more* without the button: no way to go
  to a place, and the page still grows.

## Open questions

None left (answered under **Discussion**).

## The work

In order: the tables by arena exist before anything reads them. (The plan was to delete the
experiments only once the tables had their rows; on 2026-11-27 the maintainer chose to remove the
old simulations first and run everything again in the new style: steps 6 and 8 below.)

- [x] **The engine: specs and tables by arena** (2026-11-27, PC-tested: `test_batch.py`). Settled,
  for the steps after:
  - **A spec** is the six keys `spec_of` already gives: `{"arenas": [...], "robots": [...],
    "stages": [...], "modes": [...], "seeds": 30, "max_moves": 800}`, checked by
    `batch.check_spec` (what `define` checked, now shared). **A queued spec** is
    `{"kind": "spec", "experiment": <its summary>, "spec": {...}, "note", "by", "scheduled",
    "runs"}`: the summary sits where a name did, so the queue's table needs no change.
    `batch.summary(spec)`: *robonova1 · arena_e, arena_e_plus · stages touch, head · map · 30 runs
    each, up to 800 moves* (more than 3 robots or arenas, or 4 stages, shown as a count).
    `schedule_spec`, `run_spec`, `everything_spec`; `batch.py schedule --arenas ... --robots ...
    --stages ... --modes ... --seeds ... --moves ...` (each comma-separated or `all`; modes default
    `map`, seeds 30, moves 800).
  - **An arena's table**: `results/arenas/<arena>.json` is `{"arena", "name", "written",
    "total_runs", "rows"}`, each row as an experiment's row is now plus `seeds` and `max_moves`;
    a row per robot, stage, mode and move limit, sorted in that order (the simulator's stage
    order). The `.md` has the experiments' columns without *Arena* (and with *Move limit* only if
    the rows differ). `results/arenas/index.json`: per arena its rows, runs, robots, stages, modes.
  - **Full is 30 seeds or more** (`FULL_SEEDS`): only those go into the arenas' tables, from a
    spec or a named experiment (not `smoke`); a newer full run of a row replaces it. After every
    run, any row whose runs have changed and are all cached is made again from the cache
    (`write_arenas`, as `refresh_covered` does for the experiments).
  - Still as they were until their steps: `define`, `everything` (the server uses both), the
    experiments' tables and `results/index.json`.
- [x] **Everything at full seeds** (2026-11-27, the maintainer's choices, PC-tested: `test_batch.py`).
  Every robot at every stage would be 29,160 runs, over `MAX_RUNS`, so it was first split into the
  real robots and the demo ones; then the maintainer chose **by variants**: Everything is every
  robot's every variant (its `variants.json`), in every arena and mode, at 30 seeds, one set of
  options (`everything_spec()`: 16 variants of 6 robots, 4,320 runs today). The real/demo split is
  gone.
- [x] **Up to date? by arena** (2026-11-27, PC-tested: `test_freshness.py`). Settled:
  - `freshness.arena(name)` is a saved result of kind **`"arena"`** (name: the arena's key,
    label *arena table: arena_e*), listed by `everything()` with the others, so the card, the tab
    bar's count and *↻ Rerun everything out of date* take it as they are (the JavaScript's
    `Fresh` type and `openapi.json` know the kind). A row is out of date when its runs would now
    have other fingerprints; `stale_rows` are `robot|stage|mode|max_moves`; the reasons name the
    files changed since the table's rows were written (its `made_from`, kept by `batch.py`),
    else *the simulator's code changed*.
  - **What one stale row offers:** a rerun queues **only the out-of-date rows**, never the whole
    table: `rerun_specs` makes the fewest sets of options that run exactly those rows and
    nothing more (a robot's modes with the same stages together, then the robots with the same
    stages and modes), one when the whole table is out of date. A queued set of options in that
    arena marks it *queued*.
  - Left for step 5: the arena page's save (`js/editors.js`) still reruns only experiments.
- [x] **The server takes a spec** (2026-11-27, PC-tested: `test_serve.py`). `POST /api/batch/schedule`
  with no `name` takes the options as its JSON body (`serve.schedule_options`: the six keys, anything
  else ignored, checked by `batch.check_spec`) and queues them with no name; with `name`, a saved
  experiment as before. `POST /api/batch/everything` queues every robot's every variant
  (`schedule_everything`), writing no file; its button's words say so. **`/api/batch/define`
  stays until step 4**, which takes away the form that calls it (taking it away here would break
  + New in between); `batch.define` and `batch.everything` go with it.
- [x] **The Experiments tab** (2026-11-27, PC-tested in the browser pane). The saved experiments
  card is gone; **+ New**, **+ Move check** and **+ Everything** sit over the queue. + New has no
  Name or What it's for, and one **Schedule** button (`POST /api/batch/schedule` with the options);
  it says when fewer than 30 times is a quick look. The queue's lines are named by the summary.
  **The pager**: a table longer than 25 rows shows one page (50 by default; 25, 50, 100, 200, kept
  in this browser), *‹ Prev*, the first and last pages and the two either side of this one with
  *…* between, *Next ›*, *rows 51 to 100 of 648*; a filter change goes back to page 1, the page's
  refresh keeps it; the physics results the same (*moves 1 to 50 of 82*). `/api/batch/define`,
  `serve.define_experiment`, `batch.define`, `batch.everything` and `batch.py everything` are gone,
  with their tests and `openapi.json`'s entry; the server's state has `arenas` in place of the
  list of experiments. Settled while doing it:
  - **The results read the arenas' tables first,** then, for each combination no arena table has
    yet, the fullest experiment's row (marked out of date by that experiment's freshness, ▶ still
    checking against its table). Until the maintainer's Start (step 7) every row is still an
    experiment's (648 rows today); **step 8 takes that fallback away** with the experiments.
  - *Show the table* in an arena's ✎ dialog (`?result=...&arena=...`) opens the results filtered
    to the arena (the experiment is ignored); `?arena=` alone does too.
- [x] **The other readers** (2026-11-27, PC-tested in the browser pane, with a temporary `arena_e`
  table copied from the experiment's rows, one value marked, then moved to the Recycle Bin). As
  in step 4, each reads the arena's table first and the experiment's only where that has no row
  yet; **step 8 takes those fallbacks away**:
  - **The stage strip** (`js/editors.js`, the stages ✎ dialog): the RoboNova's map rows (move limit
    800) of `arena_e` and `arena_e_plus` by stage, then `arenas-e-robonova-every-stage`'s; it says
    which it used. Its Up to date? and ↻ Rerun are the two arenas' tables (else the experiment).
  - **The arena's ✎ dialog**: its own table first (`results/arenas/index.json`: robots, stages, modes,
    rows, runs, its state and a ↻ Rerun of kind `arena`), then the experiments that ran there;
    *Show the table* opens `experiments.html?arena=<arena>`. Saving an arena or a robot offers to
    rerun arena tables too (an `arena` freshness item now has `arenas` and `robots`).
  - **The simulation viewer** (`sim-player.html`, `tableRow`): a run's row from its arena's table by
    robot, stage, mode and move limit, else `?exp=`'s; the seed labels and *All runs*' match say which
    table (*✓ matches the arena_e table*).
- [x] ~~**Schedule the docs' combinations**~~ (2026-11-27, then replaced the same day). One set of
  options for every combination the eight experiments ran (by stage) was queued; when the
  maintainer chose to run everything by variant (below), it came off the queue with the eight.
- [x] **Remove the old simulations, and queue everything by variant** (2026-11-27, the maintainer's
  choice, in place of "delete the experiments after Start"). To the Recycle Bin: the eight
  experiments (`smoke` stays, for the tests), their 17 table files in `Software/Mapping/results/`
  (`index.json` too), and the RoboNova's physics results (`results.json`, `results.md`: the 10
  builds). The fallbacks to the experiments' tables went from the Experiments tab, the arena page
  (the stage strip, the arena's ✎ dialog) and the viewer (`?exp=`), and `results` from the server's
  state. **Move checks are by variant too**: a robot's variants each on the physics build that
  stands for it (its `variants.json` `"build"`), every variant with a build by default; one with no
  build yet (the RoboNova's *Gyros, compass, turning head*) is listed but can't be ticked, saying so;
  the physics results' columns are headed by variant. The docs that cited the old tables say
  **not yet re-run** (Decisions 0017, 0018 with a dated note, 0024's wording, `Mission/Courses.md`,
  the Low-Sensors README, the Mapping README): the low sensors need a RoboNova variant with them
  before they're run again. The queue: the player data (kept), + Everything by variant (4,320
  runs) and the move check by variant (Stock and Current, 164). PC-tested in the browser pane.
- [x] **Press Start** (2026-11-27, 21:49 to 21:54, the maintainer's). The three arenas' tables were
  made by variant (48 rows each: 16 variants × 3 modes, all up to date); the physics results came
  back with all 10 old builds (the 10-build move check was already running when the queue was
  reset), so `matrix.py` now drops the cells of a build no variant stands for, and a move check by
  variant (Stock, Current) rewrote them (the maintainer's Start again, 2026-11-28 00:05): Stock and
  Current only. Up to date? now expects only the variants' builds (it counted all 10), and
  `results.md` has a column per variant (`matrix.py --table` writes it again from the results,
  simulating nothing). Everything is up to date.
- [x] **The rest by variant** (2026-11-27, the maintainer's request, PC-tested in the browser pane):
  one helper reads a robot's variants from its own files (`js/robotvariants.js`: name, `"sim"`,
  `"build"`), and every page that offers a simulation offers them. **Physics results**: a column per
  variant (on its build), the summary in variants, a variant with no build named under the table.
  **Move library**: *Variant* in place of *Robot build* (each on its build; one with none listed,
  off), and a move's table of its variants. **Map page**: *Simulated sensors* offers the chosen
  robot's variants (one the demo robot can't simulate shown off) and follows the variant chosen on
  its project page; the stages ✎ dialog lists its variants, with the chosen robot's results (it was
  always the RoboNova's). **Results**: a *Variant* column and filter (the simulator's name on
  hover). A profile with no variants (kept in `Software/Mapping/robots/`) keeps the simulator's list.
- [x] **Done** (2026-11-28). `Product/Features.md` (Scheduled experiments by variant, the Move check,
  the results tables), `Product/Site-Map.md` (the Experiments and Move library rows), `CHANGELOG.md`,
  this proposal **Done**, its line out of `NEXT-STEPS.md`.

## Discussion

- 2026-11-27, the maintainer: asked for it (remove the experiment quick links; + New without a
  name or what it's for, the queue naming it by a summary of the options; paging for the results).
- 2026-11-27, the maintainer: the quick links are the list of saved experiments (the card that
  goes in step 1); 50 rows a page is the right default.
- 2026-11-27, the maintainer: no Edit or Copy needed (nothing to start again from); the docs'
  named experiments can be deleted. So all but `smoke` go, and the results become tables by arena.
- 2026-11-27, the maintainer: one table per arena (not one for everything); CLAUDE.md's rule on
  the generated tables stays as written.
- 2026-11-27, the maintainer: accepted; the steps added.
- 2026-11-27, the maintainer: ordering a new experiment, the options should be **the defined
  variants, not the old stage list**. Done the same day: + New lists each robot with its own
  variants (its `variants.json`, each naming the simulator key that stands for it, `"sim"`), and a
  run is a robot with one of its variants, never another robot's (`check_spec` takes `"variants"`:
  `["robonova1/stock", ...]`, kept as `[{"robot", "variant", "stage"}]`; `batch.py schedule
  --variants`). The runs, their cache and the arenas' tables are by simulator key as before, so
  nothing already worked out is lost. Robots and stages stay for `+ Everything`, a rerun's exact
  rows and step 6's queued item. PC-tested in the browser pane, `test_batch.py`, `test_serve.py`.
- 2026-11-27, the maintainer: everything by variant, the move simulation too; remove the old
  simulations (the eight experiments, their tables, the physics results by build, their queue items)
  and run everything in the new style. A variant with no physics build is skipped, saying why; the
  docs that cited the old tables say *not yet re-run*.
- 2026-11-27, the maintainer: `backward_standup` and the other move checks belong in these
  experiments, not in `check_all.py`. Done the same day: `test_physics.py` keeps only checks of the
  physics code (each build's parts, the sections it reads); what the moves do is the move check's
  result, per variant (Decision 0015 has a dated note).
- 2026-11-27, the maintainer: the physics results aren't by variant, and where else are the old
  stages used? Then: convert all of them. Done the same day (the step above).

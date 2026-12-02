#!/usr/bin/env python3
"""Test watching runs (replay.py): a run watched is the same run as its row in the table.
Runs are by variant (proposal 0091, step 3b), and a what if is watched from its add-ons or its row.

    python test_replay.py

Recordings go to a temporary folder, so the project's out/ isn't touched. A few seconds.
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import testbots   # noqa: E402  (the arena tests' robot: proposal 0089)
import batch    # noqa: E402
import replay   # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def refused(fn, *args):
    try:
        fn(*args)
        return False
    except ValueError:
        return True


def main():
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        replay.REPLAYS = tmp
        wi = {"name": "ir-head", "addons": [{"addon": "scanning-head", "settings": {"sensor": "ir"}}, {"addon": "cmps-compass"}]}
        testbots.use(whatifs=[wi])           # the RoboNova is refused in the arena (its get-ups fail): its test twin runs
        job = {"arena": "arena_e", "robot": "testnova", "variant": "gyros-head", "mode": "map", "seed": 2, "max_moves": 150}
        table = batch.run_job(job)
        table.pop("seconds")
        d = replay.replay(**job)
        r.append(check("a watched run has the same numbers as the experiment's run", d["score"] == table,
                       f"{d['score'].get('coverage')} vs {table.get('coverage')}"))
        r.append(check("it has the start and every move, each with its map",
                       len(d["steps"]) == d["score"]["moves"] + 1 and len(d["steps"][-1]["grid"]) == d["grid"]["nx"] * d["grid"]["ny"],
                       f"{len(d['steps'])} steps, {d['score']['moves']} moves"))
        r.append(check("it is kept, so a second look doesn't simulate again", len(os.listdir(tmp)) == 1
                       and replay.replay(**job) == d))
        quad = {"arena": "arena_a", "robot": "quadcopter-example", "variant": "good", "mode": "find", "seed": 1, "max_moves": 200}
        t2 = batch.run_job(quad)
        r.append(check("a robot the physics check stops (the quadcopter's Good can't lift off, or its move check hasn't run): "
                       "its run is skipped with why, and watching it refuses, saying why",
                       "skipped" in t2 and refused(lambda: replay.replay(**quad)), str(t2)))

        m = replay.many("arena_e", "testnova", "gyros-head", "map", "1-3", 150)
        r.append(check("all at once: every seed, each with its path and numbers",
                       [x["seed"] for x in m["runs"]] == [1, 2, 3] and m["runs"][1]["score"] == table
                       and all("grid" not in st for x in m["runs"] for st in x["steps"])))
        r.append(check("the runs made in parallel are kept in the same folder (here, the test's)",
                       len(os.listdir(tmp)) == 3, f"{len(os.listdir(tmp))} files"))   # seeds 1-3 (the quadcopter's refused)
        r.append(check("a watched run says which variant it is", d["variant"] == "gyros-head" and not d["whatif"]
                       and d["name"] == "Gyros, compass, turning head" and m["variant"] == "gyros-head"))

        # a what if: from its add-ons, or found by its name from a saved row (the table's) or an experiment's file
        wjob = {**job, "variant": "ir-head", "whatif": wi}
        wt = batch.run_job(wjob)
        wt.pop("seconds")
        wd = replay.replay(job["arena"], "testnova", "ir-head", "map", 2, 150, whatif=wi)
        r.append(check("a what if watched has the numbers of its run, and says it's one",
                       wd["score"] == wt and wd["whatif"] and wd["name"] == "ir-head (what if)", str({k: (wd["score"].get(k), wt.get(k)) for k in set(wt) | set(wd["score"]) if wd["score"].get(k) != wt.get(k)}) + str((wd["whatif"], wd["name"]))))
        saved = batch.RESULTS
        batch.RESULTS = os.path.join(tmp, "results")
        batch.save(os.path.join(batch.RESULTS, "x.json"), {"rows": [{"robot": "testnova", "variant": "ir-head", "whatif": True,
                                                                     "addons": wi["addons"]}]})
        found = replay.find_whatif("testnova", "ir-head")
        r.append(check("a what if is found by its name from a saved row, and only for its robot",
                       found == wi and replay.find_whatif("spider", "ir-head") is None and replay.find_whatif("testnova", "nope") is None))
        r.append(check("so it can be watched by name, as the page asks (a variant of no robot's is refused)",
                       replay.replay(job["arena"], "testnova", "ir-head", "map", 2, 150)["score"] == wt
                       and refused(replay.replay, job["arena"], "testnova", "nope", "map", 2, 150)))
        batch.RESULTS = saved
        r.append(check("seeds are read as ranges and lists", replay.seeds_of("1-3,7") == [1, 2, 3, 7]))
        bad = [("unknown arena", dict(job, arena="../x")), ("unknown robot", dict(job, robot="nobody")),
               ("unknown variant", dict(job, variant="nope")), ("another robot's variant", dict(job, robot="spider")),
               ("unknown mode", dict(job, mode="fly")),
               ("seed 0", dict(job, seed=0)), ("too many moves", dict(job, max_moves=99999)),
               ("no route in arena E", dict(job, mode="route"))]
        wrong = [why for why, j in bad if not refused(lambda j=j: replay.replay(**j))]
        r.append(check("runs that can't be are refused", not wrong, ", ".join(wrong)))
        r.append(check("so are seeds that can't be", refused(replay.seeds_of, "0-3") and refused(replay.seeds_of, "1-500")
                       and refused(replay.seeds_of, "a")))
    print(f"\n{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

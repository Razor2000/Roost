#!/usr/bin/env python3
"""Test the batch runner and its queue (batch.py) with the tiny "smoke" experiment.

    python test_batch.py

Works in a temporary folder (out/ and results/ are pointed there), so the project's cache,
queue and results aren't touched. Takes a few seconds: it really runs a few short simulations.
Runs are by variant (proposal 0091, step 3b): a job is a robot's variant, or a what if.
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import batch   # noqa: E402
import testbots   # noqa: E402  (the arena tests' robot: proposal 0089)
testbots.register()   # only the test robots (proposal 0099)
testbots.nomodel()    # and one with no physics model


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
        batch.OUT = os.path.join(tmp, "out")
        batch.CACHE = os.path.join(batch.OUT, "cache")
        batch.QUEUE = os.path.join(batch.OUT, "queue.json")
        batch.STATUS = os.path.join(batch.OUT, "status.json")
        batch.STOP = os.path.join(batch.OUT, "stop")
        batch.RESULTS = os.path.join(tmp, "results")
        batch.QUICK = os.path.join(batch.OUT, "quick")
        testbots.use()                       # the RoboNova is refused in the arena (its get-ups fail): its test twin runs

        e = batch.experiment("smoke")
        r.append(check("smoke is two runs", len(batch.jobs(e)) == 2, str(len(batch.jobs(e)))))
        r.append(check("a bad or missing experiment name is refused",
                       refused(batch.experiment, "../robots/robonova1") and refused(batch.experiment, "no-such-thing")))

        batch.run("smoke", workers=2, quiet=True)
        res = batch.load(os.path.join(batch.RESULTS, "smoke.json"))
        row = res["rows"][0] if res["rows"] else {}
        r.append(check("the first run computes both", res["computed"] == 2 and row.get("runs") == 2,
                       f"computed {res['computed']}, row {row.get('runs')}"))
        r.append(check("the Markdown table is written", os.path.isfile(os.path.join(batch.RESULTS, "smoke.md"))))
        idx = batch.load(os.path.join(batch.RESULTS, "index.json"))
        r.append(check("the results index lists it, with its arena (for the arena's dialog)",
                       [x["experiment"] for x in idx] == ["smoke"] and idx[0]["arenas"] == ["arena_e"] and idx[0]["runs"] == 2))
        r.append(check("no finish in arena E: End is blank, not 0", row.get("reached_end", 0) is None))
        r.append(check("each row says how many runs did their mode's task, and why each didn't",
                       row.get("done") == sum(x["done"] for x in row.get("each", [])) and row.get("task") == batch.TASKS["map"]
                       and all(x["done"] == (x["why"] == "") for x in row.get("each", []))))
        r.append(check("the run is sane", 0 < row.get("coverage", 0) <= 1 and row.get("minutes", 0) > 0,
                       f"mapped {row.get('coverage')}, {row.get('minutes')} min"))
        r.append(check("a row is by variant: its id and name, no stage, not a what if",
                       row.get("variant") == "gyros-head" and row.get("name") == "Gyros, compass, turning head"
                       and "stage" not in row and "whatif" not in row and res["spec"]["variants"] == ["testnova/gyros-head"],
                       str({k: row.get(k) for k in ("variant", "name", "stage")})))
        r.append(check("the table names the variant", "Gyros, compass, turning head" in
                       open(os.path.join(batch.RESULTS, "smoke.md"), encoding="utf-8").read()))

        batch.run("smoke", workers=2, quiet=True)
        res = batch.load(os.path.join(batch.RESULTS, "smoke.json"))
        r.append(check("running it again uses the cache", res["computed"] == 0, f"computed {res['computed']}"))

        batch.run("smoke", workers=2, quiet=True, seeds=1)          # a quick look: seed 1 of 2
        quick = batch.load(os.path.join(batch.QUICK, "smoke.json"))
        r.append(check("a quick look runs only its seeds, from the full run's cache, into its own folder",
                       quick["rows"][0]["runs"] == 1 and quick["computed"] == 0 and quick.get("quick_of") == 2
                       and os.path.isfile(os.path.join(batch.QUICK, "smoke.md"))))
        r.append(check("a quick look leaves results/ alone",
                       batch.load(os.path.join(batch.RESULTS, "smoke.json"))["rows"][0]["runs"] == 2
                       and [x["experiment"] for x in batch.load(os.path.join(batch.RESULTS, "index.json"))] == ["smoke"]))
        r.append(check("as many seeds as the experiment's (or more) is the full run",
                       batch.quick_seeds(e, 2) is None and batch.quick_seeds(e, 9) is None and batch.quick_seeds(e, 1) == 1))
        batch.schedule("smoke", "quick", "test", seeds=1)
        r.append(check("a quick look can be scheduled", batch.queue()[-1]["seeds"] == 1 and batch.queue()[-1]["runs"] == 1))
        batch.unschedule(0)

        r.append(check("scheduling an unknown experiment is refused", refused(batch.schedule, "no-such-thing")))
        batch.schedule("smoke", "first", "test")
        batch.schedule("smoke", "second", "test")
        q = batch.queue()
        r.append(check("scheduling adds to the queue, with who and why",
                       [x["note"] for x in q] == ["first", "second"] and q[0]["by"] == "test" and q[0]["runs"] == 2))
        batch.unschedule(1)
        r.append(check("unscheduling removes one", [x["note"] for x in batch.queue()] == ["first"]))
        batch.unschedule(5)
        r.append(check("a queue position that isn't there changes nothing", len(batch.queue()) == 1))

        # start() clears any old stop request when it begins, so press Stop during the first one:
        batch.schedule("smoke", "third", "test")
        real_run = batch.run

        def run_then_stop(name, workers=None, quiet=False, seeds=None):
            out = real_run(name, workers, quiet=True, seeds=seeds)
            batch.request_stop()                         # as if Stop was pressed during the first
            return out
        batch.run = run_then_stop
        batch.start(workers=2)
        batch.run = real_run
        r.append(check("Stop after this experiment: the rest stay scheduled",
                       [x["note"] for x in batch.queue()] == ["third"], str([x["note"] for x in batch.queue()])))
        st = batch.load(batch.STATUS)
        r.append(check("after stopping it isn't shown as running, and the stop is cleared",
                       not st.get("running") and not batch.stop_requested()))

        batch.start(workers=2)
        r.append(check("Start runs everything scheduled", batch.queue() == []))

        # options with no name (proposal 0079): queued by their summary, run into the arena's table
        arenas = batch.arena_dir()
        r.append(check("the tests' own experiment never goes into the arenas' tables", not os.path.isdir(arenas)))
        spec = batch.spec_of(e)                          # smoke's options: 2 seeds, so a full run here
        batch.FULL_SEEDS = 2
        batch.schedule_spec(spec, "why", "test")
        item = batch.queue()[-1]
        r.append(check("options with no name are queued, named by their summary",
                       item["kind"] == "spec" and item["experiment"] == batch.summary(batch.check_spec(spec))
                       and item["runs"] == 2 and " · " in item["experiment"], item["experiment"]))
        exps_before = batch.experiments()
        batch.start(workers=2)
        table = batch.load(os.path.join(arenas, "arena_e.json"))
        row = table["rows"][0] if table["rows"] else {}
        r.append(check("Start runs them into the arena's table (from the cache), writing no experiment",
                       batch.queue() == [] and len(table["rows"]) == 1 and row.get("seeds") == 2 and row.get("runs") == 2
                       and batch.experiments() == exps_before and os.path.isfile(os.path.join(arenas, "arena_e.md"))))
        idx = batch.load(os.path.join(arenas, "index.json"))
        r.append(check("the arenas' index lists it", [x["arena"] for x in idx] == ["arena_e"] and idx[0]["rows"] == 1))
        batch.run_spec({**spec, "seeds": 1}, workers=2, quiet=True)
        quick = [f for f in os.listdir(batch.QUICK) if f.startswith("quick-") and f.endswith(".md")]
        r.append(check("fewer seeds is a quick look: its own table, the arena's left alone",
                       len(quick) == 1 and batch.load(os.path.join(arenas, "arena_e.json"))["rows"][0]["seeds"] == 2))
        table["rows"][0]["fingerprint"] = "stale"                       # as if the code had changed since
        batch.save(os.path.join(arenas, "arena_e.json"), table)
        r.append(check("a row out of date with all its runs cached is made again from the cache",
                       batch.write_arenas([]) == ["arena_e"]
                       and batch.load(os.path.join(arenas, "arena_e.json"))["rows"][0]["fingerprint"] != "stale"))
        r.append(check("and one up to date isn't rewritten", batch.write_arenas([]) == []))
        batch.FULL_SEEDS = 30
        ev = batch.everything_spec()
        r.append(check("Everything is every robot's every variant, in every arena and mode, at full seeds",
                       [f"{v['robot']}/{v['variant']}" for v in ev["variants"]] == [v["key"] for v in batch.options()["variants"]
                                                                         if v["physics"]["state"] != "refused"]
                       and ev["seeds"] == 30, f"{len(batch.jobs(ev))} runs, {ev['seeds']} seeds"))
        r.append(check("options are checked as the form's are",
                       refused(batch.schedule_spec, {**spec, "variants": []}) and refused(batch.schedule_spec, {**spec, "seeds": 0})
                       and refused(batch.schedule_spec, {**spec, "modes": ["fly"]}) and batch.queue() == []))

        # the options the Experiments page's + New sends (batch.check_spec), and an experiment's file
        import json
        import shutil
        real_exps = batch.EXPERIMENTS
        batch.EXPERIMENTS = os.path.join(tmp, "experiments")
        shutil.copytree(real_exps, batch.EXPERIMENTS)
        good = {"arenas": ["arena_e"], "variants": ["testnova/current", "testnova/stock"],
                "modes": ["map"], "seeds": 3, "max_moves": 200}
        c = batch.check_spec({**good, "about": "ignored"})
        r.append(check("options are checked, put in the usual order, and have every combination x the times",
                       len(batch.jobs(c)) == 6 and [v["variant"] for v in c["variants"]] == ["stock", "current"]
                       and "about" not in c, str(c["variants"])))
        bad = [("nothing ticked", {**good, "variants": []}), ("unknown arena", {**good, "arenas": ["nowhere"]}),
               ("unknown variant", {**good, "variants": ["testnova/nope"]}), ("unknown mode", {**good, "modes": ["fly"]}),
               ("0 times", {**good, "seeds": 0}), ("text times", {**good, "seeds": "30"}),
               ("too many runs", {**good, "seeds": 200, "variants": [v["key"] for v in batch.options()["variants"]],
                                  "arenas": [o["key"] for o in batch.options()["arenas"]], "modes": ["map", "route", "find"]})]
        wrong = [why for why, sp in bad if not refused(batch.check_spec, sp)]
        r.append(check("the form's mistakes are refused", not wrong, ", ".join(wrong)))
        vs = batch.options()["variants"]
        nova = [v for v in vs if v["robot"] == "testnova"]
        r.append(check("each robot's variants are offered, and no stages",
                       [v["variant"] for v in nova][:1] == ["stock"] and "stages" not in batch.options()
                       and all(v["key"] == v["robot"] + "/" + v["variant"] and v["name"] for v in vs), ", ".join(v["key"] for v in nova)))
        byv = batch.check_spec({"arenas": ["arena_e"], "variants": [nova[-1]["key"], "testnova/stock"], "modes": ["map"],
                                "seeds": 2, "max_moves": 200})
        r.append(check("by variant: each robot only at its own variants, in the usual order, and a checked spec checks the same",
                       [(j["robot"], j["variant"]) for j in batch.jobs(byv)][::2] == [("testnova", "stock"), ("testnova", nova[-1]["variant"])]
                       and batch.check_spec(byv) == byv and "testnova stock" in batch.summary(byv), batch.summary(byv)))
        r.append(check("a variant a robot doesn't have, or none, is refused",
                       refused(batch.check_spec, {**byv, "variants": ["test-nomodel/no-such-variant"]})
                       and refused(batch.check_spec, {**byv, "variants": []})))

        # the old specs with robots and stages (the queue's were rewritten as their variants, step 3c) are refused
        old = {"arenas": ["arena_e"], "robots": ["testnova"], "stages": ["6x", "3"], "modes": ["map"], "seeds": 2, "max_moves": 200}
        r.append(check("a spec of robots and stages (the old keys went in step 3c) is refused: variants only", refused(batch.check_spec, old)))

        # runs by fit: two variants with one fit share their runs; two fits don't
        code = batch.code_hash()
        jb = lambda v, **kw: {"arena": "arena_e", "robot": "testnova", "variant": v, "mode": "map", "seed": 1, "max_moves": 150, **kw}  # noqa: E731
        batch.forget_fits()
        # Stock (only the IR receiver, which the simulator doesn't model) and a what if with two add-ons it
        # doesn't model either have one fit: touch only
        same = {"robot": "testnova", "name": "unseen", "addons": [{"addon": "ir-receiver"}, {"addon": "lcd-backpack"}]}
        testbots.use(whatifs=[same])         # a what if's moves are measured too (proposal 0089)
        r.append(check("two runs with the same fit (Stock, and a what if of add-ons nothing models) share a fingerprint, so a run",
                       batch.fingerprint(jb("stock"), code) == batch.fingerprint(jb("unseen", whatif=same), code)))
        r.append(check("...two with different fits don't, nor does another seed or mode",
                       batch.fingerprint(jb("stock"), code) != batch.fingerprint(jb("gyros-head"), code)
                       and batch.fingerprint(jb("stock"), code) != batch.fingerprint(jb("stock", seed=2), code)
                       and batch.fingerprint(jb("stock"), code) != batch.fingerprint(jb("stock", mode="find"), code)))
        shared = batch.check_spec({"arenas": ["arena_e"], "variants": ["testnova/stock"], "whatifs": [same], "modes": ["map"],
                                   "seeds": 1, "max_moves": 60})
        n_cache = len(os.listdir(batch.CACHE)) if os.path.isdir(batch.CACHE) else 0
        batch.run_spec(shared, workers=1, quiet=True)
        st = batch.load(batch.STATUS)
        r.append(check("a set of two with one fit runs once, and each still has its own row",
                       st.get("total") == 2 and len(os.listdir(batch.CACHE)) == n_cache + 1,
                       f"{st.get('total')} runs, {len(os.listdir(batch.CACHE)) - n_cache} new in the cache"))

        # what ifs: add-ons no variant has together (an experiment may name them)
        own = batch.robots.robot(testbots.FOLDER).variants()["gyros-head"]["addons"]    # Gyros, compass, turning head's own
        wi = {"robot": "testnova", "name": "ir-head",
              "addons": [{"addon": f["addon"], **({"settings": f["settings"]} if f.get("settings") else {})} for f in own]}
        testbots.use(whatifs=[same, wi])
        wspec = {"arenas": ["arena_e"], "variants": [], "whatifs": [wi], "modes": ["map"], "seeds": 1, "max_moves": 60}
        wc = batch.check_spec(wspec)
        wj = batch.jobs(wc)[0]
        r.append(check("a what if is checked and is one job per seed, carrying its add-ons; its summary says so",
                       wc["whatifs"] == [wi] and wj["variant"] == "ir-head" and wj["whatif"]["addons"] == wi["addons"]
                       and "(what if)" in batch.summary(wc) and batch.check_spec(wc) == wc))
        r.append(check("a what if with a variant's own add-ons has that variant's fit, so its runs",
                       batch.fit_part(wj) == batch.fit_part({**wj, "variant": "gyros-head", "whatif": None})
                       and batch.fingerprint(wj, code) == batch.fingerprint({**wj, "variant": "gyros-head", "whatif": None}, code)))
        bad_w = [("an add-on the robot doesn't know", {**wi, "addons": [{"addon": "no-such-thing"}]}),
                 ("a setting it doesn't have", {**wi, "addons": [{"addon": "scanning-head", "settings": {"nope": 1}}]}),
                 ("a bad name", {**wi, "name": "Ir Head"}), ("a variant's name", {**wi, "name": "stock"}),
                 ("no add-ons", {**wi, "addons": []}), ("an unknown robot", {**wi, "robot": "nobody"}),
                 ("a name used twice", None)]
        wrong = [why for why, w in bad_w if not refused(batch.check_spec, {**wspec, "whatifs": [wi, wi] if w is None else [w]})]
        r.append(check("a what if with an unknown add-on or setting, a bad or taken name, none, or no robot is refused",
                       not wrong, ", ".join(wrong)))
        batch.run_spec({**wspec, "seeds": 1}, workers=1, quiet=True)
        qk = [f for f in os.listdir(batch.QUICK) if f.startswith("quick-") and f.endswith(".json")]
        wrows = [x for f in qk for x in batch.load(os.path.join(batch.QUICK, f))["rows"] if x.get("whatif") and x["variant"] == "ir-head"]
        r.append(check("a what if runs, its row marked and carrying its add-ons (to run again, or watch)",
                       len(wrows) == 1 and wrows[0]["variant"] == "ir-head" and wrows[0]["runs"] == 1
                       and wrows[0]["addons"] == wi["addons"] and "(what if)" in batch.row_name(wrows[0])
                       and batch.row_jobs(wrows[0])[0]["whatif"]["addons"] == wi["addons"],
                       str([(x["variant"], x["runs"], x.get("note", "")) for x in wrows])[:300]))
        r.append(check("...and, with a variant's own add-ons, gives that variant's run",
                       batch.run_job({**wj, "seed": 1})["coverage"] == batch.run_job({**wj, "variant": "gyros-head", "whatif": None})["coverage"]))

        # a big run refreshes the tables of the smaller experiments it covers (all their runs cached)
        with open(os.path.join(batch.EXPERIMENTS, "my-sub.json"), "w", encoding="utf-8") as f:   # seed 1 of smoke
            json.dump({"about": "x", **good, "variants": ["testnova/gyros-head"], "seeds": 1, "max_moves": 150}, f)
        r.append(check("an experiment whose runs are all cached is brought up to date, and only it",
                       batch.refresh_covered() == ["my-sub"] and batch.load(
                           os.path.join(batch.RESULTS, "my-sub.json"))["rows"][0]["runs"] == 1))
        r.append(check("one already up to date isn't rewritten", batch.refresh_covered() == []))
        os.remove(os.path.join(batch.RESULTS, "my-sub.json"))
        batch.run("smoke", workers=2, quiet=True)
        r.append(check("running an experiment does it too",
                       os.path.isfile(os.path.join(batch.RESULTS, "my-sub.json"))))
        batch.EXPERIMENTS = real_exps

        # an arena that says "maps": false (the table top) is offered to no experiment
        keys = [o["key"] for o in batch.options()["arenas"]]
        r.append(check("the table top (\"maps\": false) is not an experiment's arena; the mapping arenas are",
                       "table_top" not in keys and "arena_e" in keys, ", ".join(keys)))

        # move checks (the physics test ladder) in the same queue: scheduled, checked, never run here
        mo = batch.move_options()
        nova = next((x for x in mo["robots"] if x["robot"] == testbots.FOLDER), None)
        r.append(check("the RoboNova's moves and variants can be checked", nova is not None and "forward_walk" in nova["moves"]
                       and [v["key"] for v in nova["variants"]] == list(batch.robots.robot(testbots.FOLDER).variants())))
        batch.schedule_moves(testbots.FOLDER, ["forward_walk"], ["stock", "current"], "why", "test")
        item = batch.queue()[-1]
        r.append(check("a move check is queued with what it runs, nothing run",
                       item["kind"] == "moves" and item["runs"] == 2 and item["by"] == "test", item["experiment"]))
        r.append(check("it is queued by variant", item["variants"] == ["stock", "current"] and "builds" not in item))
        r.append(check("unknown robots, moves and variants are refused",
                       refused(batch.schedule_moves, "Nobody") and refused(batch.schedule_moves, testbots.FOLDER, ["fly"])
                       and refused(batch.schedule_moves, testbots.FOLDER, [], ["s99"])
                       and refused(batch.schedule_moves, testbots.FOLDER, [], ["s1_stock"])))
        batch.unschedule(len(batch.queue()) - 1)
        every = [v["name"] for v in nova["variants"]]
        batch.schedule_moves(testbots.FOLDER, note="why", by="test")
        item = batch.queue()[-1]
        r.append(check("a move check by default: every variant of the robot, named by its variants",
                       item["variants"] == [v["key"] for v in nova["variants"]] and all(n in item["experiment"] for n in every),
                       item["experiment"]))
        batch.unschedule(len(batch.queue()) - 1)

        # watching a move check's run: recorded as the test ladder ran it (needs MuJoCo)
        if mo["mujoco"]:
            import json
            rb = batch.robots.robot(testbots.FOLDER)
            res = os.path.join(rb.path("physics_results"), "results.json")
            table = json.load(open(res, encoding="utf-8")).get("moves", {}) if os.path.isfile(res) else {}   # the test RoboNova's are measured only
            import freshness
            stale = freshness.physics(testbots.FOLDER).get("stale", {})     # a cell out of date can't be compared
            pairs = [(m, b) for m, b in (("jump", "stock"), ("backward_standup", "stock"), ("backward_standup", "current"))
                     if table.get(m, {}).get(b, "-") != "-" and b not in stale.get(m, [])]   # worked out, and current
            if not pairs:
                print("SKIP  watching a run against its cell (no physics results yet: + Move check, then Start)")
            for move, build in pairs:
                d = batch.physics_replay(testbots.FOLDER, move, build)
                want = table[move][build].split(" (")[0]
                r.append(check(f"watching {move} on {build}: the same verdict as its cell in the table",
                               d["verdict"] == want and len(d["recording"]["samples"]) > 30, f"{d['verdict']} vs {want}"))
            d = batch.physics_replay(testbots.FOLDER, "bow_pose", "current")
            r.append(check("bow_pose on Current stays up, as it did on the as_found build it replaces", d["verdict"] == "up", d["verdict"]))
            d = batch.physics_replay(testbots.FOLDER, "jump", "stock")
            R = d["recording"]
            h0, weight = R["hud"][0], R["mass_kg"] * 9.81
            r.append(check("the HUD: standing still, the floor's push on the feet equals the robot's weight",
                           abs(sum(h0["touch"].values()) - weight) < 0.1 * weight and set(h0["touch"]) <= {"L_foot", "R_foot"},
                           f"{sum(h0['touch'].values()):.1f} N vs {weight:.1f} N"))
            lif = batch.physics_replay(testbots.KINDS["humanoid"], "standard_pose", "ok")["recording"]
            p0 = h0["power"]
            r.append(check("power: each variant has its battery (stock NiMH; LiFePO4 where the better battery add-on is fitted), and it sags under load",
                           R["battery"]["key"] == "nimh" and lif["battery"]["key"] == "lifepo4"
                           and p0["V"] < R["battery"]["volts"] and len(p0["each"]) == len(R["joints"])
                           and abs(p0["W"] - p0["V"] * p0["A"]) < 0.05, f"{p0['A']} A at {p0['V']} V"))
            r.append(check("a move that isn't valid for a variant, or doesn't exist, can't be watched on it",
                           refused(batch.physics_replay, testbots.FOLDER, "dart_load", "stock")
                           and refused(batch.physics_replay, testbots.FOLDER, "fly", "stock")))
        else:
            print("SKIP  watching a move check's run (MuJoCo isn't installed)")
        r += physics_tests()

    print(f"\n{sum(r)}/{len(r)} passed")
    return 0 if all(r) else 1


def physics_tests():
    """Physics before the arena (proposal 0089 step 4), in the test's own queue: what a run uses, scheduling refusing or
    queueing the move check first, a refused run skipped with why, robots with no model leaving the tables."""
    import json
    import simrun
    r = []
    testbots.use()
    job = {"arena": "arena_e", "robot": "testnova", "variant": "gyros-head", "mode": "map", "seed": 1, "max_moves": 60}
    prof, why = simrun.profile_for(job)
    base = batch.profiles.load("testnova")
    r.append(check("a run's profile: only the moves the physics passed, each moved by what it measured, its spread never below "
                   "the profile's", why is None and prof["moves"]["forward_walk"]["dx"] == base["moves"]["forward_walk"]["dx"]
                   and prof["moves"]["forward_walk"]["sx"] >= base["moves"]["forward_walk"].get("sx", 0.01), str(why)))
    res_path = os.path.join(testbots.robots.robot(testbots.FOLDER).path("physics_results"), "results.json")
    res = json.load(open(res_path, encoding="utf-8"))
    res["measured"]["forward_walk"]["gyros-head"].update(dx=0.123, sx=0.0)       # the physics says otherwise
    res["measured"]["jump_forward"]["gyros-head"].update(passes=False, passed=1)
    json.dump(res, open(res_path, "w", encoding="utf-8"))
    batch.forget_fits()
    prof, _ = simrun.profile_for(job)
    left = [k for k, v in prof["variants"].items() if "moves" in v and "jump_forward" not in v["moves"]]
    r.append(check("...the measured numbers in place of the profile's (12.3 cm, not its own), the spread kept at the profile's "
                   "where the physics measured none, and a move that fails left out of the variant's moves",
                   prof["moves"]["forward_walk"]["dx"] == 0.123 and prof["moves"]["forward_walk"]["sx"] == base["moves"]["forward_walk"]["sx"]
                   and bool(left), str(prof["moves"]["forward_walk"])))
    fp1 = batch.fingerprint(job, batch.code_hash())
    testbots.use()
    r.append(check("a run's fingerprint follows the physics it used (so its table goes out of date with it)",
                   batch.fingerprint(job, batch.code_hash()) != fp1))
    res = json.load(open(res_path, encoding="utf-8"))
    res["measured"]["get_up"]["stock"].update(passes=False, passed=0)
    json.dump(res, open(res_path, "w", encoding="utf-8"))
    batch.forget_fits()
    spec = {"arenas": ["arena_e"], "variants": ["testnova/stock"], "modes": ["map"], "seeds": 1, "max_moves": 60}
    n = len(batch.queue())
    r.append(check("scheduling a variant whose get-up fails is refused, saying why, and queues nothing",
                   refused(batch.schedule_spec, spec) and len(batch.queue()) == n))
    skipped = batch.run_job({**job, "variant": "stock"})
    r.append(check("...and one already queued is skipped when it runs, with its reason", "get-up" in skipped.get("skipped", ""),
                   str(skipped)))
    os.remove(res_path)                                     # no results: its move check is needed first
    batch.forget_fits()
    q0 = len(batch.queue())
    batch.schedule_spec({**spec, "variants": ["testnova/gyros-head"]})
    q = batch.queue()[q0:]
    r.append(check("scheduling with its move check missing queues the move check first, then the experiment",
                   [i.get("kind") for i in q] == ["moves", "spec"] and q[0]["robot"] == testbots.FOLDER, str([i["experiment"] for i in q])))
    wi = {"robot": "testnova", "name": "fresh-head", "addons": [{"addon": "scanning-head", "settings": {"sensor": "ir"}}]}
    testbots.use()                                          # its own results back, the what if's not measured
    q0 = len(batch.queue())
    batch.schedule_spec({**spec, "variants": [], "whatifs": [wi]})
    q = batch.queue()[q0:]
    r.append(check("a what if not measured yet: its own move check (its mapper moves, its add-ons' weights) queued first",
                   [i.get("kind") for i in q] == ["moves", "spec"] and (q[0].get("whatif") or {}).get("name") == "fresh-head",
                   str([i["experiment"] for i in q])))
    # the queue reaching an experiment whose move check hasn't run puts that move check first (its own, moved up)
    q0 = batch.queue()
    batch.save(batch.QUEUE, [])
    item = {"kind": "spec", "experiment": "x", "spec": {**spec, "variants": ["testnova/gyros-head"]}}
    check_item = {"kind": "moves", "experiment": "physics: test", "robot": testbots.FOLDER, "moves": [], "variants": [], "whatif": None}
    batch.save(batch.QUEUE, [item, {"experiment": "other"}, check_item])
    os.remove(res_path)
    batch.forget_fits()
    tried = set()
    moved = batch.checks_ahead(item, tried)
    order = [i.get("kind") for i in batch.queue()]
    again = batch.checks_ahead(item, tried)
    r.append(check("when the queue reaches an experiment whose move check hasn't run, that move check goes first (moved up), "
                   "once: the experiment then runs", moved and order == ["moves", "spec", None] and not again, str(order)))
    batch.save(batch.QUEUE, q0)
    testbots.use()
    r.append(check("a robot with no physics model has no arena runs: refused when scheduled, and its rows leave the tables",
                   batch.no_model("test-nomodel", "stock") and refused(batch.schedule_spec, {**spec, "variants": ["test-nomodel/stock"]})))
    testbots.use()
    ph = {v["key"]: v["physics"] for v in batch.options()["variants"]}
    r.append(check("+ New is told each variant's physics: ready, its move check first, or refused with why (the spider: no model)",
                   ph["testnova/stock"]["state"] == "ready" and ph["test-nomodel/stock"]["state"] == "refused"
                   and "no physics model" in ph["test-nomodel/stock"]["why"]
                   and all(p["state"] in ("ready", "needs_check", "refused") for p in ph.values()), str(ph.get("testnova/stock"))))
    mv = {"w": {"role": "forward"}, "t": {"role": "turn"}, "u": {"role": "turn"}}
    sp = simrun.run_spreads(mv, {"w": {"dx": 0.07, "dy": 0.0, "dth": 1.0, "sx": 0.007, "sth": 0.5},
                                 "t": {"dx": 0.0, "dy": 0.0, "dth": 15.0, "sx": 0.0, "sth": 1.5},
                                 "u": {"dx": 0.0, "dy": 0.0, "dth": -4.0, "sx": 0.0, "sth": 50.0}})
    none = simrun.run_spreads(mv, {"w": {"dx": 0.07, "dy": 0.0, "dth": 0.0, "sx": 0.0, "sth": 0.0}})
    r.append(check("a run's own variation from the physics: the walks' and turns' spread as a share (times sqrt 3), the walks' "
                   "heading spread; no move over 100 %; none measured (0) keeps the profile's guess",
                   abs(sp["walk_spread"] - 0.1732) < 1e-3 and abs(sp["curve_deg"] - 0.5) < 1e-9
                   and abs(sp["turn_spread"] - 3 ** 0.5 * (0.1 + 1.0) / 2) < 1e-3 and none == {}, str((sp, none))))
    row = {"robot": "testnova", "variant": "stock", "physics": {"written": "test", "left_out": {"jump_forward": "fails"}}}
    line = batch.physics_line([row])
    r.append(check("a table's header says which physics results its rows used and the moves left out",
                   "move check of test" in line and "`jump_forward`" in line, line))
    testbots.use()
    return r


if __name__ == "__main__":
    sys.exit(main())

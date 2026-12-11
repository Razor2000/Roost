#!/usr/bin/env python3
"""Test the freshness check (freshness.py): a saved table knows when it's out of date, and why.

    python test_freshness.py

Works in a temporary folder (out/, results/ and experiments/ are pointed there), so the
project's files aren't touched. Runs the tiny "smoke" experiment (two short simulations).
"""

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import testbots   # noqa: E402  (the arena tests' robot: proposal 0089)
testbots.register()   # only the test robots (proposal 0099)
testbots.nomodel()    # and one with no physics model
import batch       # noqa: E402
import freshness   # noqa: E402

sys.path.insert(0, os.path.dirname(batch.MATRIX))
import cells       # noqa: E402


def _addons():
    """A result goes out of date when the add-ons of a variant it stands for change, though the
    simulator doesn't read them (Decision 0044)."""
    import fingerprint
    import robots
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "variant.json")

        def write(addons, note):
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"name": "Stock", "addons": addons, "notes": {"x": note}}, f)
        write([], "a")
        empty = fingerprint.section(path, "addons")
        write([], "b")
        r.append(check("a variant's add-ons, its variant.json's section: its notes changing leaves it as it was",
                       fingerprint.section(path, "addons") == empty == b"[]"))
        write([{"addon": "ir-receiver"}], "b")
        r.append(check("...a first add-on counts", fingerprint.section(path, "addons") != empty))

    rb = robots.robot(testbots.FOLDER)
    stock = testbots.FOLDER + "/Variants/Stock/variant.json#addons"
    current = testbots.FOLDER + "/Variants/Current/variant.json#addons"
    r.append(check("a variant's add-ons are named by its folder (proposal 0115), and shown as its add-ons",
                   freshness._name(stock) == "test_nova stock's add-ons"
                   and freshness._name(testbots.FOLDER + "/variants.json#variants.stock.addons") == "test_nova stock's add-ons",
                   freshness._name(stock)))
    r.append(check("the add-on lists a result stands for: each variant's, named from the top",
                   rb.addon_sections(variant="stock") == [stock]))
    r.append(check("...or one variant's alone (a row by variant, step 3b of proposal 0091)",
                   rb.addon_sections(variant="current") == [current] and rb.addon_sections(variant="a-what-if") == []
                   and len(rb.addon_sections()) == len(rb.variants())))
    r.append(check("a row stands for its variant's add-ons only, and a what if for none",
                   list(batch.stands_for("testnova", "stock")) == [stock] and list(batch.stands_for("testnova", "current")) == [current]
                   and batch.stands_for("testnova", "a-what-if") == {} and batch.stands_for("nobody", "stock") == {}))

    real, fps = batch.named_hash, ["a1", "b2"]
    try:                                         # a variant's add-ons change: only its own row's fingerprint does
        before = {v: batch.row_fingerprint(fps, "testnova", v) for v in ("stock", "current")}
        batch.named_hash = lambda name: "changed" if name.replace(os.sep, "/").endswith(stock) else real(name)
        batch._stands.clear()
        after = {v: batch.row_fingerprint(fps, "testnova", v) for v in ("stock", "current")}
    finally:
        batch.named_hash = real
        batch._stands.clear()
    r.append(check("a row of results goes out of date when its variant's add-ons change...", before["stock"] != after["stock"]))
    r.append(check("...and not when another variant's do", before["current"] == after["current"]))
    r.append(check("...and a what if's row has no add-on list to change", batch.row_fingerprint(fps, "testnova", "a-what-if")
                   == batch.row_fingerprint(fps)))

    mv = {"name": "wave", "frames": [], "floor": False}
    r.append(check("a physics cell changes with its variant's add-ons and weights, and is as before with none",
                   cells.cell("c0", mv, "stock", "x") != cells.cell("c0", mv, "stock", "y")
                   and cells.cell("c0", mv, "stock", "") == cells.cell("c0", mv, "stock")))
    r.append(check("a cell changes with whether its variant can do the move",
                   cells.cell("c0", mv, "stock", "", True) != cells.cell("c0", mv, "stock", "", False)))
    r.append(check("the common part of a cell leaves the add-ons out (they count per variant), and a variant's share has its weights",
                   stock in cells.made_from(rb) and cells.stands(rb, "stock") != cells.stands(rb, "current")))
    r.append(check("the reason says whose add-ons", freshness._changed({}, {stock: "1"}) == ["test_nova stock's add-ons changed"]))
    return r


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    r = []
    # the no-model robot's copy is made again when what it was copied from changed (another branch's, in another
    # format: 2026-12-11); tried on a copy of its own, so the registered one isn't pulled from under another test
    stale_rel = "Software/Mapping/out/test_nomodel_stale"
    stale = os.path.join(testbots.robots.ROOT, *stale_rel.split("/"))
    testbots.nomodel(stale_rel, register_it=False)
    with open(os.path.join(stale, "variants.json"), "w") as f:        # a file left by another format
        f.write("{}")
    man = os.path.join(stale, "robot.json")
    data = json.load(open(man, encoding="utf-8"))
    good = data["test_made_from"]
    with open(man, "w", encoding="utf-8") as f:
        json.dump({**data, "test_made_from": "another branch"}, f)
    testbots.nomodel(stale_rel, register_it=False)
    again = json.load(open(man, encoding="utf-8"))
    r.append(check("the no-model robot's copy is made again, whole, once what it was copied from has changed; kept while it hasn't",
                   again["test_made_from"] == good and not os.path.exists(os.path.join(stale, "variants.json"))
                   and "urdf" not in again["paths"] and testbots.nomodel(stale_rel, register_it=False) == stale_rel, again.get("test_made_from")))
    shutil.rmtree(stale)                                              # its own copy, never in git
    real_experiments, real_code = batch.EXPERIMENTS, list(batch.CODE)
    testbots.use()                           # the RoboNova is refused in the arena (its get-ups fail): its test twin runs
    with tempfile.TemporaryDirectory() as tmp:
        batch.OUT = os.path.join(tmp, "out")
        batch.CACHE = os.path.join(batch.OUT, "cache")
        batch.QUEUE = os.path.join(batch.OUT, "queue.json")
        batch.STATUS = os.path.join(batch.OUT, "status.json")
        batch.STOP = os.path.join(batch.OUT, "stop")
        batch.RESULTS = os.path.join(tmp, "results")
        batch.EXPERIMENTS = os.path.join(tmp, "experiments")
        os.makedirs(batch.EXPERIMENTS)
        shutil.copy(os.path.join(real_experiments, "smoke.json"), batch.EXPERIMENTS)
        # a stand-in for one of the simulator's files, to change without touching the real code
        fake = os.path.join(tmp, "fake_sim.py")
        with open(fake, "w") as f:
            f.write("VERSION = 1\n")
        batch.CODE = real_code + [fake]

        st = freshness.experiment("smoke")
        r.append(check("never run: none, every run to work out", st["state"] == "none" and st["to_compute"] == 2, st["state"]))

        batch.run("smoke", workers=2, quiet=True)
        st = freshness.experiment("smoke")
        r.append(check("just run: up to date, nothing to work out", st["state"] == "current" and st["to_compute"] == 0,
                       f"{st['state']} {st['reasons']}"))
        res = batch.load(os.path.join(batch.RESULTS, "smoke.json"))
        r.append(check("the results say what they were made from",
                       all("fingerprint" in x for x in res["rows"]) and res["spec"]["seeds"] == 2
                       and "Software/Mapping/arenas/arena_e.json" in res["made_from"]))

        with open(fake, "w") as f:                  # only a comment: what the code does is the same
            f.write("# what this file is for\nVERSION = 1   # the first one\n")
        st = freshness.experiment("smoke")
        r.append(check("a comment added to the code: still up to date (Software/fingerprint.py)",
                       st["state"] == "current", f"{st['state']} {st['reasons']}"))
        with open(fake, "w") as f:
            f.write("VERSION = 2\n")
        st = freshness.experiment("smoke")
        r.append(check("the simulator's code changes: out of date, naming the file",
                       st["state"] == "stale" and st["to_compute"] == 2 and any("fake_sim.py" in x for x in st["reasons"]),
                       f"{st['state']} {st['reasons']}"))
        r.append(check("rerun queues it once", freshness.rerun("experiment", "smoke") == "queued smoke"
                       and "already" in freshness.rerun("experiment", "smoke") and len(batch.queue()) == 1))
        r.append(check("queued shows", freshness.experiment("smoke")["queued"]))
        batch.unschedule(0)
        batch.run("smoke", workers=2, quiet=True)
        r.append(check("run again: up to date", freshness.experiment("smoke")["state"] == "current"))

        # an arena's table (proposal 0079): out of date row by row, rerun as options with no name
        batch.FULL_SEEDS = 2                              # smoke's 2 seeds count as a full run here
        batch.run_spec(batch.spec_of(batch.experiment("smoke")), workers=2, quiet=True)
        st = freshness.arena("arena_e")
        r.append(check("an arena's table just run: up to date, and listed with the rest",
                       st["state"] == "current" and st["rows"] == 1
                       and any(i["kind"] == "arena" for i in freshness.everything()["items"]), f"{st['state']} {st['reasons']}"))
        with open(fake, "w") as f:
            f.write("VERSION = 3\n")
        st = freshness.arena("arena_e")
        r.append(check("the simulator's code changes: the arena's table is out of date, naming the file",
                       st["state"] == "stale" and st["to_compute"] == 2 and len(st["stale_rows"]) == 1
                       and any("fake_sim.py" in x for x in st["reasons"]), f"{st['state']} {st['reasons']}"))
        msg = freshness.rerun("arena", "arena_e")
        q = batch.queue()
        r.append(check("rerun queues its out-of-date rows as options with no name, once",
                       len(q) == 1 and q[0]["kind"] == "spec" and q[0]["spec"]["arenas"] == ["arena_e"] and q[0]["runs"] == 2
                       and freshness.arena("arena_e")["queued"] and "already" in freshness.rerun("arena", "arena_e"), msg))
        batch.start(workers=2)
        r.append(check("run: up to date again", freshness.arena("arena_e")["state"] == "current"))
        table = batch.load(os.path.join(batch.arena_dir(), "arena_e.json"))
        old_row = {k: v for k, v in table["rows"][0].items() if k not in ("variant", "name")} | {"stage": "6x"}
        batch.save(os.path.join(batch.arena_dir(), "arena_e.json"), {**table, "rows": [old_row]})
        st = freshness.arena("arena_e")
        r.append(check("a row saved before runs were by variant is out of date, saying why, and is run again as its variants",
                       st["state"] == "stale" and st["stale_rows"] == ["testnova|stage 6x|map|150"]
                       and any("before runs were by variant" in x for x in st["reasons"]), f"{st['state']} {st['reasons']}"))
        queued_before = len(batch.queue())
        freshness.rerun("arena", "arena_e")
        r.append(check("...queued as its robot's every variant (it can't be told which it was)",
                       [v["variant"] for v in batch.queue()[-1]["spec"]["variants"]] == ["stock", "current", "gyros-head"]
                       and len(batch.queue()) == queued_before + 1))
        batch.start(workers=2)
        table = batch.load(os.path.join(batch.arena_dir(), "arena_e.json"))
        r.append(check("...and the new row takes the old one's place",
                       [x.get("variant") for x in table["rows"]] == ["stock", "current", "gyros-head"] and freshness.arena("arena_e")["state"] == "current"))
        batch.FULL_SEEDS = 30
        wi = {"robot": "testnova", "name": "ir-head", "addons": [{"addon": "scanning-head", "settings": {"sensor": "ir"}}]}
        rows = [{"arena": "arena_e", "robot": rb, "variant": vr, "mode": md, "seeds": 30, "max_moves": 800}
                for rb, vr, md in (("testnova", "stock", "map"), ("testnova", "current", "map"), ("testnova", "stock", "route"),
                                   ("testnova", "current", "route"), ("test-nomodel", "stock", "map"), ("test-car", "ok", "find"))]
        rows.append({**rows[0], "variant": "ir-head", "whatif": True, "addons": wi["addons"], "mode": "find"})
        # a row saved before variants (its old stage key only) is run again as its robot's every variant
        rows.append({"arena": "arena_e", "robot": "testnova", "stage": "6x", "mode": "map", "seeds": 30, "max_moves": 800})
        specs = freshness.rerun_specs(rows)
        ran = sorted((j["robot"], j["variant"], j["mode"]) for s in specs for j in batch.jobs({**s, "seeds": 1}))
        want = sorted([(x["robot"], x["variant"], x["mode"]) for x in rows[:-1]] + [("testnova", "gyros-head", "map")])
        r.append(check("a rerun runs exactly the rows out of date, in as few sets of options as that takes",
                       ran == want and len(specs) == 4 and sum(bool(s["whatifs"]) for s in specs) == 1,
                       f"{len(specs)} sets: {[batch.summary(s) for s in specs]}"))
        r.append(check("...each a set that's allowed", all(batch.check_spec(s) for s in specs)))

        e = json.load(open(os.path.join(batch.EXPERIMENTS, "smoke.json")))
        e["seeds"] = 3
        json.dump(e, open(os.path.join(batch.EXPERIMENTS, "smoke.json"), "w"))
        st = freshness.experiment("smoke")
        r.append(check("the experiment's settings change: out of date, saying which",
                       st["state"] == "stale" and any("seeds" in x for x in st["reasons"]) and st["to_compute"] == 1,
                       f"{st['state']} {st['reasons']} {st['to_compute']}"))

        del res["spec"]
        json.dump(res, open(os.path.join(batch.RESULTS, "smoke.json"), "w"))
        r.append(check("a table saved before fingerprints: untracked", freshness.experiment("smoke")["state"] == "untracked"))
        r.append(check("rerun of something unknown is refused", _refused(lambda: freshness.rerun("nonsense", "smoke"))))

        o = batch.options()
        e = batch.everything_spec()
        modelled = [v for v in o["variants"] if v["physics"]["state"] != "refused"]
        want = len(o["arenas"]) * len(modelled) * len(o["modes"])
        r.append(check("Everything: every arena and mode, every robot's every variant the physics check doesn't refuse (proposal 0089), "
                       "within the run limit",
                       len(batch.jobs(e)) == want * e["seeds"] <= batch.MAX_RUNS
                       and all(e[p] == [x["key"] for x in o[p]] for p in ("arenas", "modes")),
                       f"{len(batch.jobs(e))} runs, {e['seeds']} each"))

    # a physics cell: the move's frames count, its notes don't
    mv = {"name": "wave", "frames": [{"speed": 5, "servos": [100] * 24}], "floor": False, "notes": "a"}
    a = cells.cell("c0", mv, "stock")
    r.append(check("a physics cell ignores a move's notes", a == cells.cell("c0", {**mv, "notes": "b"}, "stock")))
    r.append(check("but not its frames", a != cells.cell("c0", {**mv, "frames": [{"speed": 6, "servos": [100] * 24}]}, "stock")))
    r.append(check("nor the physics code", a != cells.cell("c1", mv, "stock")))
    r += _sections()
    r += _addons()
    batch.EXPERIMENTS, batch.CODE = real_experiments, real_code
    print(f"\n{sum(r)} of {len(r)} passed")
    # a row the arena run refused stays up to date while its variant is still refused (nothing to run again)
    refused = {"robot": "test-nomodel", "variant": "stock", "runs": 0, "note": "refused: no physics model"}
    r.append(check("a refused row whose variant is still refused counts as up to date; a row that ran, or a variant that could run now, doesn't",
                   freshness.still_refused(refused) and not freshness.still_refused({**refused, "runs": 30})
                   and not freshness.still_refused({**refused, "robot": "test-car"})
                   and not freshness.still_refused({**refused, "note": ""})))
    return 0 if all(r) else 1


def _sections():
    """Results fingerprint only the robot.json sections they read (Decision 0031)."""
    import fingerprint
    import robots
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "robot.json")

        def write(text):
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        write('{"servo": {"centre": 100}, "warnings": ["one"]}')
        servo, warnings = fingerprint.section(path, "servo"), fingerprint.section(path, "warnings")
        write('// a comment\n{"servo": {"centre": 100}, "warnings": ["two"], "note": "new"}')
        r.append(check("a section: a comment, or another section changing, leaves it as it was",
                       fingerprint.section(path, "servo") == servo))
        r.append(check("...and its own change counts", fingerprint.section(path, "warnings") != warnings))
        r.append(check("a section not there is null, so adding it counts", fingerprint.section(path, "gone") == b"null"))
        r.append(check("names: robot.json#servo", fingerprint.split(fingerprint.section_name("a/robot.json", "servo"))
                       == ("a/robot.json", "servo") and fingerprint.split("a/b.json") == ("a/b.json", None)))
        r.append(check("named_hash reads a section by its saved name",
                       batch.named_hash(fingerprint.section_name(path, "servo")) == batch.named_hash(path + "#servo")
                       and batch.named_hash(path + "#servo") != batch.named_hash(path)))

    # the physics: robot.json only by its sections, named so the freshness check can say which
    rb = robots.robot(testbots.FOLDER)
    made = cells.made_from(rb)
    names = {n for n in made if "robot.json" in n}
    r.append(check("the physics fingerprints robot.json by the sections it reads, not the whole file",
                   names == {fingerprint.section_name(testbots.FOLDER + "/robot.json", k) for k in cells.ROBOT_SECTIONS},
                   ", ".join(sorted(names))))
    r.append(check("...named from the top of the repository", all(not n.startswith("..") for n in made)))

    # bas_moves.py, the RoboNova's own code: its own test (Humanoid/RoboNova1/.../test_bas_moves_sections.py, proposal 0099)
    return r


def _refused(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


if __name__ == "__main__":
    sys.exit(main())

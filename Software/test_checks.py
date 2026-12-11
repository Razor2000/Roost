#!/usr/bin/env python3
"""Test the robots' checks engine (checks.py, proposal 0099) on a test robot made to fail: the test humanoid copied into
out/ with checks and tests of its own, then broken (a stage note with a status that isn't one of the status words, a move whose variants
are wrong). The check fails, the record has the date and the file that changed, and the impact lists the stage and
the moves it holds back; a slow check only goes on the queue (a queue of the test's own), and runs from there.

    .venv/Scripts/python.exe Software/test_checks.py

Writes only in out/ (the copied robot, a record and a queue in a temporary folder).
"""

import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "Mapping"))
import testbots   # noqa: E402  (registers the test robots: Software/Testbots/)
import robots     # noqa: E402
import jsonc      # noqa: E402
sys.path.insert(0, HERE)
import checks     # noqa: E402
import batch      # noqa: E402

FOLDER = "Software/Mapping/out/test_checks"


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return bool(ok)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def make():
    """The test humanoid copied into out/, with a checks module and two tests of its own."""
    src, dst = (os.path.join(robots.ROOT, *f.split("/")) for f in (testbots.KINDS["humanoid"], FOLDER))
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)
    data = jsonc.load(os.path.join(dst, "robot.json"))
    data["paths"]["checks"] = "own_checks.py"
    data["tests"] = ["t_ok.py", {"file": "t_slow.py", "slow": True}]
    data.update(name="Test robot for the checks", test_profile="test-checks")
    write(os.path.join(dst, "robot.json"), json.dumps(data, indent=2))
    write(os.path.join(dst, "t_ok.py"), "print('PASS  fine')\nprint('1 / 1 passed')\n")
    write(os.path.join(dst, "t_slow.py"), "import sys\nprint('FAIL  slow and wrong')\nprint('0 / 1 passed')\nsys.exit(1)\n")
    write(os.path.join(dst, "own_checks.py"),
          "import checks\nCHECKS = [checks.Check('own', 'Its own check', lambda rb, v: (True, ['own ok']),"
          " stops={'programs': ['Its-Program']})]\n")
    testbots.register(FOLDER)
    return dst


def main():
    r = []
    testbots.register()
    tmp = tempfile.mkdtemp()
    checks.OUT = os.path.join(tmp, "checks")
    batch.QUEUE = os.path.join(tmp, "queue.json")
    checks._FRESH.update(at=float("inf"), items=[])        # results up to date: no saved results to compare (freshness has its own tests)
    dst = make()
    rb = robots.robot(FOLDER)
    keys = [c.key for c in checks.checks_of(rb)]
    r.append(check("a humanoid with a library and a body gets those checks, its own module's and its tests'",
                   {"variants", "body", "variant-moves", "results", "own", "test:t_ok.py", "test:t_slow.py"} <= set(keys), str(keys)))
    st = checks.run(FOLDER)
    by = {c["id"]: c for c in st["checks"]}
    r.append(check("first run: the fast ones pass", all(by[k]["state"] == "passed" for k in ("variants", "variant-moves", "own", "test:t_ok.py")),
                   str({k: c["state"] for k, c in by.items()})))
    r.append(check("the slow test isn't run: not run yet, not queued", by["test:t_slow.py"]["state"] == "not run yet"
                   and not by["test:t_slow.py"]["queued"]))
    rec = checks.load_record(FOLDER)
    r.append(check("the record is out of git (out/checks), with a snapshot of the folder at the pass",
                   os.path.isfile(checks.record_path(FOLDER)) and rec["checks"]["variants"]["last_pass"]
                   and "Variants/Stock/variant.json" in rec["snapshots"][rec["checks"]["variants"]["last_pass_snapshot"]]))
    r.append(check("nothing changed since: not stale", not checks.changed_since(FOLDER)))

    # ---- made to fail: a run record with a status that isn't a status word, a move whose variants are wrong
    vpath = os.path.join(dst, "Variants", "Stock", "variant.json")
    v = jsonc.load(vpath)
    v.setdefault("notes", {})["bringup"] = {"run": {"status": "works great"}}   # not a status word
    write(vpath, json.dumps(v, indent=2))
    lpath = rb.path("library")
    lib = jsonc.load(lpath)
    mv = lib["moves"][0]
    vid = next(iter(mv["variants"]))
    mv["variants"][vid]["valid"] = not mv["variants"][vid]["valid"]
    write(lpath, json.dumps(lib))
    r.append(check("a file changed in its folder: stale (the page runs its fast checks again)", checks.changed_since(FOLDER)))
    st = checks.run(FOLDER, because="a note on stock")
    by = {c["id"]: c for c in st["checks"]}
    var = by["variants"]
    r.append(check("the variants check fails, saying why", var["state"] == "failed" and any("works great" in w for w in var["why"]),
                   "; ".join(var["why"])[:150]))
    r.append(check("since when (today), and the change since its last pass: the save, and the file",
                   var["since"] and var["since"][:4].isdigit() and "saved in the app: a note on stock" in var["change"]
                   and any("variant.json" in c for c in var["change"]), str(var["change"])))
    mvs = by["variant-moves"]
    r.append(check("the library check fails, naming the move it holds back", mvs["state"] == "failed" and mv["name"] in mvs["stops"]["moves"], str(mvs["why"])[:300]))
    imp = st["impact"]
    r.append(check("the impact: stage 1 (Switch on) waits on the variants, stage 6 (Its moves) on the moves; the move named",
                   any(s["n"] == "1" and "Variants and add-ons sound" in s["by"] for s in imp["stages"])
                   and any(s["key"] == "moves" for s in imp["stages"]) and mv["name"] in imp["moves"], str(imp)[:200]))
    r.append(check("the summary: what fails", st["summary"]["failed"] >= 2 and "Variants and add-ons sound" in st["summary"]["failing"]))
    first = var["since"]
    st = checks.run(FOLDER)
    r.append(check("still failing: since stays the first time", {c["id"]: c for c in st["checks"]}["variants"]["since"] == first))

    # ---- the slow one: queued, never run straight away (Decision 0019), then run from the queue
    q = checks.queue_slow(FOLDER, by="the test")
    r.append(check("its slow test goes on the queue, once", q == ["test:t_slow.py"] and checks.queue_slow(FOLDER) == []
                   and batch.queue()[-1]["kind"] == "check", str(q)))
    r.append(check("queued shows on its state", {c["id"]: c for c in checks.state(FOLDER)["checks"]}["test:t_slow.py"]["queued"]))
    batch.status_update = lambda **kw: None              # the real progress file is the maintainer's queue's
    batch.run_check(batch.queue()[-1])                   # what Start does with it
    slow = {c["id"]: c for c in checks.state(FOLDER)["checks"]}["test:t_slow.py"]
    r.append(check("run from the queue: failed, with the test's FAIL line", slow["state"] == "failed" and "FAIL  slow and wrong" in slow["why"]))

    # ---- mended: passes again, since cleared
    shutil.rmtree(dst)
    make()
    st = checks.run(FOLDER)
    var = {c["id"]: c for c in st["checks"]}["variants"]
    r.append(check("mended: passes, nothing since", var["state"] == "passed" and var["since"] is None and var["change"] == []))
    r.append(check("the record keeps only the snapshots still compared", len(checks.load_record(FOLDER)["snapshots"]) == 1))

    shutil.rmtree(dst, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{sum(r)} / {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

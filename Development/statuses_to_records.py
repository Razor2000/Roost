"""Kept for the record: the one-off migration of proposal 0117 (step 4) and Decision 0056, run once on 2026-12-11.

Until then a stage's status was typed into its note ("status", and "date" for robot-tested), by hand or by its done
button. Since then it's worked out (Software/robots.py stage_status) from the information the stage collects, the
records its actions leave and its **run record** ("run": {"date", "status", "note", "how"}). This turned every stored
note's "status" and "date" (in every <robot>/Variants/*/variant.json, the test robots' in Software/Testbots/ included)
into a run record with that status and date ("how": "typed by hand before 2026-12-11"), and took "status" and "date"
out of the note. A "not started" with nothing else said became nothing.

Before writing, it works out every robot's and variant's [(stage key, status, date)] as the notes said them (the old
rule, written out below: the stored status, kept from the variant it was made from where its add-ons don't make it
redo the stage), then the same from the migrated notes by the new rule (rb.stages()), and writes only if they're the
same, or listing each that differs, with its reason, when they aren't (--write anyway writes what's the same and
says what isn't). Run again, it finds no note with a status and changes nothing.

    .venv/Scripts/python.exe Development/statuses_to_records.py            # compare only
    .venv/Scripts/python.exe Development/statuses_to_records.py --write    # compare, then write if they're the same
"""

import copy
import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "Software"))
TESTBOTS = os.path.join(REPO, "Software", "Testbots")
import robots   # noqa: E402

HOW = "typed by hand before 2026-12-11"


def migrated(note):
    """A note with its "status" and "date" turned into a run record (a note without them, as it is)."""
    if "status" not in note and "date" not in note:
        return note
    out = {k: v for k, v in note.items() if k not in ("status", "date")}
    status = note.get("status", "not started")
    if status != "not started":
        out["run"] = {**({"date": note["date"]} if note.get("date") else {}), "status": status, "how": HOW}
    return out


def old_notes(rb, variant):
    """A variant's notes on the stages by the old rule (robots.py notes() before 2026-12-11): its own; from the one
    it was made from where its add-ons don't make it redo the stage (only the design's from another unit: a status of
    PC-tested or simulated); a stage to redo as not started, with how it's done kept."""
    v = rb.variants()[variant]
    own = dict(v.get("notes", {}))
    if not v.get("from"):
        return own
    parent = old_notes(rb, v["from"])
    other = not rb.same_unit(variant, v["from"])
    how, keys, _ = rb.redo(variant)
    out = {}
    for st in robots.stages():
        k = st["key"]
        if k in own:
            out[k] = own[k]
        elif how == "some" and k not in keys:
            if k in parent:
                kept = parent[k]
                if other:
                    kept = {f: x for f, x in kept.items() if f not in robots.RECORDS and f not in ("status", "date")}
                    s = parent[k].get("status", "not started")
                    kept["status"] = s if s in ("PC-tested", "simulated") else "not started"
                    if s in ("PC-tested", "simulated") and parent[k].get("date"):
                        kept["date"] = parent[k]["date"]
                out[k] = kept
        elif k in parent:
            kept = {f: parent[k][f] for f in ("how", "program", "move", "script") if f in parent[k]}
            if parent[k].get("status", "not started") != "not started" or kept:
                out[k] = {**kept, "status": "not started"}
    return out


def old_stages(rb, variant):
    """[(key, status, date)] by the old rule: each stage's stored status, as old_notes() gives it."""
    notes, kind = old_notes(rb, variant), rb.data.get("kind", "")
    out = []
    for st in robots.stages():
        note = notes.get(st["key"], {})
        if not robots.applies(st, kind):
            out.append((st["key"], "not for this robot", None))
        else:
            out.append((st["key"], note.get("status", "not started"), note.get("date")))
    return out


def new_stages(rb, variant):
    """[(key, status, date)] worked out by the new rule (robots.py stages())."""
    return [(s["key"], s["status"], s.get("date") if s["status"] != "not for this robot" else None) for s in rb.stages(variant)]


def why(rb, variant, key, before, after):
    """Why a stage's status differs: what the new rule found missing."""
    st = next(s for s in robots.stages() if s["key"] == key)
    if rb.data.get("example"):
        return "a demo robot: its run record should stand"
    import body
    b = body.drawing(rb, variant)
    f = rb.variant_file("body", variant)
    rows = [r for r in robots.gate(b, st.get("leaves"), True if f is None else f["same_unit"]) if not r["met"]]
    note = rb.stages(variant)[st["index"]]
    recs = [k for k in robots.stage_records(st, rb.talks_back(variant)[0]) if not robots.record_good(k, note.get(k))]
    bits = [f"{r['step']} wants {r['want']}, is {r['now']}" for r in rows] + [f"its {k} record isn't there or isn't good" for k in recs]
    if before[1] == after[1] == "robot-tested":
        bits.append(f"robot-tested on {before[2]} as typed; the latest record or measurement is {after[2]}")
    return "; ".join(bits) or "(no reason found)"


def main(write=False):
    plans, differ = [], []
    for name in robots.names():
        rb = robots.robot(name)
        whole = rb.file()
        new = copy.deepcopy(whole)
        changed = False
        for v in new["variants"].values():
            notes = v.get("notes", {})
            for k in list(notes):
                m = migrated(notes[k])
                if m is not notes[k]:
                    notes[k], changed = m, True
        if not changed:
            continue
        after_rb = rb.with_file(new)
        for vid in whole["variants"]:
            before, after = old_stages(rb, vid), new_stages(after_rb, vid)
            for b, a in zip(before, after):
                if b != a:
                    differ.append((name, vid, b, a, why(after_rb, vid, b[0], b, a)))
        plans.append((rb, whole, new))
    for name, vid, b, a, reason in differ:
        print(f"DIFFERS  {name} {vid} stage {b[0]}: was {b[1]} {b[2] or ''}, now {a[1]} {a[2] or ''}  ({reason})")
    print(f"{len(plans)} robots with statuses to turn into run records; {len(differ)} statuses differ")
    if not write:
        return 0 if not differ else 1
    if differ and "--anyway" not in sys.argv:
        print("Nothing written: the statuses differ (look at each above; --write --anyway writes regardless)")
        return 1
    for rb, whole, new in plans:
        folders = rb.variant_folders()
        for vid, v in new["variants"].items():
            if v == whole["variants"][vid]:
                continue
            path = os.path.join(folders[vid], robots.VARIANT_FILE)
            old = open(path, encoding="utf-8", newline="").read()
            nl = "\r\n" if "\r\n" in old else "\n"
            text = robots.dumps_variant(v, robots.leading_comments(old)).replace("\n", nl)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            print("wrote", os.path.relpath(path, REPO).replace(os.sep, "/"))
    return 0


if __name__ == "__main__":
    os.environ[  # the test robots too (Software/Testbots/, proposal 0099): their notes held statuses as well
        robots.TEST_ROBOTS] = os.pathsep.join("Software/Testbots/" + f for f in sorted(os.listdir(TESTBOTS))
                                              if os.path.isfile(os.path.join(TESTBOTS, f, "robot.json")))
    sys.exit(main("--write" in sys.argv))

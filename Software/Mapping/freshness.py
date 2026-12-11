#!/usr/bin/env python3
"""Are the saved simulation results still what the code and files would give now?

    .venv/Scripts/python.exe Software/Mapping/freshness.py          # each one: up to date or why not

Much of the Control Room shows results worked out earlier: the experiments' tables (batch.py), the
physics results per move and variant (Simulation/physics/matrix.py) and the simulation player's
data (each robot's export script), and each arena's table (results/arenas/, proposal 0079).
Each is saved with what it was made from (fingerprints of every file and setting that decides
it, and the add-ons of the variants it stands for: Decision 0044), so this can tell, without running anything, whether it's out of date and why: which file
changed, or the experiment's settings. The Control Room asks
serve.py (GET /api/freshness) and offers to run them again; check_all.py lists them.

States: "current"; "stale" (something it was made from has changed); "untracked" (saved
before results recorded what they were made from: run it again to know); "none" (never run).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import batch      # noqa: E402
import robots     # noqa: E402

sys.path.insert(0, os.path.dirname(batch.MATRIX))
import cells      # noqa: E402  (Simulation/physics/cells.py: a physics cell's fingerprint)


def _changed(saved, now):
    """The files whose fingerprint differs (or that are new or gone), by name; a variant's add-ons
    (Decision 0044) as "<robot> <variant>'s add-ons"."""
    names = [f for f in now if saved.get(f) != now[f]] + [f for f in saved if f not in now]
    return [f"{_name(n)} changed" for n in names[:4]] + ([f"and {len(names) - 4} more"] if len(names) > 4 else [])


def _name(n):
    """How a saved name is shown: a file's own name, or a variant's add-ons ("<robot>/Variants/<Folder>/variant.json
    #addons", proposal 0115; or, saved before it, "<robot>/variants.json#variants.<id>.addons")."""
    file, _, key = n.partition("#")
    parts, bits = key.split("."), file.split("/")
    if key == "addons" and bits[-1] == robots.VARIANT_FILE and len(bits) >= 4 and bits[-3] == "Variants":
        return f"{bits[-4]} {bits[-2].lower()}'s add-ons"
    if len(parts) == 3 and parts[0] == "variants" and parts[2] == "addons":
        return f"{file.rsplit('/', 2)[-2]} {parts[1]}'s add-ons"
    if n.endswith("/results.json"):                  # a robot's physics results (proposal 0089): say whose
        bits = n.split("/")
        return f"{'/'.join(bits[:2])}'s physics results"
    return n.rsplit("/", 1)[-1]


def experiment(name):
    """One experiment's results: state, why, and how many runs a rerun would work out."""
    e = batch.experiment(name)
    code = batch.code_hash()
    groups, todo = {}, 0
    for j in batch.jobs(e):
        fp = batch.fingerprint(j, code)
        groups.setdefault(batch.row_key(j), []).append(fp)
        todo += not os.path.isfile(os.path.join(batch.CACHE, fp + ".json"))
    out = {"kind": "experiment", "name": name, "label": name, "runs": sum(map(len, groups.values())), "to_compute": todo,
           "rows": len(groups), "arenas": e["arenas"], "robots": sorted({r for r, _, _ in batch.variants_of(e)}),
           "queued": batch.queued("experiment", name)}
    path = os.path.join(batch.RESULTS, name + ".json")
    if not os.path.isfile(path):
        return {**out, "state": "none", "reasons": ["not run yet"]}
    r = batch.load(path)
    out["written"] = r.get("written", "")
    if "spec" not in r or any("fingerprint" not in row for row in r["rows"]):
        return {**out, "state": "untracked", "reasons": ["saved before results recorded what they were made from"]}
    expected = {k: batch.row_fingerprint(v, k[1], k[2]) for k, v in groups.items()}
    saved = {(x["arena"], x["robot"], batch.row_variant(x), x["mode"]): x["fingerprint"] for x in r["rows"]}
    stale = sorted({"|".join(k) for k in set(expected) | set(saved) if expected.get(k) != saved.get(k)})
    reasons = []
    spec = batch.spec_of(e)
    diff = [k for k in spec if r["spec"].get(k) != spec[k]]
    if diff:
        reasons.append("the experiment's " + ", ".join(diff) + (" have" if len(diff) > 1 else " has") + " changed")
    reasons += _changed(r.get("made_from", {}), batch.inputs(e))
    if stale and not reasons:
        reasons.append("the simulator's code changed")
    out.update(stale_rows=stale, state="stale" if stale else "current", reasons=reasons if stale else [])
    return out


def still_refused(row):
    """A row the arena run refused (no runs, its note "refused: ...", proposal 0089) whose variant is still refused:
    up to date, since running it again would only be refused again. Once its variant could run (its moves fixed,
    its move check passing), it's stale like any other row, and the next run fills it in."""
    if row.get("runs") or not str(row.get("note", "")).startswith("refused") or row.get("whatif"):
        return False
    try:
        return bool(batch.physics_of(batch._probe(row["robot"], row["variant"]))["refused"])
    except Exception:                                 # a robot or variant gone: let it show as stale
        return False


def arena(name):
    """One arena's table (results/arenas/<name>.json, proposal 0079): which rows are out of date,
    and how many runs working them out again would compute."""
    path = os.path.join(batch.arena_dir(), name + ".json")
    out = {"kind": "arena", "name": name, "label": f"arena table: {name}", "queued": batch.queued("arena", name)}
    if not os.path.isfile(path):
        return {**out, "state": "none", "reasons": ["not run yet"], "runs": 0, "to_compute": 0, "rows": 0}
    t = batch.load(path)
    out.update(written=t.get("written", ""), rows=len(t["rows"]), runs=t.get("total_runs", 0), arenas=[name],
               robots=sorted({x["robot"] for x in t["rows"]}))
    if any("fingerprint" not in x or "seeds" not in x for x in t["rows"]):
        return {**out, "state": "untracked", "reasons": ["saved before results recorded what they were made from"],
                "to_compute": out["runs"]}
    code, stale, todo = batch.code_hash(), [], 0
    for x in t["rows"]:
        if still_refused(x):                          # nothing to run again: the table already says why it can't
            continue
        fps = [batch.fingerprint(j, code) for j in batch.row_jobs(x)]
        if not fps or batch.row_fingerprint(fps, x["robot"], x["variant"]) != x["fingerprint"]:
            stale.append(x)                          # a row saved before variants has no runs to look for
            todo += sum(not os.path.isfile(os.path.join(batch.CACHE, fp + ".json")) for fp in fps) or x["seeds"]
    if not stale:
        return {**out, "state": "current", "reasons": [], "to_compute": 0, "stale_rows": []}
    if any("variant" not in x for x in stale):           # saved before runs were by variant: nothing to compare
        reasons = ["rows saved before runs were by variant: run them again"]
    else:
        now = batch.inputs({"arenas": [name], "variants": sorted({f"{x['robot']}/{x['variant']}" for x in t["rows"]
                                                                  if not x.get("whatif")}),
                            "whatifs": [{"robot": x["robot"], "name": x["variant"], "addons": x.get("addons", [])}
                                        for x in t["rows"] if x.get("whatif")]})
        waiting = sorted({x["robot"] for x in stale if "variant" in x and not x.get("whatif")
                          and batch.physics_of(batch._probe(x["robot"], x["variant"]))["needs_check"]})
        reasons = _changed(t.get("made_from", {}), now) or (
            [f"{r}'s moves changed: its move check comes first" for r in waiting] if waiting      # proposal 0089
            else ["the simulator's code changed"])
    return {**out, "state": "stale", "reasons": reasons, "to_compute": todo,
            "stale_rows": ["|".join((x["robot"], batch.row_variant(x), x["mode"], str(x["max_moves"]))) for x in stale]}


def as_variant_rows(rows):
    """Rows of an arena's table as rows by variant: one saved before variants (only its old stage key) can't
    be told from which variant it was, so it becomes a row for each of its robot's variants (to run them all)."""
    every = batch.robot_variants()
    out = []
    for x in rows:
        if x.get("variant"):
            out.append(x)
        else:
            out += [{**x, "variant": v["variant"]} for v in every if v["robot"] == x["robot"]]
    return out


def rerun_specs(rows):
    """The fewest sets of options that run exactly these rows (by variant: as_variant_rows) again and
    nothing more (a set of options runs every combination of what's in it): the rows grouped by seeds
    and move limit, then the variants with the same modes together. A table that's all out of date is
    one set. A what if is a set of its own (its add-ons are in its row), with its modes."""
    by, whatifs = {}, {}
    for x in as_variant_rows(rows):
        if x.get("whatif"):
            whatifs.setdefault((x["arena"], x["seeds"], x["max_moves"], x["robot"], x["variant"],
                                batch.json.dumps(x.get("addons", []), sort_keys=True)), set()).add(x["mode"])
        else:
            by.setdefault((x["arena"], x["seeds"], x["max_moves"], f"{x['robot']}/{x['variant']}"), set()).add(x["mode"])
    sets = {}
    for (a, sd, mv, key), mds in by.items():
        sets.setdefault((a, sd, mv, frozenset(mds)), set()).add(key)
    o = batch.options()

    def ordered(part, chosen):                           # the usual order; anything no longer offered last
        known = [x["key"] for x in o[part]]
        return [k for k in known if k in chosen] + sorted(set(chosen) - set(known))
    out = [{"arenas": [a], "variants": ordered("variants", keys), "whatifs": [],
            "modes": ordered("modes", mds), "seeds": sd, "max_moves": mv}
           for (a, sd, mv, mds), keys in sorted(sets.items(), key=lambda kv: repr(kv[0]))]
    out += [{"arenas": [a], "variants": [], "whatifs": [{"robot": rb, "name": name, "addons": batch.json.loads(ads)}],
             "modes": ordered("modes", mds), "seeds": sd, "max_moves": mv}
            for (a, sd, mv, rb, name, ads), mds in sorted(whatifs.items(), key=lambda kv: repr(kv[0]))]
    return out


def physics(robot):
    """A robot's physics results (every move on each of its variants, on the weights its add-ons give,
    proposal 0091): which cells are out of date."""
    rb = robots.robot(robot)
    lib = cells.moves(rb)                     # its library's moves, a flying robot's flights, a wheeled one's drives, an arm's
    variants = list(rb.variants())
    out = {"kind": "moves", "name": robot, "label": f"physics: {robot}", "runs": len(lib) * len(variants),
           "queued": batch.queued("moves", robot)}
    path = os.path.join(rb.path("physics_results"), "results.json")
    if not os.path.isfile(path):
        return {**out, "state": "none", "reasons": ["no move check yet"], "to_compute": out["runs"]}
    res = batch.load(path)
    out["written"] = res.get("written", "")
    if "cells" not in res:
        return {**out, "state": "untracked", "reasons": ["saved before results recorded what they were made from"],
                "to_compute": out["runs"]}
    common = cells.common_hash(rb)
    stood = {v: cells.stands(rb, v) for v in variants}
    stale = {}
    for mv in lib:
        saved = res["cells"].get(mv["name"], {})
        bad = [v for v in variants if saved.get(v) != cells.cell(common, mv, v, stood[v], cells.valid(rb, mv, v))]
        if bad:
            stale[mv["name"]] = bad
    reasons = _changed(res.get("made_from", {}), cells.made_from(rb)) if stale else []
    if stale and not reasons:
        reasons = [f"{len(stale)} move{'s' if len(stale) > 1 else ''} changed or new"]
    return {**out, "state": "stale" if stale else "current", "reasons": reasons, "stale": stale,
            "to_compute": sum(map(len, stale.values()))}


def player(robot):
    """A robot's simulation player data (its export script's datasets)."""
    rb = robots.robot(robot)
    out = {"kind": "player", "name": robot, "label": f"player data: {robot}", "runs": 1, "to_compute": 1,
           "queued": batch.queued("player", robot)}
    src = os.path.join(rb.path("player_data"), "sources.json")
    if not os.path.isdir(rb.path("player_data")) or not os.listdir(rb.path("player_data")):
        return {**out, "state": "none", "reasons": ["not made yet"]}
    if not os.path.isfile(src):
        return {**out, "state": "untracked", "reasons": ["made before the data recorded what it was made from"]}
    s = batch.load(src)
    now = {}
    for f in s["made_from"]:                  # a file, or one section of robot.json ("robot.json#servo")
        p = os.path.join(robots.ROOT, f)
        if os.path.isfile(batch.meaning.split(p)[0]):
            now[f] = batch.named_hash(p)
    reasons = _changed(s["made_from"], now)
    return {**out, "written": s.get("written", ""), "state": "stale" if reasons else "current", "reasons": reasons,
            "to_compute": 1 if reasons else 0}


def everything():
    """Every saved result the app shows, and how many are out of date (stale or untracked)."""
    items = [experiment(n) for n in batch.experiments() if n not in batch.PROTECTED]   # not the tests' own
    d = batch.arena_dir()
    items += [arena(f[:-5]) for f in sorted(os.listdir(d)) if f.endswith(".json") and f != "index.json"] \
        if os.path.isdir(d) else []
    items += [physics(r["robot"]) for r in batch.move_options()["robots"]]
    items += [player(r) for r in batch.player_options()]
    return {"items": items, "out_of_date": sum(i["state"] in ("stale", "untracked") for i in items)}


def rerun(kind, name, note="out of date", by="you"):
    """Queue one saved result to be worked out again (only what changed is: the experiments and
    move checks reuse what they can). Nothing runs until the queue starts. Returns a message."""
    if kind == "experiment":
        if batch.queued("experiment", name):
            return f"{name} is already queued"
        batch.schedule(name, note, by)
        return f"queued {name}"
    if kind == "arena":
        if batch.queued("arena", name):
            return f"{name}'s table is already queued"
        st = arena(name)
        if st["state"] == "none":
            raise ValueError(f"no table for {name}")
        rows = batch.load(os.path.join(batch.arena_dir(), name + ".json"))["rows"]
        if st["state"] == "stale":
            want = set(st["stale_rows"])
            rows = [x for x in rows if "|".join((x["robot"], batch.row_variant(x), x["mode"], str(x["max_moves"]))) in want]
        rows = [{"seeds": batch.FULL_SEEDS, "max_moves": 800, **x} for x in as_variant_rows(rows)]
        # a variant the physics check refuses can't be run (proposal 0089): its row says so now, nothing simulated
        # (no physics model: its row leaves the table); the rest are queued
        refused = [x for x in rows if batch.physics_of(batch._probe(x["robot"], x["variant"],
                                                                       {"name": x["variant"], "addons": x.get("addons", [])}
                                                                       if x.get("whatif") else None))["refused"]]
        if refused:
            runs = [(j, {"skipped": batch.why_not(batch.physics_of(j))}) for x in refused for j in batch.row_jobs(x)]
            batch.write_arenas(runs)
        specs = rerun_specs([x for x in rows if x not in refused])
        for spec in specs:
            batch.schedule_spec(spec, note, by)
        said = f"{len(refused)} row{'s' if len(refused) != 1 else ''} refused by the physics check, marked so; " if refused else ""
        return said + ("queued " + "; ".join(i["experiment"] for i in batch.queue()[len(batch.queue()) - len(specs):])
                       if specs else f"nothing else in {name}'s table to work out again")
    if kind == "moves":
        if batch.queued("moves", name):
            return f"a move check for {name} is already queued"
        st = physics(name)
        moves = sorted(st.get("stale", {})) if st["state"] == "stale" else []
        variants = sorted({v for vs in st.get("stale", {}).values() for v in vs}) if st["state"] == "stale" else []
        if st["state"] == "stale" and len(moves) == len(cells.moves(robots.robot(name))):   # a library, flights, drives
            moves = []                                  # every move: the whole ladder
        batch.schedule_moves(name, moves, variants, note, by)
        return f"queued {batch.queue()[-1]['experiment']}"
    if kind == "player":
        if batch.queued("player", name):
            return f"{name}'s player data is already queued"
        batch.schedule_player(name, note, by)
        return f"queued player data: {name}"
    raise ValueError(f"not something to run again: {kind}")


def rerun_all(by="you"):
    """Queue everything out of date. Returns a message."""
    done = [rerun(i["kind"], i["name"], by=by) for i in everything()["items"]
            if i["state"] in ("stale", "untracked") and not i["queued"]]
    return "; ".join(done) if done else "nothing out of date to queue"


def main():
    f = everything()
    for i in f["items"]:
        extra = f" ({i['to_compute']} of {i['runs']} to work out)" if i["state"] == "stale" else ""
        print(f"{i['state']:9s} {i['label']:32s} {'; '.join(i['reasons'])}{extra}")
    print(f"\n{f['out_of_date']} out of date")
    return 0


if __name__ == "__main__":
    sys.exit(main())

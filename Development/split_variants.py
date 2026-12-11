#!/usr/bin/env python3
"""Split every robot's variants.json into a folder a variant (proposal 0115): run once, on 2026-12-11, and kept
for the record. Running it again does nothing (a robot whose robot.json already says "paths": {"variants":
"Variants"} is left as it is).

    .venv/Scripts/python.exe Development/split_variants.py

For every robot (Software/robots.py names(), and the test robots in Software/Testbots/) it:
1. records, before, what the engines read for each variant: its notes, its stages with their statuses, its
   add-ons' ids, what it redoes, the robot's main variant, and how many add-on lists a saved result stands for;
2. writes <robot>/Variants/<Folder>/variant.json for each variant (its fields exactly as they were) and robot.json's
   "variants" ({"about", "mass_g", "move_channels", "main", "order"}), and points robot.json's "paths": "variants"
   at Variants (its // comments and the rest kept: robots.jsonc_set);
3. checks the same calls give the same answers after (the fingerprints' names aside: they name the folders now),
   and stops if they don't.
It leaves each variants.json where it was: moved to the Recycle Bin by hand once the check has passed.
"""

import os
import sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "Software"))
import jsonc    # noqa: E402
import robots   # noqa: E402

NEW = "Variants"
new_file = robots.Robot.file


def legacy_file(self):
    """file() as it was for a robot not split yet (its variants.json), as it is now for one that is: so the
    robots made from another read it the same before and after."""
    if getattr(self, "_file", None):
        return self._file
    p = self.path("variants")
    return jsonc.load(p) if p.endswith(".json") else new_file(self)


def snapshot(rb):
    """What the engines read for each of a robot's variants."""
    out = {"main": rb.main(), "sections": len(rb.addon_sections()), "file": rb.file(), "order": list(rb.variants())}
    for v in rb.variants():
        out[v] = {"notes": rb.notes(v), "stages": [(s["key"], s["status"]) for s in rb.stages(v)],
                  "fitted": [a.get("id") for a, _ in rb.fitted(v)], "redo": rb.redo(v)}
    return out


def main():
    robots.Robot.file = legacy_file
    tests = [f"Software/Testbots/{d}" for d in sorted(os.listdir(os.path.join(REPO, "Software", "Testbots")))
             if os.path.isfile(os.path.join(REPO, "Software", "Testbots", d, "robot.json"))]
    os.environ[robots.TEST_ROBOTS] = os.pathsep.join(tests)
    todo = [n for n in robots.names() if robots.Robot(n).data["paths"]["variants"] != NEW]
    before = {n: snapshot(robots.Robot(n)) for n in todo}
    for n in todo:
        rb = robots.Robot(n)
        whole = rb.file()
        manifest = os.path.join(rb.dir, "robot.json")
        text = open(manifest, encoding="utf-8", newline="").read()
        with open(manifest, "w", encoding="utf-8", newline="") as f:
            f.write(robots.jsonc_set(text, ["paths", "variants"], '"Variants"'))
        written = robots.Robot(n).save_file(whole)
        print(f"{n}: {len(written) - 1} variant.json, robot.json")
    bad = []
    for n in todo:
        now, was = snapshot(robots.Robot(n)), before[n]
        for k in was:
            if now.get(k) != was[k]:
                bad.append(f"{n}: {k} differs after the split")
    if bad:
        sys.exit("\n".join(bad))
    print(f"{len(todo)} robots split; the same notes, stages, add-ons, redo, main and fingerprint count before and after."
          f" Their variants.json can go to the Recycle Bin now.")


if __name__ == "__main__":
    main()

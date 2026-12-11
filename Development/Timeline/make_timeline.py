#!/usr/bin/env python3
"""Build the project timeline: the robot's variants and the software's growth, side by side.

    python make_timeline.py            # measure today, write the timeline
    python make_timeline.py --check    # only check timeline.json (used by test_timeline.py)

Sources, in order (a later one wins):
  1. Found:    the decisions (Development/Decisions/NNNN-*.md: date, title), the robot
               the RoboNova's variants not yet robot-tested (its Variants/ folders), and
               every robot's robot-tested stages, with their dates (worked out from each robot's
               Variants/<Folder>/variant.json notes: their records and run records, Decision 0056).
  2. Measured: the code today (Python lines, Control Room lines, test files, check_all checks),
               kept day by day in metrics-measured.json.
  3. By hand:  timeline.json: your own entries, each variant's status, and "overrides" by id
               (change any field, or {"hide": true}); "metrics" for any day.

Writes Timeline.md and timeline-built.json (generated: edit timeline.json, not these).
"""

import argparse
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Software"))
import jsonc   # noqa: E402  (Software/jsonc.py: JSON with // comments)
import robots  # noqa: E402  (Software/robots.py: every robot folder and its stages)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
MANUAL = os.path.join(HERE, "timeline.json")
MEASURED = os.path.join(HERE, "metrics-measured.json")
BUILT = os.path.join(HERE, "timeline-built.json")
MD = os.path.join(HERE, "Timeline.md")
ROBOT = "Humanoid/RoboNova1"      # the robot whose variants are the robot track's planned items
TRACKS = ("robot", "software")
STATUSES = ("planned", "next", "simulated", "robot-tested")
FIELDS = {"id", "date", "track", "title", "why", "what", "kind", "link", "status", "note", "hide"}
METRICS = {"python_lines": "Python lines", "web_lines": "Control Room lines", "test_files": "Test files",
           "checks": "check_all checks"}
DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def load(path):
    """A JSON file; the hand-written ones (timeline.json) may carry // comments."""
    return jsonc.load(path)


def save_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


# ---------------------------------------------------------------- found
def decisions():
    out = []
    for p in sorted(glob.glob(os.path.join(REPO, "Development", "Decisions", "[0-9][0-9][0-9][0-9]-*.md"))):
        text = open(p, encoding="utf-8").read()
        num = os.path.basename(p)[:4]
        head = re.search(r"^# *\d+\. *(.+)$", text, re.M)
        date = re.search(r"\*\*Date:\*\* *(\d{4}-\d{2}-\d{2})", text)
        out.append({"id": f"decision-{num}", "date": date.group(1) if date else "", "track": "software",
                    "kind": "decision", "title": f"Decision {num}: {head.group(1).strip() if head else num}",
                    "link": "Development/Decisions/" + os.path.basename(p)})
    return out


def planned():
    """The robot's variants not yet robot-tested (one is when every stage its notes name is, its status worked out:
    robots.py stages()): the robot track's planned items, each with its add-ons (proposal 0091, replacing the build
    ladder)."""
    rb = robots.robot(ROBOT)
    out = []
    for vid, v in rb.variants().items():
        notes = v.get("notes", {})
        status = {st["key"]: st["status"] for st in rb.stages(vid)}
        if notes and all(status.get(k) == "robot-tested" for k in notes):
            continue
        out.append({"id": f"variant-{vid}", "key": vid, "track": "robot", "kind": "variant", "title": v.get("name", vid),
                    "addons": [f["addon"] for f in v.get("addons", [])], "status": "planned", "date": ""})
    return out


def stages():
    """Every robot's robot-tested stages, on the robot track, each with its status and date worked out (robots.py
    stages(), Decision 0056) on the variant whose own note it is (one a variant keeps from the one it was made from
    is that one's, so it's shown once)."""
    out = []
    for name in robots.names():
        rb = robots.robot(name)
        for vid, v in rb.variants().items():
            for row in rb.stages(vid):
                st, note = row, v.get("notes", {}).get(row["key"])
                if note is not None and row["status"] == "robot-tested" and row.get("date"):
                    which = "" if vid == rb.main() else f" ({v.get('name', vid)})"
                    out.append({"id": f"stage-{name.replace('/', '-')}-{vid}-{st['n']}", "date": str(row["date"]), "track": "robot",
                                "kind": "stage", "title": f"{rb.data.get('name', name)}{which}: stage {st['n']}, {note.get('how') or st['name']}, robot-tested",
                                "link": rb.variant_path(vid)})
    return out


# ---------------------------------------------------------------- measured
def lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f)


def measure():
    """Today's size: the same rule as the estimates in timeline.json."""
    m = {"python_lines": 0, "web_lines": 0, "test_files": 0}
    # the shared software, and each robot's own (the same folders as before the 2026-11-15 move)
    for top in ("Software", "Development", "Humanoid/RoboNova1/Software", "Humanoid/RoboNova1/3D-Models", "Humanoid/RoboNova1/Chair"):
        for root, dirs, files in os.walk(os.path.join(REPO, top)):
            dirs[:] = [d for d in dirs if d not in ("node_modules", "out", "__pycache__", "Previous-Owner")]
            for f in files:
                p = os.path.join(root, f)
                if f.endswith(".py"):
                    m["python_lines"] += lines(p)
                    m["test_files"] += f.startswith("test_")
                elif (f.endswith((".js", ".html")) and "Control-Room" in root
                      or f.endswith(".html") and ("Simulation" in root or "Robot-Probe" in root)):
                    m["web_lines"] += lines(p)
    src = open(os.path.join(REPO, "Development", "check_all.py"), encoding="utf-8").read()
    block = src.split("CHECKS = [", 1)[1].split("\n]", 1)[0] if "CHECKS = [" in src else ""
    m["checks"] = len(re.findall(r"^\s*\(\"", block, re.M))
    return m


# ---------------------------------------------------------------- checking the hand-made file
def check(manual, found_ids, variant_keys):
    """Problems with timeline.json, as a list of strings (empty = fine)."""
    bad = []
    ids = set()
    for e in manual.get("entries", []):
        i = e.get("id", "")
        if not i or i in ids or i in found_ids:
            bad.append(f"entry id missing or used twice: {i!r}")
        ids.add(i)
        if not DATE.match(str(e.get("date", ""))):
            bad.append(f"{i}: date {e.get('date')!r} isn't YYYY, YYYY-MM or YYYY-MM-DD")
        if e.get("track") not in TRACKS:
            bad.append(f"{i}: track must be one of {TRACKS}")
        if not e.get("title"):
            bad.append(f"{i}: no title")
        if set(e) - FIELDS:
            bad.append(f"{i}: unknown fields {sorted(set(e) - FIELDS)}")
    for k, v in manual.get("variants", {}).items():
        if k not in variant_keys:
            bad.append(f"variants: no variant called {k} among the robot's planned ones")
        if "status" in v and v["status"] not in STATUSES:
            bad.append(f"variants.{k}: status must be one of {STATUSES}")
        if v.get("status") == "robot-tested" and not DATE.match(str(v.get("date", ""))):
            bad.append(f"variants.{k}: robot-tested needs the date it was")
    for k, v in manual.get("overrides", {}).items():
        if k not in found_ids and k not in ids:
            bad.append(f"overrides: nothing has the id {k}")
        if set(v) - FIELDS:
            bad.append(f"overrides.{k}: unknown fields {sorted(set(v) - FIELDS)}")
        if "track" in v and v["track"] not in TRACKS:
            bad.append(f"overrides.{k}: track must be one of {TRACKS}")
        if "date" in v and not DATE.match(str(v["date"])):
            bad.append(f"overrides.{k}: bad date {v['date']!r}")
    for d, v in manual.get("metrics", {}).items():
        if not DATE.match(d) or len(d) != 10:
            bad.append(f"metrics: {d!r} isn't YYYY-MM-DD")
        if set(v) - set(METRICS) - {"estimated"}:
            bad.append(f"metrics.{d}: unknown {sorted(set(v) - set(METRICS) - {'estimated'})}")
    return bad


# ---------------------------------------------------------------- building
def build(manual, measured):
    found = decisions() + planned() + stages()
    entries = {e["id"]: dict(e, source="found") for e in found}
    for e in manual.get("entries", []):
        entries[e["id"]] = dict(e, source="by hand")
    for k, v in manual.get("variants", {}).items():                    # each variant's status, by hand
        if "variant-" + k in entries:
            entries["variant-" + k].update(v)
    for k, v in manual.get("overrides", {}).items():                   # then any field of anything
        if k in entries:
            entries[k].update(v)
            entries[k]["overridden"] = sorted(v)
    shown = [e for e in entries.values() if not e.get("hide")]
    dated = sorted((e for e in shown if e.get("kind") != "variant"), key=lambda e: (e["date"], e["track"], e["id"]))
    ladder = [e for e in shown if e.get("kind") == "variant"]

    metrics = {}
    for d, v in measured.items():
        metrics[d] = dict(v, estimated=False, source="measured")
    for d, v in manual.get("metrics", {}).items():
        metrics[d] = dict(metrics.get(d, {}), **v, source="by hand")
    return {"about": "Generated by Development/Timeline/make_timeline.py from timeline.json (edit that), "
                     "the decisions, each robot's variants and the code. Do not edit.",
            "written": time.strftime("%Y-%m-%d %H:%M"),
            "metrics_names": METRICS, "metrics_note": manual.get("metrics_note", ""),
            "entries": dated, "variants": ladder,
            "metrics": [dict(v, date=d) for d, v in sorted(metrics.items())]}


def markdown(t):
    icon = {"robot": "🤖", "software": "💻"}
    md = ["# Timeline", "", "*Generated by `make_timeline.py`: edit `timeline.json` (your entries and "
          "overrides win), then run it again. The Control Room's Timeline tab shows the same.*", "",
          "## The robot's variants", "", "| Variant | Status | Date | Note |", "|---|---|---|---|"]
    for b in t["variants"]:
        md.append(f"| {b['title']} | {b.get('status', '')} | {b.get('date', '') or '–'} | {b.get('note', '')} |")
    md += ["", "## What happened, and why", ""]
    day = None
    for e in t["entries"]:
        if e["date"] != day:
            day = e["date"]
            md += ["", f"### {day}", ""]
        text = f"- {icon[e['track']]} **{e['title']}**"
        if e.get("why"):
            text += f" *Why:* {e['why']}"
        if e.get("what"):
            text += f" {e['what']}"
        if e.get("link"):
            text += f" ([{os.path.basename(e['link'])}](../../{e['link']}))"
        md.append(text)
    names = t["metrics_names"]
    md += ["", "## How big the software is", "", t["metrics_note"], "",
           "| Day | " + " | ".join(names.values()) + " | |", "|---" * (len(names) + 2) + "|"]
    for m in t["metrics"]:
        md.append(f"| {m['date']} | " + " | ".join(str(m.get(k, "–")) for k in names) +
                  f" | {'estimated' if m.get('estimated') else m.get('source', '')} |")
    return "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only check timeline.json")
    a = ap.parse_args()
    manual = load(MANUAL)
    found = decisions() + planned()
    bad = check(manual, {e["id"] for e in found}, {e["key"] for e in found if e.get("kind") == "variant"})
    for b in bad:
        print("timeline.json:", b)
    if bad or a.check:
        print("timeline.json: OK" if not bad else f"{len(bad)} problem(s)")
        return 1 if bad else 0
    measured = load(MEASURED) if os.path.isfile(MEASURED) else {}
    measured[time.strftime("%Y-%m-%d")] = measure()                   # today's, replaced by each run today
    save_json(MEASURED, dict(sorted(measured.items())))
    t = build(manual, measured)
    save_json(BUILT, t)
    with open(MD, "w", encoding="utf-8", newline="\n") as f:
        f.write(markdown(t))
    print(f"{len(t['entries'])} entries, {len(t['variants'])} variants, {len(t['metrics'])} days of metrics -> Timeline.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())

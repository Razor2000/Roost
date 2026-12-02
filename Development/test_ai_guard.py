#!/usr/bin/env python3
"""Tests for ai_guard.py, the AI assistant's guard (proposal 0090): each rule refuses what it should
and lets the rest through; every generated-files pattern matches a file and names a maker that exists.

    .venv/Scripts/python.exe -I Development/test_ai_guard.py
"""

import io
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_guard  # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def hook(mode, data):
    """Run the hook as Claude Code does: JSON in, JSON (or nothing) out."""
    real_in, real_out = sys.stdin, sys.stdout
    sys.stdin, sys.stdout = io.StringIO(json.dumps(data)), io.StringIO()
    try:
        ai_guard.main([mode])
        text = sys.stdout.getvalue().strip()
    finally:
        sys.stdin, sys.stdout = real_in, real_out
    return json.loads(text) if text else {}


def denied(out):
    return out.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


def main():
    r = []
    cp = ai_guard.command_problem
    r.append(check("refuses running experiments directly",
                   all(cp(c) for c in (".venv/Scripts/python.exe Software/Mapping/batch.py run all",
                                       "python -I Software/Mapping/batch.py start",
                                       "cd x && python3 batch.py run e1"))))
    r.append(check("...but not scheduling them, or a command that only mentions them",
                   not any(cp(c) for c in ("python Software/Mapping/batch.py schedule e1 --note why",
                                           "grep -n 'batch.py run' CLAUDE.md", "echo batch.py start"))))
    r.append(check("refuses text-mode sed -i",
                   all(cp(c) for c in ("sed -i 's/a/b/' f.md", "sed -ni 's/a/b/' f", "FOO=1 sed --in-place 's/a/b/' f",
                                       "ls | sed -i 's/a/b/' x"))))
    r.append(check("...but not sed -b -i, or sed without -i",
                   not any(cp(c) for c in ("sed -b -i 's/a/b/' f", "sed -bi 's/a/b/' f", "sed -n 1,5p f",
                                           "sed --binary --in-place 's/a/b/' f"))))

    rel = ai_guard.relative
    r.append(check("paths from the top of the repository, outside it None",
                   rel(os.path.join(ai_guard.REPO, "Software", "robots.py")) == "Software/robots.py"
                   and rel("Software/robots.py") == "Software/robots.py"
                   and rel(os.path.join(tempfile.gettempdir(), "x.txt")) is None))
    ep = ai_guard.edit_problem
    gen = ep("Humanoid/RoboNova1/Programs/current/Routines.bas")
    r.append(check("refuses an edit to a generated file, naming its maker",
                   gen and gen[0] and "regenerate_all.py" in gen[1]))
    r.append(check("...but not to its template, or a hand-written program it copies into each variant's folder",
                   ep("Humanoid/RoboNova1/Software/roboBasic/Routines.template.bas") is None
                   and ep("Humanoid/RoboNova1/Software/roboBasic/Safe-Idle.bas") is None))
    priv = ep("Humanoid/RoboNova1/Third-Party/Addons/x.pdf")
    r.append(check("warns (doesn't refuse) about writing into Third-Party/ or Private/, not their README",
                   priv and not priv[0] and ep("Media/Private/README.md") is None
                   and ep("Software/robots.py") is None))

    out = hook("pre", {"tool_name": "Bash", "tool_input": {"command": "sed -i 's/a/b/' x.md"}})
    r.append(check("the hook answers a refused command with a deny and its reason",
                   denied(out) and "CR" in out["hookSpecificOutput"]["permissionDecisionReason"]))
    out = hook("pre", {"tool_name": "Write", "tool_input": {"file_path": os.path.join(ai_guard.REPO, "Software", "Mapping",
                                                                                         "results", "x.md")}})
    r.append(check("...and a refused edit", denied(out)))
    out = hook("pre", {"tool_name": "Edit", "tool_input": {"file_path": "Arm/Moveo/Private/notes.md"}})
    r.append(check("...a warning, without a decision", "systemMessage" in out and not denied(out)))
    r.append(check("...and nothing for anything else",
                   hook("pre", {"tool_name": "Bash", "tool_input": {"command": "ls"}}) == {}
                   and hook("pre", {"tool_name": "Edit", "tool_input": {"file_path": "Software/robots.py"}}) == {}))

    # the check before "done", in a session of its own (nothing else's state touched)
    real_state, real_changed = ai_guard.STATE, ai_guard.changed_since
    with tempfile.TemporaryDirectory() as tmp:
        ai_guard.STATE = tmp
        s = {"session_id": "test"}
        try:
            hook("start", s)
            ai_guard.changed_since = lambda t: []
            r.append(check("stop: nothing changed, nothing to say", hook("stop", s) == {}))
            ai_guard.changed_since = lambda t: [(time.time(), "Software/robots.py")]
            out = hook("stop", s)
            r.append(check("stop: code changed and no check since: asks for the full check, once",
                           out.get("decision") == "block" and "check_all.py" in out["reason"]
                           and "decision" not in hook("stop", {**s, "stop_hook_active": True})))
            ai_guard.changed_since = lambda t: [(time.time() - 5, "Software/robots.py")]
            hook("post", {**s, "tool_name": "Bash", "tool_input": {"command": ".venv/Scripts/python.exe Development/check_all.py"}})
            r.append(check("stop: quiet once the full check has run since", hook("stop", s) == {}))
            hook("post", {**s, "tool_name": "Bash", "tool_input": {"command": "python Development/check_all.py --docs"}})
            ai_guard.changed_since = lambda t: [(time.time() - 5, "README.md")]
            r.append(check("stop: Markdown only, and a check since: quiet", hook("stop", s) == {}))
            # code, then the full check, then a Markdown edit and a docs check: quiet (the full check covers the code)
            now = time.time()
            ai_guard.changed_since = lambda t: [(now - 20, "Software/robots.py"), (now - 5, "NEXT-STEPS.md")]
            hook("start", s)
            st = ai_guard.load_state("test")
            st["checks"] = [{"t": now - 10, "kind": "full"}, {"t": now - 2, "kind": "docs"}]
            ai_guard.save_state("test", st)
            r.append(check("stop: code checked in full, then a Markdown edit with a docs check after: quiet",
                           hook("stop", s) == {}))
            st["checks"] = [{"t": now - 30, "kind": "full"}, {"t": now - 2, "kind": "docs"}]
            ai_guard.save_state("test", st)
            r.append(check("stop: ...but code changed after the last full check still asks for it",
                           hook("stop", {**s, "stop_hook_active": False}).get("decision") == "block"))
            # a large context: warned once per mark passed, again after it shrinks (compacted)
            ai_guard.changed_since = lambda t: []
            tr = os.path.join(tmp, "t.jsonl")

            def say(tokens):
                with open(tr, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"type": "assistant", "message": {"usage": {
                        "input_tokens": 2, "cache_read_input_tokens": tokens - 2}}}) + "\n")
            c = {"session_id": "big", "transcript_path": tr}
            say(100_000)
            r.append(check("context: small, nothing to say", hook("start", c) == {}))
            say(450_000)
            out = hook("start", c)
            r.append(check("context: past a mark, both the maintainer and the assistant are told",
                           "450k" in out.get("systemMessage", "")
                           and "additionalContext" in out.get("hookSpecificOutput", {})))
            r.append(check("...once", hook("start", c) == {} and hook("stop", c) == {}))
            say(650_000)
            r.append(check("...and again at the next mark, at the end of a turn too",
                           "650k" in hook("stop", c).get("systemMessage", "")))
            say(50_000)
            hook("start", c)
            say(420_000)
            r.append(check("...and again after the context shrank", "420k" in hook("start", c).get("systemMessage", "")))
            r.append(check("context: no transcript, nothing to say",
                           hook("start", {"session_id": "none", "transcript_path": os.path.join(tmp, "no.jsonl")}) == {}))
        finally:
            ai_guard.STATE, ai_guard.changed_since = real_state, real_changed
    r.append(check("which check a command runs",
                   [ai_guard.check_kind(c) for c in ("python Development/check_all.py", "check_all.py --docs",
                                                     "check_all.py --quick", "ls")] == ["full", "docs", "quick", None]))

    # the shared list and each robot's own (its robot.json "generated"): every pattern matches something, names a maker that exists
    entries = ai_guard.entries()
    r.append(check("a robot's generated files are its own to list: none in the shared list names a robot's folder",
                   not [e for e in json.load(open(ai_guard.GENERATED, encoding="utf-8"))["generated"]
                        if os.path.isfile(os.path.join(ai_guard.REPO, *e["path"].split("/")[:2], "robot.json"))]))
    import subprocess
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ai_guard.REPO,
                           capture_output=True, text=True).stdout.split()
    if not files:                                       # no git: walk the folders the list names
        for e in entries:
            top = os.path.join(ai_guard.REPO, e["path"].split("*")[0].rsplit("/", 1)[0])
            for root, _, names in os.walk(top):
                files += [ai_guard.relative(os.path.join(root, n)) for n in names]
    # a "local" one is kept out of git (the player's data): made on the PC that uses it, so a fresh clone (CI) has none
    empty = [e["path"] for e in entries if not e.get("local") and not any(ai_guard.generated_by(f, [e]) for f in files)]
    gone = [e["made_by"] for e in entries if not os.path.isfile(os.path.join(ai_guard.REPO, e["made_by"]))]
    r.append(check("every generated-files pattern matches a file", not empty, ", ".join(empty)))
    r.append(check("...and names a maker that exists", not gone, ", ".join(gone)))
    tracked = [e["path"] for e in entries if e.get("local") and any(ai_guard.generated_by(f, [e]) for f in files)]
    r.append(check("a \"local\" pattern is kept out of git: none of its files is in the project's files", not tracked, ", ".join(tracked)))

    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

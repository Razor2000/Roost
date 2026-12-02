#!/usr/bin/env python3
"""The project's rules that a computer can check, checked as an AI assistant works (proposal 0090).

Claude Code runs this from the hooks in `.claude/settings.json`, passing what's about to happen (or
just happened) as JSON on standard input. A broken rule is refused with the reason and where the
rule comes from, so the assistant learns why; `check_all.py` stays the judge for everyone else.

    ai_guard.py pre     before a tool: refuses a command or an edit that breaks a rule
    ai_guard.py post    after a tool: notes when check_all.py ran (for "stop")
    ai_guard.py start   when the person sends a message: notes when the turn began
    ai_guard.py stop    when the assistant finishes: if files changed this turn and the check
                        hasn't run since, runs --docs itself (Markdown only) or asks for the full check

The rules:
- No experiment run directly: `batch.py run` and `batch.py start` are the maintainer's (Decision 0019);
  `batch.py schedule` is fine.
- No text-mode `sed -i`: Git Bash's sed strips every CR, which broke 59 images and videos on
  2026-11-19 (CLAUDE.md); `sed -b -i` is fine.
- Generated files aren't edited by hand (CLAUDE.md): the list is `Development/generated.json`.
- Nothing from outside the project goes in: writing into `Third-Party/`, `Private/` or `_Not-In-Repo/`
  is warned about, not refused (the maintainer sometimes asks for it). Their README.md is public.
- The check before "done" (CLAUDE.md): see "stop" above.
- A large context is warned about: at "start" and "stop", the size of the conversation so far (from the
  last reply's token counts in the transcript) is checked against `CONTEXT_WARN`, and the first time each
  mark is passed both the maintainer and the assistant are told, so a long session can be wrapped up
  (memory, a note of what's next) and a new one started. `ROOST_CONTEXT_WARN` (tokens, comma-separated)
  changes the marks.

It never stops a tool by failing: if anything goes wrong in here, the tool goes ahead.
Standard library only.
"""

import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
import time

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GENERATED = os.path.join(REPO, "Development", "generated.json")
STATE = os.path.join(tempfile.gettempdir(), "roost-ai-guard")   # one small file per session
OUTSIDE = ("Third-Party", "Private", "_Not-In-Repo")
EDITING = ("Edit", "Write", "NotebookEdit", "MultiEdit")
NOT_CHANGES = ("Software/Mapping/out/", "out/", ".claude/scheduled_tasks.lock")   # written by running things, not by edits
CONTEXT_WARN = (400_000, 600_000, 800_000)   # tokens; the window is about 1M (sessions here have passed 600k)
TAIL = 4_000_000                             # bytes of the transcript read from its end to find the last reply


def python():
    """The project's Python (Windows or macOS/Linux layout), else the one running this."""
    for p in (os.path.join(REPO, ".venv", "Scripts", "python.exe"), os.path.join(REPO, ".venv", "bin", "python")):
        if os.path.isfile(p):
            return p
    return sys.executable


# ---------------------------------------------------------------- the rules
def command_problem(cmd):
    """Why a shell command breaks a rule, or None."""
    for part in re.split(r"&&|\|\||[;|\n]", cmd):
        words = part.split()
        while words and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=\S*", words[0]):
            words = words[1:]                                        # VAR=x before the command
        if not words:
            continue
        for i, w in enumerate(words):
            if w.strip("'\"").replace("\\", "/").endswith("batch.py") and i + 1 < len(words) \
                    and words[i + 1] in ("run", "start") and (i == 0 or "python" in words[i - 1].lower() or words[i - 1] == "-I"):
                return (f"`batch.py {words[i + 1]}` runs simulation experiments, which only the maintainer starts "
                        "(Decision 0019, CLAUDE.md). Schedule it instead: `batch.py schedule <name> --note \"why\"`, "
                        "and tell the maintainer to press Start.")
        if os.path.basename(words[0]) == "sed":
            flags = [w for w in words[1:] if w.startswith("-") and not w.startswith("--")]
            long_flags = [w for w in words[1:] if w.startswith("--")]
            in_place = any("i" in f[1:] for f in flags) or any(f.startswith("--in-place") for f in long_flags)
            binary = any("b" in f[1:] for f in flags) or "--binary" in long_flags
            if in_place and not binary:
                return ("`sed -i` in Git Bash rewrites files in text mode and strips every CR (it broke 59 images and "
                        "videos on 2026-11-19, CLAUDE.md). Use `sed -b -i`, or the Edit tool.")
    return None


def relative(path):
    """A path from the top of the repository, with forward slashes; None if it's outside it."""
    if not path:
        return None
    full = os.path.normpath(path if os.path.isabs(path) else os.path.join(REPO, path))
    try:
        rel = os.path.relpath(full, REPO)
    except ValueError:                                              # another drive
        return None
    rel = rel.replace(os.sep, "/")
    return None if rel.startswith("../") or rel == ".." else rel


def entries():
    """Every generated-file entry: each robot's own (its robot.json "generated", paths from its folder: a robot's files
    are its own to list, never the shared list's), first, so a robot's own maker wins over a shared pattern; then
    Development/generated.json's (the shared files). Each {"path", "made_by", "except"?, "local"?}, from the top."""
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import jsonc                                   # robot.json may carry // comments (Decision 0029)
    out = []
    for kind in sorted(os.listdir(REPO)):
        top = os.path.join(REPO, kind)
        if not os.path.isdir(top) or kind.startswith((".", "_")):
            continue
        for name in sorted(os.listdir(top)):
            manifest = os.path.join(top, name, "robot.json")
            if not os.path.isfile(manifest):
                continue
            try:
                mine = jsonc.load(manifest).get("generated") or []
            except (OSError, ValueError):
                continue
            for e in mine:
                maker = os.path.relpath(os.path.normpath(os.path.join(top, name, e["made_by"])), REPO).replace(os.sep, "/")
                out.append({**e, "path": f"{kind}/{name}/{e['path']}", "made_by": maker,
                            **({"except": [f"{kind}/{name}/{x}" for x in e["except"]]} if e.get("except") else {})})
    with open(GENERATED, encoding="utf-8") as f:
        return out + json.load(f)["generated"]


def generated_by(rel, entries_=None):
    """The program that makes this file, if it's generated (a robot's robot.json "generated", or
    Development/generated.json); else None."""
    for e in (entries_ if entries_ is not None else entries()):
        if fnmatch.fnmatchcase(rel, e["path"]) and not any(fnmatch.fnmatchcase(rel, x) for x in e.get("except", [])):
            return e["made_by"]
    return None


def edit_problem(rel, entries=None):
    """(refuse, message) for an edit to this file: refuse a generated file; warn about one outside the project."""
    if rel is None:
        return None
    maker = generated_by(rel, entries)
    if maker:
        return True, (f"{rel} is generated: never edited by hand (CLAUDE.md, Development/generated.json). "
                      f"Change what it's made from and run {maker} instead.")
    parts = rel.split("/")
    hit = next((p for p in OUTSIDE if p in parts[:-1]), None)
    if hit and parts[-1] != "README.md":
        return False, (f"{rel} is in a {hit}/ folder, which git keeps out (other people's files, or the maintainer's "
                       "unpublished ones): only write there if the maintainer asked (CLAUDE.md).")
    return None


# ---------------------------------------------------------------- what happened this turn
def state_path(session):
    return os.path.join(STATE, re.sub(r"[^A-Za-z0-9_-]", "_", session or "none") + ".json")


def load_state(session):
    try:
        with open(state_path(session), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_state(session, st):
    os.makedirs(STATE, exist_ok=True)
    with open(state_path(session), "w", encoding="utf-8") as f:
        json.dump(st, f)


def check_kind(cmd):
    """Which check a command runs: "docs", "quick", "full" or None."""
    if "check_all.py" not in cmd:
        return None
    return "docs" if "--docs" in cmd else "quick" if "--quick" in cmd else "full"


def changed_since(t):
    """The project's files (what git would include) changed after time t, newest last: [(mtime, rel)]."""
    try:
        r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO, capture_output=True, timeout=20)
        names = [n for n in r.stdout.decode("utf-8", "replace").split("\0") if n]
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    for n in names:
        if n.startswith(NOT_CHANGES):
            continue
        try:
            m = os.path.getmtime(os.path.join(REPO, n))
        except OSError:
            continue
        if m > t:
            out.append((m, n))
    return sorted(out)


def stop(data):
    """At the end of a turn: what the check before "done" needs, as the hook's answer (a dict)."""
    session = data.get("session_id")
    st = load_state(session)
    start = st.get("turn_start")
    if not start:
        return {}
    changed = changed_since(start)
    if not changed:
        return {}
    checks = st.get("checks", [])
    code = [(m, n) for m, n in changed if not n.endswith(".md")]
    if code:                         # anything but Markdown: the full check, after the last such change
        fulls = [c["t"] for c in checks if c["kind"] == "full" and c["t"] >= code[-1][0]]
        if not fulls:
            names = [n for _, n in code]
            shown = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
            msg = (f"Files other than Markdown changed this turn ({shown}) and the full check hasn't run since: run "
                   ".venv/Scripts/python.exe Development/check_all.py and report its result before saying it's done (CLAUDE.md).")
            if data.get("stop_hook_active"):
                return {"systemMessage": msg}
            return {"decision": "block", "reason": msg}
        changed = [(m, n) for m, n in changed if n.endswith(".md") and m > max(fulls)]   # Markdown changed after it
        if not changed:
            return {}
    last = changed[-1][0]
    ran = {c["kind"] for c in checks if c["t"] >= last}      # a check since the last Markdown change
    names = [n for _, n in changed]
    shown = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
    if names:
        if ran:
            return {}
        r = subprocess.run([python(), "-I", "Development/check_all.py", "--docs", "--quiet"], cwd=REPO, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
        st.setdefault("checks", []).append({"t": time.time(), "kind": "docs"})
        save_state(session, st)
        if r.returncode == 0:
            return {"systemMessage": f"Docs check passed ({len(names)} Markdown file{'s' if len(names) > 1 else ''} changed)."}
        if data.get("stop_hook_active"):
            return {"systemMessage": "The docs check fails: " + r.stdout.strip()[-400:]}
        return {"decision": "block", "reason": "The docs check (Development/check_all.py --docs) fails after this turn's "
                f"changes ({shown}):\n{r.stdout.strip()[-1500:]}\nFix it, or say why it can't be, before finishing."}
    return {}


# ---------------------------------------------------------------- a large context
def context_marks():
    """The token counts to warn at: ROOST_CONTEXT_WARN if it's set and readable, else CONTEXT_WARN."""
    try:
        marks = sorted(int(x) for x in os.environ.get("ROOST_CONTEXT_WARN", "").split(",") if x.strip())
        return tuple(marks) or CONTEXT_WARN
    except ValueError:
        return CONTEXT_WARN


def context_size(transcript):
    """Tokens in the conversation as of the last reply (its input and cache counts), or None."""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - TAIL))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return None
    for line in reversed(lines):
        if '"assistant"' not in line or '"usage"' not in line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue                                            # the first line may be cut in half
        u = (d.get("message") or {}).get("usage") if d.get("type") == "assistant" and not d.get("isSidechain") else None
        if u:
            return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return None


def context_warning(data, event):
    """The hook's answer (a dict) the first time the context passes a mark; {} otherwise."""
    size = context_size(data.get("transcript_path"))
    if size is None:
        return {}
    session = data.get("session_id")
    st = load_state(session)
    warned = st.get("context_warned", 0)
    if size < warned:                                           # compacted or cleared: warn again later
        warned = st["context_warned"] = 0
        save_state(session, st)
    top = max([m for m in context_marks() if size >= m], default=0)
    if top <= warned:
        return {}
    st["context_warned"] = top
    save_state(session, st)
    k = f"{size // 1000}k"
    msg = (f"This session's context is large: about {k} tokens (the warning marks: "
           f"{', '.join(f'{m // 1000}k' for m in context_marks())}). Long sessions get slower and costlier, and "
           "may be compacted. Consider wrapping up: save what's next to memory, then start a new session.")
    note = (f"The context is about {k} tokens. At a natural break, offer to save what's next "
            "(memory, the proposal) so the maintainer can start a new session.")
    out = {"systemMessage": msg}
    if event == "UserPromptSubmit":
        out["hookSpecificOutput"] = {"hookEventName": event, "additionalContext": note}
    return out


# ---------------------------------------------------------------- the hook's entry
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    mode = argv[0] if argv else ""
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    out = {}
    tool, inp = data.get("tool_name", ""), data.get("tool_input") or {}
    if mode == "pre":
        if tool == "Bash":
            why = command_problem(inp.get("command", ""))
            if why:
                out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": why}}
        elif tool in EDITING:
            got = edit_problem(relative(inp.get("file_path") or inp.get("notebook_path")))
            if got and got[0]:
                out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": got[1]}}
            elif got:
                out = {"systemMessage": got[1],
                       "hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": got[1]}}
    elif mode == "post" and tool == "Bash":
        kind = check_kind(inp.get("command", ""))
        if kind:
            st = load_state(data.get("session_id"))
            st.setdefault("checks", []).append({"t": time.time(), "kind": kind})
            save_state(data.get("session_id"), st)
    elif mode == "start":
        warned = load_state(data.get("session_id")).get("context_warned", 0)
        save_state(data.get("session_id"), {"turn_start": time.time(), "checks": [], "context_warned": warned})
        out = context_warning(data, "UserPromptSubmit")
    elif mode == "stop":
        out = stop(data)
        big = context_warning(data, "Stop")
        if big and out.get("systemMessage"):
            out["systemMessage"] += "\n" + big["systemMessage"]
        elif big:
            out.update(big)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:                                  # never block a tool by failing
        print(json.dumps({"systemMessage": f"ai_guard.py failed ({type(e).__name__}: {e}); nothing was checked."}))
        sys.exit(0)

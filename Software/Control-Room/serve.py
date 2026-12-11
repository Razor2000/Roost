#!/usr/bin/env python3
"""Serve the Control Room locally, for development and for using it on this PC.

    .venv/Scripts/python.exe Software/Control-Room/serve.py        # then open http://127.0.0.1:8770/

Serves the repository read-only, on this PC only (127.0.0.1), because the app reads the
mapping code, robot profiles and move library from their own folders. Opening index.html
straight from disk doesn't work: browsers block those reads from file pages. On a phone, use
the GitHub Pages copy once the repository is public (https is needed for Web Serial and the
camera).

The API: the pages ask it for what a static copy can't do, through the routes under /api/ (the
route tables GET_ROUTES and POST_ROUTES, below). Every route, with what it takes and returns, is
described once, in openapi.json beside this file (OpenAPI 3.1): served at /api/openapi.json, drawn
by api.html (the Control Room's API tab, where the read-only routes can be tried), and checked
against the tables by test_serve.py. In short:
    /api/info, /api/openapi.json          is serve.py here; the API's description
    /api/machine                          this PC and the simulations' speed (machine.py)
    /api/batch...                         the experiments queue (Software/Mapping/batch.py): nothing
                                          runs until POST /api/batch/start
    /api/freshness, /api/batch/rerun...   are the saved results up to date (freshness.py)
    /api/programs...                      a robot's own programs (Software/Programming/programs.py)
    /api/sim/run(s), /api/physics/run     runs recorded to watch (replay.py, physics.py)
    /api/robot, /api/variant...           a robot's project page and its variants (Software/robots.py)
    /api/body                             measured values into its body drawings (Software/body.py)
    /api/command                          a command's bytes for one variant's channels (Software/Links/commands.py; writes nothing)
    /api/addrobot                         a new robot's folder, from the Add a robot page (Software/addrobot.py; ?check=1 writes nothing)
    /api/addaddon...                      a new add-on's folder, from the Add an add-on page (Software/addaddon.py; ?check=1 writes nothing)
    /api/roost                            what the Roost shows, over the folders (Software/roost.py)
    /api/checks...                        a robot's checks (Software/checks.py, proposal 0099): its fast ones run
                                          when its folder changed; the slow ones only queued
    /api/save, /api/player/save           writes (below)

What it writes, and only there: robot profiles and arenas edited in the app (POST /api/save), as
.json files in Software/Mapping/robots/ or arenas/ (or a robot's own folder, where its robot.json
says), after checking they parse, adding a new one to that folder's index.json (the robot list is written again, profiles.py); a robot's wiring
(kind=wiring), to the file its robot.json names (a profile of your own: robots/wiring/),
after the same check as the app's;
a robot's variants (POST /api/variant: a new one or one changed; /api/variant/main), into its
variants file; roost.json (POST /api/roost: a robot or a variant taken out of the Roost or put back,
nothing deleted);
measured or documented values (a part's length, the whole robot's weight) into a robot's body
drawings (POST /api/body, the Measure dialog: only that part's line rewritten, each drawing
checked first, Software/body.py), or a variant's whole drawing (POST /api/body?whole=1, the
drawing's editor, checked with every drawing, its wiring and joint map first);
a new robot's folder (POST /api/addrobot, the Add a robot page: Software/addrobot.py, which never
overwrites a file and refuses the whole robot before writing anything);
a new add-on's folder in a robot's Addons/ (POST /api/addaddon, the Add an add-on page: Software/addaddon.py, the same way);
and the simulation player's recordings (POST /api/player/save), .mp4 or .webm into
Media/Video/Simulation/. The experiments and programs routes change the queue, the experiments'
definitions, the programs' templates and their record, each through its own engine's checks.

The simulation player (Software/Simulation/player/sim-player.html) is served too, with what its
overview video needs (read-only: /media/, /overview/; a robot's own files by their path).
"""

import http.server
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.parse

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
KINDS = {"robots": "Software/Mapping/robots", "arenas": "Software/Mapping/arenas"}
MAPPING = os.path.join(REPO, "Software", "Mapping")
VIDEO_DIR = os.path.join(REPO, "Media", "Video", "Simulation")     # where the player's recordings go
# Read-only short names the simulation player's overview video uses
MOUNTS = {"/media/": os.path.join(REPO, "Media"),       # a robot's own files are served by their path (/Humanoid/...)
          "/overview/": os.path.join(REPO, "Mission", "Overview-Video")}


def save_video(name, stream, n, folder=None):
    """Write a recording from the simulation player: only .mp4 or .webm, only into
    Media/Video/Simulation/. Returns its path relative to the repository."""
    folder = folder or VIDEO_DIR
    if not re.fullmatch(r"[\w.-]{1,120}\.(mp4|webm)", name):
        raise ValueError("the name must be <file>.mp4 or .webm")
    if n <= 0 or n > 500 * 1024 * 1024:
        raise ValueError("empty or too large")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path, "wb") as f:
        left = n
        while left:
            chunk = stream.read(min(left, 1 << 20))
            if not chunk:
                break
            f.write(chunk)
            left -= len(chunk)
    return "Media/Video/Simulation/" + name if folder == VIDEO_DIR else path
sys.path.insert(0, MAPPING)
import batch   # noqa: E402  (Software/Mapping/batch.py)
import jsonc   # noqa: E402  (Software/jsonc.py, put on the path by batch: JSON with // comments)
import replay  # noqa: E402  (Software/Mapping/replay.py)
import freshness  # noqa: E402  (Software/Mapping/freshness.py: are the saved results up to date?)
import profiles  # noqa: E402  (Software/Mapping/profiles.py: where each robot's profile is)
import robots as robots_module  # noqa: E402  (Software/robots.py: the robot folders, their stages' checks)
import roost  # noqa: E402  (Software/roost.py: what the Roost shows, over the folders; nothing deleted)
import body as body_module  # noqa: E402  (Software/body.py: a robot's body drawing, its rules)
import addrobot  # noqa: E402  (Software/addrobot.py: a new robot's folder, from its kind's example)
import addaddon  # noqa: E402  (Software/addaddon.py: a new add-on's folder in a robot's Addons/)
sys.path.insert(0, os.path.join(REPO, "Software", "Links"))
import commands  # noqa: E402  (Software/Links/commands.py: every command's bytes, for a variant's channels only)
sys.path.insert(0, os.path.join(REPO, "Software", "Programming"))
import programs  # noqa: E402  (Software/Programming/programs.py)
import machine  # noqa: E402  (machine.py, beside this file: this PC's cores, CPU, memory, GPU, simulation speed)
sys.path.insert(0, os.path.join(REPO, "Software", "Simulation", "physics"))
import weights  # noqa: E402  (Software/Simulation/physics/weights.py: what a variant's add-ons add to, or take off, its model)
import checks as checks_module  # noqa: E402  (Software/checks.py: each robot's checks, proposal 0099)


def programs_post(what, q, body=b""):
    """The Program tab's changes. Returns a message; ValueError for anything not allowed."""
    p = programs.Programs(q.get("robot", [None])[0] or None, q.get("variant", [None])[0] or None)
    name = q.get("program", [""])[0]
    if what == "settings":
        values = json.loads(body.decode("utf-8") or "null")
        if not isinstance(values, dict):
            raise ValueError("expected a JSON object {NAME: number}")
        changed, files = p.set_settings(name, values)
        if not changed:
            return "no settings changed"
        return f"set {', '.join(changed)}; regenerated " + (", ".join(f.rsplit('/', 1)[1] for f in files) or "nothing (same text)")
    if what == "regenerate":
        files = p.regenerate()
        return "regenerated: " + (", ".join(f.rsplit('/', 1)[1] for f in files) if files else "every program was already up to date")
    if what == "mark":
        how = q.get("what", [""])[0]
        p.mark(name, how, q.get("note", [""])[0])
        return f"{name}: recorded as {'downloaded to the robot' if how == 'downloaded' else 'compiled'}"
    if what == "open":
        return p.open_in_tool(name)
    raise ValueError("unknown")

_runner = None                                   # the background "batch.py start", if running
_runner_started = 0.0                            # when it was started (time.time())
_fresh = [0.0, None]                             # freshness.everything(), and when


def fresh(force=False):
    """Whether the saved results are up to date: worked out again at most every 5 s (the page
    asks every second while something runs), or at once after a change from the page."""
    if force or _fresh[1] is None or time.time() - _fresh[0] > 5:
        _fresh[:] = [time.time(), freshness.everything()]
    return _fresh[1]


def batch_state():
    """Everything the Experiments page shows."""
    st = batch.load(batch.STATUS) if os.path.isfile(batch.STATUS) else {}
    if st.get("running") and not runner_alive():
        st["running"] = False                    # it was stopped or crashed: don't show it as running
    # started, but it hasn't written its status yet (a second or two): the page shows "Starting…"
    st["starting"] = runner_alive() and not st.get("running") and not (
        os.path.isfile(batch.STATUS) and os.path.getmtime(batch.STATUS) >= _runner_started)
    st["stop"] = bool(st.get("running")) and batch.stop_requested()
    index = os.path.join(batch.arena_dir(), "index.json")
    arenas = [{"arena": x["arena"], "written": x["written"], "rows": x["rows"]} for x in batch.load(index)] \
        if os.path.isfile(index) else []
    return {"queue": batch.queue(), "status": st, "arenas": arenas, "options": batch.options(),
            "move_checks": batch.move_options(), "freshness": fresh()}


def schedule_move_check(body, note=""):
    """The page's Move check form: {"robot", "moves": [] (every one), "variants": [] (every one)}."""
    spec = json.loads(body)
    if not isinstance(spec, dict):
        raise ValueError("expected a JSON object")
    q = batch.schedule_moves(spec.get("robot"), spec.get("moves") or [], spec.get("variants") or [], note, "you")
    return f"scheduled {q[-1]['experiment']}"


def schedule_options(body, note=""):
    """The page's + New (proposal 0079): just the options, {"arenas", "variants" (each a robot with
    one of its variants, "robonova1/stock"), "modes", "seeds", "max_moves"} (and "whatifs", for an
    API caller: proposal 0091),
    checked (batch.check_spec) and queued with no name. Nothing runs."""
    spec = json.loads(body)
    if not isinstance(spec, dict):
        raise ValueError("expected a JSON object")
    keys = ("arenas", "variants", "whatifs", "modes", "seeds", "max_moves")
    q = batch.schedule_spec({k: spec.get(k) for k in keys}, note, "you")
    return f"scheduled {q[-1]['experiment']} ({q[-1]['runs']} runs)"


def schedule_everything(note=""):
    """+ Everything: every arena and mode, and every robot's every variant, 30 runs each, queued as
    one set of options. Nothing runs."""
    q = batch.schedule_spec(batch.everything_spec(), note or "everything", "you")
    return f"scheduled everything: {q[-1]['experiment']} ({q[-1]['runs']} runs)"


def runner_alive():
    return _runner is not None and _runner.poll() is None


def start_runner():
    global _runner, _runner_started
    if runner_alive():
        return "already running"
    if not batch.queue():
        return "nothing scheduled"
    _runner_started = time.time()
    _runner = subprocess.Popen([sys.executable, "-I", os.path.join(MAPPING, "batch.py"), "start"], cwd=MAPPING,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "started"


def stop_runner(now=False):
    batch.request_stop()                         # batch.py stops after the current experiment
    if now and runner_alive():                   # or at once: the runner and its worker processes
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(_runner.pid)], capture_output=True)
        else:
            _runner.kill()
        batch.request_stop(False)
        batch.status_update(running=False, stopped=time.strftime("%Y-%m-%d %H:%M:%S"))
    return "stopping"


def profile_entries(index, repo=REPO):
    """The robot profiles the index lists, and a test robot a test has registered, by its test profile (proposal 0099:
    the tests open the test robots only)."""
    return list(index["files"]) + [
        {"file": jsonc.load(os.path.join(repo, *f.split("/"), "robot.json"))["test_profile"] + ".json", "robot": f}
        for f in robots_module.test_robots(repo)]


def save_config(kind, name, text, repo=REPO):
    """Write an edited robot profile or arena; returns its path relative to the repository.
    Raises ValueError for anything not allowed."""
    if kind not in KINDS:
        raise ValueError("kind must be robots or arenas")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,60}\.json", name) or name == "index.json":
        raise ValueError("file name: lower-case letters, digits, - and _, ending .json (not index.json)")
    data = jsonc.loads(text)                                  # ValueError if it isn't JSON (// comments allowed)
    if not isinstance(data, dict) or "name" not in data:
        raise ValueError("expected a JSON object with a name")
    folder = os.path.join(repo, KINDS[kind])
    index_path = os.path.join(folder, "index.json")
    index = json.load(open(index_path, encoding="utf-8"))
    entry = next((i for i in (profile_entries(index, repo) if kind == "robots" else index["files"]) if i["file"] == name), None)
    root = os.path.normpath(repo)
    if kind == "robots" and entry:                      # a robot's own profile lives in its folder (its robot.json says where)
        target = profiles.entry_path(entry, root=root)  # ValueError if that's outside the repository
    else:
        target = os.path.normpath(os.path.join(folder, name))
    if os.path.commonpath([target, root]) != root or not target.endswith(".json"):   # never outside the repository
        raise ValueError("not a file this server may write")
    with open(target, "w", encoding="utf-8") as f:
        if jsonc.has_comments(text):                    # written as typed, so its // comments are kept
            f.write(text.replace("\r\n", "\n").rstrip() + "\n")
        else:                                           # no comments: tidied to the project's 2-space style
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if kind == "robots":                                # the robot list is generated: written again from the folders
        profiles.write_index(root)
    else:
        if entry:
            entry["name"] = data["name"]
        else:
            index["files"].append({"file": name, "name": data["name"]})
            index["files"].sort(key=lambda i: i["file"])
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, ensure_ascii=False)
    return os.path.relpath(target, root).replace(os.sep, "/")


def save_stages(robot, text, repo=REPO):
    """Write one variant's notes on the shared stages into a robot's variants file (where its
    robot.json says: "paths": "variants"), edited in the Control Room. Only {"variant", "notes"} is
    taken from the edit (the variant: its main one if left out); the rest of the file and its
    opening // comments are kept. Checked first as check_all.py does (Software/robots.py
    note_problems: real stages, none not for its kind, the status words, robot-tested with a date).
    README.md's robot table is written again (Development/make_robot_table.py), so it stays up to
    date. Returns the path written."""
    root = os.path.normpath(repo)
    if robot not in robots_module.names(root):
        raise ValueError(f"no robot folder called {robot!r}")
    folder = os.path.join(root, *robot.split("/"))
    rbj = jsonc.load(os.path.join(folder, "robot.json"))
    rel = rbj.get("paths", {}).get("variants")
    if not rel:
        raise ValueError(f'{robot}/robot.json names no variants ("paths": "variants")')
    target = os.path.normpath(os.path.join(folder, rel))
    if os.path.commonpath([target, root]) != root or not target.endswith(".json"):
        raise ValueError("not a file this server may write")
    data = json.loads(text)                                   # ValueError if it isn't JSON
    notes = data.get("notes") if isinstance(data, dict) else None
    old = open(target, encoding="utf-8").read()
    whole = jsonc.loads(old)
    variant = (data.get("variant") if isinstance(data, dict) else None) or whole.get("main", "stock")
    if variant not in whole.get("variants", {}):
        raise ValueError(f"{robot} has no variant called {variant!r}")
    errors = robots_module.note_problems(f"{robot} variant {variant}", rbj.get("kind", ""), notes)
    if errors:
        raise ValueError("; ".join(errors))
    whole["variants"][variant]["notes"] = notes
    head = []                                                 # the file's opening // comments, kept as they were
    for line in old.splitlines():
        if not line.startswith("//"):
            break
        head.append(line)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(robots_module.dumps(whole, head))
    readme = os.path.join(root, "README.md")
    if os.path.isfile(readme):                                # the robot table is made from the variants' notes
        sys.path.insert(0, os.path.join(REPO, "Development"))
        import make_robot_table
        text_now = open(readme, encoding="utf-8").read()
        if make_robot_table.START in text_now:
            with open(readme, "w", encoding="utf-8", newline="\n") as f:
                f.write(make_robot_table.updated(text_now))
    return os.path.relpath(target, root).replace(os.sep, "/")


def variant_notes(robot, variant, repo=REPO):
    """A copy of one variant's notes on the stages, as its variants file under `repo` has them now (so one record
    after another builds up, and a test's copy of the project is the one read)."""
    folder = os.path.join(os.path.normpath(repo), *robot.split("/"))
    rel = jsonc.load(os.path.join(folder, "robot.json")).get("paths", {}).get("variants")
    if not rel:
        raise ValueError(f'{robot}/robot.json names no variants ("paths": "variants")')
    whole = jsonc.load(os.path.normpath(os.path.join(folder, rel)))
    if variant not in whole.get("variants", {}):
        raise ValueError(f"{robot} has no variant called {variant!r}")
    return json.loads(json.dumps(whole["variants"][variant].get("notes", {})))


def save_stage_record(robot, variant, text, repo=REPO):
    """One stage record (proposal 0106: the stop tried, the link test) written into a variant's notes on that stage,
    through save_stages (checked as check_all.py does; the rest of the notes kept). The body: {"stage", "key", "value"}.
    Never a status: robot-tested stays the stage's done button."""
    data = json.loads(text)
    if not isinstance(data, dict) or data.get("key") not in robots_module.RECORDS:
        raise ValueError(f"a record is {{stage, key, value}}, key one of {', '.join(robots_module.RECORDS)}")
    bad = robots_module.record_problems(data["key"], data.get("value"))
    if bad:
        raise ValueError("; ".join(bad))
    if robot not in robots_module.names(os.path.normpath(repo)):
        raise ValueError(f"no robot folder called {robot!r}")
    variant = variant or robots_module.robot(robot).main()
    notes = variant_notes(robot, variant, repo)
    notes.setdefault(str(data.get("stage", "")), {})[data["key"]] = data["value"]
    return save_stages(robot, json.dumps({"variant": variant, "notes": notes}), repo)


def mark_stage_done(robot, variant, text, repo=REPO):
    """A stage marks itself robot-tested (proposal 0107, Decision 0054), from what Control recorded on the robot.
    The body: {"stage", "date" (YYYY-MM-DD)}. Only a stage whose list, for a robot that talks back, has the probe's
    rows, on a variant that does talk back, and only when every recorded row of it has a good record
    (Software/robots.py record_good: the stop made every servo limp; nothing missing, failed or unconfirmed).
    Its Sim readiness gate is the page's to check before asking (js/readiness.js; a robot's own checks flag a
    robot-tested stage whose gate isn't met). Written through save_stages; the other notes are kept."""
    data = json.loads(text)
    if not isinstance(data, dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(data.get("date", ""))):
        raise ValueError("a stage is marked with {stage, date (YYYY-MM-DD)}")
    if robot not in robots_module.names(os.path.normpath(repo)):
        raise ValueError(f"no robot folder called {robot!r}")
    st = next((s for s in robots_module.stages() if s["key"] == data.get("stage")), None)
    if st is None:
        raise ValueError(f"no stage called {data.get('stage')!r}")
    keys = [robots_module.RECORD_OF[a["do"]] for a in st.get("actions", []) if a.get("do") in robots_module.RECORD_OF]
    if not any(k in robots_module.PROBE_RECORDS for k in keys):
        raise ValueError(f"stage {st['n']} ({st['name']}) doesn't mark itself: only one the probe records does")
    rb = robots_module.robot(robot)
    variant = variant or rb.main()
    if variant not in rb.variants():
        raise ValueError(f"{robot} has no variant called {variant!r}")
    if not rb.talks_back(variant)[0]:
        raise ValueError(f"{variant} doesn't talk back: its stage is done on film, with its done button")
    notes = variant_notes(robot, variant, repo)
    note = notes.setdefault(st["key"], {})
    short = [k for k in keys if not robots_module.record_good(k, note.get(k))]
    if short:
        raise ValueError(f"not marked: {', '.join(short)} not recorded as done yet")
    note["status"], note["date"] = "robot-tested", data["date"]
    return save_stages(robot, json.dumps({"variant": variant, "notes": notes}), repo)


def post_stage_done(h, q):
    """Mark a stage robot-tested from its records (?robot=...&variant=..., the body: {stage, date})."""
    where = mark_stage_done(q.get("robot", ""), q.get("variant") or None, read_body(h, 2_000).decode("utf-8"))
    print("saved", where, "(a stage marked from its records)", flush=True)
    return 200, {"written": where}


def save_probe_findings(robot, variant, text, repo=REPO):
    """The probe's findings (proposal 0107), written each time one of its buttons finishes on the real robot:
    <the robot's folder>/Media/Probe/<variant>-findings.json, the latest in place of the last (its "saved" says
    when). What the probe's own Save findings downloads, without the snapshots' pictures. Returns the path."""
    root = os.path.normpath(repo)
    if robot not in robots_module.names(root):
        raise ValueError(f"no robot folder called {robot!r}")
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("channels"), list) or not isinstance(data.get("ad"), list):
        raise ValueError("findings are {channels: [...], ad: [...], ...}")
    name = re.sub(r"[^\w-]+", "_", variant or robots_module.robot(robot).main() or "robot").strip("_") or "robot"   # none named: its main one
    folder = os.path.join(root, *robot.split("/"), "Media", "Probe")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, f"{name}-findings.json")
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return os.path.relpath(target, root).replace(os.sep, "/")


def post_probe_findings(h, q):
    """Save the probe's findings for a robot's variant (?robot=...&variant=..., the body: the findings)."""
    where = save_probe_findings(q.get("robot", ""), q.get("variant") or "", read_body(h, 500_000).decode("utf-8"))
    print("saved", where, flush=True)
    return 200, {"written": where}


def post_stage_record(h, q):
    """Save a stage record for a robot's variant (?robot=...&variant=..., the body: {stage, key, value})."""
    where = save_stage_record(q.get("robot", ""), q.get("variant") or None, read_body(h, 20_000).decode("utf-8"))
    print("saved", where, flush=True)
    return 200, {"written": where}


def robot_summary(name, variant=None, repo=REPO):
    """Everything a robot's project page needs, for one variant (Software/robots.py summary):
    its variants with what each redoes, and its steps with their actions (proposal 0047). And the
    Roost's say on it (Software/roost.py, proposal 0052): "removed" (the date it was taken out of the
    Roost, or ""), and on each variant "removed" (the same) and "cant" (why it can't be taken out, or,
    once out, why it can't go back; "" if it can); and for its Variants page, each one's "now" ({n,
    name, status} of its first stage not robot-tested, or None) and "own_tested" (how many stages it's
    robot-tested on itself)."""
    if name not in robots_module.names(os.path.normpath(repo)):
        raise ValueError(f"no robot folder called {name!r}")
    rb = robots_module.robot(name)
    if variant and variant not in rb.variants():
        raise ValueError(f"{name} has no variant called {variant!r}")
    out = rb.summary(variant or None)
    gone, vs = roost.removed_variants(name, repo), rb.variants()
    for vid, v in out["variants"].items():
        at = rb.now(vid)                                      # where each is now, and its own robot-tested notes (the Variants page)
        v["now"] = at and {"n": at["n"], "name": at["name"], "status": at["status"]}
        v["own_tested"] = sum(1 for n in vs[vid].get("notes", {}).values() if n.get("status") == "robot-tested")
        v["removed"] = gone.get(vid, "")
        v["cant"] = roost.why_not_put_back(vs, gone, vid) if v["removed"] else roost.why_not_remove(vs, out["main"], gone, vid)
    out["removed"] = roost.removed_robots(repo).get(name, "")
    out["can_do"] = can_do(rb, out["variant"])
    out["sensors"] = rb.sensors(out["variant"])          # the probe's and the side column's (proposal 0105)
    out["drawn_addons"] = rb.drawn_addons(out["variant"])   # its other add-ons the drawing places (the probe's live view)
    try:                                                  # the model's links this variant hasn't (an add-on with a link of its own,
        out["absent_links"] = list(weights.absent(rb, out["variant"]))   # taken off: the dart launcher's), so the 3D view leaves them out
    except (ValueError, KeyError):
        out["absent_links"] = []
    return out


SENSES = robots_module.SENSES   # what an add-on gives that it senses by (Software/robots.py)
TOLD = {"uart": "its link", "ir": "the IR remote"}


def can_do(rb, variant):
    """What a variant can do (proposal 0080, step E7: the project page's *What it can do* card): what it senses
    ([{give, by, pin, read}]: read is whether its programs can read it, None where its language has no maker), what
    it can be told by and how many commands, and which of its programs it runs ([{name, missing}]). Worked out from
    its add-ons, its ports and its commands list (Software/Programming/robobasic/maker.py), never typed."""
    import addons as addons_module
    cfg = rb.data.get("programming") or {}
    plan = None
    if cfg.get("language") == "robobasic":
        import maker
        try:
            plan = maker.plan(rb, variant)
        except (OSError, ValueError, KeyError):
            plan = None
    read = {(s["addon"], g) for g, srcs in (plan or {}).get("reads", {}).items() for s in srcs}
    senses = []
    for a, s in rb.fitted(variant):
        im = addons_module.impact(a, s)
        for g in im["gives"]:
            if g in SENSES:
                senses.append({"give": g, "by": a.get("name", a["id"]), "pin": (im.get("pins") or [None])[0],
                               "read": None if plan is None else (a["id"], g) in read})
    told, commands = [], 0
    if plan is not None:
        told = [TOLD.get(h, h) for h in plan["hears"]]
        cmds = maker.commands(rb)
        commands = sum(1 for c in cmds.values()      # those it can be given: by letter on its link, by key on its remote
                       if ("letter" in c and "uart" in plan["hears"]) or ("ir" in c and "ir" in plan["hears"]))
    elif rb.talks(variant)["how"] == "live":
        told = ["its link"]
    progs = []
    if cfg.get("language") == "robobasic":
        try:
            ov = programs.Programs(rb.name, variant).overview()
            progs = [{"name": p["name"], "missing": p.get("missing", [])} for p in ov["programs"]]
        except (OSError, ValueError, KeyError):
            progs = []
    return {"senses": senses, "told_by": told, "commands": commands, "programs": progs,
            "left_out": (plan or {}).get("left_out", [])}


def gamepad_problems(b):
    """What's wrong with a pad's choices (proposal 0100): up, down, left, right and each button a move's letter (or
    ""), allOff a button number that is given nothing else (Hazard Log M5: it is always ALL OFF)."""
    if not isinstance(b, dict):
        return ["a pad's choices are {up, down, left, right, buttons, allOff}"]
    out = [f"{k}: a move's letter, or nothing" for k in ("up", "down", "left", "right") if not isinstance(b.get(k, ""), str)]
    btn = b.get("buttons", {})
    if not isinstance(btn, dict) or not all(isinstance(k, str) and k.isdigit() and isinstance(v, str) for k, v in btn.items()):
        out.append("buttons: a button's number -> a move's letter")
    off = b.get("allOff")
    if not isinstance(off, int) or isinstance(off, bool) or off < 0:
        out.append("allOff: the number of the button that is ALL OFF")
    elif isinstance(btn, dict) and btn.get(str(off)):
        out.append(f"button {off} is ALL OFF and can't also be a move")
    return out


def _gamepad_path(robot, repo=REPO):
    """The robot's gamepad file, as its robot.json's "paths" names it (absolute), or "" if it names none."""
    if robot not in robots_module.names(repo):
        raise ValueError(f"no robot folder called {robot!r}")
    rbj = jsonc.loads(open(os.path.join(repo, robot, "robot.json"), encoding="utf-8").read())
    rel = (rbj.get("paths") or {}).get("gamepad")
    return os.path.join(repo, robot, rel) if rel else ""


def gamepad(robot, repo=REPO):
    """A robot's gamepad choices (proposal 0100): {"file": its path from robot.json ("" if it names none), "pads": {...}}."""
    path = _gamepad_path(robot, repo)
    if not path:
        return {"file": "", "pads": {}}
    data = json.loads(open(path, encoding="utf-8").read()) if os.path.exists(path) else {"pads": {}}
    return {"file": os.path.relpath(path, repo).replace(os.sep, "/"), "pads": data.get("pads", {})}


def save_gamepad(robot, pad, text, repo=REPO):
    """One pad's choices saved in the robot's gamepad file (the one its robot.json names), checked first."""
    b = json.loads(text)
    errors = gamepad_problems(b)
    if errors:
        raise ValueError("; ".join(errors))
    if not pad or len(pad) > 200:
        raise ValueError("which pad: the name the browser gives it, or \"any\"")
    path = _gamepad_path(robot, repo)
    if not path:
        raise ValueError(f"{robot}/robot.json names no gamepad file (\"paths\": \"gamepad\")")
    data = json.loads(open(path, encoding="utf-8").read()) if os.path.exists(path) else {}
    keep = {k: b[k] for k in ("up", "down", "left", "right", "buttons", "allOff") if k in b}
    data.setdefault("pads", {})[pad] = keep
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    return os.path.relpath(path, repo).replace(os.sep, "/")


def post_gamepad(h, q):
    """Save one pad's choices for a robot (?robot=...&pad=..., the body: {up, down, left, right, buttons, allOff})."""
    where = save_gamepad(q.get("robot", ""), q.get("pad", ""), read_body(h, 20_000).decode("utf-8"))
    print("saved", where, flush=True)
    return 200, {"written": where}


def robot_addons(name):
    """Every add-on a robot can be fitted with (Software/robots.py addons: the generic ones, then its
    own real parts), each as its file says, for its project page's new-variant dialog."""
    if name not in robots_module.names():
        raise ValueError(f"no robot folder called {name!r}")
    return [{k: v for k, v in a.items() if not k.startswith("_")} for a in robots_module.robot(name).addons().values()]


def _variants_target(robot, repo):
    """A robot's variants file: (the Robot, its path, its text, its data). For a test's copy of the
    repository, a Robot read from there."""
    root = os.path.normpath(repo)
    if robot not in robots_module.names(root):
        raise ValueError(f"no robot folder called {robot!r}")
    rb = robots_module.Robot(robot) if root == os.path.normpath(REPO) else None
    if rb is None:                                            # a test's copy of the repository
        rb = robots_module.Robot.__new__(robots_module.Robot)
        rb.name, rb.dir = robot, os.path.join(root, *robot.split("/"))
        rb.data = jsonc.load(os.path.join(rb.dir, "robot.json"))
    target = rb.path("variants")
    old = open(target, encoding="utf-8").read()
    return rb, target, old, jsonc.loads(old)


def _write_variants(target, old, whole, repo):
    """Write a variants file again, its opening // comments kept; returns its path in the repository."""
    head = []
    for line in old.splitlines():
        if not line.startswith("//"):
            break
        head.append(line)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(robots_module.dumps(whole, head))
    return os.path.relpath(target, os.path.normpath(repo)).replace(os.sep, "/")


# What the Measure dialog writes (proposals 0059 and 0061): a part's length and zero, the whole robot's
# weight, overall size and power (the power ramp's results); and stage 2's sign-off of the drawing,
# "channels" (the project page's checklist), which is only ever measured and has no value of its own:
# its source says how and when ("probe, 2026-11-27").
MEASURABLE = {"length_mm": "a part", "zero": "a part", "mass_g": "the whole robot", "size_mm": "the whole robot",
              "power": "the whole robot", "channels": "the whole robot"}
WHOLE = tuple(f for f, who in MEASURABLE.items() if who == "the whole robot")
POWER_KEYS = ("hold_a", "max_a", "max_step", "volts_at_max")


def _num_ok(x):
    """A number above 0 (and below 100,000), not a bool."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < x <= 100_000


def _value_problem(field, value, who):
    """What's wrong with a value the Measure dialog sends for one field ("" if nothing)."""
    if field == "channels":
        return "" if value is True else f"{who}: the sign-off's value is true (its source says how and when)"
    if field == "size_mm":
        return "" if isinstance(value, list) and len(value) == 3 and all(_num_ok(x) for x in value) \
            else f"{who}: its overall size is [height, width, depth], three numbers above 0 (mm)"
    if field == "power":
        if not isinstance(value, dict) or any(k not in value for k in POWER_KEYS):
            return f"{who}: its power needs {', '.join(POWER_KEYS)}"
        if not all(_num_ok(value[k]) for k in POWER_KEYS) or not isinstance(value["max_step"], int):
            return f"{who}: its power's numbers are above 0, and max_step a whole number"
        return ""
    return "" if _num_ok(value) else f"{who}: {value!r} isn't a number above 0"


def _whole_line(doc):
    """The one line a drawing keeps the whole robot's values on: each WHOLE field it has, then its
    "measured" and "documented" maps (which also hold the stage 2 sign-off, "channels"), so the two
    maps are never typed twice."""
    keys = [k for k in WHOLE if k in doc] + [k for k in body_module.SOURCED if doc.get(k)]
    return "  " + ", ".join(f"{json.dumps(k)}: {json.dumps(doc[k], ensure_ascii=False)}" for k in keys) + ","


def _drawing_path(rb, whole, vid):
    """A variant's body drawing, as Software/body.py's load() finds it: stock's is robot.json's
    "paths": "body", any other's its "body" in variants.json (a full copy, Decision 0039)."""
    if vid != "stock":
        if vid not in whole["variants"]:
            raise ValueError(f"{rb.name} has no variant called {vid!r}")
        rel = whole["variants"][vid].get("body")
        if not rel:
            raise ValueError(f"{whole['variants'][vid].get('name', vid)} has no body drawing of its own")
        return os.path.normpath(os.path.join(rb.dir, rel))
    if not rb.has("body"):
        raise ValueError(f"{rb.name} has no body drawing")
    return rb.path("body")


def _sourced(obj, field, how, source):
    """obj with its "measured" or "documented" {field: source} set, the other's entry for the field
    dropped (a new value comes from one place); a new one placed just after the field."""
    out = {}
    for k, v in obj.items():
        if k in body_module.SOURCED:
            v = {f: s for f, s in v.items() if f != field}
            if k == how:
                v[field] = source
            if not v:
                continue
        out[k] = v
        if k == field and how not in obj:
            out[how] = {field: source}
    return out


def save_body(robot, text, repo=REPO, dry=False):
    """Measured or documented values into a robot's body drawings (the Measure dialog, proposal
    0059, and 0061's fields). The body: {"changes": [{"variants": [ids], "part": a part's name (none
    for the whole robot's), "field": one of MEASURABLE, "value": a number above 0 (size_mm three,
    power {hold_a, max_a, max_step, volts_at_max}), "how": "measured" or "documented", "source":
    where it came from}]}. Each drawing is a typed file, one part to a line: only that part's line
    (or the whole robot's line, _whole_line) is rewritten, the rest kept as it is.
    Each drawing is checked as check_all.py does (Software/body.py problems) before anything is
    written; then, unless dry, written. Returns each change with its old value, and the files written."""
    rb, _, _, whole = _variants_target(robot, repo)
    asked = json.loads(text)
    changes = asked.get("changes") if isinstance(asked, dict) else None
    if not isinstance(changes, list) or not changes:
        raise ValueError('send {"changes": [{variants, part, field, value, how, source}]}')
    files, ends, shown = {}, {}, []                           # path -> its lines, as they'll be written; its line ending
    for c in changes:
        field, how, value = c.get("field"), c.get("how"), c.get("value")
        source, part = str(c.get("source") or "").strip(), c.get("part") or None
        if field not in MEASURABLE:
            raise ValueError(f"only {', '.join(MEASURABLE)} can be measured here, not {field!r}")
        if how not in body_module.SOURCED:
            raise ValueError(f"how it was got: {' or '.join(body_module.SOURCED)}, not {how!r}")
        problem = _value_problem(field, value, part or "the whole robot")
        if problem:
            raise ValueError(problem)
        if not source:
            raise ValueError(f"{part or 'the whole robot'}: say where the value came from (a ruler, the manual's page)")
        if (field in WHOLE) != (part is None):
            raise ValueError(f"{', '.join(WHOLE)} are the whole robot's (no part); length_mm and zero are a part's")
        for vid in c.get("variants") or ["stock"]:
            path = _drawing_path(rb, whole, vid)
            if path not in files:
                with open(path, encoding="utf-8", newline="") as f:
                    raw = f.read()
                ends[path] = "\r\n" if "\r\n" in raw else "\n"
                files[path] = raw.replace("\r\n", "\n").split("\n")
            lines = files[path]
            if part is not None:
                start = f"{json.dumps(part, ensure_ascii=False)}: {{"
                at = [i for i, line in enumerate(lines) if line.strip().startswith(start)]
                if len(at) != 1:
                    raise ValueError(f"{os.path.basename(path)}: no line of its own for {part!r} (it's typed one part to a line)")
                line = lines[at[0]]
                indent, rest = line[:len(line) - len(line.lstrip())], line.strip()[len(start) - 1:]
                comma = rest.endswith(",")
                obj = json.loads(rest[:-1] if comma else rest)
                old = obj.get(field)
                obj = _sourced({**obj, field: value}, field, how, source)
                lines[at[0]] = f"{indent}{json.dumps(part, ensure_ascii=False)}: {json.dumps(obj, ensure_ascii=False)}{',' if comma else ''}"
            else:
                # the whole robot's values, and where each came from, on one line (_whole_line): the
                # lines they were on are taken out, and the one line put where the first was
                doc = json.loads("\n".join(lines))
                old = (doc.get("measured") or {}).get("channels") if field == "channels" else doc.get(field)
                if field == "channels":                  # the sign-off: a source, no value
                    if how != "measured":
                        raise ValueError("the drawing's sign-off is measured (the probe, or the show-me film), never from a document")
                else:
                    doc[field] = value
                for k in body_module.SOURCED:
                    m = {f: x for f, x in (doc.get(k) or {}).items() if f != field}
                    if k == how:
                        m[field] = source
                    doc[k] = m
                heads = tuple(f'  {json.dumps(k)}: ' for k in WHOLE + body_module.SOURCED)
                at = [i for i, line in enumerate(lines) if line.startswith(heads)]
                if at:
                    for i in reversed(at):
                        del lines[i]
                    lines.insert(at[0], _whole_line(doc))
                else:
                    about = [i for i, line in enumerate(lines) if line.startswith('  "about": ')]
                    if not about or not lines[about[0]].endswith(","):
                        raise ValueError(f"{os.path.basename(path)}: no \"about\" line to put the whole robot's values after")
                    lines.insert(about[0] + 1, _whole_line(doc))
            shown.append({"variant": vid, "file": os.path.relpath(path, os.path.normpath(repo)).replace(os.sep, "/"),
                          "part": part, "field": field, "old": old, "new": value, "how": how, "source": source})
    for path, lines in files.items():
        try:
            b = json.loads("\n".join(lines))
        except ValueError as e:
            raise ValueError(f"{os.path.basename(path)} wouldn't be JSON any more ({e}): nothing written") from e
        bad = body_module.problems(b, os.path.basename(path), rb.data.get("kind"),
                                   servo_values=(rb.data.get("servo") or {}).get("values"))
        if bad:
            raise ValueError("; ".join(bad) + ": nothing written")
    written = []
    if not dry:
        for path, lines in files.items():
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(ends[path].join(lines))
            written.append(os.path.relpath(path, os.path.normpath(repo)).replace(os.sep, "/"))
    return {"changes": shown, "written": written}


def get_body(h, q):
    """A variant's drawing, for the pages (?robot=...&variant=..., its main one if left out): its own file, or
    composed from the drawing it was made from and its add-ons' parts (Software/body.py drawing(), proposal
    0049), which a page can't work out alone. {"robot", "variant", "own", "drawing"} (drawing null: none)."""
    rb, _, _, whole = _variants_target(q.get("robot", ""), REPO)
    vid = q.get("variant") or whole.get("main") or "stock"
    if vid not in whole["variants"]:
        raise ValueError(f"{rb.name} has no variant called {vid!r}")
    return 200, {"robot": rb.name, "variant": vid, "own": body_module.own_drawing(rb, vid), "drawing": body_module.drawing(rb, vid)}


def variant_fit(robot, variant=None, addons=None, repo=REPO):
    """Whether a variant's add-ons fit (proposal 0087, step D1; Software/robots.py fit()): the variant's own
    add-ons, or, when addons is given ([{"addon", "settings"}]: as they would be, so the variant dialog can ask
    before saving), those in their place; nothing is written. Returns {"robot", "variant", "used", "have",
    "problems", "warnings", "redo" ("all" | "some"), "redo_stages", "why"}: the budget as fit() gives it, and
    what the variant would redo against the one it was made from (as the summary says)."""
    rb, _, _, whole = _variants_target(robot, repo)
    vid = variant or whole.get("main") or "stock"
    if vid not in whole["variants"]:
        raise ValueError(f"{robot} has no variant called {vid!r}")
    if addons is not None:
        if not isinstance(addons, list):
            raise ValueError('addons: a list of {"addon", "settings"}')
        fits = _fits({"addons": addons})
        known = rb.addons()
        for f in fits:
            if f["addon"] not in known:
                raise ValueError(f"{robot} has no add-on called {f['addon']!r}")
        whole["variants"][vid] = {**whole["variants"][vid], "addons": fits}
        rb = rb.with_file(whole)
    how, keys, why = rb.redo(vid)
    return {"robot": robot, "variant": vid, **rb.fit(vid),
            "redo": how, "redo_stages": keys, "why": why}


def get_variant_fit(h, q):
    """GET /api/variant/fit?robot=...&variant=... (its main one if left out)&addons=[...] (JSON: the add-ons as they
    would be; the variant's own if left out): variant_fit()."""
    try:
        addons = json.loads(q["addons"]) if q.get("addons") else None
    except ValueError as e:
        raise ValueError('addons: JSON, a list of {"addon", "settings"}') from e
    return 200, variant_fit(q.get("robot", ""), q.get("variant") or None, addons)


def save_drawing(robot, text, repo=REPO, dry=False):
    """A variant's whole body drawing, changed on the Add a robot page's editor for a robot already here
    (proposal 0049, part 4). The body: {"variant": its id (stock if left out), "drawing": the whole
    body.json}. Checked as check_all.py checks every drawing (Software/body.py robot_problems: sound, only
    its add-ons' parts beyond stock's, the main variant's giving its wiring.json and joint map exactly)
    before anything is written; then, unless dry, written one part to a line (body.dumps). Returns
    {"variant", "file", "added", "changed": {part: [fields]}, "gone", "written"}."""
    rb, _, _, whole = _variants_target(robot, repo)
    asked = json.loads(text)
    if not isinstance(asked, dict) or not isinstance(asked.get("drawing"), dict):
        raise ValueError('send {"variant": its id, "drawing": the whole body.json}')
    vid, new = asked.get("variant") or "stock", asked["drawing"]
    path = _drawing_path(rb, whole, vid)
    with open(path, encoding="utf-8", newline="") as f:
        raw = f.read()
    old = json.loads(raw)
    bad, _ = body_module.robot_problems(rb, {vid: new}, wiring_too=False)   # its wiring.json is made from it after
    if bad:
        raise ValueError("; ".join(bad) + ": nothing written")
    op, np = old.get("parts") or {}, new.get("parts") or {}
    changed = {n: sorted(k for k in set(p) | set(op[n]) if p.get(k) != op[n].get(k)) for n, p in np.items() if n in op and p != op[n]}
    out = {"variant": vid, "file": os.path.relpath(path, os.path.normpath(repo)).replace(os.sep, "/"),
           "added": [n for n in np if n not in op], "changed": changed, "gone": [n for n in op if n not in np],
           "others": sorted(k for k in set(new) | set(old) if k != "parts" and new.get(k) != old.get(k)), "written": []}
    if not dry:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(body_module.dumps(new).replace("\n", "\r\n" if "\r\n" in raw else "\n"))
        out["written"] = [out["file"]]
        if rb.has("wiring") and vid == body_module.wiring_source(rb):     # wiring.json is made from this drawing (proposal 0105)
            target = os.path.join(os.path.normpath(repo), *robot.split("/"), *rb.data["paths"]["wiring"].split("/"))
            with open(target, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(body_module.wiring_doc(new, os.path.basename(path)), indent=2, ensure_ascii=False) + "\n")
            out["written"].append(os.path.relpath(target, os.path.normpath(repo)).replace(os.sep, "/"))
    return out


def _fits(new):
    """A variant's add-ons as sent: [{"addon", "settings"}] (settings left out when empty)."""
    return [{"addon": a["addon"], **({"settings": a["settings"]} if a.get("settings") else {})}
            for a in new.get("addons", []) if isinstance(a, dict) and a.get("addon")]


def save_variant(robot, text, repo=REPO, dry=False, edit=None):
    """A new variant, made from one the robot has (proposal 0048): {"id", "name", "from", "addons":
    [{"addon", "settings"}], "about"}; or, with edit (a variant's id, proposal 0052), that variant
    changed: its name, about and add-ons from the body, its id, what it was made from and its notes
    kept. Stock can change its add-ons too (proposal 0087; the dialog warns what goes out of date). Checked with the whole file
    as check_all.py does (Software/robots.py problems: the add-ons there, fitting it and its ports,
    settings in range); then, unless dry, written into its variants file (other variants and its
    opening comments kept). Returns the variant as its project page shows it (what it redoes, and
    why), and where it was written."""
    rb, target, old, whole = _variants_target(robot, repo)
    new = json.loads(text)
    if not isinstance(new, dict):
        raise ValueError("a variant is {id, name, from, addons}")
    if edit:
        vid = edit
        if vid not in whole["variants"]:
            raise ValueError(f"{robot} has no variant called {vid!r}")
        was = whole["variants"][vid]
        v = dict(was)
        if "name" in new:
            v["name"] = str(new.get("name") or vid)
        if "about" in new:
            if new.get("about"):
                v["about"] = str(new["about"])
            else:
                v.pop("about", None)
        if "sign" in new:                               # how it shows its steps, where it has two (proposal 0080, D5)
            if new.get("sign"):
                v["sign"] = str(new["sign"])
            else:
                v.pop("sign", None)
        if "addons" in new:
            fits = _fits(new)
            v["addons"] = fits                          # Stock can change its add-ons too (proposal 0087; 0080's D3):
                                                        # the dialog warns what goes out of date and queues it again
        order = [k for k in robots_module.VARIANT_KEYS if k in v]
        v = {k: v[k] for k in order + [k for k in v if k not in order]}
    else:
        vid, base = str(new.get("id", "")), new.get("from")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", vid):
            raise ValueError("its id: lower case letters, digits and dashes (sonar-front)")
        if vid in whole["variants"]:
            raise ValueError(f"{robot} already has a variant called {vid!r}")
        if base not in whole["variants"]:
            raise ValueError(f"made from {base!r}, which isn't one of its variants")
        v = {"name": str(new.get("name") or vid), "from": base}
        if new.get("about"):
            v["about"] = str(new["about"])
        v["addons"] = _fits(new)
        v["notes"] = {}
    whole["variants"][vid] = v
    tried = rb.with_file(whole)
    errors = [p for p in robots_module.problems(tried) if f"variant {vid}" in p or not p.startswith(f"{robot} variant ")]
    if errors:
        raise ValueError("; ".join(errors))
    shown = tried.summary(vid)
    if dry:
        return {"variant": shown["variants"][vid], "written": ""}
    return {"variant": shown["variants"][vid], "written": _write_variants(target, old, whole, repo)}


def set_main(robot, vid, repo=REPO):
    """Make one of a robot's variants its main one (the one the Roost shows, proposal 0052): written
    into its variants file. Not one taken out of the Roost. Returns where it was written."""
    _, target, old, whole = _variants_target(robot, repo)
    if vid not in whole["variants"]:
        raise ValueError(f"{robot} has no variant called {vid!r}")
    if vid in roost.removed_variants(robot, os.path.normpath(repo)):
        raise ValueError(f"{whole['variants'][vid].get('name', vid)} is out of the Roost: put it back first")
    whole["main"] = vid
    return _write_variants(target, old, whole, repo)


def roost_post(body, repo=REPO):
    """Take a robot, or one of its variants, out of the Roost or put it back (Software/roost.py):
    {"robot", "variant" (left out for the robot itself), "removed": true | false}. Nothing is deleted:
    roost.json lists what's out. Returns where it was written."""
    if not isinstance(body, dict) or not isinstance(body.get("removed"), bool):
        raise ValueError('the body is {"robot", "variant" (optional), "removed": true or false}')
    root = os.path.normpath(repo)
    if body.get("variant"):
        return roost.set_variant(str(body.get("robot", "")), str(body["variant"]), body["removed"], root)
    return roost.set_robot(str(body.get("robot", "")), body["removed"], root)


def check_wiring(data, channels=32, ports=16):
    """Problems with a robot's wiring (Software/Control-Room/Robot-Probe/outlines.js checkWiring, the same rules)."""
    if not isinstance(data, dict):
        return ['wiring should be {"servos": {...}, "sensors": {...}}']
    errors = []
    for key, top, what in (("servos", channels, "channel"), ("sensors", ports, "AD port")):
        m = data.get(key, {})
        if not isinstance(m, dict):
            errors.append(f"{key} should be {{part: number}}")
            continue
        seen = {}
        for part, v in m.items():
            if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v < top:
                errors.append(f"{part}: {what} should be 0 to {top - 1}")
            elif v in seen:
                errors.append(f"{what} {v} is used twice ({seen[v]} and {part})")
            else:
                seen[v] = part
    return errors


def _wiring_into_drawing(robot, data, root):
    """A robot's wiring saved into the drawing its wiring.json is made from (proposal 0105: the main variant's own
    drawing, else stock's): each named part's channel or port set, a part left out of the wiring unwired; every
    other field and line of the drawing kept (it's typed one part to a line). Checked as check_all.py checks a
    drawing before anything is written; then the drawing, and its wiring.json made again. Returns the wiring
    file's path, relative to the repository."""
    folder = os.path.join(root, *robot.split("/"))
    rbj = jsonc.load(os.path.join(folder, "robot.json"))
    paths = rbj.get("paths", {})
    if not paths.get("wiring"):
        raise ValueError(f'{robot}/robot.json names no wiring file: add "wiring" to its "paths" first')
    if not paths.get("body"):
        raise ValueError(f"{robot} has no body drawing to save its wiring into: draw it first (Add a robot's drawing)")
    vs = jsonc.load(os.path.join(folder, paths["variants"])) if paths.get("variants") else {}
    main = vs.get("main", "stock")
    rel = (vs.get("variants", {}).get(main) or {}).get("body") if main != "stock" else None
    rel = rel or paths["body"]
    path = os.path.normpath(os.path.join(folder, rel))
    raw = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    b = json.loads(raw)
    parts = b.get("parts", {})
    for key in ("servos", "sensors"):
        missing = [n for n in (data.get(key) or {}) if n not in parts]
        if missing:
            raise ValueError(f"not on {rel}: {', '.join(missing)} (put a part on the drawing before wiring it)")
    lines = raw.split(nl)
    for name, p in parts.items():
        q = dict(p)
        for key, field in (("servos", "channel"), ("sensors", "port")):
            if name in (data.get(key) or {}):
                q[field] = data[key][name]
            elif q.get(field) is not None:
                q[field] = None                       # unwired: not known yet (the probe finds it)
        if q == p:
            continue
        start = json.dumps(name, ensure_ascii=False) + ": {"
        at = [i for i, line in enumerate(lines) if line.strip().startswith(start)]
        if len(at) != 1:
            raise ValueError(f"{rel}: no line of its own for {name!r} (it's typed one part to a line)")
        line = lines[at[0]]
        indent, comma = line[:len(line) - len(line.lstrip())], line.rstrip().endswith(",")
        lines[at[0]] = f"{indent}{start[:-1]}{json.dumps(q, ensure_ascii=False)}{',' if comma else ''}"
        parts[name] = q
    text = nl.join(lines)
    if json.loads(text) != b:
        raise ValueError(f"{rel}: couldn't rewrite it line by line")
    bad = body_module.problems(b, f"{robot} {rel}", rbj.get("kind"), servo_values=(rbj.get("servo") or {}).get("values"),
                               mounts=rbj.get("mounts"))
    if bad:
        raise ValueError("; ".join(bad))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    target = os.path.normpath(os.path.join(folder, paths["wiring"]))
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(body_module.wiring_doc(b, rel), indent=2, ensure_ascii=False) + "\n")
    return os.path.relpath(target, root).replace(os.sep, "/")


def save_wiring(profile, text, repo=REPO):
    """Save a robot's wiring (which channel and AD port each part is on) for the robot profile `profile` (a file in
    robots/index.json). A robot with a folder: into the drawing its wiring.json is made from, then wiring.json made
    again (proposal 0105, _wiring_into_drawing); robot.json itself is never rewritten (it's typed by hand, with
    comments), so a robot that names no wiring file is refused until it's named there. A profile of your own (in
    robots/, no folder, no drawing): to wiring/<profile> there, and the robot list is written again. Returns the
    wiring file's path relative to the repository."""
    data = json.loads(text)                                   # ValueError if it isn't JSON
    errors = check_wiring(data)
    if errors:
        raise ValueError("; ".join(errors))
    folder = os.path.join(repo, KINDS["robots"])
    index_path = os.path.join(folder, "index.json")
    index = json.load(open(index_path, encoding="utf-8"))
    entry = next((i for i in profile_entries(index, repo) if i["file"] == profile), None)
    if entry is None:
        raise ValueError(f"no robot profile {profile!r} in the project (save the profile first)")
    root = os.path.normpath(repo)
    if entry.get("robot"):
        return _wiring_into_drawing(entry["robot"], data, root)
    rel = "wiring/" + profile                                 # a profile of your own, kept in robots/
    target = os.path.normpath(os.path.join(folder, rel))
    if os.path.commonpath([target, root]) != root or not target.endswith(".json"):
        raise ValueError("not a file this server may write")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if rel:                                                   # the generated list names it now
        profiles.write_index(root)
    return os.path.relpath(target, root).replace(os.sep, "/")


# ------------------------------------------------------------------ the API: every route, in two tables
#
# Each route is a small function that gets the request (`h`, the Handler below) and its query
# (`q`: each ?name=value, the first value of each) and returns (status code, reply). A reply that's
# a dict or list is sent as JSON; a str as plain text. Raising ValueError means the request was
# wrong: 400, with the message as the reply (JSON {"error": ...} or text, like the route's own replies).
#
# The API's description, openapi.json beside this file, lists exactly these routes (test_serve.py
# checks both ways), with what each one takes and returns. It's served at /api/openapi.json and
# drawn as a page by api.html (the Control Room's API tab). Add a route here and there together.

API_SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "openapi.json")


def read_body(h, limit, required=True):
    """The request's body (bytes), at most `limit` bytes; ValueError if it's empty (when required) or too large."""
    n = int(h.headers.get("Content-Length", 0))
    if (required and n <= 0) or n > limit:
        raise ValueError("empty or too large")
    return h.rfile.read(n) if n > 0 else b""


def run_args(q):
    """The arena, robot, variant and mode that pick one row of an experiment (the replays' shared query)."""
    return q.get("arena", ""), q.get("robot", ""), q.get("variant", ""), q.get("mode", "map")


def get_batch_result(h, q):
    name = q.get("name", "")
    path = os.path.join(batch.RESULTS, name + ".json")
    if name not in batch.experiments() or not os.path.isfile(path):
        return 404, {"error": "no results for " + name}
    return 200, batch.load(path)


def get_physics_run(h, q):
    try:
        return 200, batch.physics_replay(q.get("robot", ""), q.get("move", ""), q.get("variant", ""))
    except (RuntimeError, OSError) as e:           # MuJoCo missing, or the simulation itself failed
        return 500, {"error": str(e)}


# ---------------------------------------------------------------- a robot's checks (proposal 0099)
_checks_lock = threading.Lock()                  # one run of a robot's checks at a time (the page asks for each)
_saved = {}                                      # robot -> what the app last saved of it, for the record's "change"
SAVE_WORDS = {"/api/save": "its {kind}", "/api/variant": "a variant", "/api/variant/main": "its main variant",
              "/api/body": "its body drawing", "/api/gamepad": "its gamepad", "/api/stage-record": "a stage's record", "/api/stage-done": "a stage marked from its records", "/api/probe-findings": "the probe's findings", "/api/programs/settings": "a program's settings",
              "/api/programs/regenerate": "its programs, made again", "/api/roost": "the Roost"}


def note_save(path, q):
    """After a save in the app, note what was saved of which robot: its fast checks run on the page's next ask (the
    folder changed), and the record says this was the change if one starts failing (answer 5)."""
    robot = q.get("robot") or (q.get("file") if q.get("kind") in ("stages", "wiring") else None)
    if path in SAVE_WORDS and robot and robot in robots_module.names():
        what = SAVE_WORDS[path].format(kind=q.get("kind", "file"))
        _saved[robot] = what + (f" ({q['edit']})" if q.get("edit") else f" ({q['variant']})" if q.get("variant") else "")


def get_checks(h, q):
    """A robot's checks: run first if a file in its folder changed since they last ran (or run=1)."""
    robot = q.get("robot", "")
    if robot not in robots_module.names():
        raise ValueError(f"no robot called {robot!r}")
    with _checks_lock:
        if q.get("run") == "1" or checks_module.changed_since(robot):
            return 200, checks_module.run(robot, because=_saved.pop(robot, None))
        return 200, checks_module.state(robot)


def get_checks_all(h, q):
    """Every robot's checks from their records, nothing run (the Roost's marks)."""
    out = []
    for n in robots_module.names():
        try:
            st = checks_module.state(n)
        except (OSError, ValueError, KeyError):
            continue
        out.append({"robot": n, "summary": st["summary"], "impact": st["impact"], "ran": st["ran"], "stale": st["stale"]})
    return 200, {"robots": out}


def get_greyed(h, q):
    """The stages each robot's main variant can't do (proposal 0093), for the Home tab's boxes: {robot: {stage key:
    what it needs}}. A robot that can't be read is left out (the Home tab then counts every stage for it)."""
    out = {}
    for n in robots_module.names():
        try:
            out[n] = {st["key"]: st["cant"] for st in robots_module.Robot(n).stages() if st.get("cant")}
        except (OSError, ValueError, KeyError):
            continue
    return 200, out


def post_checks_queue(h, q):
    """Its slow checks (or one: id) onto the Experiments queue; nothing runs until Start (Decision 0019)."""
    robot = q.get("robot", "")
    if robot not in robots_module.names():
        raise ValueError(f"no robot called {robot!r}")
    done = checks_module.queue_slow(robot, only=[q["id"]] if q.get("id") else None, by="you")
    return 200, {"ok": f"queued {len(done)} slow check{'s' if len(done) != 1 else ''}" if done else "already queued",
                 **checks_module.state(robot)}


def get_openapi(h, q):
    with open(API_SPEC, encoding="utf-8") as f:
        return 200, json.load(f)


GET_ROUTES = {
    "/api/info": lambda h, q: (200, {"save": True, "server": "serve.py"}),   # can this copy write to the project?
    "/api/openapi.json": get_openapi,
    "/api/addaddon/starts": lambda h, q: (200, addaddon.starts()),
    "/api/machine": lambda h, q: (200, machine.snapshot(alive=runner_alive() or None)),
    "/api/batch": lambda h, q: (200, batch_state()),
    "/api/batch/result": get_batch_result,
    "/api/freshness": lambda h, q: (200, fresh(force=q.get("force") == "1")),
    "/api/programs": lambda h, q: (200, programs.Programs(q.get("robot") or None, q.get("variant") or None).overview()),
    "/api/sim/run": lambda h, q: (200, replay.replay(*run_args(q), int(q.get("seed", "1")), int(q.get("max_moves", "800")))),
    "/api/sim/runs": lambda h, q: (200, replay.many(*run_args(q), q.get("seeds", "1-30"), int(q.get("max_moves", "800")))),
    "/api/physics/run": get_physics_run,
    "/api/robot": lambda h, q: (200, robot_summary(q.get("name", ""), q.get("variant") or None)),
    "/api/robot/addons": lambda h, q: (200, robot_addons(q.get("name", ""))),
    "/api/gamepad": lambda h, q: (200, gamepad(q.get("robot", ""))),
    "/api/roost": lambda h, q: (200, roost.not_added()),
    "/api/body": get_body,
    "/api/variant/fit": get_variant_fit,
    "/api/checks": get_checks,
    "/api/checks/all": get_checks_all,
    "/api/greyed": get_greyed,
}


def batch_route(what):
    """The Experiments page's changes: each returns a message, then the page gets the new state."""
    def run(h, q):
        note = q.get("note", "")[:200]
        if what == "schedule" and not q.get("name"):   # just the options, in the body (proposal 0079)
            msg = schedule_options(read_body(h, 100_000).decode("utf-8"), note)
        elif what == "schedule":
            batch.schedule(q.get("name", ""), note, "you")
            msg = "scheduled"
        elif what == "moves":
            msg = schedule_move_check(read_body(h, 100_000).decode("utf-8"), note)
        elif what == "everything":                 # every combination, real and demo, queued (not run)
            msg = schedule_everything(note)
        elif what == "rerun":
            msg = freshness.rerun(q.get("kind", ""), q.get("name", ""))
        elif what == "rerun_all":
            msg = freshness.rerun_all()
        elif what == "unschedule":
            batch.unschedule(int(q.get("i", "-1")))
            msg = "removed"
        elif what == "start":
            msg = start_runner()
        else:                                      # stop
            msg = stop_runner(q.get("now") == "1")
        if what in ("rerun", "rerun_all") and q.get("start") == "1":
            msg += "; " + start_runner()
        fresh(force=True)                          # queued, or a new experiment: say so at once
        return 200, {"ok": msg, **batch_state()}
    return run


def programs_route(what):
    """The Program tab's changes: a message, then the programs as they are now."""
    def run(h, q):
        body = read_body(h, 100_000, required=False)
        lists = {k: [v] for k, v in q.items()}     # programs_post takes parse_qs's lists
        msg = programs_post(what, lists, body)
        return 200, {"ok": msg, **programs.Programs(q.get("robot") or None, q.get("variant") or None).overview()}
    return run


def post_programs_make(h, q):
    """One program made for a variant, now (proposal 0096): its text, what it was made from and its check; with
    write=1, written into its variant's folder (Programs/<variant>/) unless it fails its check."""
    p = programs.Programs(q.get("robot") or None, q.get("variant") or None)
    made = p.make(q.get("program", ""))
    wrote = p.write(made) if q.get("write") == "1" else False
    return 200, {**made, "written": wrote}


def post_save(h, q):
    """An edited robot profile, arena, wiring or stages, into the project (plain-text reply: where it went)."""
    kind, file = q.get("kind", ""), q.get("file", "")
    text = read_body(h, 1_000_000).decode("utf-8")
    if kind == "stages":                                       # file: the robot's folder, e.g. Humanoid/RoboNova1
        where = save_stages(file, text)
    else:
        where = save_wiring(file, text) if kind == "wiring" else save_config(kind, file, text)
    print("saved", where, flush=True)
    return 200, where


def post_variant(h, q):
    """A new variant for a robot (?robot=Humanoid/RoboNova1), or one changed (&edit=<its id>); ?dry=1
    only checks it and says what it redoes."""
    text = read_body(h, 100_000).decode("utf-8")
    out = save_variant(q.get("robot", ""), text, dry=q.get("dry") == "1", edit=q.get("edit") or None)
    if out["written"]:
        print("saved", out["written"], flush=True)
        out["programs"] = remake_programs(q.get("robot", ""), q.get("edit") or json.loads(text).get("id", ""))
    return 200, out


def remake_programs(robot, variant):
    """A variant saved: its programs made again into its folder, so the change and its programs land together
    (proposal 0096, step 4). {"changed": [files], "failed": [why]}, or None for a robot with no program maker."""
    rb = robots_module.robot(robot)
    if (rb.data.get("programming") or {}).get("language") != "robobasic" or variant not in rb.variants():
        return None
    out = programs.Programs(robot, variant).remake()
    for f in out["changed"]:
        print("made", f, flush=True)
    return out


def post_body(h, q):
    """Measured or documented values into a robot's body drawings (?robot=...; ?dry=1 only checks them
    and says each old value, for the Measure dialog's review)."""
    if q.get("whole") == "1":                     # a whole drawing, from the editor (save_drawing)
        out = save_drawing(q.get("robot", ""), read_body(h, 500_000).decode("utf-8"), dry=q.get("dry") == "1")
        for w in out["written"]:
            print("saved", w, flush=True)
        return 200, out
    out = save_body(q.get("robot", ""), read_body(h, 100_000).decode("utf-8"), dry=q.get("dry") == "1")
    for w in out["written"]:
        print("saved", w, flush=True)
    return 200, out


def command(text):
    """A command's bytes for one variant of a robot (Software/Links/commands.py, proposal 0078). The body:
    {"robot", "variant" (its main one if left out), "controller" (commands.CONTROLLERS), "do": "jog",
    "off", "all_off", "ask" or "move", "channel", "value", "what" (for ask), "move" (a library move's
    name), "probe": true (the probe finding channels: any channel)}. Returns {"bytes": [numbers],
    "channels": the variant's, "frames": for a move, each frame's bytes}; a command it refuses raises
    ValueError with the reason. Nothing is sent or written: the page holds the link."""
    asked = json.loads(text)
    if not isinstance(asked, dict):
        raise ValueError('send {"robot", "controller", "do", ...}')
    name = asked.get("robot", "")
    if not name and asked.get("probe") and asked.get("do") != "move":   # the probe on its own, finding channels: no robot yet
        ctl, do = asked.get("controller", ""), asked.get("do")
        b = (commands.jog(ctl, asked.get("channel"), asked.get("value"), (), True) if do == "jog"
             else commands.walk(ctl, asked.get("channel"), asked.get("value"), (), True) if do == "walk"
             else commands.nudge(ctl, asked.get("channel"), asked.get("value"), (), True) if do == "nudge"
             else commands.arm(ctl, asked.get("value", True)) if do == "arm"
             else commands.rock(ctl, asked.get("value")) if do == "rock"
             else commands.target(ctl, asked.get("channel"), asked.get("value"), (), True) if do == "target"
             else commands.go(ctl) if do == "go"
             else commands.run(ctl, asked.get("value")) if do == "run"
             else commands.zerotest(ctl, asked.get("value")) if do == "zerotest"
             else commands.check(ctl, asked.get("value")) if do == "check"
             else commands.next_step(ctl, asked.get("value")) if do == "next"
             else commands.off(ctl, asked.get("channel"), (), True) if do == "off"
             else commands.all_off(ctl) if do == "all_off"
             else commands.ask(ctl, asked.get("what"), asked.get("channel")) if do == "ask" else None)
        if b is None:
            raise ValueError("do: jog, walk, nudge, arm, rock, target, go, run, zerotest, check, next, off, all_off or ask")
        return {"robot": "", "variant": "", "controller": ctl, "channels": [], "bytes": list(b)}
    if name not in robots_module.names():
        raise ValueError(f"no robot called {name!r}")
    rb = robots_module.robot(name)
    variant = asked.get("variant") or rb.main()
    if variant not in rb.variants():
        raise ValueError(f"{name} has no variant {variant!r}")
    chans, ctl, do, probe = rb.channels(variant), asked.get("controller", ""), asked.get("do"), bool(asked.get("probe"))
    out = {"robot": name, "variant": variant, "controller": ctl, "channels": chans}
    if do == "jog":
        b = commands.jog(ctl, asked.get("channel"), asked.get("value"), chans, probe)
    elif do == "walk":                                    # the slow jog (proposal 0107): the nudge's
        b = commands.walk(ctl, asked.get("channel"), asked.get("value"), chans, probe)
    elif do == "nudge":                                   # out, back and off in one command: value is the units, + or -
        b = commands.nudge(ctl, asked.get("channel"), asked.get("value"), chans, probe)
    elif do == "arm":                                     # before a rock: the power ramp's (proposal 0107, B2)
        b = commands.arm(ctl, asked.get("value", True))
    elif do == "rock":
        b = commands.rock(ctl, asked.get("value"))
    elif do == "target":                                  # the zero pose (proposal 0107, part C): where each held servo goes
        b = commands.target(ctl, asked.get("channel"), asked.get("value"), chans, probe)
    elif do == "go":
        b = commands.go(ctl)
    elif do == "run":                                     # a stored move, by number (proposal 0110, part B)
        b = commands.run(ctl, asked.get("value"), len(rb.data.get("programming", {}).get("stored_moves", [])))
    elif do == "zerotest":                                # the zero write test's steps (a quick test, proposal 0110)
        b = commands.zerotest(ctl, asked.get("value"), isinstance((rb.data.get("programming", {}).get("zero_test") or {}).get("now"), list))
    elif do == "check":                                   # a filmed check, by number (RoboNova proposal 0116)
        b = commands.check(ctl, asked.get("value"), len(rb.data.get("programming", {}).get("checks", [])))
    elif do == "next":                                    # at a filmed check's pause: go on to step k
        b = commands.next_step(ctl, asked.get("value"))
    elif do == "off":
        b = commands.off(ctl, asked.get("channel"), chans, probe)
    elif do == "all_off":
        b = commands.all_off(ctl)
    elif do == "ask":
        b = commands.ask(ctl, asked.get("what"), asked.get("channel"))
    elif do == "move":
        if not rb.has("library"):
            raise ValueError(f"{name} has no move library")
        with open(rb.path("library"), encoding="utf-8") as f:
            lib = {m["name"]: m for m in json.load(f)["moves"]}
        if asked.get("move") not in lib:
            raise ValueError(f"{name}'s library has no move {asked.get('move')!r}")
        start = rb.data.get("standard_pose") or [commands.CONTROLLERS.get(ctl, {}).get("centre", 100)] * 24
        frames = commands.move(ctl, lib[asked["move"]]["frames"], chans, start)
        out["frames"] = [list(fr) for fr in frames]
        b = b"".join(frames)
    else:
        raise ValueError("do: jog, off, all_off, ask or move")
    return {**out, "bytes": list(b)}


def add_robot(text, repo=REPO, check=False):
    """A new robot's folder from the Add a robot page's answers (Software/addrobot.py, proposal 0049).
    check: only what it would write and what's wrong (addrobot.plan); else written, refused before
    anything is (ValueError naming each problem). Returns {"problems", "folder", "files"} (relative to repo)."""
    answers = json.loads(text)
    if check:
        return addrobot.plan(answers, repo)
    out = addrobot.plan(answers, repo)
    if out["problems"]:
        raise ValueError("; ".join(out["problems"]))
    written = addrobot.create(answers, repo)
    return {"problems": [], "folder": out["folder"],
            "files": [os.path.relpath(w, repo).replace(os.sep, "/") for w in written]}


def post_addrobot(h, q):
    """Add a robot (the body: addrobot.py's answers); ?check=1 only says what it would write."""
    out = add_robot(read_body(h, 5_000_000).decode("utf-8"), check=q.get("check") == "1")   # a photo in it: 3 MB, as base64
    if q.get("check") != "1":
        print("added", out["folder"], flush=True)
    return 200, out


def add_addon(text, repo=REPO, check=False):
    """A new add-on's folder from the Add an add-on page's answers (Software/addaddon.py, proposal 0112).
    check: only what it would write and what's wrong; else written, refused before anything is (ValueError)."""
    answers = json.loads(text)
    out = addaddon.plan(answers, repo)
    if check:
        return out
    written = addaddon.create(answers, repo)
    return dict(out, files=[os.path.relpath(w, repo).replace(os.sep, "/") for w in written])


def post_addaddon(h, q):
    """Add an add-on (the body: addaddon.py's answers); ?check=1 only says what it would write."""
    out = add_addon(read_body(h, 500_000).decode("utf-8"), check=q.get("check") == "1")
    if q.get("check") != "1":
        print("added", out["folder"], flush=True)
    return 200, out


def post_command(h, q):
    """A command's bytes for one variant (the body: command() above). Writes nothing."""
    try:
        return 200, command(read_body(h, 10_000).decode("utf-8"))
    except commands.Refused as e:
        raise ValueError(str(e)) from None


def post_variant_main(h, q):
    """Make a variant a robot's main one (?robot=...&id=...)."""
    where = set_main(q.get("robot", ""), q.get("id", ""))
    print("saved", where, flush=True)
    return 200, {"written": where}


def post_roost(h, q):
    """Take a robot or a variant out of the Roost, or put it back (the body: {robot, variant, removed})."""
    where = roost_post(json.loads(read_body(h, 10_000).decode("utf-8")))
    print("saved", where, flush=True)
    return 200, {"written": where, **roost.not_added()}


def post_player_save(h, q):
    """A recording from the simulation player (plain-text reply: where it went)."""
    where = save_video(q.get("name", ""), h.rfile, int(h.headers.get("Content-Length", 0)))
    print("saved", where, flush=True)
    return 200, where


POST_ROUTES = {
    **{"/api/batch/" + w: batch_route(w) for w in ("schedule", "moves", "everything", "rerun",
                                                   "rerun_all", "unschedule", "start", "stop")},
    **{"/api/programs/" + w: programs_route(w) for w in ("settings", "regenerate", "mark", "open")},
    "/api/programs/make": post_programs_make,
    "/api/save": post_save,
    "/api/variant": post_variant,
    "/api/variant/main": post_variant_main,
    "/api/gamepad": post_gamepad,
    "/api/stage-record": post_stage_record,
    "/api/stage-done": post_stage_done,
    "/api/probe-findings": post_probe_findings,
    "/api/body": post_body,
    "/api/command": post_command,
    "/api/addrobot": post_addrobot,
    "/api/addaddon": post_addaddon,
    "/api/roost": post_roost,
    "/api/player/save": post_player_save,
    "/api/checks/queue": post_checks_queue,
}
TEXT_ROUTES = {"/api/save", "/api/player/save"}      # these reply in plain text, the rest in JSON


class Handler(http.server.SimpleHTTPRequestHandler):
    """Serves the repository's files read-only, and the API above."""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=REPO, **k)

    def translate_path(self, path):
        clean = urllib.parse.unquote(urllib.parse.urlparse(path).path)
        for prefix, root in MOUNTS.items():
            if clean.startswith(prefix):
                full = os.path.normpath(os.path.join(root, clean[len(prefix):]))
                if os.path.commonpath([full, root]) == root:       # nothing outside the folder
                    return full
                return os.path.join(root, "__nope__")
        return super().translate_path(path)

    def reply(self, code, data, extra=None):
        """Send a reply: JSON for a dict or list, plain text for a str."""
        text = isinstance(data, str)
        body = (data if text else json.dumps(data)).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8" if text else "application/json")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def api(self, routes, other):
        """Answer an /api/ request from `routes` (GET_ROUTES or POST_ROUTES); True if it was one."""
        u = urllib.parse.urlparse(self.path)
        if not u.path.startswith("/api/"):
            return False
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        route = routes.get(u.path)
        if route is None:
            if u.path in other:                    # it exists, but not with this method (e.g. GET /api/save)
                self.reply(405, {"error": f"{u.path} takes {'POST' if routes is GET_ROUTES else 'GET'}"},
                           {"Allow": "POST" if routes is GET_ROUTES else "GET"})
            else:
                self.reply(404, {"error": f"no such route: {u.path} (every route: /api/openapi.json)"})
            return True
        try:
            code, data = route(self, q)
            if routes is POST_ROUTES and code == 200:
                note_save(u.path, q)               # a robot's fast checks run again on the page's next ask (proposal 0099)
            self.reply(code, data)
        except ValueError as e:                    # a wrong request: say what was wrong
            self.reply(400, str(e) if u.path in TEXT_ROUTES else {"error": str(e)})
        return True

    def do_GET(self):
        if self.api(GET_ROUTES, POST_ROUTES):
            return
        if self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/Software/Control-Room/")
            self.end_headers()
            return
        super().do_GET()                           # a file from the repository

    def do_POST(self):
        if not self.api(POST_ROUTES, GET_ROUTES):
            self.send_error(404)                   # only the API takes POST

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


class OwnPortServer(http.server.ThreadingHTTPServer):
    """The server, refusing a port another program is already listening on. Python's HTTP server asks to reuse its
    address, which on Linux and macOS only lets it start again quickly, but on Windows lets a second server share a
    port the first is using, so two Control Rooms could both answer on 8770 (the maintainer, 2026-12-01). On Windows it
    asks for the port to itself (SO_EXCLUSIVEADDRUSE) instead."""
    if os.name == "nt":
        allow_reuse_address = False

    def server_bind(self):
        if os.name == "nt":
            import socket
            self.socket.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE", -5), 1)
        super().server_bind()


def make_server(port, handler=None):
    """The server on 127.0.0.1:port. Raises OSError, saying so, if something is already listening there."""
    try:
        return OwnPortServer(("127.0.0.1", port), handler or Handler)
    except OSError as e:
        raise OSError(f"port {port} is already in use (another Control Room, or another program): "
                      f"close it, or start this one on another port (serve.py {port + 1})") from e


if __name__ == "__main__":
    try:
        server = make_server(PORT)
    except OSError as e:
        print(f"Robot Control Room: not started: {e}", file=sys.stderr, flush=True)
        sys.exit(1)
    print(f"Robot Control Room: http://127.0.0.1:{PORT}/", flush=True)
    server.serve_forever()

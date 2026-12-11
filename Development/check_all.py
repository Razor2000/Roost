#!/usr/bin/env python3
"""Run every automatic check in the project (Development/Testing.md).

    .venv/Scripts/python.exe Development/check_all.py            # everything (about a minute)
    .venv/Scripts/python.exe Development/check_all.py --quick    # skip the slower checks
    .venv/Scripts/python.exe Development/check_all.py --docs     # only the checks a Markdown-only change can break
    .venv/Scripts/python.exe Development/check_all.py --quiet    # print only the failures and the summary (any of the above)

Prints one line per check and a summary; exits non-zero if anything fails. Nothing in the
repository is changed: generated programs are rebuilt in a temporary folder and compared.
"""

import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, ".."))         # D:\\Robots: the shared software and every robot
sys.path.insert(0, os.path.join(REPO, "Software"))
import jsonc   # noqa: E402  (Software/jsonc.py: JSON files with // comments, Decision 0029)
PY = sys.executable
# Without git: walk only the project's folders, never the downloads and private folders beside
# them (with git, .gitignore's allow-list decides: project_files)
PROJECT_TOP = ["Software", "Development", "Mission", "Media", "Humanoid", "Arm", "Car", "Flying"]
SKIP_DIRS = {".venv", ".git", "out", "data", "Third-Party", "Private", "__pycache__", "node_modules", "Video",
             "grbl-thor"}   # grbl-thor: published third-party code (GPL), checked upstream, not here

# The tests of the software, on the test robots only (Software/Testbots/, proposal 0099). A robot's own code's tests
# (its robot.json "tests") and its checks run in the Control Room instead (Software/checks.py).
TESTS = ["Software/Mapping/test_batch.py",
         "Software/Mapping/test_fit.py",
         "Software/Mapping/test_judge.py",
         "Software/Mapping/test_replay.py",
         "Software/Mapping/test_freshness.py",
         "Software/Mapping/test_drops.py",
         "Software/Mapping/test_profile_physics.py",
         "Software/Mapping/test_physics_ready.py",
         "Development/Timeline/test_timeline.py",
         "Software/Simulation/physics/test_physics.py",
         "Software/Simulation/physics/test_weights.py",
         "Software/Simulation/physics/test_flight.py",
         "Software/Simulation/physics/test_drive.py",
         "Software/Simulation/physics/test_arm_physics.py",
         "Software/Simulation/physics/test_measure.py",
         "Software/Simulation/moves/test_basic_moves.py",
         "Software/Simulation/urdf/test_block_urdf.py",
         "Software/Simulation/moves/test_support.py",
         "Software/Simulation/moves/test_hexapod_moves.py",
         "Software/Control-Room/test_app.py",
         "Software/Control-Room/test_serve.py",
         "Software/Programming/test_programs.py",
         "Software/Programming/robobasic/test_maker.py",
         "Software/Programming/robobasic/test_robobasic.py",
         "Software/Programming/test_firmware.py",
         "Software/Arm/test_arm_moves.py",
         "Software/test_jsonc.py",
         "Software/test_robots.py",
         "Software/test_kinds.py",
         "Software/test_controllers.py",
         "Software/test_checks.py",
         "Software/test_roost.py",
         "Software/test_body.py",
         "Software/test_addrobot.py",
         "Software/test_addaddon.py",
         "Software/Links/test_commands.py",
         "Software/Links/test_links.py",
         "Software/test_ports.py",
         "Development/test_ai_guard.py"]


_FILES: list = []


def project_files():
    """Every file in the project: what git would include (the .gitignore allow-list keeps out
    the downloads and private folders in D:\\Robots), or, without git, a walk of the project's own
    folders. Generated and local-only folders are left out either way."""
    if not _FILES:
        try:
            r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO, capture_output=True)
            listed = [p for p in r.stdout.decode("utf-8", "replace").split("\0") if p] if r.returncode == 0 else []
        except OSError:
            listed = []
        if listed:
            _FILES.extend(os.path.join(REPO, p) for p in listed
                          if not set(p.split("/")[:-1]) & SKIP_DIRS)
        else:
            _FILES.extend(os.path.join(REPO, n) for n in os.listdir(REPO) if os.path.isfile(os.path.join(REPO, n)))
            for top in PROJECT_TOP:
                for root, dirs, names in os.walk(os.path.join(REPO, top)):
                    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                    _FILES.extend(os.path.join(root, n) for n in names)
    return _FILES


def files(pattern):
    for p in project_files():
        if re.fullmatch(pattern, os.path.basename(p)) and os.path.isfile(p):
            yield p


def rel(p):
    return os.path.relpath(p, REPO).replace("\\", "/")


def run(args, cwd=REPO, env=None):
    return subprocess.run([PY, "-I"] + args, cwd=cwd, capture_output=True, text=True, env=env)


# The tests see the test robots only (Software/Testbots/, proposal 0099): Software/robots.py lists no other robot while
# this is set, so a test that opens a real or demo robot fails, saying which. Not for the timeline's test, which checks
# a generated file (the maintainer, 2026-12-01: generated-file checks read the robots).
GUARDED_ENV = {**os.environ, "ROOST_TESTS_ONLY": "1"}
UNGUARDED = {"Development/Timeline/test_timeline.py"}


def guarded(t):
    """Does test t run with only the test robots (every test but a generated file's)?"""
    return t not in UNGUARDED


# ---------------------------------------------------------------- checks: (ok, detail)
def check_python():
    bad = []
    for p in files(r".*\.py"):
        try:
            py_compile.compile(p, doraise=True, cfile=os.path.join(tempfile.gettempdir(), "check_all.pyc"))
        except py_compile.PyCompileError as e:
            bad.append(f"{rel(p)}: {e.msg.splitlines()[-1]}")
    return not bad, bad or ["all compile"]


# The JSON files people edit by hand, which may carry // comments (Software/jsonc.py, Decision 0029).
# Every other JSON file is written by a program (results, moves.json, the index files, wiring,
# compiled.json, an experiment the Control Room defines): writing it again would lose any comment.
COMMENTS_OK = re.compile(r"""^(
    \.vscode/[^/]+ | \.claude/[^/]+ | jsconfig                        # editor and tool settings
  | [^/]+/[^/]+/(robot|firmware|commands) | [^/]+/[^/]+/Variants/[^/]+/variant   # a robot's robot.json, firmware record, commands and variants
  | [^/]+/[^/]+/Addons/[^/]+/addon | Software/Addons/[^/]+            # add-ons: a robot's real parts, and the generic ones
  | Software/Testbots/[^/]+/((robot|firmware|commands) | Variants/[^/]+/variant | Addons/[^/]+/addon)   # the test robots: frozen copies of the same files (proposal 0099)
  | Software/stages | Software/kinds | Software/Controllers/[^/]+     # the stages every robot goes through; the kinds of robot; the boards
  | Software/Control-Room/home                                         # the Home tab's path through the app
  | Software/Mapping/(arenas|robots)/(?!index\.json)[^/]+             # arenas and example profiles (not the indexes)
  | [^/]+/[^/]+/Simulation/moves/(dances|walk_styles|routines)      # a robot's moves it types by hand
  | Development/Timeline/timeline | [^/]+/[^/]+/Mission/sessions | Mission/Overview-Video/storyboard
)\.json$""", re.X)


def check_json():
    """Every JSON file parses (// comments allowed), and only hand-edited ones have comments."""
    sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
    import profiles as prof
    profiles = {os.path.normpath(prof.entry_path(i)) for i in prof.entries() if i.get("robot")}   # each robot's own profile
    bad, n, commented = [], 0, 0
    for p in files(r".*\.json"):
        n += 1
        try:
            text = open(p, encoding="utf-8").read()
            jsonc.loads(text)
        except Exception as e:
            bad.append(f"{rel(p)}: {e}")
            continue
        if jsonc.has_comments(text):
            commented += 1
            if not (COMMENTS_OK.match(rel(p).replace(os.sep, "/")) or os.path.normpath(p) in profiles):
                bad.append(f"{rel(p)}: has // comments, but a program writes this file (they'd be lost): "
                           "explain it in its \"about\" field instead")
    return not bad, bad or [f"{n} files parse ({commented} with comments, all hand-edited)"]


def check_tests():
    out, ok = [], True
    for t in TESTS:
        r = run([t], env=GUARDED_ENV if guarded(t) else None)
        last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        ok &= r.returncode == 0
        out.append(f"{t}: {last}" + ("" if r.returncode == 0 else "  <-- FAILED"))
        if r.returncode:
            out += ["    " + l for l in r.stdout.splitlines() if l.startswith("FAIL")][:10]
    return ok, out


def check_generated():
    """Every robot's made programs (each robot.json's "programming": "regenerate", proposal 0096) match their sources,
    and each variant's passes its check (roboBASIC's, and the robot's own rules)."""
    import importlib.util
    sys.path.insert(0, os.path.join(REPO, "Software"))
    sys.path.insert(0, os.path.join(REPO, "Software", "Programming"))
    import robots
    import programs
    bad, n, robots_made = [], 0, []
    for name in robots.names():
        rb = robots.robot(name)
        script = (rb.data.get("programming") or {}).get("regenerate")
        if not script:
            continue
        path = os.path.normpath(os.path.join(rb.dir, script))
        spec = importlib.util.spec_from_file_location("_regenerate_" + re.sub(r"\W", "_", name), path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as d:
            try:
                made = mod.regenerate(d)
            except SystemExit as e:
                bad.append(f"{name}: regenerating failed: {e}")
                continue
            n += len(made)
            robots_made.append(name)
            bad += [f"out of date (run {rel(path)}): {rel(home)}" for new, home in made
                    if not os.path.isfile(home) or open(new, "rb").read() != open(home, "rb").read()]
            for v, names in mod.for_variants(rb).items():
                pr = programs.Programs(name, v)
                for prog in names:
                    with open(os.path.join(d, v, prog + ".bas"), encoding="latin-1") as f:
                        text = f.read()          # universal newlines: the CRLF file read with one newline a line
                    bad += [f"{name} {v}/{prog}.bas fails its check, line {c['line']}: {c['text']}"
                            for c in pr.check_made(prog, text) if c["level"] == "error"]
    return not bad, (bad or [f"{n} generated programs of {', '.join(robots_made)} match their sources, every variant's passing its check"])


def check_maker_files():
    """The hosted copy's list of the files the program maker reads (Software/Control-Room/maker-files.json, proposal
    0096) is up to date, and enough: every program made from only those files is the same."""
    out = []
    for flag in ("--check", "--sandbox"):
        r = run(["Software/Programming/maker_files.py", flag])
        if r.returncode:
            return False, (r.stdout + r.stderr).strip().splitlines()[-5:]
        out.append((r.stdout.strip().splitlines() or [""])[-1])
    return True, out


def check_models():
    """Every block URDF (Software/Simulation/urdf/block_urdf.py) is what its robot's drawing makes now,
    and every basic move library (Software/Simulation/moves/basic_moves.py) what its designer makes
    (both generated files, never edited by hand: proposal 0086)."""
    sys.path.insert(0, os.path.join(REPO, "Software", "Simulation", "urdf"))
    sys.path.insert(0, os.path.join(REPO, "Software", "Simulation", "moves"))
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import block_urdf
    import basic_moves
    import robots
    bad = [f"{n}: its block URDF is out of date (run Software/Simulation/urdf/block_urdf.py --all)" for n, _ in block_urdf.stale()]
    sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
    import make_fits                                   # the simulator's fits (a generated file: moved from test_fit.py, proposal 0099)
    if not make_fits.current():
        bad.append("Software/Mapping/fits.json is out of date (run Software/Mapping/make_fits.py)")
    libs = 0
    for n in robots.names():
        rb = robots.robot(n)
        if not rb.has("library") or not os.path.isfile(rb.path("library")):
            continue
        with open(rb.path("library"), encoding="utf-8") as f:
            lib = json.load(f)
        if lib.get("about") != basic_moves.LIBRARY_ABOUT:
            continue                                     # not a basic library (the RoboNova's has its own makers)
        libs += 1
        if basic_moves.Humanoid(rb).library(lib.get("step_mm")) != lib:
            bad.append(f"{n}: its basic move library is out of date (run Software/Simulation/moves/basic_moves.py --robot {n})")
        sp = [round(x, 1) for x in rb.data.get("standard_pose", [])]
        if sp != [round(x, 1) for x in basic_moves.Humanoid(rb).std]:
            bad.append(f"{n}: robot.json standard_pose isn't its basic library's standing pose")
    n_block = sum(1 for n in robots.names() if block_urdf.is_block(robots.robot(n)))
    return not bad, bad or [f"{n_block} block URDFs and {libs} basic move libraries match their drawings"]


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def check_links():
    bad, n = [], 0
    for p in files(r".*\.md"):
        text = open(p, encoding="utf-8", errors="replace").read()
        text = re.sub(r"```.*?```", "", text, flags=re.S)          # not inside code blocks
        for target in LINK.findall(text):
            if re.match(r"^(https?:|mailto:|#|<)", target):
                continue
            path = target.split("#")[0].replace("%20", " ")
            if not path:
                continue
            n += 1
            full = os.path.normpath(os.path.join(os.path.dirname(p), path))
            if not os.path.exists(full) and not git_ignored(full):
                bad.append(f"{rel(p)}: {target}")
            elif os.path.exists(full) and not case_matches(full):
                bad.append(f"{rel(p)}: {target} (the letters' case differs from the file's: "
                           "broken on macOS and Linux)")
    return not bad, bad or [f"{n} relative links resolve (links to files kept out of git, "
                            "like manuals, only work on the maintainer's PC: THIRD-PARTY.md)"]


def check_diagram_keys():
    """Every diagram has a key (Coding-Standards.md, principle 7): each drawing in the docs (an SVG,
    but not a logo) holds one, marked class="diagram-key" so it can be found."""
    bad, n = [], 0
    for p in files(r".*\.svg"):
        if re.search(r"logo|social-preview", os.path.basename(p), re.I):
            continue
        n += 1
        if 'class="diagram-key"' not in open(p, encoding="utf-8", errors="replace").read():
            bad.append(f"{rel(p)}: no key (a <g class=\"diagram-key\"> saying what each mark and colour means)")
    return not bad, bad or [f"{n} drawings, each with its key"]


_LISTED: dict = {}


def case_matches(full):
    """Whether a path inside the repository is spelt with the same case as on disk. Windows and
    macOS find a file whatever the case; Linux doesn't (Development/Platforms.md)."""
    r = os.path.relpath(full, REPO)
    if r.startswith(".."):
        return True
    here = REPO
    for part in r.split(os.sep):
        if part in (".", ""):
            continue
        if here not in _LISTED:
            try:
                _LISTED[here] = set(os.listdir(here))
            except OSError:
                return True
        if part not in _LISTED[here]:
            return False
        here = os.path.join(here, part)
    return True


WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
DRIVE_PATH = re.compile(r"""r?["'][A-Za-z]:[\\/]""")     # "D:\\..." in Python: one PC's drive


def check_portable():
    """Runs on Windows, macOS and Linux (Development/Platforms.md): file names every system can
    hold, no two names differing only in case, no drive letters in Python, and the shell run
    files start with #!, have LF endings and are executable in git."""
    bad, seen = [], {}
    names = [rel(p) for p in project_files()]
    for r in names:
        for part in r.split("/"):
            stem = part.split(".")[0].upper()
            if re.search(r'[<>:"|?*\\]', part) or part != part.rstrip(" .") or stem in WINDOWS_RESERVED:
                bad.append(f"{r}: a name Windows can't hold")
                break
        other = seen.setdefault(r.lower(), r)
        if other != r:
            bad.append(f"{r} and {other}: names that differ only in case (one file on Windows and macOS)")
    for p in files(r".*\.py"):
        for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
            if not line.lstrip().startswith("#") and DRIVE_PATH.search(line.split("  #")[0]):
                bad.append(f"{rel(p)}:{i}: a drive letter (build the path from REPO, or an environment variable)")
    scripts = [p for p in project_files() if p.endswith((".sh", ".command")) or rel(p).startswith("Development/hooks/")]
    for p in scripts:
        if not os.path.isfile(p):
            continue
        data = open(p, "rb").read()
        if not data.startswith(b"#!"):
            bad.append(f"{rel(p)}: should start with #! (e.g. #!/bin/sh)")
        if b"\r" in data:
            bad.append(f"{rel(p)}: has CRLF line endings (sh can't run it): .gitattributes keeps it LF")
        try:
            staged = subprocess.run(["git", "ls-files", "-s", "--", rel(p)], cwd=REPO,
                                    capture_output=True, text=True).stdout.split()
        except OSError:
            staged = []
        if staged and staged[0] != "100755":
            bad.append(f"{rel(p)}: not executable in git: git update-index --chmod=+x \"{rel(p)}\"")
    return not bad, bad or [f"{len(names)} file names, {len(scripts)} shell run files: fine on Windows, macOS and Linux"]


CRLF_FILES = (".bas", ".bat", ".ps1", ".cmd")   # .gitattributes: text eol=crlf


def _media_boxes_ok(f, size):
    """An MP4/3GP file is a chain of boxes whose sizes add up to the file's."""
    i = 0
    while i < size:
        f.seek(i)
        head = f.read(16)
        if len(head) < 8:
            return False
        n = int.from_bytes(head[:4], "big")
        if not all(48 <= b < 123 or b == 32 for b in head[4:8]):   # a box type is 4 letters
            return False
        if n == 1:
            n = int.from_bytes(head[8:16], "big")
        elif n == 0:                                   # the last box runs to the end
            return True
        if n < 8:
            return False
        i += n
    return i == size


def _jpeg_segments_ok(f):
    """A JPEG's header segments, each FF xx plus its length, chain up to the image data (FF DA)."""
    i = 2
    while True:
        f.seek(i)
        m = f.read(4)
        if len(m) < 4 or m[0] != 0xFF or m[1] in (0x00, 0xFF):
            return False
        if m[1] == 0xDA:
            return True
        i += 2 + int.from_bytes(m[2:4], "big")


# Compressed data holds about one CR LF pair per 64 KB, so a megabyte of it with none at all
# has had them stripped (the chance it's natural is about e^-16).
NO_CRLF_SUSPECT = (".png", ".jpg", ".jpeg", ".gif", ".mp4", ".3gp", ".mov", ".m4a", ".zip", ".onnx",
                   ".mp3", ".wav", ".webm")


def binary_damage(p):
    """Why a binary file looks damaged (a CRLF -> LF rewrite drops bytes), or None."""
    ext = os.path.splitext(p)[1].lower()
    size = os.path.getsize(p)
    if ext in NO_CRLF_SUSPECT and size >= 1 << 20:
        with open(p, "rb") as f:
            if b"\r\n" not in f.read():
                return "a megabyte or more with no CR LF bytes in it"
    with open(p, "rb") as f:
        head = f.read(16)
        f.seek(max(0, size - 64))
        tail = f.read().rstrip(b"\0")
        if ext == ".png" and not (head.startswith(b"\x89PNG\r\n\x1a\n") and b"IEND" in tail):
            return "not a whole PNG"
        if ext in (".jpg", ".jpeg") and not (head.startswith(b"\xff\xd8\xff") and tail.endswith(b"\xff\xd9")
                                             and _jpeg_segments_ok(f)):
            return "not a whole JPEG"
        if ext == ".gif" and not head.startswith((b"GIF87a", b"GIF89a")):
            return "not a GIF"
        if ext == ".pdf" and not head.startswith(b"%PDF"):
            return "not a PDF"
        if ext in (".mp4", ".3gp", ".m4a", ".mov") and not _media_boxes_ok(f, size):
            return "its video boxes don't add up to the file's size"
        if ext == ".stl" and not head.lstrip().startswith(b"solid") and size >= 84:
            f.seek(80)
            count = int.from_bytes(f.read(4), "little")
            if size != 84 + 50 * count:
                return f"a binary STL of {count} triangles should be {84 + 50 * count} bytes"
    return None


def check_file_integrity():
    """Binary files whole, and the CRLF file types still CRLF. On Windows, Git Bash's `sed -i`
    rewrites every file it is given in text mode, dropping each CR before LF: run over a list of
    every project file, it broke 59 images and videos on 2026-11-19 (restored from the backups)."""
    bad, n_bin, n_crlf = [], 0, 0
    for p in project_files():
        if not os.path.isfile(p):
            continue
        if p.lower().endswith(CRLF_FILES):
            n_crlf += 1
            data = open(p, "rb").read()
            if data.count(b"\n") != data.count(b"\r\n"):
                bad.append(f"{rel(p)}: lines without CRLF (.gitattributes keeps this type CRLF)")
            continue
        n_bin += 1
        why = binary_damage(p)
        if why:
            bad.append(f"{rel(p)}: {why} (damaged? a text-mode rewrite such as `sed -i` drops bytes)")
    return not bad, bad or [f"{n_bin} other files checked by type, {n_crlf} CRLF files: all whole"]


def git_ignored(path):
    """Files deliberately kept out of git (THIRD-PARTY.md) exist only on the maintainer's PC;
    a link to one isn't broken, just local. Needs git; without it, nothing counts as ignored."""
    try:
        return subprocess.run(["git", "check-ignore", "-q", path], cwd=REPO,
                              capture_output=True).returncode == 0
    except OSError:
        return False


def check_indexes():
    """arenas/index.json lists exactly the files in its folder; robots/index.json is what
    Software/Mapping/profiles.py generates from the robot folders (proposal 0001); every path in
    every robot.json is there (a robot is found and described from its folder alone)."""
    bad = []
    d = os.path.join(REPO, "Software/Mapping/arenas")
    listed = {i["file"] for i in json.load(open(os.path.join(d, "index.json"), encoding="utf-8"))["files"]}
    present = {f for f in os.listdir(d) if f.endswith(".json") and f != "index.json"}
    if listed != present:
        bad.append(f"Software/Mapping/arenas/index.json: missing {sorted(present - listed)}, extra {sorted(listed - present)}")
    sys.path.insert(0, os.path.join(REPO, "Software", "Mapping"))
    import profiles
    try:
        if not profiles.index_current():
            bad.append("Software/Mapping/robots/index.json is out of date: run Software/Mapping/profiles.py")
    except ValueError as e:                              # two profiles with one name
        bad.append(f"Software/Mapping/robots/index.json can't be made: {e}")
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import robots
    for name in robots.names():
        rb = robots.robot(name)
        for key, rel in rb.data.get("paths", {}).items():
            if not os.path.exists(rb.path(key)) and key not in GENERATED_PATHS:
                bad.append(f"{name}/robot.json: paths.{key} ({rel}) isn't there")
    return not bad, bad or ["arenas listed in their index.json; the robot list generated from the robot folders and up to date; every path in every robot.json is there"]


def check_stages():
    """The shared add-ons are in the format (Software/addons.py), each stage's actions are sound, and roost.json
    names only robots and variants that are there, and none that can't be out of the Roost (Software/roost.py).
    Each robot's own variants, add-ons and drawings are its checks, in the Control Room (Software/checks.py
    "variants" and "body", proposal 0099): the app changes them."""
    sys.path.insert(0, os.path.join(REPO, "Software"))
    import robots
    import addons
    bad = []
    files = list(addons.generic().values())
    for a in files:
        bad += addons.problems(a)
    bad += robots.action_problems()                       # each stage's actions (proposal 0047)
    bad += robots.stage_rule_problems()                   # what redoes each stage, what holds it up (proposal 0119 B)
    bad += addons.words_problems()                        # the add-on words, Software/Addons/types.json (0119 C)
    bad += robots.layout_problems()                       # each kind's start layout (proposal 0107)
    bad += robots.ramp_problems()                         # and its power ramp
    bad += robots.zero_pose_problems()                    # and the poses its zeros are found in
    bad += robots.information_problems()                  # what each stage collects (proposal 0117)
    import roost
    bad += roost.problems()                               # roost.json: what's out of the Roost (proposal 0052)
    return not bad, bad or [f"{len(files)} shared add-on files in the format; the stages' actions, the information list and roost.json sound"]


def check_robot_table():
    """README.md's robot table is what Development/make_robot_table.py makes from each robot's
    robot.json and Variants/ folders (proposal 0037: one fact, one place)."""
    sys.path.insert(0, os.path.join(REPO, "Development"))
    import make_robot_table as t
    text = open(t.README, encoding="utf-8").read()
    try:
        ok = t.updated(text) == text
    except SystemExit as e:                              # the markers are missing
        return False, [str(e)]
    return ok, ["made from the robot folders"] if ok else ["out of date: run Development/make_robot_table.py"]


# robot.json paths to what a script makes, which a fresh checkout may not have yet
GENERATED_PATHS = {"player_data"}


def tool(module):
    """A Python dev tool in this environment (the dev group: uv sync --all-groups), or None."""
    try:
        __import__(module)
        return [PY, "-m", module]
    except ImportError:
        return None


def check_ruff():
    """Lint (pyproject.toml [tool.ruff])."""
    cmd = tool("ruff")
    if not cmd:
        return True, ["SKIPPED: ruff isn't installed (uv sync --all-groups)"]
    r = subprocess.run(cmd + ["check", "--output-format", "concise", "."], cwd=REPO, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode == 0, (["no findings"] if r.returncode == 0 else lines[:20])


def check_mypy():
    """Types (pyproject.toml [tool.mypy]): the mapping core."""
    cmd = tool("mypy")
    if not cmd:
        return True, ["SKIPPED: mypy isn't installed (uv sync --all-groups)"]
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode == 0, lines[-1:] if r.returncode == 0 else lines[:20]


def check_js_types():
    """JavaScript types (jsconfig.json, TypeScript checking plain JS; no build)."""
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx or not os.path.isdir(os.path.join(REPO, "node_modules", "typescript")):
        return True, ["SKIPPED: needs Node.js and npm ci (package.json)"]
    r = subprocess.run([npx, "tsc", "-p", "jsconfig.json"], cwd=REPO, capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    return r.returncode == 0, (["no findings: " + ", ".join(json.load(open(os.path.join(REPO, "jsconfig.json")))["include"])]
                               if r.returncode == 0 else lines[:20])


JS_TESTS = ["Software/Control-Room/Robot-Camera/test_breakdown.js", "Software/Control-Room/test_stagetodo.mjs", "Software/Control-Room/test_probecheck.mjs", "Software/Control-Room/test_sitemap.mjs", "Software/Control-Room/test_addrobot_page.mjs", "Software/Control-Room/test_addaddon_page.mjs", "Software/Control-Room/test_bodyedit.mjs",
            "Software/Control-Room/test_home.mjs", "Software/Control-Room/test_bodyview.mjs",
            "Software/Control-Room/test_told.mjs", "Software/Control-Room/test_readiness.mjs",
            "Software/Control-Room/test_measure.mjs", "Software/Control-Room/test_key.mjs",
            "Software/Control-Room/test_leaves.mjs", "Software/Control-Room/test_signoff.mjs",
            "Software/Control-Room/test_state.mjs", "Software/Control-Room/test_probelink.mjs", "Software/Control-Room/test_gamepad.mjs", "Software/Control-Room/test_tabs.mjs", "Software/Control-Room/test_variants.mjs", "Software/Links/test_links.mjs"]


def check_js_tests():
    """JavaScript tests, run by Node.js (plain scripts like the Python ones: PASS/FAIL lines)."""
    node = shutil.which("node") or shutil.which("node.exe")
    if not node:
        return True, ["SKIPPED: needs Node.js"]
    out, ok = [], True
    for t in JS_TESTS:
        r = subprocess.run([node, t], cwd=REPO, capture_output=True, text=True, env=GUARDED_ENV)   # test robots only
        last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        ok &= r.returncode == 0
        out.append(f"{t}: {last}" + ("" if r.returncode == 0 else "  <-- FAILED"))
        if r.returncode:
            out += ["    " + l for l in (r.stdout + r.stderr).splitlines() if l.startswith("FAIL") or "Error" in l][:10]
    return ok, out


CHECKS = [("Python files compile", check_python, False),
          ("Robot and arena indexes", check_indexes, False),
          ("Shared add-ons, stage actions and roost.json", check_stages, False),
          ("README.md's robot table up to date", check_robot_table, False),
          ("JSON files parse", check_json, False),
          ("Tests", check_tests, False),
          ("JavaScript tests (Node.js)", check_js_tests, False),
          ("Generated programs up to date", check_generated, True),
          ("The maker's files for the hosted copy", check_maker_files, False),
          ("Block models and basic moves up to date", check_models, False),
          ("Links in the docs", check_links, False),
          ("Every diagram has a key", check_diagram_keys, False),
          ("Runs on Windows, macOS and Linux", check_portable, False),
          ("Images, videos and CRLF files intact", check_file_integrity, False),
          ("Lint (ruff)", check_ruff, False),
          ("Python types (mypy)", check_mypy, False),
          ("JavaScript types (TypeScript)", check_js_types, False)]


# The checks a change to Markdown files alone (proposals, decisions, the changelog) can break:
# a link that no longer resolves, a new file name that won't work on macOS or Linux, or a
# search-and-replace across the files that rewrote images in text mode.
DOCS_CHECKS = {"Links in the docs", "Every diagram has a key", "Runs on Windows, macOS and Linux", "Images, videos and CRLF files intact"}


def main():
    quick = "--quick" in sys.argv
    docs = "--docs" in sys.argv
    quiet = "--quiet" in sys.argv      # for AI assistants: a passing check costs one summary line, not a page
    failed = passed = 0
    t0 = time.time()
    for name, fn, slow in CHECKS:
        if quick and slow:
            if not quiet:
                print(f"SKIP  {name} (--quick)")
            continue
        if docs and name not in DOCS_CHECKS:
            continue
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, [f"crashed: {type(e).__name__}: {e}"]
        failed += not ok
        passed += ok
        if quiet and ok:
            continue
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        for d in detail[:25]:
            print("      " + d)
        if len(detail) > 25:
            print(f"      ... and {len(detail) - 25} more")
    print(f"\n{'All checks passed' if not failed else f'{failed} check(s) FAILED'} "
          f"({passed} passed, {time.time() - t0:.0f} s)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

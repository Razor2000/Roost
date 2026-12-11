#!/usr/bin/env python3
"""A robot's own programs, in its native language: list them, change their settings,
regenerate them, check them before compiling, and keep a record of what's on the robot.

The Control Room's Program tab uses this through serve.py; it also runs on its own:

    .venv/Scripts/python.exe Software/Programming/programs.py                 # every program, its state
    .venv/Scripts/python.exe Software/Programming/programs.py --robot Humanoid/RoboNova1 --check Mapping-Robot

What's the robot's comes from its robot.json "programming" section (Software/robots.py):
    language    the driver here: "robobasic" (Hitec MR-C3024 and its family) is the only one so far
    programs    its Programs folder: one folder in it for each variant, holding what's downloaded for it
                (proposal 0060: Programs/<variant>/<Name>.bas, its .obj beside it)
    sources     where what makes them is (<Name>.template.bas is a generated one's source)
    for_variants  which programs each variant gets: {"every": [names], "talks_back": [names], "no_link": [names]}
                (the second only for a variant that talks back, the third only for one that doesn't: RoboNova
                proposal 0116); read by its regenerate script
    regenerate  a script with regenerate(out_dir) -> [(generated file, where it lives)]
    tool        the native programming tool (opened by open_in_tool()), if it's installed

The compile and the download stay in the native tool (roboBASIC): its download protocol isn't
published. This keeps track of them instead: each program's text is fingerprinted (SHA-256)
when it's marked compiled or downloaded, so any later change shows. The record is each variant's own
(proposal 0115): its folder's compiled.json (Variants/<Folder>/compiled.json: {"programs": {name: {"compiled":
stamp}}, "on_robot": stamp with "program" and "variant", or null}), written by mark(); a variant with none reads the
nearest up its "from" line (robots.py variant_file). What's on the robot is its unit's (the physical robot's): one
program at a time, so a download clears it from the other variants of the same unit. Standard library only.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
import robots  # noqa: E402  (Software/robots.py)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "robobasic"))
import maker   # noqa: E402  (roboBASIC programs made for a variant: proposal 0080, group E)

REPO = robots.ROOT

from keywords import ROBOBASIC_WORDS   # noqa: E402  (roboBASIC v2.72's keywords: Software/Programming/robobasic/keywords.py, proposal 0104)

CONST_RE = re.compile(r"^(CONST\s+([A-Za-z_]\w*)\s*=\s*)(-?\d+)([^\n]*)$", re.M)
SPEAKS_RE = re.compile(r"^'\s*Speaks:\s*([A-Za-z0-9_-]+)", re.M)   # ' Speaks: letters  (proposal 0080, step A2e)
SETTING_MAX = 65535          # roboBASIC numbers are BYTE or INTEGER: whole, 0 to 65535


def dialects():
    """The dialects there are (Software/Links/links.json, made by make_links.py): their names."""
    with open(os.path.join(REPO, "Software", "Links", "links.json"), encoding="utf-8") as f:
        return set(json.load(f)["dialects"])


def _rel(path):
    try:
        return os.path.relpath(path, REPO).replace(os.sep, "/")
    except ValueError:                       # another drive (a test's temporary copy)
        return path.replace(os.sep, "/")


def sha(path):
    """A program's fingerprint: its text with line endings made the same (roboBASIC saves CRLF)."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


class Programs:
    """One robot's programs (its robot.json "programming" section)."""

    def __init__(self, name=None, variant=None):
        self.robot = robots.robot(name)
        self.cfg = self.robot.data.get("programming")
        if not self.cfg:
            raise ValueError(f"{self.robot.name}/robot.json has no programming section")
        if self.cfg.get("language") != "robobasic":
            raise ValueError(f"no driver for {self.cfg.get('language')!r} yet (only robobasic)")
        self.variant = variant or self.robot.main()
        if self.variant not in self.robot.variants():
            raise ValueError(f"{self.robot.name} has no variant {self.variant!r}")
        self.folder = os.path.normpath(os.path.join(self.robot.dir, self.cfg["programs"], self.variant))
        self.sources = [os.path.normpath(os.path.join(self.robot.dir, f)) for f in self.cfg.get("sources", [])]
        self.record_path = self.robot.own_file("compiled", self.variant)   # its own record, where mark() writes

    # ------------------------------------------------------------------ what's there
    def files(self):
        """{name: path} of every program in the variant's folder (not templates, not the move library listing)."""
        out = {}
        skip = set(self.cfg.get("not_programs", []))
        if not os.path.isdir(self.folder):
            return out
        for f in sorted(os.listdir(self.folder)):
            if f.endswith(".bas") and not f.endswith(".template.bas") and f[:-4] not in skip:
                out[f[:-4]] = os.path.join(self.folder, f)
        return out

    def path(self, name):
        p = self.files().get(name)
        if not p:
            raise ValueError(f"no program called {name!r}")
        return p

    def template(self, name):
        """A generated program's template (where its settings are: in its sources), or None."""
        self.path(name)
        for d in self.sources:
            t = os.path.join(d, name + ".template.bas")
            if os.path.isfile(t):
                return t
        return None

    def generated(self, name):
        """True if the program is made by the regenerate script (never edited by hand)."""
        if self.template(name):
            return True
        with open(self.path(name), encoding="utf-8", errors="replace") as f:
            head = f.read(600)
        return "GENERATED" in head

    @staticmethod
    def describe_text(text, limit=40):
        """What a program is for: its opening comment, up to the first divider line ('====)
        after some text, or the first line that isn't a comment. "" if it has none."""
        out = []
        for raw in text.splitlines()[:limit + 5]:
            s = raw.strip()
            if not s.startswith("'"):
                if s:
                    break
                continue
            body = s[1:].strip()
            if re.fullmatch(r"[=\-_*#~ ]{4,}", body):          # a divider
                if any(out):
                    break
                continue
            out.append(body)
            if len(out) >= limit:
                break
        while out and not out[-1]:
            out.pop()
        return "\n".join(out).strip()

    @staticmethod
    def speaks_text(text):
        """The dialect a program says it speaks on its link, from its "' Speaks: <dialect>" line
        (Software/Links/dialects/), or None: a program that says nothing speaks no dialect (it may
        still beep, show the LCD or send status lines: proposal 0080)."""
        m = SPEAKS_RE.search(text[:8000])
        return m.group(1) if m else None

    @staticmethod
    def summary(name, about, most=200):
        """The description's first sentence, without a leading "<name>.bas:"."""
        first = " ".join(about.split("\n\n", 1)[0].split())
        first = re.sub(rf"^{re.escape(name)}\.bas:\s*", "", first)
        first = re.split(r"(?<=[.!?])\s", first, maxsplit=1)[0]
        if len(first) > most:
            first = first[:most].rsplit(" ", 1)[0] + "…"
        return first[:1].upper() + first[1:]

    def description(self, name):
        with open(self.path(name), encoding="utf-8", errors="replace") as f:
            return self.describe_text(f.read(8000))

    def settings(self, name):
        """The CONST lines of a generated program's template: [{name, value, note}]."""
        t = self.template(name)
        if not t:
            return []
        text = open(t, encoding="utf-8").read()
        return [{"name": m.group(2), "value": int(m.group(3)), "note": m.group(4).split("'", 1)[1].strip() if "'" in m.group(4) else ""}
                for m in CONST_RE.finditer(text)]

    def moves(self, name):
        """How many library moves a generated program takes in (its .moves.txt), or None."""
        t = self.template(name)
        listing = t[:-4] + ".moves.txt" if t else None
        if not listing or not os.path.isfile(listing):
            return None
        return len([m for m in open(listing, encoding="utf-8").read().replace("\n", ",").split(",") if m.strip()])

    # ------------------------------------------------------------------ the record
    @staticmethod
    def _read(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def _unit_records(self):
        """The own records (compiled.json) of the other variants of its unit (the same physical robot): {path: record}."""
        rb, out = self.robot, {}
        for vid, folder in rb.variant_folders().items():
            path = os.path.join(folder, "compiled.json")
            if vid != self.variant and rb.same_unit(vid, self.variant) and os.path.isfile(path) \
                    and os.path.normcase(path) != os.path.normcase(self.record_path):
                out[path] = self._read(path)
        return out

    def record(self):
        """{"variants": {variant: {name: {"compiled": stamp}}}, "on_robot": stamp with "program" and "variant"}: its own
        record, else the nearest up its "from" line's (under that variant's id, so its programs aren't taken for this
        one's), and what's on its unit (the same physical robot) now, whichever variant's record holds it."""
        if os.path.isfile(self.record_path):
            vid, rec = self.variant, self._read(self.record_path)
        else:
            found = self.robot.variant_file("compiled", self.variant)
            vid, rec = (found["from"], self._read(found["path"])) if found and found["same_unit"] and found["from"] else (self.variant, {})
        on = rec.get("on_robot") or next((r["on_robot"] for r in self._unit_records().values() if r.get("on_robot")), None)
        return {"variants": {vid: rec.get("programs", {})}, "on_robot": on}

    def mark(self, name, what, note="", today=None):
        """Record that a program was compiled ("compiled") or downloaded to the robot
        ("downloaded": compiled too). Returns the record."""
        if what not in ("compiled", "downloaded"):
            raise ValueError("what must be compiled or downloaded")
        p = self.path(name)
        stamp = {"sha256": sha(p), "date": today or time.strftime("%Y-%m-%d"), "note": note[:200]}
        own = self._read(self.record_path) if os.path.isfile(self.record_path) else {"programs": {}, "on_robot": None}
        own.setdefault("programs", {})[name] = {"compiled": stamp}
        if what == "downloaded":
            own["on_robot"] = {"program": name, "variant": self.variant, **stamp}
            for path, rec in self._unit_records().items():        # one program on the robot: the others' records say none
                if rec.get("on_robot"):
                    rec["on_robot"] = None
                    self._write(path, rec)
        os.makedirs(os.path.dirname(self.record_path), exist_ok=True)
        self._write(self.record_path, own)
        return self.record()

    @staticmethod
    def _write(path, rec):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2)
            f.write("\n")

    # ------------------------------------------------------------------ checks before compiling
    @staticmethod
    def check_text(text):
        """What roboBASIC is likely to refuse, before you try: [{level, line, text}].
        level "error": a name that's one of its keywords; "note": things that have failed before
        or aren't proven yet (to look at if the compile fails)."""
        found = []
        longest = ("", 0)
        uses = {}
        for i, raw in enumerate(text.splitlines(), 1):
            line = raw.split("'", 1)[0].strip()               # comments out
            if not line:
                continue
            names = []
            m = re.match(r"(?i)DIM\s+([A-Za-z_]\w*)\s+AS\b", line)
            if m:
                names.append(("variable", m.group(1)))
            m = re.match(r"(?i)CONST\s+([A-Za-z_]\w*)\s*=", line)
            if m:
                names.append(("constant", m.group(1)))
            m = re.match(r"([A-Za-z_]\w*):", line)
            if m:
                names.append(("label", m.group(1)))
                if len(m.group(1)) > longest[1]:
                    longest = (m.group(1), len(m.group(1)))
            for kind, n in names:
                if n.upper() in ROBOBASIC_WORDS:
                    found.append({"level": "error", "line": i,
                                  "text": f"the {kind} {n} is a roboBASIC keyword ({n.upper()}): rename it"})
            for word in ("MOD", "MUSIC"):
                if re.search(rf"(?i)\b{word}\b", line):
                    uses.setdefault(word, i)
        if longest[1]:
            found.append({"level": "note", "line": 0,
                          "text": f"longest label: {longest[0]} ({longest[1]} characters; 19 have compiled)"})
        for word, i in uses.items():
            found.append({"level": "note", "line": i, "text": f"uses {word} (first on this line): check it if the compile fails"})
        said = Programs.speaks_text(text)
        if said and said not in dialects():
            line = text[:text.find("Speaks:")].count(chr(10)) + 1
            found.append({"level": "note", "line": line,
                          "text": f"says it speaks {said!r}, which isn't a dialect in Software/Links/dialects/ ({', '.join(sorted(dialects()))})"})
        return found

    def check(self, name):
        return self.check_text(open(self.path(name), encoding="utf-8", errors="replace").read())

    # ------------------------------------------------------------------ made for a variant (proposal 0096)
    GROUPS = {"G6A": range(0, 6), "G6B": range(6, 12), "G6C": range(12, 18), "G6D": range(18, 24),
              "G8A": range(0, 8), "G8B": range(8, 16), "G8C": range(16, 24), "G12": range(0, 12),
              "G16": range(0, 16), "G24": range(0, 24)}

    @staticmethod
    def channels_used(text):
        """The servo channels a roboBASIC program moves or powers: MOVE Gxx with a value given for the channel,
        SERVO n, MOTOR n (a number, not a constant's name)."""
        used = set()
        for raw in text.splitlines():
            line = raw.split("'", 1)[0].strip()
            m = re.match(r"(?i)MOVE\s+(G\w+)\s*,(.*)$", line)
            if m and m.group(1).upper() in Programs.GROUPS:
                chans = Programs.GROUPS[m.group(1).upper()]
                for ch, v in zip(chans, m.group(2).split(",")):
                    if v.strip():
                        used.add(ch)
            m = re.match(r"(?i)(?:SERVO|MOTOR)\s+(\d+)\b", line)
            if m:
                used.add(int(m.group(1)))
        return used

    def _regenerate_module(self):
        script = os.path.normpath(os.path.join(self.robot.dir, self.cfg["regenerate"]))
        spec = importlib.util.spec_from_file_location("_regenerate", script)
        if spec is None or spec.loader is None:
            raise ValueError(f"can't load {script}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def wanted(self):
        """The programs this variant's folder holds (its robot's for_variants rule), in order."""
        mod = self._regenerate_module()
        return mod.for_variants(self.robot).get(self.variant, []) if hasattr(mod, "for_variants") else list(self.files())

    def check_made(self, name, text):
        """What a made program must pass (proposal 0096, step 2): roboBASIC's check (an "error" fails it), the robot's
        own rules (its regenerate script's check_program(name, text, variant): the RoboNova's dart rule), and a note
        for each channel it moves that the variant hasn't (a note until proposal 0092 makes each variant's
        programs use only its channels). [{level, line, text}]."""
        found = self.check_text(text)
        mod = self._regenerate_module()
        if hasattr(mod, "check_program"):
            found += mod.check_program(name, text, self.variant)
        extra = sorted(self.channels_used(text) - set(self.robot.channels(self.variant)))
        if extra:
            found.append({"level": "note", "line": 0, "text": f"moves channel{'s' if len(extra) > 1 else ''} "
                          f"{', '.join(map(str, extra))}, which {self.variant} hasn't (each variant's own channels: proposal 0092)"})
        return found

    def make(self, name):
        """One program made for this variant, now (proposal 0096): {"name", "variant", "text" ("\n" line ends),
        "made_from", "check", "ok" (no error), "file" (where it goes), "same" (the same as the copy there)}.
        ValueError if it can't be made for it."""
        if name not in self.wanted():
            raise ValueError(f"{name} isn't one of {self.variant}'s programs ({', '.join(self.wanted())})")
        text, made_from = self._regenerate_module().make_program(name, self.variant, self.robot)
        check = self.check_made(name, text)
        home = os.path.join(self.folder, name + ".bas")
        same = os.path.isfile(home) and open(home, "rb").read() == text.replace("\n", "\r\n").encode("latin-1")
        return {"name": name, "variant": self.variant, "text": text, "made_from": made_from, "check": check,
                "ok": not any(c["level"] == "error" for c in check), "file": _rel(home), "same": same}

    def write(self, made):
        """Write a made program into its variant's folder (CRLF, as roboBASIC keeps them), unless it fails its
        check. Returns whether it changed the file."""
        if not made["ok"]:
            raise ValueError(f"{made['name']} for {made['variant']} fails its check: not written")
        if made["same"]:
            return False
        os.makedirs(self.folder, exist_ok=True)
        with open(os.path.join(self.folder, made["name"] + ".bas"), "wb") as f:
            f.write(made["text"].replace("\n", "\r\n").encode("latin-1"))
        return True

    def remake(self):
        """Make every one of this variant's programs again and write those that changed (a variant saved:
        proposal 0096, step 4). Returns {"changed": [files], "failed": [why]}."""
        changed, failed = [], []
        for name in self.wanted():
            try:
                made = self.make(name)
                if self.write(made):
                    changed.append(made["file"])
            except ValueError as e:
                failed.append(f"{name}: {e}")
        return {"changed": changed, "failed": failed}

    # ------------------------------------------------------------------ the overview
    def state(self, name, rec=None):
        rec = rec if rec is not None else self.record()
        p = self.path(name)
        now = sha(p)
        compiled = rec.get("variants", {}).get(self.variant, {}).get(name, {}).get("compiled")
        on = rec.get("on_robot") or None
        if on and on.get("variant", self.variant) != self.variant:
            on = None                                   # another variant's program is on the robot
        obj = p[:-4] + ".obj"
        checks = self.check(name)
        about = self.description(name)
        summary = self.summary(name, about)
        with open(p, encoding="utf-8", errors="replace") as f:
            head = f.read(8000)
        speaks = self.speaks_text(head)
        tpl = self.template(name)
        needs = maker.needs_of(open(tpl, encoding="latin-1").read() if tpl else head)
        if not compiled:
            status = "never compiled" if not os.path.isfile(obj) else "not recorded"
        else:
            status = "compiled" if compiled["sha256"] == now else "changed since compiled"
        return {
            "name": name,
            "file": _rel(p),
            "template": _rel(self.template(name)) if self.template(name) else None,
            "generated": self.generated(name),
            "about": about,
            "summary": summary,
            "bytes": os.path.getsize(p),
            "lines": sum(1 for _ in open(p, encoding="utf-8", errors="replace")),
            "moves": self.moves(name),
            "speaks": speaks,
            "settings": self.settings(name),
            "obj": {"date": time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(obj))),
                    "bytes": os.path.getsize(obj)} if os.path.isfile(obj) else None,
            "compiled": compiled,
            "status": status,
            "on_robot": bool(on and on.get("program") == name),
            "on_robot_changed": bool(on and on.get("program") == name and on.get("sha256") != now),
            "needs": needs,                             # what it needs ("' Needs:" line), and what this variant hasn't
            "missing": maker.missing(self.robot, self.variant, needs, self._plan()) if needs else [],
            "errors": sum(1 for c in checks if c["level"] == "error"),
            "checks": checks,
        }

    def _plan(self):
        """What this variant's programs answer by, hear and read (maker.plan), worked out once."""
        if not hasattr(self, "_made_for"):
            self._made_for = maker.plan(self.robot, self.variant)
        return self._made_for

    def overview(self):
        rec = self.record()
        return {"robot": self.robot.name, "variant": self.variant, "folder": _rel(self.folder),
                "language": self.cfg.get("about", self.cfg["language"]),
                "tool": self.tool(), "how": self.cfg.get("how", ""),
                "made_for": self._plan(),                   # how its made programs answer, hear and read (read-only)
                "on_robot": rec.get("on_robot"),
                "programs": [self.state(n, rec) for n in self.files()]}

    # ------------------------------------------------------------------ changing them
    def regenerate(self):
        """Run the robot's regenerate script into a scratch folder and copy over only the
        programs whose text changed (so an unchanged one keeps its date). Returns the changed
        files, relative to the repository."""
        script = os.path.normpath(os.path.join(self.robot.dir, self.cfg["regenerate"]))
        spec = importlib.util.spec_from_file_location("_regenerate", script)
        if spec is None or spec.loader is None:
            raise ValueError(f"can't load {script}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        changed = []
        with tempfile.TemporaryDirectory() as d:
            for made, home in mod.regenerate(d):
                if not os.path.isfile(home) or open(made, "rb").read() != open(home, "rb").read():
                    shutil.copyfile(made, home)
                    changed.append(_rel(home))
        return changed

    def set_settings(self, name, values):
        """Change CONST values in a generated program's template, then regenerate.
        values: {NAME: whole number}. Returns (changed settings, regenerated files)."""
        t = self.template(name)
        if not t:
            raise ValueError(f"{name} has no template: it isn't generated, so change it in roboBASIC")
        known = {s["name"]: s["value"] for s in self.settings(name)}
        for k, v in values.items():
            if k not in known:
                raise ValueError(f"{name} has no setting {k}")
            if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= SETTING_MAX:
                raise ValueError(f"{k}: a whole number from 0 to {SETTING_MAX}")
        todo = {k: v for k, v in values.items() if known[k] != v}
        if not todo:
            return [], []
        raw = open(t, "rb").read()
        crlf = b"\r\n" in raw
        text = raw.decode("utf-8")

        def put(m):
            return m.group(1) + str(todo[m.group(2)]) + m.group(4) if m.group(2) in todo else m.group(0)
        text = CONST_RE.sub(put, text)
        with open(t, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as f:
            f.write(text.replace("\r\n", "\n"))
        return sorted(todo), self.regenerate()

    # ------------------------------------------------------------------ the native tool
    def tool(self):
        """The native programming tool's path, if it's installed here."""
        exe = self.cfg.get("tool")
        return exe if exe and os.path.isfile(exe) else None

    def open_in_tool(self, name):
        """Open a program in the native tool (roboBASIC). Returns what was started."""
        exe = self.tool()
        if not exe:
            raise ValueError(f"{self.cfg.get('tool') or 'the programming tool'} isn't installed on this PC")
        p = self.path(name)
        subprocess.Popen([exe, p], cwd=os.path.dirname(exe))
        return f"opened {_rel(p)} in {os.path.basename(exe)}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--robot", default=None)
    ap.add_argument("--variant", default=None, help="its variant (its main one if not given)")
    ap.add_argument("--check", metavar="PROGRAM", help="list what roboBASIC may refuse in one program")
    ap.add_argument("--regenerate", action="store_true",
                    help="make every variant's programs again, through the robot's own regenerate script (proposal 0096)")
    a = ap.parse_args()
    p = Programs(a.robot, a.variant)
    if a.regenerate:
        changed = p.regenerate()
        print(f"{p.robot.name}: " + (", ".join(changed) if changed else "every program was already up to date"))
        return
    if a.check:
        for c in p.check(a.check):
            print(f"{c['level']:5}  line {c['line']:4}  {c['text']}")
        return
    ov = p.overview()
    on = ov["on_robot"]
    print(f"{ov['robot']}: {ov['language']}; on the robot: "
          + (f"{on['program']} ({on['date']})" if on else "not recorded"))
    for s in ov["programs"]:
        print(f"  {s['name']:30} {'generated' if s['generated'] else 'by hand':9}  {s['status']:23}"
              f" {s['errors']} errors  {s['file']}")


if __name__ == "__main__":
    main()

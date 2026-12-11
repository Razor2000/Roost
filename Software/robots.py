"""Find the robots and their specifics: the shared engines' one way into a robot's folder.

Every robot has a folder <Kind>/<Name>/ with a robot.json in it: two levels down, always
(Humanoid/RoboNova1/, Arm/Thor/, Arm/Moveo/, Car/Tamiya-Baja-King/), and an example of each kind,
to copy from (Humanoid/Example-Humanoid/, Car/Example-Car/, Hexapod/Example-Spider/,
Flying/Example-Quadcopter/, Arm/Example-Arm/: "example": true, only a profile, wiring, a body diagram and its variants;
the arm's move library too). A robot's name is that path, with forward slashes ("Humanoid/RoboNova1", "Arm/Thor").
The engines (Software/Mapping, Software/Simulation, ...) are shared; what belongs to one robot
(its profile, model, URDF, moves, servo settings) lives in its folder, and robot.json says where:

    import robots
    rb = robots.robot("Humanoid/RoboNova1")  # or robots.robot(): the ROBOT env var, else roost.json's "default"
    rb.path("urdf")                          # an absolute path, from robot.json's "paths"
    rb.variants()                            # its variants: stock, and each made from another with add-ons
    rb.stages("sonar")                       # every stage with that variant's status, worked out (its main one if left out)
    rb.data["physics"]["loaded"]             # any other setting
    robots.names()                           # every robot with a robot.json

A robot's folder may also hold Third-Party/ and Private/: kept out of git (.gitignore), never
read by the engines. Standard library only.

**robot.json is the front door** (proposal 0001): who the robot is, its settings, and in "paths"
where every other file of its is, so a robot is found and described from its folder alone
(Development/check_all.py checks every path is there). Every other file has one job and one
writer: **typed** (by the maintainer), **saved** (by the Control Room, through serve.py),
**measured** (from the robot), or **generated** (by a script: never edited by hand).

    path key          its job                                           its writer
    profile           the mapper's description: size, moves, sensors    typed (or saved: ✎ Robot)
    wiring            which channel and AD port each part is on         made from its drawing by Software/body.py --wiring (✎ Robot and the probe save into the drawing)
    body              its body diagram: each part, its parent, axis,    typed (later saved: the Add a robot page)
                      range and spot on the drawing (Software/body.py):
                      stock's; another variant's is its folder's body.json
    model             the 3D model (OpenSCAD)                           typed
    urdf              the simulation's model, and its meshes            generated (generate_urdf.py)
    moves             the folder of its move tools                      typed (code)
    library           every move, checked for balance                   generated (build_library.py)
    variants          its variants, a folder each (Variants/<Folder>/   typed, or saved (✎ Stages)
                      variant.json: add-ons, settings, its unit, notes
                      on each shared stage: how, records, its run; proposal
                      0115), and each one's own files beside it
                      (body.json, compiled.json: variant_file());
                      what's about all of them is robot.json "variants"
    joint_map         each channel's joint, offset and direction        typed (later measured: proposal 0042)
    balance_check     its static balance check                          typed (code)
    physics_results   every move on every variant                       generated (physics/matrix.py)
    player_data       the simulation player's data                      generated (player_export)
    player_export     the script that makes player_data                 typed (code)
    programs          its own programs                                  generated from templates
    firmware          its controllers' firmware, as recorded            typed
    sessions          its filming sessions, with each step              typed
    sessions_built    those sessions with their timelines               generated (Filming/make_sessions.py)
    arm_moves         an arm's basic moves                              typed
    checks            its own checks: a module with CHECKS (Software/   typed (code)
                      checks.py, proposal 0099), run by the Control Room

"tests" (outside "paths"): its own code's tests, files in its folder, each run as one of its checks in the Control
Room, never by Development/check_all.py ({"file", "slow": true} for one taking seconds: queued, not run).

Settings outside "paths" are typed: "name", "kind", "summary" and "series" make the robot's row
in README.md's robot table (Development/make_robot_table.py). A result reads only the sections it lists (Decision 0031),
so editing one nothing reads (a note, the warnings) marks no result out of date.
"""

import json
import os
import re

import addons  # the add-ons' format and what each changes (Software/addons.py)
import body    # its body drawing: the body's channels (Software/body.py, Decision 0045)
import jsonc   # JSON with // comments (Software/jsonc.py, beside this file)
import ports as portlib   # the port format (Software/ports.py, proposal 0080)

TRANSPORTS = ("serial", "ble-nus", "websocket")   # the kinds of "pc" that are a transport (Software/Links/transports/)

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def default_name(root=None):
    """The robot meant when none is named: roost.json's "default" (the project's choice, data: never typed in an
    engine), else the first robot folder there is (names()). None with no robot at all."""
    root = root or ROOT
    try:
        with open(os.path.join(root, "roost.json"), encoding="utf-8") as f:
            want = json.load(f).get("default")
    except (OSError, ValueError):
        want = None
    there = names(root)
    return want if want in there else (there[0] if there else None)
STAGES = os.path.join(ROOT, "Software", "stages.json")    # the stages every robot goes through, in four phases (proposal 0048)
STATUSES = ("not started", "PC-tested", "simulated", "robot-tested")   # the project's status words, worst first


class Robot:
    def __init__(self, name):
        name = name.replace("\\", "/").strip("/")
        if name not in names():                  # only a listed robot: never a path out of the repository
            raise ValueError(f"no robot called {name} (no {name}/robot.json); robots: {names()}")
        self.name = name
        self.dir = os.path.join(ROOT, *name.split("/"))
        manifest = os.path.join(self.dir, "robot.json")
        self.data = jsonc.load(manifest)          # robot.json may carry // comments
        if "variants" not in self.data.get("paths", {}):     # every robot has its variants from the start
            raise ValueError(f'{name}/robot.json names no variants ("paths": "variants"): every robot needs them, '
                             "a stock variant at least, with its notes on the shared stages (Software/stages.json)")

    # ------------------------------------------------------------ variants (proposal 0048; a folder each, 0115)
    @classmethod
    def at(cls, name, root):
        """The robot called name in a repository at root (a test's copy of it: names(root) lists it), read from
        there; the same as Robot(name) for this repository."""
        root = os.path.normpath(root)
        if root == os.path.normpath(ROOT):
            return cls(name)
        if name not in names(root):
            raise ValueError(f"no robot folder called {name!r}")
        rb = cls.__new__(cls)
        rb.name, rb.dir = name, os.path.join(root, *name.split("/"))
        rb.data = jsonc.load(os.path.join(rb.dir, "robot.json"))
        return rb

    def variant_folders(self):
        """Its variants' folders, {id: absolute path}: each folder of its Variants/ (robot.json "paths": "variants")
        with a variant.json in it, its id the folder's name in small letters (proposal 0115)."""
        top = self.path("variants")
        if not os.path.isdir(top):
            return {}
        return {f.lower(): os.path.join(top, f) for f in sorted(os.listdir(top))
                if os.path.isfile(os.path.join(top, f, VARIANT_FILE))}

    def file(self):
        """Its variants as one dict, as variants.json had them (proposal 0115: in memory nothing changes):
        {"about", "mass_g", "move_channels", "main", "variants": {id: {...}}}, made from robot.json's "variants"
        ({"about", "mass_g", "move_channels", "main", "order"}) and each folder's variant.json, in "order" (a
        folder not in it after, by name); or, while one is being tried (with_file), that one."""
        tried = getattr(self, "_file", None)
        if tried:
            return tried
        section = self.data.get("variants") or {}
        out = {k: v for k, v in section.items() if k not in ("order", "folders")}
        folders = self.variant_folders()
        order = [v for v in section.get("order", []) if v in folders] + [v for v in folders if v not in section.get("order", [])]
        out["variants"] = {vid: jsonc.load(os.path.join(folders[vid], VARIANT_FILE)) for vid in order}
        return out

    def save_file(self, data):
        """Write its variants (a dict as file() gives it) back: robot.json's "variants" ({"about", "mass_g",
        "move_channels", "main", "order"}, and "folders" for an id whose folder isn't named as folder_name() would
        name it: its // comments and the rest of it kept) and one variant.json a variant, in its folder (made for a
        new one: folder_of(); a variant.json's opening // comments kept). A folder
        whose variant isn't in data is refused, never deleted (move it to the Recycle Bin by hand). Returns the
        files written, relative to the robot's folder."""
        vs = data.get("variants") or {}
        folders = self.variant_folders()
        gone = [vid for vid in folders if vid not in vs]
        if gone:
            raise ValueError(f"{self.name}: the folders of {', '.join(gone)} would be left with no variant: "
                             "move them to the Recycle Bin by hand first (nothing here deletes a variant)")
        section = {k: data[k] for k in SECTION_ORDER if k in data and k not in ("order", "folders")}
        section.update({k: x for k, x in data.items() if k not in FILE_KEYS and k != "folders"})
        section["order"] = list(vs)
        top = self.path("variants")
        named = {vid: os.path.basename(folders.get(vid) or os.path.join(top, self.folder_of(vid))) for vid in vs}
        hand = {vid: f for vid, f in named.items() if f != folder_name(vid)}   # a hand-named folder (RoboNova-1B)
        if hand:
            section["folders"] = hand
        manifest = os.path.join(self.dir, "robot.json")
        text = open(manifest, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in text else "\n"
        text = jsonc_set(text, ["variants"], dumps_section(section).replace("\n", nl))
        written = []
        for vid, v in vs.items():
            folder = folders.get(vid) or os.path.join(top, named[vid])
            path = os.path.join(folder, VARIANT_FILE)
            head, vnl = [], "\n"
            if os.path.isfile(path):
                old = open(path, encoding="utf-8", newline="").read()
                vnl = "\r\n" if "\r\n" in old else "\n"
                head = leading_comments(old)
            else:
                head = variant_head(self.data.get("name") or self.name)
            new = dumps_variant(v, head).replace("\n", vnl)
            if not os.path.isfile(path) or open(path, encoding="utf-8", newline="").read() != new:
                os.makedirs(folder, exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(new)
                written.append(os.path.relpath(path, self.dir).replace(os.sep, "/"))
        with open(manifest, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        written.append("robot.json")
        self.data = jsonc.loads(text)
        return written

    def with_file(self, data):
        """The same robot with its variants as data, to check or preview an edit before it's
        written (serve.py's new variant): problems(), redo() and summary() all read it."""
        rb = Robot.__new__(Robot)
        rb.name, rb.dir, rb.data, rb._file = self.name, self.dir, self.data, data
        return rb

    def variants(self):
        """Its variants, {id: {"name", "from", "addons", "notes", ...}}, stock first."""
        return self.file()["variants"]

    def variant_path(self, variant):
        """Where a variant's variant.json is (proposal 0115), relative to the repository, with forward slashes:
        its folder's, or, for one not saved yet, the one save_file() would make (a robot outside the repository, a
        test's: the whole path)."""
        folder = self.variant_folders().get(variant) or os.path.join(self.path("variants"), self.folder_of(variant))
        path = os.path.join(folder, VARIANT_FILE)
        try:
            return os.path.relpath(path, ROOT).replace(os.sep, "/")
        except ValueError:                                    # on another drive
            return path.replace(os.sep, "/")

    def folder_of(self, variant):
        """A variant's folder's name: robot.json "variants" "folders" names a hand-named one ({"robonova-1b":
        "RoboNova-1B"}, as the hosted copy finds it: js/variantsfile.js), else folder_name()."""
        named = (self.data.get("variants") or {}).get("folders") or {}
        return named.get(variant) or folder_name(variant)

    # ------------------------------------------------------------ units: which physical robot (proposal 0115)
    def unit(self, variant=None):
        """Which physical robot a variant is (its main one if not named): its own "unit" ("RoboNova-1"), else the unit
        of the variant it's made from, else (made from none, with none) the robot's name: its only one. Two variants
        with the same unit are one robot as fitted at two times; with different units, two robots."""
        vs, at, seen = self.variants(), variant or self.main(), set()
        while at in vs and at not in seen:
            seen.add(at)
            if vs[at].get("unit"):
                return vs[at]["unit"]
            at = vs[at].get("from")
        return self.name

    def same_unit(self, a, b):
        """Are two of its variants the same physical robot (unit())?"""
        return self.unit(a) == self.unit(b)

    def variant_file(self, item, variant=None):
        """A variant's own file of one item (proposal 0115; 0117 lists the items): "body" (its body drawing),
        "zeros", "compiled" (what was compiled for it and what's on the robot), any other name the same way: the
        <item>.json in its folder, else the nearest up its "from" line, else the robot's own (robot.json "paths":
        item, stock's: its body.json). {"path" (absolute), "from": the variant it came from (None: the robot's
        own), "same_unit": whether that's the same physical robot (the robot's own counts as its first
        variant's)}, or None if there's none."""
        variant = variant or self.main()
        vs, folders, name = self.variants(), self.variant_folders(), f"{item}.json"
        at, top, seen = variant, variant, set()
        while at in vs and at not in seen:
            seen.add(at)
            path = os.path.join(folders.get(at) or os.path.join(self.path("variants"), self.folder_of(at)), name)
            if os.path.isfile(path):
                return {"path": path, "from": at, "same_unit": self.same_unit(at, variant)}
            top, at = at, vs[at].get("from")
        if self.has(item) and os.path.isfile(self.path(item)):
            return {"path": self.path(item), "from": None, "same_unit": top not in vs or self.same_unit(top, variant)}
        return None

    def own_file(self, item, variant):
        """Where a variant's own file of an item is, or would be written (its folder's <item>.json), absolute."""
        folder = self.variant_folders().get(variant) or os.path.join(self.path("variants"), self.folder_of(variant))
        return os.path.join(folder, f"{item}.json")

    def addon_sections(self, variant=None):
        """The add-on lists a saved result stands for (Decision 0044): the fingerprint names
        ("Humanoid/RoboNova1/Variants/Stock/variant.json#addons", proposal 0115) of the variants (or the one
        named), an empty list too, so a first add-on counts. A result records them with what it was made from, so
        changing a variant's add-ons makes the results that stand for it out of date."""
        return [f"{self.variant_path(vid)}#addons" for vid in self.variants()
                if variant is None or vid == variant]

    # ------------------------------------------------------------ made from another (Decision 0045)
    def made_from(self):
        """The robot this one was made from by a body change, and which of its variants: robot.json
        "made_from": {"robot": "Humanoid/RoboNova1", "variant": "current"} (the variant left out: that
        robot's main one), as (Robot, variant id). None for a robot made from none, or one that
        names a robot or variant that isn't there (robots.problems says so)."""
        m = self.data.get("made_from")
        if not isinstance(m, dict) or m.get("robot") == self.name or m.get("robot") not in names():
            return None
        rb = Robot(m["robot"])
        v = m.get("variant") or rb.main()
        return (rb, v) if v in rb.variants() else None

    def ancestors(self):
        """The robots this one was made from, nearest first (a loop stops at its first repeat)."""
        out, seen, at = [], {self.name}, self.made_from()
        while at and at[0].name not in seen:
            out.append(at[0])
            seen.add(at[0].name)
            at = at[0].made_from()
        return out

    def made_into(self):
        """The robots made from this one: [{"robot", "name"}], in name order."""
        out = []
        for n in names():
            if n == self.name:
                continue
            d = jsonc.load(os.path.join(ROOT, *n.split("/"), "robot.json"))
            if isinstance(d.get("made_from"), dict) and d["made_from"].get("robot") == self.name:
                out.append({"robot": n, "name": d.get("name", n)})
        return out

    def main(self):
        """The variant shown when none is named: its "main", else stock."""
        return self.file().get("main", "stock")

    def addons(self):
        """Every add-on it can use: the generic ones (Software/Addons/), then the real parts of the
        robots it was made from (their Addons/, farthest first: Decision 0045 shares them), then
        its own (its Addons/<Folder>/addon.json); the nearer winning a shared id."""
        out = dict(addons.generic())
        for rb in reversed(self.ancestors()):
            out.update(addons.in_folder(os.path.join(rb.dir, "Addons")))
        out.update(addons.in_folder(os.path.join(self.dir, "Addons")))
        return out

    def fitted(self, variant=None):
        """A variant's add-ons with their settings filled in: [(add-on, settings)]."""
        known, out = self.addons(), []
        for f in self.variants()[variant or self.main()].get("addons", []):
            a = known[f["addon"]]
            out.append((a, addons.settings(a, f.get("settings"))))
        return out

    def sensors(self, variant=None):
        """A variant's sensors and inputs (proposal 0105), from its add-ons, never typed: every fitted add-on with a
        pin, or that senses something (SENSES), one entry per pin: {addon, name, pin ("AD3", or None), port (the AD
        port's number, or None), gives (what it senses), input (it gives commands, not a reading: the IR receiver),
        simulated (the simulator models it: its "simulate"), read (what its program block says a reading means:
        fallen, absent_above, note), at (the part on the variant's drawing that names it, or None)}."""
        variant = variant or self.main()
        b = body.load(self, variant) if body.own_drawing(self, variant) else body.load(self)   # its own, else stock's
        drawn, parts = {}, body.parts(b or {})
        for n, p in parts.items():
            if p.get("addon") and p.get("type") == "sensor":
                drawn.setdefault(p["addon"], n)

        def spot(a):       # where its part is on the drawing's main view, and the way it points (the probe's live view)
            p = parts.get(drawn.get(a), {})
            return {"xy": (p.get("at") or {}).get("main"), "points": p.get("points")}
        out = []
        for a, s in self.fitted(variant):
            im = addons.impact(a, s, self.data.get("kind"))
            pins, gives = [p for p in (im.get("pins") or []) if p], list(im.get("gives") or [])
            if not pins and not set(gives) & set(SENSES):
                continue
            prog = (a.get("program") or {}).get("robobasic") or {}
            read = {k: prog[k] for k in ("fallen", "absent_above", "note") if k in prog}
            for i, pin in enumerate(pins or [None]):
                m = re.fullmatch(r"AD(\d+)", str(pin or ""), re.I)
                out.append({"addon": a["id"], "name": a.get("name", a["id"]) + (f" ({i + 1})" if len(pins) > 1 else ""),
                            "pin": pin, "port": int(m.group(1)) if m else None,
                            "gives": [g for g in gives if g in SENSES], "input": not gives,
                            "simulated": bool(a.get("simulate")), "read": read, "at": drawn.get(a["id"]), **spot(a["id"])})
        return out

    def drawn_addons(self, variant=None):
        """A variant's fitted add-ons that its drawing places but that aren't a joint or a sensor (a Bluetooth
        module, a display): [{name (the part's), addon, xy (its place on the main view)}], for the probe's live view."""
        variant = variant or self.main()
        b = body.load(self, variant) if body.own_drawing(self, variant) else body.load(self)   # its own, else stock's
        fitted = {a.get("id") for a, _ in self.fitted(variant)}
        return [{"name": n, "addon": p["addon"], "xy": p["at"]["main"]} for n, p in body.parts(b or {}).items()
                if p.get("addon") in fitted and p.get("type") in ("other", "controller", "battery") and (p.get("at") or {}).get("main")]

    def changed(self, variant):
        """The add-ons a variant adds, removes or sets up differently from the one it was made from:
        [(add-on, settings)] (a removed one as its parent had it)."""
        v = self.variants()[variant]
        if not v.get("from"):
            return []
        known = self.addons()
        mine = [(f["addon"], f.get("settings") or {}) for f in v.get("addons", [])]
        theirs = [(f["addon"], f.get("settings") or {}) for f in self.variants()[v["from"]].get("addons", [])]
        diff = [x for x in mine if x not in theirs] + [x for x in theirs if x not in mine]
        return [(known[i], addons.settings(known[i], st)) for i, st in diff if i in known]

    def redo(self, variant):
        """What a variant redoes against the one it was made from: ("all" | "some", [stage keys], [why])
        (Software/addons.py redo: from its add-ons' impact; a big change redoes every stage)."""
        if not self.variants()[variant].get("from"):
            return "all", [], ["the first variant: every stage"]
        f = self.file()
        return addons.redo(self.changed(variant), f.get("mass_g"), self.moved_channels(),
                           [st["key"] for st in stages()])

    # ------------------------------------------------------------ its controller (proposal 0080, step B1)
    def controller(self):
        """Its controller's section of robot.json, {"name", "about", "channels", "ports"} ({} without one)."""
        c = self.data.get("controller")
        return c if isinstance(c, dict) else {}

    def controller_channels(self):
        """The channels its controller has: first..last of its "channels" [first, last] as a list; None if it doesn't say."""
        c = self.controller().get("channels")
        if isinstance(c, list) and len(c) == 2 and all(_whole(x) and x >= 0 for x in c) and c[0] <= c[1]:
            return list(range(c[0], c[1] + 1))
        return None

    def ports(self):
        """Its controller's ports, {kind: entry} (Software/ports.py); None if it doesn't list them."""
        p = self.controller().get("ports")
        return p if isinstance(p, dict) else None

    def supply_ma(self):
        """What its supply gives, in mA (robot.json "power": {"supply_ma"}); None if it doesn't say."""
        p = self.data.get("power")
        s = p.get("supply_ma") if isinstance(p, dict) else None
        return s if isinstance(s, (int, float)) and not isinstance(s, bool) and s > 0 else None

    # ------------------------------------------------------------ channels (Decision 0045)
    def body_channels(self):
        """The body's channels: the joints its own drawing gives (Software/body.py body_channels);
        [] for a robot with no drawing."""
        b = body.load(self) if self.has("body") else None
        return body.body_channels(b) if b else []

    def channels(self, variant=None):
        """A variant's channels (its main one if not named): the body's, its add-ons' "channels",
        and those its own drawing gives its add-ons' parts. What a command for it may reach."""
        v = variant or self.main()
        out = set(self.body_channels())
        mine = set()
        for a, s in self.fitted(v):
            out |= set(addons.impact(a, s)["channels"])
            mine.add(a["id"])
        # its drawing (its own, else composed: Software/body.py drawing()): the parts there of the add-ons it has
        b = body.drawing(self, v)
        if b:
            out |= {c for a, cs in body.addon_channels(b).items() if a in mine for c in cs}
        return sorted(out)

    def moved_channels(self):
        """The channels the moves drive: the body's, and any the move library still drives besides
        (robot.json "variants" "move_channels", until a robot's moves are cut to its body: proposal 0078).
        An add-on taking one of these is a big change (Software/addons.py redo)."""
        return sorted(set(self.body_channels()) | set(self.file().get("move_channels", [])))

    def notes(self, variant=None):
        """A variant's notes on the shared stages, {stage key: {"how", "note", "run", records..., ...}} (its main one
        if not named): its own, and for a stage its add-ons don't make it redo, the one it was made from's (marked
        "from": that variant). A stage to redo with no note of its own keeps how it's done, with the status the one it
        was made from has on it ("before", worked out: stages()) and "redo": true. From a variant of another unit
        (another physical robot, unit()), a note is the design's only (carried()): how it's done, its program, a run
        record of PC-tested or simulated; never a robot-tested run or a record, what the other robot had is in
        "other_unit". A robot made from another (Decision 0045) is another unit: its first variant keeps that robot's
        notes on the stages that carry over (stages.json "carries": Switch on, Native program control) where it has none of its own, so carried, marked
        "from": that variant and "from_robot": that robot; every later stage starts again. No note holds a status: a
        stage's status is worked out (stage_status, Decision 0056)."""
        variant = variant or self.main()
        v = self.variants()[variant]
        own = dict(v.get("notes", {}))
        if not v.get("from"):
            origin = self.made_from()
            if origin:
                theirs, unit = origin[0].notes(origin[1]), origin[0].unit(origin[1])
                had = {st["key"]: st for st in origin[0].stages(origin[1])}
                for st in stages():
                    if st.get("carries") and st["key"] not in own and st["key"] in theirs:   # stages.json "carries"
                        own[st["key"]] = {**carried(theirs[st["key"]], unit, had.get(st["key"])), "from": origin[1], "from_robot": origin[0].name}
            return own
        parent = self.notes(v["from"])
        had = {st["key"]: st for st in self.stages(v["from"])}     # the one it was made from's statuses, worked out
        other = None if self.same_unit(variant, v["from"]) else self.unit(v["from"])   # made from another robot's
        how, keys, _ = self.redo(variant)
        out = {}
        for st in stages():
            k = st["key"]
            if k in own:
                out[k] = own[k]
            elif how == "some" and k not in keys:
                if k in parent:
                    kept = parent[k] if other is None else carried(parent[k], other, had.get(k))
                    out[k] = {**kept, "from": parent[k].get("from", v["from"])}
            elif k in parent:                          # done again: how it's done (and its program) kept, not its records
                kept = {f: parent[k][f] for f in ("how", "program", "move", "script") if f in parent[k]}
                was = (had.get(k) or {}).get("status", "not started")
                if was in ("not for this robot",):
                    was = "not started"
                if was != "not started" or kept:
                    out[k] = {**kept, **({"before": was, "redo": True} if was != "not started" else {})}
        return out

    def stages(self, variant=None):
        """Every shared stage, in order, with a variant's notes on it (its main one if not named):
        [{"n", "key", "name", "test", "phase", "phase_name", "title" (its "how", else the stage's
        name), "status", "date", "note", "run", records...}]. Its status is worked out (stage_status, Decision 0056,
        proposal 0117), never read from a note: from the information it "leaves" (judged on the variant's body
        drawing, a drawing from another unit counting only as documented), the records its actions leave, and its run
        record. One not for its kind is "not for this robot". A stage the variant can't do (its "needs": can()) says why
        in "cant" ("needs a grip"): greyed, left out of its count and never where it is now (proposal 0093). A stage
        that holds a variant without something ("held_without": "talks_back", stage 2: proposal 0109, Decision 0058)
        says in "held" what it needs and what would give it ("needs a link: ..."): counted, never greyed, so the
        variant stays there until it's given one."""
        variant = variant or self.main()
        notes, kind, out = self.notes(variant), self.data.get("kind", ""), []
        known, ctx = {}, {}
        own_notes = self.variants()[variant].get("notes", {})

        def context():                                   # what a status is judged on, read once and only when needed
            if not ctx:
                f = self.variant_file("body", variant)
                try:
                    ctx["body"] = body.drawing(self, variant)
                except (OSError, ValueError, KeyError):
                    ctx["body"] = None
                ctx["same_unit"] = True if f is None else f["same_unit"]
                ctx["own"] = body.own_drawing(self, variant)
                how, keys, _ = self.redo(variant)
                ctx["redo"] = set() if not self.variants()[variant].get("from") else \
                    {st["key"] for st in stages()} if how == "all" else set(keys)
            return ctx
        example = bool(self.data.get("example"))
        for st in stages():
            note = notes.get(st["key"], {})
            row = {**st, **{k: v for k, v in note.items() if k != "how"}, "title": note.get("how") or st["name"]}
            if not applies(st, kind):
                row["status"] = "not for this robot"
            elif example:                                # a demo robot: its run records stand (Decision 0035)
                row["status"], date = stage_status(st, note, None, example=True)
                if date:
                    row["date"] = date
            else:
                c = context()
                # a stage its add-ons make it do again, not done again yet: what it was made from measured doesn't count
                fresh = st["key"] in c["redo"] and st["key"] not in own_notes and not c["own"]
                row["status"], date = stage_status(st, note, c["body"], c["same_unit"] and not fresh)
                if date:
                    row["date"] = date
            if st.get("held_without") == "talks_back" and row["status"] != "not for this robot":
                if "talks_back" not in known:
                    known["talks_back"] = self.can("talks_back", variant)
                if not known["talks_back"]:
                    row["held"] = self.needs_link(variant)
            need = st.get("needs")
            if need and row["status"] != "not for this robot":
                if need not in known:
                    known[need] = self.can(need, variant)
                if not known[need]:
                    row["cant"] = need_words(need)
            out.append(row)
        return out

    def needs_link(self, variant=None):
        """What a variant with no link is held at stage 2 by (proposal 0109, Decision 0058): "needs a link: why it has
        none; the add-ons that would give it one (any of them, by name)", from talks_back() and the add-ons it can use
        whose impact talks back."""
        why = self.talks_back(variant)[1]
        give = [a.get("name", i) for i, a in self.addons().items() if addons.impact(a, addons.settings(a))["talks_back"]]
        return f"needs a link: {why}" + (f"; an add-on would give it one: {', '.join(give)}" if give else
                                          "; none of its add-ons gives one yet")

    def information(self, variant=None):
        """The information list (stages.json "information", proposal 0117) for a variant (its main one if not named),
        each item with where the variant has it from: {key: {"name", "whose", "stage", ..., "file": the item's file
        ("body", "calibration", ...: its "where"'s first <name>.json, None for robot.json's or variant.json's),
        "found": whether there's one, "from": the variant whose file it is (None: the robot's own), "unit": that
        physical robot, "same_unit": whether it's this one, "tested": when it's another, the date its stage was
        robot-tested there, else None}}. js/readiness.js shows an item from another robot as documented at most."""
        variant = variant or self.main()
        out, rows = {}, {}
        for key, it in information().items():
            m = re.match(r"(\w+)\.json", it.get("where", ""))
            item = m.group(1) if m and m.group(1) not in ("robot", "variant") else None
            f = self.variant_file(item, variant) if item else None
            row = {**it, "file": item, "found": f is not None, "from": None, "unit": self.unit(variant), "same_unit": True, "tested": None}
            if f is not None:
                src = f["from"]
                if src is None:                            # the robot's own: its first variant's, up this one's line
                    vs, src, seen = self.variants(), variant, set()
                    while vs.get(src, {}).get("from") and src not in seen:
                        seen.add(src)
                        src = vs[src]["from"]
                    row["from"] = None
                else:
                    row["from"] = src
                row["unit"], row["same_unit"] = self.unit(src), f["same_unit"]
                if not f["same_unit"]:
                    if src not in rows:
                        rows[src] = {st["key"]: st for st in self.stages(src)}
                    there = rows[src].get(it["stage"], {})
                    row["tested"] = there.get("date") if there.get("status") == "robot-tested" else None
            out[key] = row
        return out

    def programs_dir(self, variant=None):
        """Where a variant's programs are, as downloaded (proposal 0060): Programs/<variant>/ (paths "programs")."""
        return os.path.join(self.path("programs"), variant or self.main())

    def can(self, need, variant=None):
        """Can this variant do what a stage "needs"? "talks_back": talks_back(); any other word: one of its
        add-ons gives it (proposal 0093). A grip may be the body's own too: a joint in its drawing that grips
        (axis "grips"), or an arm's gripper (robot.json "arm": {"gripper": ...}: the Moveo's, the Thor's)."""
        if need == "talks_back":
            return self.talks_back(variant)[0]
        if any(need in addons.impact(a, s)["gives"] for a, s in self.fitted(variant)):
            return True
        if need == "grip" and ((self.data.get("controller") or {}).get("gcode") or {}).get("gripper"):
            return True                                   # an arm's gripper, on its controller
        axis = (addons.WORDS["gives"].get(need) or {}).get("body_axis")   # a joint drawn this way gives it too (types.json)
        if axis:
            b = body.drawing(self, variant or self.main())
            return any(str(p.get("axis", "")).lstrip("-") == axis for p in body.parts(b or {}).values())
        return False

    def counted(self, variant=None):
        """The stages that count for a variant (proposal 0093): for its kind, and none it can't do."""
        return [st for st in self.stages(variant) if st["status"] != "not for this robot" and not st.get("cant")]

    def steps(self, variant=None):
        """stages(variant), each with its actions filled from the variant's note (fill_actions):
        what its project page shows (proposal 0047). One list a stage (proposal 0109): every stage from 2 on assumes
        the link stage 2 proves."""
        notes = self.notes(variant)
        return [{**st, "actions": fill_actions(st, notes.get(st["key"], {}))} for st in self.stages(variant)]

    def drawn_mounts(self, variant=None):
        """The mounts its drawing's parts already fill, one name per part: the "mount" of every part of the
        variant's drawing (its own, else composed: a composed part names no mount, its add-on fills it)."""
        v = variant or self.main()
        b = body.drawing(self, v)
        return [p["mount"] for p in body.parts(b or {}).values() if p.get("mount")]

    def fit(self, variant=None):
        """Whether a variant's add-ons fit it (proposal 0087, step C1): addons.fit() over its controller's
        ports, channels, mounts and supply, and its drawing's parts. {"used", "have", "problems", "warnings"}.
        The spare servo sockets are worked out here, never typed: when the controller lists ports but no
        "servo", its channels less the body's are its servo ports (none left: no entry, so an add-on that
        needs one is told it has none)."""
        variant = variant or self.main()
        kind = self.data.get("kind", "")
        ps, channels = self.ports(), self.controller_channels()
        if ps is not None and "servo" not in ps and channels is not None:
            spare = len(channels) - len(self.body_channels())
            if spare > 0:
                ps = {**ps, "servo": {"way": "out", "count": spare}}
        return addons.fit(self.fitted(variant), ps, channels, body.mounts(kind, self.data.get("mounts")),
                          self.supply_ma(), kind, self.drawn_mounts(variant))

    def talks(self, variant=None):
        """How a variant talks while its program runs (proposal 0080, step C1): {"how": "live" | "signs" |
        "nothing" | None, "transports": [...], "signs": [...], "sign": str | None, "why": text}.
        None: nothing says yet how the PC reaches its ports (links()); live: it has a link (the transports);
        signs: no link, but a port that shows its steps to a person (a buzzer's beeps, an LCD's text,
        in that order), where "sign" is the one its variant picked ("sign" in its variant.json), or the only one;
        nothing otherwise. A port with "empty_until" counts only once an add-on fills its kind."""
        lk, lk_why = self.links(variant)
        if lk is None:
            return {"how": None, "transports": [], "signs": [], "sign": None, "why": lk_why}
        if lk:
            return {"how": "live", "transports": lk, "signs": [], "sign": None, "why": f"live: {', '.join(lk)}"}
        fitted = [(a, addons.impact(a, s)) for a, s in self.fitted(variant)]
        filled = {k for _a, im in fitted for k, n in im["ports"].items() if n > 0}
        entries = list((self.ports() or {}).items()) + [kv for _a, im in fitted for kv in im["provides"].get("ports", {}).items()]
        pcs = {e["pc"] for k, e in entries if isinstance(e, dict) and "pc" in e and (not e.get("empty_until") or k in filled)}
        signs = [sign for sign, pc in SIGNS if pc in pcs]
        if not signs:
            return {"how": "nothing", "transports": [], "signs": [], "sign": None, "why": "says nothing while it runs"}
        picked = self.variants()[variant or self.main()].get("sign")
        sign = signs[0] if len(signs) == 1 else (picked if picked in signs else None)
        why = (f"signs only: {SIGN_WORDS[sign]}" if sign else "two signs: pick one on its How it talks card")
        return {"how": "signs", "transports": [], "signs": signs, "sign": sign, "why": why}

    def port_table(self, variant=None):
        """Its controller's ports for a variant, as the How it talks card and Control's link column show them
        (proposal 0080, step D5): [{"kind", "label", "count", "used", "by": [add-on names], "carries", "pc", "baud",
        "way"}], in robot.json's order, then a port an add-on brings of its own (its "from": the add-on's name).
        [] for a robot that lists no ports."""
        fitted = [(a, addons.impact(a, s)) for a, s in self.fitted(variant)]
        rows = []
        for kind, e in (self.ports() or {}).items():
            if not isinstance(e, dict):
                continue
            by = [a.get("name", a.get("id", "?")) for a, im in fitted for _ in range(im["ports"].get(kind, 0))]
            rows.append({"kind": kind, "label": e.get("label", kind), "count": e.get("count", 1), "used": len(by),
                         "by": by, "carries": e.get("carries", []), "pc": e.get("pc"), "baud": e.get("baud"),
                         "way": e.get("way", "")})
        for a, im in fitted:
            for kind, e in (im["provides"].get("ports") or {}).items():
                if isinstance(e, dict):
                    rows.append({"kind": kind, "label": e.get("label", kind), "count": e.get("count", 1), "used": 0, "by": [],
                                 "carries": e.get("carries", []), "pc": e.get("pc"), "baud": e.get("baud"),
                                 "way": e.get("way", ""), "from": a.get("name", a.get("id", "?"))})
        for a, im in fitted:                            # a link add-on: how the PC reaches the port it fills
            if im["pc"]:
                for row in rows:
                    if a.get("name", a.get("id")) in row["by"] and not row["pc"]:
                        row["pc"] = im["pc"]
        return rows

    def talks_back(self, variant=None):
        """Can this variant send to the PC while its program runs? (bool, why) (proposal 0061):
        from talks() when that says how (off, with its why, when signs or nothing; on when live, saying
        who gives the link as below, else the live transports); else
        on if its controller does (robot.json "talks_back") or one of its add-ons does (its impact
        "talks_back": the name of the first); off otherwise, and why not."""
        t = self.talks(variant)
        if t["how"] is not None and t["how"] != "live":
            return False, t["why"]
        if self.data.get("talks_back"):
            return True, f"its controller ({self.controller().get('name') or self.data.get('name', self.name)}) talks back"
        for a, s in self.fitted(variant):
            if addons.impact(a, s)["talks_back"]:
                return True, f"{a.get('name', a['id'])} gives it a link"
        if t["how"] == "live":                       # a live link no add-on or controller flag names: say it as talks() does
            return True, t["why"]
        return False, "its controller can't talk back and none of its add-ons gives it a link"

    def links(self, variant=None):
        """How the PC can reach this variant while it runs (proposal 0080, step A2e): (transports, why).
        transports: the transports (Software/Links/transports/) of its live ports, from its controller's
        ports (robot.json "controller": {"ports": ...}), its add-ons' own ports ("provides") and its link
        add-ons ("pc"); a port is live when it carries commands, isn't waiting for an add-on
        ("empty_until") and the PC reaches it by a transport. None while nothing in the robot or its
        add-ons says how the PC reaches it yet (steps B1 and B2): then the page offers what it always has."""
        transports = [p for p in portlib.PCS if p in TRANSPORTS]
        found, said = [], False

        def live(entries):
            nonlocal said
            for e in (entries or {}).values():
                if isinstance(e, dict) and "pc" in e:
                    said = True
                    if e["pc"] in transports and "commands" in e.get("carries", []) and not e.get("empty_until"):
                        found.append(e["pc"])
        live(self.ports())
        for a, s in self.fitted(variant):
            im = addons.impact(a, s)
            live(im["provides"].get("ports"))
            if im["pc"]:
                said = True
                if im["pc"] in transports:
                    found.append(im["pc"])
        if not said:
            return None, "its ports don't say yet how the PC reaches them: proposal 0080, steps B1 and B2"
        out = list(dict.fromkeys(found))
        return out, (f"its live link: {', '.join(out)}" if out else
                     "none of its ports or add-ons is reached by a transport; a link add-on gives it one")

    def summary(self, variant=None):
        """Everything a robot's project page needs, for one variant (serve.py /api/robot): the
        variants (each with what it was made from, its add-ons with their names, what it redoes,
        and whether a generic add-on stands for a part not chosen yet), the steps, and now."""
        variant = variant or self.main()
        known, vs = self.addons(), self.variants()
        out = {}
        for vid, v in vs.items():
            how, keys, why = self.redo(vid)
            fits = [{"addon": f["addon"], "settings": f.get("settings", {}),
                     "name": known.get(f["addon"], {}).get("name", f["addon"]),
                     "generic": addons.is_generic(known.get(f["addon"], {}))} for f in v.get("addons", [])]
            out[vid] = {**{k: x for k, x in v.items() if k != "notes"}, "addons": fits, "redo": how, "redo_stages": keys,
                        "why": why, "part_not_chosen": not self.data.get("example") and any(f["generic"] for f in fits)}
        now, (talks, talks_why), (lk, lk_why) = self.now(variant), self.talks_back(variant), self.links(variant)
        origin = self.made_from()
        made_from = origin and {"robot": origin[0].name, "name": origin[0].data.get("name", origin[0].name),
                                "variant": origin[1], "variant_name": origin[0].variants()[origin[1]].get("name", origin[1])}
        return {"robot": self.name, "name": self.data.get("name", self.name), "kind": self.data.get("kind", ""),
                "example": bool(self.data.get("example")), "main": self.main(), "variant": variant,
                "variants": out, "steps": self.steps(variant), "now": now and now["key"],
                "information": self.information(variant),             # what each stage collects, and where it's from (proposal 0117)
                "talks_back": talks, "talks_back_why": talks_why, "talks": self.talks(variant),
                "layout": layout(self.data.get("kind", "")),      # its kind's start layout, or None (proposal 0107)
                "ramp": ramp(self.data.get("kind", "")),          # its kind's power ramp, or None
                "zero_poses": zero_poses(self.data.get("kind", "")),   # the pose its zeros are found in, or []
                "zero_checks": zero_checks(self.data.get("kind", "")),  # the position checks that follow it, or []
                "stand_test": stand_test(self.data.get("kind", "")),   # its standing test's words and picture, or None
                "standing_pose": self.data.get("standard_pose"),       # its standing pose, a value a channel, or None
                "zero_test": self.data.get("programming", {}).get("zero_test"),   # the zero write test (a quick test, proposal 0110): {channel, by, now}
                "stored_moves": list(self.data.get("programming", {}).get("stored_moves", [])),   # kept in its Get-It-Working program, run by number from 1 (proposal 0110)
                "filmed_checks": self.filmed_checks(),            # kept in its Get-It-Working program, run by number from 1 (RoboNova proposal 0116)
                "ports": self.port_table(variant),
                "links": lk, "links_why": lk_why, "controller": self.controller().get("name", ""),
                "made_from": made_from or None, "made_into": self.made_into()}

    def filmed_checks(self):
        """The filmed checks kept in its link program, in their number's order (robot.json "programming": "checks",
        by filming session: RoboNova proposal 0116): [{"n", "id", "title", "film", "steps": {step: what}}], one
        step each ("4-6" written out). [] if it keeps none."""
        ids = self.data.get("programming", {}).get("checks", [])
        if not ids or not self.has("sessions"):
            return []
        import jsonc
        with open(self.path("sessions"), encoding="utf-8") as f:
            sess = {x["id"]: x for x in jsonc.loads(f.read()).get("sessions", [])}
        out = []
        for n, sid in enumerate(ids, 1):
            x = sess.get(sid)
            if not x:
                continue
            steps = {}
            for k, what in x.get("steps", {}).items():
                a, _, b = k.partition("-")
                for i in range(int(a), int(b or a) + 1):
                    steps[i] = what
            out.append({"n": n, "id": sid, "title": x.get("title", sid), "film": x.get("film", ""),
                        "steps": {str(i): steps[i] for i in sorted(steps)}})
        return out

    def now(self, variant=None):
        """Where a variant is now (its main one if not named): its first stage not yet robot-tested
        (None once all are), leaving out a stage not for its kind or one it can't do ("cant")."""
        return next((st for st in self.stages(variant) if st["status"] not in ("robot-tested", "not for this robot") and not st.get("cant")), None)

    def path(self, key):
        """An absolute path from robot.json's "paths" (relative to the robot's folder)."""
        rel = self.data.get("paths", {}).get(key)
        if rel is None:
            raise KeyError(f"{self.name}/robot.json has no paths.{key}")
        return os.path.normpath(os.path.join(self.dir, rel))

    def has(self, key):
        return key in self.data.get("paths", {})

    def __repr__(self):
        return f"Robot({self.name!r})"


GUARD = "ROOST_TESTS_ONLY"     # set while the developers' check runs its tests (proposal 0099): only the test robots


def names(root=ROOT):
    """Every robot: a <Kind>/<Name>/ folder with a robot.json (Kind: a top-level folder not
    starting with "." or "_", like Humanoid/, Arm/, Car/, Flying/, Hexapod/). The examples
    (Car/Example-Car/, ..., "example": true in their robot.json) are robots too.
    root: the repository (a test's copy of it)."""
    if os.environ.get(GUARD) and os.path.abspath(root) == os.path.abspath(ROOT):   # the tests see the test robots only,
        # never one the app can change (a test's own copy of the repository, where it made the robots, is its own)
        return sorted(test_robots(root))
    out = []
    for kind in os.listdir(root):
        top = os.path.join(root, kind)
        if kind.startswith((".", "_")) or not os.path.isdir(top):
            continue
        out += [f"{kind}/{n}" for n in os.listdir(top)
                if os.path.isfile(os.path.join(top, n, "robot.json"))]
    out += test_robots(root)
    return sorted(out)


TEST_ROBOTS = "ROOST_TEST_ROBOTS"     # set by a test only: its test robots' folders, listed with the robots


def test_robots(root=ROOT):
    """The test robots a test has registered (the ROOST_TEST_ROBOTS environment variable: folders relative to the
    repository, os.pathsep between them; its worker processes inherit it), each a folder with a robot.json.
    Never set outside the tests, so no page or table sees them (Software/Testbots/, proposals 0089 and 0099)."""
    folders = [f.replace("\\", "/").strip("/") for f in os.environ.get(TEST_ROBOTS, "").split(os.pathsep) if f.strip()]
    return [f for f in folders if os.path.isfile(os.path.join(root, *f.split("/"), "robot.json"))]


_stages = None


def stages():
    """The shared stages, in order: [{"n" ("1".."21"), "key", "name", "test", "applies", "phase",
    "phase_name", "index"}]. A stage's number is its place in Software/stages.json."""
    global _stages
    if _stages is None:
        data, _stages = jsonc.load(STAGES), []
        for ph in data["phases"]:
            for st in ph["stages"]:
                _stages.append({**st, "n": str(len(_stages) + 1), "phase": ph["key"], "phase_name": ph["name"], "index": len(_stages)})
    return _stages


LAYOUT_KEYS = ("name", "say", "joints", "unchecked", "tolerance", "free")


def layout(kind):
    """A kind's start layout (stages.json "layouts": how it's laid out by hand, servos off, before the stages done
    lying down over its link), or None for a kind with none."""
    return jsonc.load(STAGES).get("layouts", {}).get(kind)


def zero_poses(kind):
    """A kind's zero poses (stages.json "zero_poses": the pose stage 4 finds each joint's zero in), or []."""
    return jsonc.load(STAGES).get("zero_poses", {}).get(kind, [])


def zero_checks(kind):
    """A kind's position checks (stages.json "zero_checks": the poses it's sent to from the zeros just found, each
    judged by eye), or []."""
    return jsonc.load(STAGES).get("zero_checks", {}).get(kind, [])


def zero_pose_problems(root=None):
    """What's wrong with the zero poses (check_all.py): a key, a name, its words, moved to, angles in degrees, a
    picture that's there; the position checks: a key, a name, its words, angles in degrees, a picture that's there; the standing tests."""
    bad, keys = [], ("key", "name", "how", "say", "joints", "image")
    root = root or os.path.join(os.path.dirname(os.path.abspath(__file__)), "Control-Room")
    for kind, poses in jsonc.load(STAGES).get("zero_poses", {}).items():
        if not isinstance(poses, list) or not poses:
            bad.append(f"the {kind}'s zero poses: should be a list of one or more")
            continue
        for p in poses:
            at = f"the {kind}'s zero pose {p.get('key', '?') if isinstance(p, dict) else '?'}"
            if not isinstance(p, dict) or set(p) != set(keys) or not all(isinstance(p[k], str) and p[k] for k in keys if k != "joints"):
                bad.append(f"{at}: should be {{{', '.join(keys)}}}, each but joints text")
                continue
            if p["how"] != "move":
                bad.append(f"{at}: how should be move")
            if not isinstance(p["joints"], dict) or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p["joints"].values()):
                bad.append(f"{at}: joints should be {{the end of a part's name (or *): degrees}}")
            if not os.path.isfile(os.path.join(root, *p["image"].split("/"))):
                bad.append(f"{at}: its picture {p['image']} isn't in Software/Control-Room/")
        if len({p.get("key") for p in poses if isinstance(p, dict)}) != len(poses):
            bad.append(f"the {kind}'s zero poses: two share a key")
    for kind, checks in jsonc.load(STAGES).get("zero_checks", {}).items():
        if not isinstance(checks, list) or not checks:
            bad.append(f"the {kind}'s position checks: should be a list of one or more")
            continue
        for c in checks:
            at = f"the {kind}'s position check {c.get('key', '?') if isinstance(c, dict) else '?'}"
            if not isinstance(c, dict) or set(c) != {"key", "name", "say", "joints", "image"} or not all(isinstance(c[k], str) and c[k] for k in ("key", "name", "say", "image")):
                bad.append(f"{at}: should be {{key, name, say, joints, image}}, each but joints text")
                continue
            if not isinstance(c["joints"], dict) or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in c["joints"].values()):
                bad.append(f"{at}: joints should be {{the end of a part's name (or *): degrees}}")
            if not os.path.isfile(os.path.join(root, *c["image"].split("/"))):
                bad.append(f"{at}: its picture {c['image']} isn't in Software/Control-Room/")
        if len({c.get("key") for c in checks if isinstance(c, dict)}) != len(checks):
            bad.append(f"the {kind}'s position checks: two share a key")
        if kind not in jsonc.load(STAGES).get("zero_poses", {}):
            bad.append(f"the {kind}'s position checks: it has no zero pose to run them from")
    for kind, st in jsonc.load(STAGES).get("stand_tests", {}).items():
        if not isinstance(st, dict) or set(st) != {"name", "say", "image"} or not all(isinstance(v, str) and v for v in st.values()):
            bad.append(f"the {kind}'s standing test: should be {{name, say, image}}, each text")
        elif not os.path.isfile(os.path.join(root, *st["image"].split("/"))):
            bad.append(f"the {kind}'s standing test: its picture {st['image']} isn't in Software/Control-Room/")
    return bad


def stand_test(kind):
    """A kind's standing test (stages.json "stand_tests": stage 4's last step over the link), or None."""
    return jsonc.load(STAGES).get("stand_tests", {}).get(kind)


def ramp(kind):
    """A kind's power ramp (stages.json "ramps": stage 3's steps over the link), or None for a kind with none."""
    return jsonc.load(STAGES).get("ramps", {}).get(kind)


def ramp_problems():
    """What's wrong with the power ramps (check_all.py): a rock of 1 to 5 units, a sag between 0 and 1, steps with a
    name and what they hold (a step's own rock and times 1 to 5), the first holding nothing (its volts are what a sag
    is measured from)."""
    bad = []
    for kind, r in jsonc.load(STAGES).get("ramps", {}).items():
        at = f"the {kind}'s power ramp"
        if not isinstance(r, dict) or set(r) != {"rock", "sag", "steps"}:
            bad.append(f"{at}: should be {{rock, sag, steps}}")
            continue
        if not isinstance(r["rock"], int) or isinstance(r["rock"], bool) or not 1 <= r["rock"] <= 5:
            bad.append(f"{at}: rock should be 1 to 5 units")
        if not isinstance(r["sag"], (int, float)) or isinstance(r["sag"], bool) or not 0 < r["sag"] < 1:
            bad.append(f"{at}: sag should be a fraction between 0 and 1")
        steps = r["steps"] if isinstance(r["steps"], list) else []
        if len(steps) < 2 or not all(isinstance(s, dict) and s.get("name") and isinstance(s.get("hold"), list) and set(s) <= {"name", "hold", "still", "rock", "times"} for s in steps):
            bad.append(f"{at}: steps should be two or more of {{name, hold: [...], still, rock, times}}")
        elif steps[0]["hold"]:
            bad.append(f"{at}: its first step should hold nothing (a sag is measured from its volts)")
        for s in steps:
            for k in ("rock", "times"):
                if isinstance(s, dict) and k in s and (not isinstance(s[k], int) or isinstance(s[k], bool) or not 1 <= s[k] <= 5):
                    bad.append(f"{at}: step {s.get('name')!r}'s {k} should be 1 to 5")
    return bad


def stage_rule_problems():
    """What's wrong with the stage rules in Software/stages.json (proposal 0119 part B; check_all.py): each stage's
    "redo_when" words ones an add-on's impact has (addons.REDO_WHEN, or "gives:<a gives word>"), "carries" and
    "sim_readiness" true or false, "blocked_by" naming shared checks (checks.SHARED); "big_change" its types (add-on
    types) and its share (above 0, below 1)."""
    import addons                                         # Software/addons.py: the impact's words
    import checks                                         # Software/checks.py: the shared checks' keys
    keys, bad = {c.key for c in checks.SHARED}, []
    for st in stages():
        at = f"stage {st['n']} ({st['key']})"
        when = st.get("redo_when", [])
        if not isinstance(when, list) or not all(addons.redo_word_ok(w) for w in when):
            bad.append(f"{at}: redo_when should list words of an add-on's impact ({', '.join(addons.REDO_WHEN)}, "
                       f"or gives:<word>), not {when!r}")
        for k in ("carries", "sim_readiness"):
            if k in st and not isinstance(st[k], bool):
                bad.append(f"{at}: {k} should be true or false")
        blocked = st.get("blocked_by", [])
        if not isinstance(blocked, list) or any(b not in keys for b in blocked):
            bad.append(f"{at}: blocked_by should name shared checks ({', '.join(sorted(keys))}), not {blocked!r}")
    big = jsonc.load(STAGES).get("big_change")
    if (not isinstance(big, dict) or not isinstance(big.get("types"), list) or any(t not in addons.TYPES for t in big["types"])
            or not isinstance(big.get("share"), (int, float)) or not 0 < big["share"] < 1):
        bad.append(f"big_change should be {{types: add-on types ({', '.join(addons.TYPES)}), share: above 0 and below 1}}")
    return bad


def layout_problems():
    """What's wrong with the start layouts (check_all.py, with the stages' actions): known fields, words, angles in
    degrees, a tolerance, "free" one way or the other."""
    bad = []
    for kind, lay in jsonc.load(STAGES).get("layouts", {}).items():
        at = f"the {kind}'s start layout"
        if not isinstance(lay, dict) or not lay.get("name") or not lay.get("say"):
            bad.append(f"{at}: needs a name and its words (say)")
            continue
        bad += [f"{at}: {k!r} isn't one of {', '.join(LAYOUT_KEYS)}" for k in lay if k not in LAYOUT_KEYS]
        if not isinstance(lay.get("joints"), dict) or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in lay.get("joints", {}).values()):
            bad.append(f"{at}: joints should be {{the end of a part's name (or *): degrees}}")
        if not isinstance(lay.get("tolerance"), int) or isinstance(lay.get("tolerance"), bool) or not 1 <= lay["tolerance"] <= 90:
            bad.append(f"{at}: tolerance should be 1 to 90 (the controller's units)")
        if not all(v in (1, -1) for v in (lay.get("free") or {}).values()):
            bad.append(f"{at}: free should be {{the end of a part's name: 1 or -1}}")
        if not isinstance(lay.get("unchecked", []), list):
            bad.append(f"{at}: unchecked should be a list of the ends of parts' names")
    return bad


def phases():
    """The four phases, in order: [{"key", "name", "stages": [their numbers]}]."""
    out = []
    for st in stages():
        if not out or out[-1]["key"] != st["phase"]:
            out.append({"key": st["phase"], "name": st["phase_name"], "stages": []})
        out[-1]["stages"].append(st["n"])
    return out


def applies(stage, kind):
    """Is this stage (a stages() entry) for this kind of robot? "moving": every kind but the fixed ones (an arm)."""
    a = stage.get("applies", "all")
    if a == "all":
        return True
    if a == "moving":
        return kind not in jsonc.load(STAGES).get("fixed_kinds", [])
    return kind in a


# What an add-on gives that it senses by (the What it can do card, proposal 0080; the probe's sensors, proposal 0105)
SENSES = tuple(g for g, d in addons.WORDS["gives"].items() if d.get("senses"))   # Software/Addons/types.json
NOTE_KEYS = ("how", "was", "note", "program", "move", "script", "run", "stop", "link", "servos", "layout", "nudge", "sensors", "ramp", "range", "zeropose", "stand")
# A stage's records (proposal 0106), the only note fields that aren't text: what the Control Room measured on the robot.
# "stop": ALL OFF tried with the link open, and whether every servo went limp; "link": the five-minute link test.
# The probe's (proposal 0107, stage 2 over the link), each against the variant's drawing and add-ons:
# "servos": Find servos: the joints' channels that answered ("found"), the joints that didn't ("missing", by name) and
# channels that answered with no joint on them ("extra"); "nudge": each joint moved "by" units each way and back, its
# read-back following ("moved"), or not ("failed"), and the person's key press that it was the joint the drawing shows
# (one not said yes to is "unconfirmed"); "sensors": each sensing add-on's port and reading ("read": {name, port, raw}),
# and those that returned nothing, or 0 or 255 ("missing").
RECORDS = {
    "stop": {"date": str, "how": str, "sent": str, "all_limp": bool},
    "link": {"date": str, "minutes": (int, float), "sent": int, "answered": int, "round_trip_ms": dict, "dropouts": int,
             "link": str, "stopped_early": bool},
    "servos": {"date": str, "found": list, "missing": list, "extra": list},
    # Find servos' readings against the kind's start layout (LAYOUTS below): the joints read further from it than its
    # tolerance ("off": each in words, with what it reads and where the layout puts it)
    "layout": {"date": str, "name": str, "tolerance": int, "off": list},
    "nudge": {"date": str, "by": int, "moved": list, "failed": list, "unconfirmed": list},
    "sensors": {"date": str, "read": list, "missing": list},
    # the power ramp (stages.json "ramps"): each step done ({name, held, still, volts, amps}: how many servos were held, whether still, and
    # what the person typed), how far it rocked them, and why it stopped early ("": it didn't)
    "ramp": {"date": str, "rock": int, "steps": list, "stopped": str},
    # the range check (stage 4, before the zero pose): servos off, each joint moved by hand to one end and the other,
    # read at each ({name, channel, min, max}, in the controller's units); those that read nothing at an end or didn't
    # move ("off", in words), and those whose span is short of the drawing's range ("narrow", in words: kept, never
    # what makes the record bad, it's what the check is for)
    "range": {"date": str, "joints": list, "off": list, "narrow": list},
    # the zero pose (stage 4 over the link; "pose": the kind's zero pose): each joint ({name, sent, read, zero}: its
    # value in the pose, as nudged; where it read there; the zero that stands for), those that read further from it
    # than the tolerance ("off", in words), and the position checks answered ("checks": {name, true}; kept, never
    # what makes the record bad: one that isn't true may be the drawing's joint_map, not a zero)
    "zeropose": {"date": str, "pose": str, "tolerance": int, "joints": list, "off": list, "checks": list},
    # the standing test (stage 4's last step): each joint in its standing pose ({name, sent, read}), those reading
    # further from where they were sent than the tolerance ("off"), and whether the person said it stood true
    "stand": {"date": str, "stood": bool, "tolerance": int, "joints": list, "off": list},
}
# The record each kind of action leaves (js/stagetodo.js RECORD_OF says the same), and the probe's among them.
RECORD_OF = {"stop": "stop", "readings": "link", "servos": "servos", "layout": "layout", "nudge": "nudge", "sensors": "sensors", "ramp": "ramp", "range": "range", "zeropose": "zeropose", "stand": "stand"}
PROBE_RECORDS = ("servos", "nudge", "sensors", "ramp", "range", "zeropose", "stand")
# What makes a record bad: its row isn't done, and the stage can't mark itself (js/stagetodo.js recordGood says the same).
RECORD_BAD = {"servos": ("missing",), "layout": ("off",), "nudge": ("failed", "unconfirmed"), "sensors": ("missing",), "ramp": ("stopped",), "range": ("off",), "zeropose": ("off",), "stand": ("off",)}


def record_good(key, rec):
    """Is a stage's record one its row counts as done? (the stop: every servo limp; the probe's: nothing missing,
    failed or unconfirmed; the link test: it has one)."""
    if not isinstance(rec, dict):
        return False
    if key == "stop":
        return rec.get("all_limp") is True
    if (key == "ramp" and not rec.get("steps")) or (key in ("range", "zeropose", "stand") and not rec.get("joints")):
        return False
    if key == "stand" and rec.get("stood") is not True:
        return False
    return not any(rec.get(f) for f in RECORD_BAD.get(key, ()))


def record_problems(key, rec):
    """What's wrong with a stage's record (proposal 0106): its fields, their types, a date with a time."""
    want = RECORDS[key]
    if not isinstance(rec, dict):
        return [f"its {key} should be {{{', '.join(want)}}}"]
    bad = [f"its {key} has {f!r}, not one of {', '.join(want)}" for f in rec if f not in want]
    bad += [f"its {key} needs {f!r}" for f in want if f not in rec and f != "stopped_early"]
    for f, t in want.items():
        if f in rec and (not isinstance(rec[f], t) or (t is int and isinstance(rec[f], bool))):
            bad.append(f"its {key}'s {f} has the wrong type")
    if isinstance(rec.get("date"), str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", rec["date"]):
        bad.append(f"its {key}'s date should be YYYY-MM-DD HH:MM")
    if key == "link" and isinstance(rec.get("round_trip_ms"), dict) and set(rec["round_trip_ms"]) != {"median", "p95", "max"}:
        bad.append("its link's round_trip_ms should be {median, p95, max}")
    return bad

# A stage's run record (proposal 0117, Decision 0056): what was run on it, when, how it went and how it was recorded
# (from the Control Room where it ran, or typed against the film). Where a stage that collects only its run (Dance,
# Route, Map, Find, Handles, Launches, Runs in ROS 2) gets its status, and a PC-tested or simulated try of its program
# or move. "status": one of RUN_STATUSES; "date": YYYY-MM-DD (or with the time), needed for robot-tested.
RUN_KEYS = {"date": str, "status": str, "note": str, "how": str}
RUN_STATUSES = ("PC-tested", "simulated", "robot-tested")


def run_problems(run):
    """What's wrong with a stage's run record."""
    if not isinstance(run, dict):
        return [f"its run should be {{{', '.join(RUN_KEYS)}}}"]
    bad = [f"its run has {f!r}, not one of {', '.join(RUN_KEYS)}" for f in run if f not in RUN_KEYS]
    bad += [f"its run's {f} should be text" for f, t in RUN_KEYS.items() if f in run and not isinstance(run[f], t)]
    if run.get("status") not in RUN_STATUSES:
        bad.append(f"its run's status {run.get('status')!r} isn't one of {', '.join(RUN_STATUSES)}")
    if "date" in run and not re.fullmatch(r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2})?", str(run["date"])):
        bad.append("its run's date should be YYYY-MM-DD (or YYYY-MM-DD HH:MM)")
    if run.get("status") == "robot-tested" and not run.get("date"):
        bad.append("its run is robot-tested, so it needs its date")
    return bad


# ------------------------------------------------------------ the information each stage collects (proposal 0117)
INFO_KEYS = ("name", "whose", "stage", "checked_per_robot", "checked_again", "under_load", "where")
WHOSE = ("design", "robot")


def information():
    """The information items (stages.json "information", proposal 0117): {key: {"name", "whose", "stage", ...}}."""
    return jsonc.load(STAGES).get("information", {})


def information_problems():
    """What's wrong with the information list (check_all.py): its fields, a known whose, a real stage key, and every
    key a stage "leaves" in it."""
    info, keys = information(), {st["key"] for st in stages()}
    if not isinstance(info, dict) or not info:
        return ['stages.json: "information" should be {item: {name, whose, stage}}']
    bad = []
    for k, it in info.items():
        at = f'stages.json information {k!r}'
        if not isinstance(it, dict):
            bad.append(f"{at}: should be {{name, whose, stage}}")
            continue
        bad += [f"{at}: {f!r} isn't one of {', '.join(INFO_KEYS)}" for f in it if f not in INFO_KEYS]
        if not isinstance(it.get("name"), str) or not it.get("name"):
            bad.append(f"{at}: needs its name")
        if it.get("whose") not in WHOSE:
            bad.append(f"{at}: whose {it.get('whose')!r} isn't one of {', '.join(WHOSE)}")
        if it.get("stage") not in keys:
            bad.append(f"{at}: stage {it.get('stage')!r} isn't a stage's key")
        for f in ("checked_again",):
            if f in it and (not isinstance(it[f], list) or any(x not in keys for x in it[f])):
                bad.append(f"{at}: {f} should list stages' keys")
        if "under_load" in it and it["under_load"] not in keys:
            bad.append(f"{at}: under_load {it['under_load']!r} isn't a stage's key")
        if "checked_per_robot" in it and (it["checked_per_robot"] is not True or it.get("whose") != "design"):
            bad.append(f"{at}: checked_per_robot is true, on one of the design's, or left out")
    for st in stages():
        for k in (st.get("leaves") or {}):
            if k not in info:
                bad.append(f"stage {st['n']} ({st['name']}): leaves {k!r}, which isn't in the information list")
            elif info[k]["stage"] != st["key"] and st["key"] not in info[k].get("checked_again", []):
                bad.append(f"stage {st['n']} ({st['name']}): leaves {k!r}, which the information list has collected at "
                           f"{info[k]['stage']!r} (or checked again: checked_again)")
    return bad


# The values each item needs, from a variant's body drawing (js/readiness.js VALUES says the same): each
# (name, there, where from: "measured" | "documented" | "", its source's text). An item not here has none yet.
def _value(name, o, field):
    o = o or {}
    v, m, d = o.get(field), (o.get("measured") or {}).get(field), (o.get("documented") or {}).get(field)
    return (name, v is not None, "measured" if m else "documented" if d else "", str(m or d or ""))


def _parts(b, types):
    return [(n, p) for n, p in ((b or {}).get("parts") or {}).items() if p.get("type") in types]


def item_values(key, b):
    """The values an information item needs from a body drawing (None: an item with no values in the drawing)."""
    joints, sensors = _parts(b, ("servo", "stepper")), _parts(b, ("sensor",))
    signed = ((b or {}).get("measured") or {}).get("channels")
    if key == "overall":
        return [_value("the whole robot", b, "size_mm")]
    if key == "weight":
        if b and isinstance(b.get("mass_g"), (int, float)) and b["mass_g"] > 0:
            return [_value("the whole robot", b, "mass_g")]
        return [_value(n, p, "mass_g") for n, p in ((b or {}).get("parts") or {}).items()]
    if key == "body":       # the sign-off is only ever measured: every joint and sensor answered (the probe) or ticked on film
        return [("the sign-off", bool(signed), "measured" if signed else "", str(signed or ""))]
    if key == "servos":     # each joint's channel and way, as the sign-off checked them (each servo's type: proposal 0117)
        return [(n, p.get("channel") is not None, "measured" if signed else "", str(signed or "")) for n, p in joints]
    if key == "size":
        return [_value(n, p, "length_mm") for n, p in joints]
    if key == "power":
        return [_value("the whole robot", b, "power")]
    if key == "zeros":
        return [_value(n, p, "zero") for n, p in joints]
    if key == "ranges":
        return [_value(n, p, "range_deg") for n, p in joints]
    if key == "sensors":
        return [_value(n, p, "points") for n, p in sensors]
    return None


LEAVE_RANK = {"missing": 0, "guessed": 1, "documented": 2, "ready": 3}


def gate(b, leaves, same_unit=True):
    """A stage's "leaves" judged on a body drawing (js/readiness.js gate() says the same): [{"step", "want", "now",
    "met"}]. A value measured on another physical robot (same_unit False) counts as documented, never as ready."""
    rows = []
    for step, w in (leaves or {}).items():
        want = "documented" if w == "documented" else "ready"
        vs = item_values(step, b)
        if vs is None:
            rows.append({"step": step, "want": want, "now": "missing", "met": False})
            continue
        if not same_unit:
            vs = [(n, has, "documented" if f == "measured" else f, src) for n, has, f, src in vs]
        if step == "sensors" and b and not vs:          # no sensors on the variant: nothing to place
            now = "ready"
        elif not vs or not all(has for _, has, _, _ in vs):
            now = "missing"
        else:
            now = "ready" if all(f == "measured" for _, _, f, _ in vs) else "documented" if all(f for _, _, f, _ in vs) else "guessed"
        rows.append({"step": step, "want": want, "now": now, "met": LEAVE_RANK[now] >= LEAVE_RANK[want],
                     "dates": [d for _, has, f, src in vs if has and f == "measured" for d in re.findall(r"\d{4}-\d{2}-\d{2}", src)]})
    return rows


def stage_records(stage):
    """The records a stage's actions leave (RECORD_OF), in order."""
    out = []
    for a in stage.get("actions", []):
        k = RECORD_OF.get(a.get("do"))
        if k and k not in out:
            out.append(k)
    return out


def stage_status(stage, note, b=None, same_unit=True, example=False):
    """A stage's status on a variant, worked out (proposal 0117, Decision 0056; js/stages.js stageStatus says the
    same): (status, date or ""). Robot-tested once every item it "leaves" is met by its body drawing's values (b;
    measured on this robot: same_unit) and every record its actions leave is good, its date the latest of those
    records and its run record (else the latest the values were measured); a stage that leaves nothing and whose
    actions leave no record is robot-tested by its run record. Else its run record's status where that's PC-tested or
    simulated (a robot-tested run isn't enough without what the stage collects), and not started with nothing. A demo
    robot (example, Decision 0035) has its run record's status as it is: its values are the demo's guesses."""
    note = note or {}
    run = note.get("run") if isinstance(note.get("run"), dict) else {}
    ran = run.get("status") if run.get("status") in RUN_STATUSES else "not started"
    if example:
        return ran, str(run.get("date", ""))[:10] if ran != "not started" else ""
    leaves, recs = stage.get("leaves") or {}, stage_records(stage)
    if leaves or recs:
        rows = gate(b, leaves, same_unit)
        if all(r["met"] for r in rows) and all(record_good(k, note.get(k)) for k in recs):
            dates = [str(note[k]["date"])[:10] for k in recs]
            if ran == "robot-tested":
                dates.append(str(run["date"])[:10])
            if not dates:
                dates = [d for r in rows for d in r.get("dates", [])]
            return "robot-tested", max(dates) if dates else ""
    elif ran == "robot-tested":
        return "robot-tested", str(run.get("date", ""))[:10]
    if ran in ("PC-tested", "simulated"):
        return ran, str(run.get("date", ""))[:10]
    return "not started", ""


# A stage's actions (Software/stages.json "actions", proposal 0047): what each kind opens in the
# Control Room ("page", a tab under the robot; "control:probe" is Control on its Probe part, proposal 0055), and the fields it may take. "{program}", "{move}" and
# "{script}" in an action are filled from the variant's note on that stage. One list a stage (proposal 0109: the
# second, for a robot that doesn't talk back, went with Decision 0058).
ACTIONS = {
    "connect":  {"page": "control", "about": "Connect: the demo robot (Sim) or the robot's link (Real)"},
    "probe":    {"page": "control:probe", "about": "Every motor and sensor answers, in the probe"},
    "upload":   {"page": "program", "takes": ["program"], "about": "A program onto it: a simulated download (Sim), or its own tool (Real)"},
    "move":     {"page": "library", "takes": ["move", "page"], "about": "Its moves: played in the physics (Sim), or sent to it (Real)"},
    "run":      {"page": "map", "takes": ["mode", "script", "on"], "about": "The Control Room runs it: route, map or find, in the arena chosen there"},
    "readings": {"page": "control:drive", "about": "Its readings (voltage, current)"},
    "check":    {"page": "library", "takes": ["check"], "about": "A check on the PC: balance, compare, limits"},
    "film":     {"page": "film", "about": "Film it: the camera page, with this stage's session"},
    "measure":  {"page": "model", "takes": ["step"], "about": "Enter values: the Measure dialog, on one Sim readiness step's values (proposal 0059)"},
    "stop":     {"page": "control", "about": "Try ALL OFF with the link open, and say whether every servo went limp: recorded in the stage's notes (proposal 0106)"},
    "servos":   {"page": "control:probe", "about": "The probe's Find servos: every joint in the drawing answers on its channel; recorded (proposal 0107)"},
    "layout":   {"page": "control:probe", "about": "Find servos' readings against the kind's start layout (stages.json \"layouts\"): every joint near where it puts it, before anything is nudged; recorded (proposal 0107)"},
    "nudge":    {"page": "control:probe", "about": "The probe nudges each joint a little and back, its read-back following, and the person says it's the one the drawing shows; recorded (proposal 0107)"},
    "sensors":  {"page": "control:probe", "about": "The probe's Read the sensors: every sensing add-on returns a value on its port; recorded (proposal 0107)"},
    "ramp":     {"page": "control:probe", "about": "The probe's power ramp: more of the robot held a step at a time and rocked, the meter typed in at each; recorded, and the drawing's power written from it (proposal 0107)"},
    "range":    {"page": "control:probe", "about": "The probe's range check: servos off, each joint moved by hand to one end of its travel and the other, the servo read at each; recorded"},
    "zeropose": {"page": "control:probe", "about": "The probe's zero pose: every servo to its zero while the robot is held, read back, trimmed and saved as the drawing's zeros; recorded (proposal 0107)"},
    "stand":    {"page": "control:probe", "about": "The probe's standing test: its standing pose from the zeros just found, set on its feet with hands close; the person says whether it stands true; recorded (proposal 0107)"},
    "none":     {"page": "", "about": "No page yet"},
}
ACTION_FIELDS = ("do", "say", "program", "move", "script", "mode", "on", "check", "page", "step")
# The stage fields proposal 0061 adds, and the words they take.
LEAVE_STATES = ("ready", "documented")
# "needs": talks_back, or a word an add-on gives (proposal 0093), and how a greyed stage says it
NEEDS = ("talks_back",) + addons.GIVES
NEED_WORDS = {"talks_back": "needs Talks back",
              **{g: d["needs"] for g, d in addons.WORDS["gives"].items() if d.get("needs")}}   # and types.json's


def need_words(need):
    """What a greyed stage says: "needs a grip"."""
    return NEED_WORDS.get(need, f"needs an add-on that gives {need}")


def fill_actions(stage, note):
    """A stage's actions for one variant: each {"do", "page", "say", ...} with its {placeholders}
    filled from the note, and "missing" naming any the note doesn't fill yet."""
    out = []
    for a in stage.get("actions", []):
        b = dict(a)
        b.setdefault("page", ACTIONS.get(a["do"], {}).get("page", ""))
        for k, v in a.items():
            if isinstance(v, str) and v.startswith("{") and v.endswith("}"):
                field = v[1:-1]
                if note.get(field):
                    b[k] = note[field]
                else:
                    b[k] = ""
                    b["missing"] = field
        out.append(b)
    return out


def action_problems():
    """What's wrong with the stages' actions (check_all.py): known kinds, known fields, placeholders
    a note can fill, every stage with at least one."""
    bad = []
    for st in stages():
        at = f"stage {st['n']} ({st['name']})"
        if not st.get("actions"):
            bad.append(f"{at}: no actions")
        if "actions_without" in st:
            bad.append(f"{at}: actions_without is gone: one list a stage (proposal 0109, Decision 0058)")
        if st.get("held_without") not in (None, "talks_back"):
            bad.append(f"{at}: held_without should be talks_back (a variant with no link held here)")
        for a in st.get("actions", []):
            if a.get("do") not in ACTIONS:
                bad.append(f"{at}: action {a.get('do')!r} isn't one of {', '.join(ACTIONS)}")
            if a.get("do") == "measure" and not a.get("step"):
                bad.append(f"{at}: a measure action needs the Sim readiness step it's for (\"step\")")
            for k, v in a.items():
                if k not in ACTION_FIELDS:
                    bad.append(f"{at}: action field {k!r} isn't one of {', '.join(ACTION_FIELDS)}")
                if isinstance(v, str) and v.startswith("{") and v[1:-1] not in NOTE_KEYS:
                    bad.append(f"{at}: {v} isn't a note's field")
        # proposal 0061: what a stage leaves (its information items, proposal 0117) and what it needs; no done button
        leaves = st.get("leaves")
        if leaves is not None:
            if not isinstance(leaves, dict) or not leaves:
                bad.append(f"{at}: leaves should be {{an information item: ready or documented}}")
            else:
                bad += [f"{at}: leaves {k} {w!r} isn't one of {', '.join(LEAVE_STATES)}" for k, w in leaves.items() if w not in LEAVE_STATES]
        if st.get("needs") is not None and st["needs"] not in NEEDS:
            bad.append(f"{at}: needs {st['needs']!r} isn't one of {', '.join(NEEDS)}")
        jn = (st.get("match") or {}).get("joints_need")
        if jn is not None and jn not in NEEDS:
            bad.append(f"{at}: match joints_need {jn!r} isn't one of {', '.join(NEEDS)}")
    return bad
VARIANT_KEYS = ("name", "about", "from", "unit", "addons", "notes", "sign")
SIGNS = tuple((k, d["pc"]) for k, d in addons.WORDS["signs"].items())   # a sign a variant can give, and the port's "pc"
SIGN_WORDS = {k: d["says"] for k, d in addons.WORDS["signs"].items()}   # that shows it (talks()): Software/Addons/types.json
FILE_KEYS = ("about", "mass_g", "move_channels", "main", "variants")   # file()'s, as variants.json had them
CONTROLLER_KEYS = ("name", "about", "board", "channels", "ports", "documented", "gcode")   # robot.json's "controller" section (proposal 0080;
# "board": its board's file in Software/Controllers/, proposal 0119 part D; "gcode": how an arm's firmware addresses its
# joints, Decision 0057)
GCODE_KEYS = ("about", "ready", "feed_deg_min", "start", "home", "not_ready", "note", "joints", "gripper")


def gcode_problems(g, where):
    """An arm's controller "gcode": {joints: {name: {about?, axes: [letters], units_per_deg: number or null}}, gripper?:
    {command with {}, closed, open, note?}, ready, feed_deg_min, start: [lines], home, ...}."""
    if not isinstance(g, dict):
        return [f"{where}: 'gcode' should be a section"]
    bad = [f"{where}: 'gcode' has an unknown key {k!r} (one of {', '.join(GCODE_KEYS)})" for k in g if k not in GCODE_KEYS]
    js = g.get("joints")
    if not isinstance(js, dict) or not js:
        bad.append(f"{where}: 'gcode' needs its joints: {{name: {{axes, units_per_deg}}}}, in order")
    else:
        for n, j in js.items():
            if (not isinstance(j, dict) or not isinstance(j.get("axes"), list) or not j["axes"]
                    or not all(isinstance(a, str) and a for a in j["axes"])
                    or not (j.get("units_per_deg") is None or (isinstance(j.get("units_per_deg"), (int, float)) and j["units_per_deg"] > 0))
                    or not set(j) <= {"about", "axes", "units_per_deg"}):
                bad.append(f"{where}: 'gcode' joint {n!r} should be {{about?, axes: [letters], units_per_deg: a number or null}}")
    if not isinstance(g.get("ready"), bool):
        bad.append(f"{where}: 'gcode' needs 'ready': true or false")
    if not (isinstance(g.get("feed_deg_min"), (int, float)) and g["feed_deg_min"] > 0):
        bad.append(f"{where}: 'gcode' needs 'feed_deg_min', a number above 0")
    gr = g.get("gripper")
    if gr is not None and not (isinstance(gr, dict) and isinstance(gr.get("command"), str) and "{}" in gr["command"]
                               and all(isinstance(gr.get(k), (int, float)) for k in ("closed", "open"))):
        bad.append(f"{where}: 'gcode' 'gripper' should be {{command with {{}} for its value, closed, open}}")
    return bad
POWER_KEYS = ("pack", "supply_ma", "note", "documented")                   # and its "power" section
ROBOT_KEYS = ("model_includes", "mounts_at")    # robot.json's weights (proposal 0091 step 4, Software/Simulation/physics/weights.py)
# "documented": {a key of the same section: where it came from} (a manual's page, a README), as in body.json


def problems(rb):
    """What's wrong with a robot's variants (check_all.py): stock first and every other made from
    one that's there; add-ons that exist, fit its kind and its controller's ports, set up within
    their settings; notes on real stages, none on a stage not for its kind, the status words,
    robot-tested with a date."""
    try:
        f = rb.file()
        vs = f["variants"]
    except (OSError, KeyError, ValueError) as e:
        return [f"{rb.name}: its variants can't be read ({e})"]
    bad, kind, known = [], rb.data.get("kind", ""), rb.addons()
    bad += [f"{rb.name}: {k!r} isn't one of {', '.join(FILE_KEYS)}" for k in f if k not in FILE_KEYS]
    if not getattr(rb, "_file", None):                         # what's on disk (proposal 0115): a folder for each in "order"
        bad += [f'{rb.name}: robot.json "variants" "order" names {vid!r}, which has no folder ({VARIANT_FILE} in its Variants/)'
                for vid in (rb.data.get("variants") or {}).get("order", []) if vid not in vs]
        named = (rb.data.get("variants") or {}).get("folders", {})
        if not isinstance(named, dict) or not all(isinstance(x, str) for x in named.values()):
            bad.append(f'{rb.name}: robot.json "variants" "folders" is {{id: its folder\'s name}}')
        else:
            bad += [f'{rb.name}: robot.json "variants" "folders" names {f!r} for {vid!r}: a folder\'s name in small letters '
                    "is its variant's id" + ("" if vid in vs else ", and there's no such variant")
                    for vid, f in named.items() if f.lower() != vid or vid not in vs]
    bad += made_from_problems(rb)
    bad += controller_problems(rb)
    bad += motion_problems(rb)
    bad += weights_problems(rb)
    if not isinstance(vs, dict) or "stock" not in vs:
        return bad + [f'{rb.name}: its variants need a "stock" one, the robot as bought or first built']
    if vs["stock"].get("from"):
        bad.append(f"{rb.name}: stock is the first variant, made from nothing")
    if f.get("main", "stock") not in vs:
        bad.append(f"{rb.name}: its main variant {f.get('main')!r} isn't one of its variants")
    for vid, v in vs.items():
        where = f"{rb.name} variant {vid}"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", vid):
            bad.append(f"{where}: a variant's id is lower case letters, digits and dashes")
        bad += [f"{where}: {k!r} isn't one of {', '.join(VARIANT_KEYS)}" for k in v if k not in VARIANT_KEYS]
        if "unit" in v and (not isinstance(v["unit"], str) or not v["unit"].strip()):
            bad.append(f'{where}: its unit is the name of the physical robot it is ("RoboNova-1"), proposal 0115')
        seen, at = {vid}, v
        while at.get("from"):                                  # made from one that's there, no loops
            if at["from"] not in vs:
                bad.append(f"{where}: made from {at['from']!r}, which isn't one of its variants")
                break
            if at["from"] in seen:
                bad.append(f'{where}: its "from" goes round in a loop')
                break
            seen.add(at["from"])
            at = vs[at["from"]]
        used = []
        for fit in v.get("addons", []):
            a = known.get(fit.get("addon")) if isinstance(fit, dict) else None
            if a is None:
                bad.append(f"{where}: no add-on called {fit.get('addon') if isinstance(fit, dict) else fit!r} "
                           "(Software/Addons/, or its own Addons/*/addon.json)")
                continue
            kinds = a.get("fits", {}).get("kinds", "all")
            if kinds != "all" and kind not in kinds:
                bad.append(f"{where}: {a['id']} doesn't fit a {kind} (it fits {', '.join(kinds)})")
            bad += addons.setting_problems(a, fit.get("settings") or {}, f"{where} {a['id']}")
            used.append((a, addons.settings(a, fit.get("settings"))))
            if a.get("type") == "joints":
                bad.append(f"{where}: {a['id']} adds joints, which makes a new robot made from this one, "
                           "not a variant (Decision 0045)")
            for c in sorted(set(addons.impact(a)["channels"]) & set(rb.body_channels())):
                bad.append(f"{where}: {a['id']} takes channel {c}, one of the body's (Decision 0045)")
        if isinstance(v.get("addons"), list) and all(isinstance(x, dict) and x.get("addon") in known for x in v["addons"]):
            bad += [f"{where}: {p}" for p in rb.fit(vid)["problems"]]      # ports, channels, pins, mounts (proposal 0087)
        if "sign" in v:
            signs = rb.talks(vid)["signs"]
            if v["sign"] not in dict(SIGNS):
                bad.append(f"{where}: 'sign' should be one of {', '.join(dict(SIGNS))}")
            elif v["sign"] not in signs:
                bad.append(f"{where}: its sign {v['sign']!r} isn't one it has (it has: {', '.join(signs) or 'none'})")
        bad += note_problems(where, kind, v.get("notes", {}))
        if not any(b.startswith(where) for b in bad):
            bad += sensor_port_problems(rb, vid)
    return bad


def sensor_port_problems(rb, variant, b=None):
    """A drawn sensor that names an add-on must be on that add-on's pin in the variant (proposal 0105: the add-on's
    pin setting is the one place for a sensor's port). b: the drawing to check (the variant's, else its stock one)."""
    if b is None:
        b = body.load(rb, variant) if body.own_drawing(rb, variant) else body.load(rb)
    pins = {x["addon"]: x["port"] for x in rb.sensors(variant) if x["port"] is not None}
    return [f"{rb.name} variant {variant}: its drawing puts {n!r} on port {p.get('port')}, but its add-on {p['addon']!r} "
            f"is on AD{pins[p['addon']]} (its pin setting is the one place for it, proposal 0105)"
            for n, p in body.parts(b or {}).items()
            if p.get("type") == "sensor" and p.get("addon") in pins and p.get("port") != pins[p["addon"]]]


def weights_problems(rb):
    """What's wrong with robot.json's "model_includes" (add-on ids this robot has: what its model already weighs) and
    "mounts_at" ({mount: {"link": a link of its URDF, "point": [x, y, z]?}}, a mount of its kind)."""
    d, bad = rb.data, []
    where = f'{rb.name}: its robot.json'
    if "model_includes" in d:
        mi = d["model_includes"]
        ids = [i.get("addon") if isinstance(i, dict) else i for i in mi] if isinstance(mi, list) else None
        if ids is None or not all(isinstance(i, str) for i in ids):
            bad.append(f'{where} "model_includes" should be a list of add-on ids, or {{"addon": id, "settings": {{...}}}} for one the model has set up another way than its default')
        else:
            known = rb.addons()
            bad += [f'{where} "model_includes": no add-on {i!r}' for i in ids if i not in known]
            for i in mi:
                if isinstance(i, dict) and i.get("addon") in known:
                    bad += addons.setting_problems(known[i["addon"]], i.get("settings") or {}, f'{where} "model_includes" {i["addon"]}')
    if "mounts_at" in d:
        ma = d["mounts_at"]
        if not isinstance(ma, dict):
            return bad + [f'{where} "mounts_at" should be {{mount: {{"link", "point"}}}}']
        links = None
        if rb.has("urdf"):
            try:
                with open(rb.path("urdf"), encoding="utf-8") as f:
                    links = set(re.findall(r'<link\s+name="([^"]+)"', f.read()))
            except OSError:
                links = None
        have = body.mounts(d.get("kind", ""), d.get("mounts"))
        for m, at in ma.items():
            if m not in have:
                bad.append(f"{where} 'mounts_at': {m!r} is not a mount of a {d.get('kind', '')} ({', '.join(have)})")
            if not (isinstance(at, dict) and set(at) <= {"link", "point"} and isinstance(at.get("link"), str)):
                bad.append(f'{where} "mounts_at" {m}: should be {{"link": a link, "point": [x, y, z]}}')
                continue
            if links is not None and at["link"] not in links:
                bad.append(f"{where} 'mounts_at' {m}: {at['link']!r} is not a link of its URDF")
            p = at.get("point")
            if "point" in at and not (isinstance(p, list) and len(p) == 3 and all(
                    isinstance(x, (int, float)) and not isinstance(x, bool) for x in p)):
                bad.append(f'{where} "mounts_at" {m}: point should be three numbers')
    return bad


def _whole(v):
    """A whole number (a bool is not one)."""
    return isinstance(v, int) and not isinstance(v, bool)


# The engines' numbers a robot.json may say (proposal 0119 part E): the move designers' gait (basic_moves.py's for a
# humanoid, hexapod_moves.py's for a hexapod; test_robots.py checks these hold every key of theirs), a humanoid's get-ups,
# a flying robot's limits (flight.py).
GAIT_KEYS = ("bend_deg", "lift_mm", "step_mm", "side_mm", "shift_mm", "scuff_mm", "yaw_deg", "speed", "hold_ms",
             "turn_deg", "sit_mm", "spread_mm", "min_margin_mm")
FLIGHT_LIMIT_KEYS = ("max_tilt_deg", "usable", "box_cm", "max_safe_tilt_deg", "land_within_cm", "headroom")


def motion_problems(rb):
    """What's wrong with robot.json's "gait", "get_up" and "flight_limits" (proposal 0119 part E): known keys, each a
    number (shift_mm may be null: to the middle of the foot; speed a roboBASIC SPEED, 1 to 15); each get-up row
    [{joint: degrees}, speed, hold ms]; the share of the pack flown above 0 and at most 1, the box three sizes."""
    bad, d = [], rb.data
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)   # noqa: E731
    g = d.get("gait")
    if g is not None:
        where = f'{rb.name}: its robot.json "gait"'
        if not isinstance(g, dict):
            bad.append(f"{where} should be a section")
        else:
            bad += [f"{where}: unknown key {k!r} (one of {', '.join(GAIT_KEYS)})" for k in g if k not in GAIT_KEYS]
            bad += [f"{where}: {k} should be a number" for k, v in g.items()
                    if k in GAIT_KEYS and not (num(v) or (k == "shift_mm" and v is None))]
            if "speed" in g and not (num(g["speed"]) and 1 <= g["speed"] <= 15):
                bad.append(f"{where}: speed should be a roboBASIC SPEED, 1 to 15")
    up = d.get("get_up")
    if up is not None:
        where = f'{rb.name}: its robot.json "get_up"'
        if not isinstance(up, dict) or set(up) - {"front", "roll_over"}:
            bad.append(f"{where} should be {{front, roll_over}}: each a list of rows")
        else:
            for k, rows in up.items():
                ok = isinstance(rows, list) and all(
                    isinstance(r, list) and len(r) == 3 and isinstance(r[0], dict) and all(num(x) for x in r[0].values())
                    and num(r[1]) and 1 <= r[1] <= 15 and num(r[2]) and r[2] >= 0 for r in rows)
                if not ok:
                    bad.append(f"{where}: {k} should be rows of [{{joint: degrees}}, speed 1 to 15, hold ms]")
    lim = d.get("flight_limits")
    if lim is not None:
        where = f'{rb.name}: its robot.json "flight_limits"'
        if not isinstance(lim, dict):
            bad.append(f"{where} should be a section")
        else:
            bad += [f"{where}: unknown key {k!r} (one of {', '.join(FLIGHT_LIMIT_KEYS)})" for k in lim if k not in FLIGHT_LIMIT_KEYS]
            bad += [f"{where}: {k} should be a number above 0" for k, v in lim.items()
                    if k in FLIGHT_LIMIT_KEYS and k != "box_cm" and not (num(v) and v > 0)]
            if "usable" in lim and num(lim["usable"]) and lim["usable"] > 1:
                bad.append(f"{where}: usable is a share of the pack, at most 1")
            if "box_cm" in lim and not (isinstance(lim["box_cm"], list) and len(lim["box_cm"]) == 3
                                        and all(num(v) and v > 0 for v in lim["box_cm"])):
                bad.append(f"{where}: box_cm should be three sizes above 0 (across, front to back, high)")
    return bad


def controller_problems(rb):
    """What's wrong with robot.json's "controller" and "power" sections (proposal 0080, step B1):
    the controller is {"name": text, "about": text, "channels": [first, last], "ports": {kind: entry}},
    the power {"pack": text, "supply_ma": a number above 0, "note": text}; both optional."""
    bad, d = [], rb.data
    if "controller" in d:
        c, where = d["controller"], f'{rb.name}: its robot.json "controller"'
        if not isinstance(c, dict):
            bad.append(f"{where} should be a section: {{name, about, channels, ports}}")
        else:
            bad += [f"{where}: unknown key {k!r} (one of {', '.join(CONTROLLER_KEYS)})" for k in c if k not in CONTROLLER_KEYS]
            if not isinstance(c.get("name"), str) or not c["name"].strip():
                bad.append(f"{where} needs a name (text)")
            if "about" in c and not isinstance(c["about"], str):
                bad.append(f"{where}: 'about' should be text")
            if "gcode" in c:
                bad += gcode_problems(c["gcode"], where)
            if "board" in c:
                import controllers   # Software/controllers.py: the board files
                if c["board"] not in controllers.names():
                    bad.append(f"{where}: 'board' should name a file in Software/Controllers/ ({', '.join(controllers.names())})")
            if "channels" in c:
                ch = c["channels"]
                if not (isinstance(ch, list) and len(ch) == 2 and all(_whole(x) and x >= 0 for x in ch) and ch[0] <= ch[1]):
                    bad.append(f"{where}: 'channels' should be [first, last]: whole numbers, 0 or more, first no more than last")
            if "ports" in c:
                bad += portlib.problems(c["ports"], f"{where}: ports")
            bad += _documented_problems(c, where)
    if "power" in d:
        p, where = d["power"], f'{rb.name}: its robot.json "power"'
        if not isinstance(p, dict):
            bad.append(f"{where} should be a section: {{pack, supply_ma}}")
        else:
            bad += [f"{where}: unknown key {k!r} (one of {', '.join(POWER_KEYS)})" for k in p if k not in POWER_KEYS]
            for k in ("pack", "note"):
                if k in p and not isinstance(p[k], str):
                    bad.append(f"{where}: {k!r} should be text")
            s = p.get("supply_ma", 1)
            if not (isinstance(s, (int, float)) and not isinstance(s, bool) and s > 0):
                bad.append(f"{where}: 'supply_ma' should be a number above 0")
            bad += _documented_problems(p, where)
    return bad


def _documented_problems(section, where):
    """A section's "documented": {one of its own keys: where it came from (text)}."""
    if "documented" not in section:
        return []
    d = section["documented"]
    if not isinstance(d, dict):
        return [f"{where}: 'documented' should be {{key: where it came from}}"]
    return [f"{where}: documented {k!r} isn't one of its values" if k not in section or k == "documented"
            else f"{where}: documented {k!r} should say where it came from (text)"
            for k, v in d.items() if k not in section or k == "documented" or not isinstance(v, str) or not v.strip()]


def made_from_problems(rb):
    """What's wrong with robot.json's "made_from" (Decision 0045): {"robot": another robot of the same
    kind, "variant": one of its variants (optional)}, and no loop of robots made from each other."""
    m = rb.data.get("made_from")
    if m is None:
        return []
    where = f'{rb.name}: its robot.json "made_from"'
    if not isinstance(m, dict) or set(m) - {"robot", "variant"} or not isinstance(m.get("robot"), str):
        return [f'{where} should be {{"robot": "<Kind>/<Name>", "variant": "<id>"}} (the variant may be left out)']
    if m["robot"] == rb.name:
        return [f"{where} names itself"]
    if m["robot"] not in names():
        return [f"{where} names {m['robot']}, which isn't a robot here"]
    other = Robot(m["robot"])
    bad = []
    if other.data.get("kind") != rb.data.get("kind"):
        bad.append(f"{where}: {m['robot']} is a {other.data.get('kind')}, not a {rb.data.get('kind')}")
    if m.get("variant") is not None and m["variant"] not in other.variants():
        bad.append(f"{where}: {m['robot']} has no variant {m['variant']!r}")
    if any(a.name == rb.name for a in other.ancestors()):
        bad.append(f"{where}: {m['robot']} is made from this one: a loop")
    return bad


def note_problems(name, kind, notes):
    """problems() for notes not yet saved (serve.py checks an edit before writing it)."""
    if not isinstance(notes, dict) or not all(isinstance(v, dict) for v in notes.values()):
        return [f"{name}: its notes should be {{stage key: {{how, run, ...}}}}"]
    bad, keys = [], {st["key"]: st for st in stages()}
    for k, note in notes.items():
        st = keys.get(k)
        if st is None:
            bad.append(f"{name}: no stage called {k!r} (Software/stages.json)")
            continue
        where = f"{name} stage {st['n']} ({st['name']})"
        if not applies(st, kind):
            bad.append(f"{where}: isn't for a {kind}")
        for f in note:
            if f in ("status", "date"):
                bad.append(f"{where}: a stage's status is worked out, never written (Decision 0056): "
                           f"what was run, when and how it went is its run record (\"run\")")
            elif f not in NOTE_KEYS:
                bad.append(f"{where}: {f!r} isn't one of {', '.join(NOTE_KEYS)}")
            elif f in RECORDS:
                bad += [f"{where}: {p}" for p in record_problems(f, note[f])]
            elif f == "run":
                bad += [f"{where}: {p}" for p in run_problems(note[f])]
            elif not isinstance(note[f], str):
                bad.append(f"{where}: its {f} should be text")
    return bad


def carried(note, unit, had=None):
    """A note as a variant of another unit keeps it (proposal 0115): what's about the design (how it's done, its
    program, its words; a run record of PC-tested or simulated: the program tried on the PC, the move in the
    simulator), never what's about that robot (a robot-tested run, the stage's records: RECORDS). What that robot had is
    in "other_unit": {"unit", "status", "date", "records": [the records' names]} when its stage there was
    robot-tested (had: its row from that variant's stages(), the status worked out) or holds a record, so the page
    can say so."""
    out = {f: x for f, x in note.items() if f not in RECORDS and f not in ("run", "other_unit", "before", "redo")}
    run = note.get("run") if isinstance(note.get("run"), dict) else None
    if run and run.get("status") in ("PC-tested", "simulated"):
        out["run"] = run
    status = (had or {}).get("status", "not started")
    date = (had or {}).get("date", "")
    recs = [f for f in note if f in RECORDS]
    if status == "robot-tested" or recs:
        out["other_unit"] = {"unit": unit, "status": status, **({"date": date} if date else {}),
                             **({"records": recs} if recs else {})}
    return out


SECTION_ORDER = ("about", "mass_g", "move_channels", "main", "order", "folders")   # robot.json's "variants" (proposal 0115)
VARIANT_FILE = "variant.json"     # one a variant, in its folder: <robot>/Variants/<Folder>/variant.json


def folder_name(vid):
    """A new variant's folder: its id with a capital at the start and after each "-" ("gyros-head" is
    "Gyros-Head"); a variant's id is its folder's name in small letters (proposal 0115)."""
    return "-".join(p[:1].upper() + p[1:] for p in vid.split("-"))


def leading_comments(text):
    """A file's opening // comment lines, kept when it's written again."""
    head = []
    for line in text.splitlines():
        if not line.startswith("//"):
            break
        head.append(line)
    return head


def variant_head(robot_name):
    """The opening comment of a new variant.json."""
    return [f"// One of {robot_name}'s variants (proposal 0115): its name, what it's made \"from\" (none for stock), its add-ons",
            "// and its notes on the shared stages (Software/stages.json). Its id is this folder's name in small",
            "// letters; what's about all its variants is robot.json's \"variants\". Typed by hand, or edited in the Control Room."]


def dumps_variant(v, head=()):
    """A variant.json's text, laid out the one way (a field to a line, a note to a line), after its opening //
    comments (head)."""
    parts = [f"  {json.dumps(k)}: {json.dumps(x, ensure_ascii=False)}" for k, x in v.items() if k != "notes"]
    notes = v.get("notes", {})
    body = ",\n".join(f"    {json.dumps(k)}: {json.dumps(x, ensure_ascii=False)}" for k, x in notes.items())
    parts.append('  "notes": {' + ("\n" + body + "\n  }" if notes else "}"))
    return "\n".join(list(head) + ["{", ",\n".join(parts), "}"]) + "\n"


def dumps_section(section):
    """robot.json's "variants" section's text (a field to a line), indented as robot.json's top level."""
    keys = [k for k in SECTION_ORDER if k in section] + [k for k in section if k not in SECTION_ORDER]
    return "{\n" + ",\n".join(f"    {json.dumps(k)}: {json.dumps(section[k], ensure_ascii=False)}" for k in keys) + "\n  }"


def _skip(text, i):
    while i < len(text) and text[i] in " \t\r\n":
        i += 1
    return i


def jsonc_set(text, keys, value):
    """JSONC text (// comments allowed) with the value at keys (["paths", "variants"]) set to value (its JSON text,
    laid out as wanted), everything else (comments, layout) as it was; a last key that isn't there is added at the
    end of its object, on a line of its own."""
    plain = jsonc.strip_comments(text)          # the same length: comments become spaces
    dec = json.JSONDecoder()
    i = _skip(plain, 0)
    for depth, key in enumerate(keys):
        if plain[i] != "{":
            raise ValueError(f"{'.'.join(keys[:depth]) or 'the file'} isn't an object")
        i, last_end = _skip(plain, i + 1), None
        found = None
        while plain[i] != "}":
            k, i = dec.raw_decode(plain, i)
            i = _skip(plain, _skip(plain, i) + 1)          # past the ":"
            start = i
            _, end = dec.raw_decode(plain, i)
            if k == key:
                found = (start, end)
                break
            last_end, i = end, _skip(plain, end)
            if plain[i] == ",":
                i = _skip(plain, i + 1)
        if found:
            i = found[0]
            if depth == len(keys) - 1:
                return text[:found[0]] + value + text[found[1]:]
            continue
        if depth != len(keys) - 1:
            raise ValueError(f"no {'.'.join(keys[:depth + 1])} to set {'.'.join(keys)} in")
        indent = "  " * (depth + 1)
        nl = "\r\n" if "\r\n" in text else "\n"
        if last_end is None:                                # an empty object
            return text[:i] + nl + indent + json.dumps(key) + ": " + value + nl + "  " * depth + text[i:]
        eol = plain.find("\n", last_end)                   # after any comment on the last value's line
        eol = len(plain) if eol == -1 or "}" in plain[last_end:eol] else eol
        eol = last_end if "}" in plain[last_end:eol] else eol
        if text[eol - 1:eol] == "\r":
            eol -= 1
        return (text[:last_end] + "," + text[last_end:eol] + nl + indent + json.dumps(key) + ": " + value
                + text[eol:])
    raise ValueError("no keys")


def robot(name=None):
    """The robot called name (its <Kind>/<Name> folder), or the default: the ROBOT environment variable, else
    default_name() (roost.json's "default")."""
    return Robot(name or os.environ.get("ROBOT") or default_name())

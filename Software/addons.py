"""Add-ons: one format for every piece of hardware a robot can be fitted with (proposal 0048, Decision 0033).

An add-on is one kind of hardware, **set up by its settings** rather than one add-on per arrangement:
a sonar add-on has a list of sensors, each with its direction, so one front sonar, two at ±25° and
four all round are the same add-on configured three ways. A robot's **variant** is the robot with
some add-ons, each with its settings (its Variants/<Folder>/variant.json, Software/robots.py).

Where they are:
- **generic** add-ons, for the demo robots and for planning ("a distance sensor"):
  Software/Addons/<id>.json, "part": "generic";
- **a real robot's**, real parts it can actually take: <Kind>/<Name>/Addons/<Folder>/addon.json.

    import addons
    a = addons.generic()["distance"]                 # an add-on (a dict, as in its file)
    addons.problems(a)                               # what's wrong with its file
    s = addons.settings(a, {"sensors": [{"direction_deg": 25}, {"direction_deg": -25}]})
    addons.impact(a, s)                              # {"mass_g": 8.6, "power_ma": 4, "ports": {...}, "gives": [...], ...}
    addons.redo([(a, s)], robot_mass_g=1600)         # ("some", ["bringup", "power", ...], [why...]) or ("all", ...)

**The file** (every key but "id", "name", "type" and "part" may be left out):

    id        a short name, unique among a robot's add-ons and the generic ones
    name      what it is, in words
    type      distance, scan, heading, position, touch, display, link, grip, controller, joints, stronger, power, other
    part      the real part ("MaxBotix MB1010") or "generic"
    fits      {"kinds": [...] or "all", "needs": {port kind: count}}: what a robot must have for it; a
              "needs" key that is one of the gives words below ({"onboard": 1}) means another fitted
              add-on must give it (the low ToF needs the ESP32 head's onboard controller): fit() checks it
    settings  {name: a setting}: {"default", "min", "max", "choices", "about"}; a list of things set
              up the same way is {"list": true, "min", "max", "each": {name: a setting}, "default": [...]}
    impact    what fitting it changes:
              mass_g, power_ma, ports ({kind: count}): per add-on (mass_g below 0 for a lighter part), or per item of the list setting
                  named by "per" ("per": "sensors": two sensors, twice the weight)
              once      {mass_g, power_ma, ports, mounts} added once on top, however many items "per" counts
                        (a bundle's own board or display, with a list of the sensors fitted; a bundle
                        that takes one place whatever it lists: its mounts here, not multiplied)
              at        where the weight sits ({"link": ..., "point": [x, y, z]}), for the physics; without
                        one it sits at its mount (the robot's robot.json "mounts_at"), or only an offset
                        above that: {"above_mount": [x, y, z]} (a LiDAR 2 cm over the head point)
              own_link  true if it has a link of its own in the robot's model (the dart launcher), which
                        isn't there without it (physics/weights.py absent())
              presses   {contact: what happens}: a floor contact it takes weight on, a warning for a move
                        that uses it (the LCD backpack's back)
              recentred_by_moves  true if the moves' own channel settings put its servo back to centre
                        (the pan servo of the scanning head)
              channels  the servo channels it takes (a move using one makes it a big change)
              channel_names  {name: channel}: what each of its fixed channels is, for the robot's own makers to find
                        one by name rather than by number ({"aim": 15, "trigger": 16}); each one of its "channels"
              never_grouped  the channels of its "channels" never moved or rocked with the others (the dart
                        launcher's trigger: hazard G1). never_grouped() gives them for every add-on a robot has,
                        fitted or not, and its makers leave them out of every move made together
              channels_each  a channel for each item of the list "per" names, from one of its
                        settings: {"side": {"left": 9, "right": 15}} (the Hitec grip: a hand's side)
              mounts_each  a mount for each item of the list "per" names, the same way:
                        {"side": {"left": {"hand_l": 1}, "right": {"hand_r": 1}}} (proposal 0087, step B3)
              blocks    the floor contacts it rules out (back, front, hands, roll)
              gives     what it lets the robot do: touch, distance, scan, heading, position, tilt,
                        grip, onboard, wireless, display, power, launches (the dart launcher: proposal 0093), hip_yaw, light
                        (a library move's "needs" say what they need by these words: proposal 0091, step 4b)
              new_program  true if the robot needs a new program to use it (Native program control again)
              drives    true for a link the Control Room drives the robot over
              talks_back  true if the robot can send to the PC while its program runs over it
                        (proposal 0061); robots.talks_back() works the robot's switch out from it
              redo      overrides the rule below: a list of stage keys, or "all"
              mounts    the places on the body it fills (proposal 0087): {mount: count}, or for a generic
                        add-on {kind: {mount: count}} (a value that's a dict means by kind); "per" multiplies it
              pins      the pins it takes, by the port's names (["AD3"]); never multiplied
              pins_from the name of a setting that gives the pin ("pin": {"default": "AD0", "choices": ["AD0", ...]}),
                        in place of a fixed "pins" (a sensor that can be moved to another port); with "per" naming a
                        list, that setting of each item, one pin each (two sonars); impact() fills pins from it
              off_robot_when  {setting: value}: when its settings match, it isn't on the robot (the LCD held above it,
                        cabled): impact() gives mass_g 0 and no mounts, blocks or presses; its power_ma, ports and
                        gives stay (the robot's battery still feeds it). impact() says so in "off_robot"
              provides  what it gives the robot: {"ports": {kind: entry}} (the port format, Software/ports.py:
                        a controller add-on's own ports) and/or "supply_ma" (a power add-on's supply, in
                        place of the robot's)
              pc, baud  how the PC reaches the port it fills, for a link add-on (one of ports.PCS:
                        "serial" for the Bluetooth module or a USB-TTL lead), and its speed (proposal 0080)
    many      (top level) true if one variant may fit it more than once (two grippers); false if left out

    addons.fit(fitted, ports, channels, mounts, supply_ma, kind, drawn)   # used, have, problems, warnings
    program   how a native program uses it, by language (proposal 0080, step E4), where its sensor model
              (Software/sensors.json "robobasic") doesn't say: {"robobasic": {"read": "AD", "samples": 1 or 2,
              "blocked": {"below"|"above": n}, "fallen": {"below": n, "above": n} (a tilt sensor), "absent_above": n
              (a pin that reads this with nothing plugged in), "hears": "ir" (it carries the remote's keys), "note"}}.
              Software/Programming/robobasic/maker.py writes the read_ and hear_ routines from it
    simulate  how the simulator models it (proposal 0091, step 1), or null for nothing it models:
              sensor    a part in Software/sensors.json ("maxsonar-ez1"), or chosen by a setting:
                        {"setting": "kind", "choose": {"sonar": "maxsonar-ez1", "ir": ..., "gps": null}}
                        (with "per", the setting of each listed item; null: that choice isn't modelled)
              heading   a heading sensor in sensors.json ("compass", "imu"), or chosen the same way
              fix       a position fix in sensors.json ("uwb", "beacons", "overhead"), or chosen the same way
              per       one sensor for each item of this list setting (each at its own direction_deg)
              pans_deg  the angles it's pointed at (a pan servo's stops), or chosen by a setting the
                        same way ({"setting": "sensor", "choose": {"sonar": [-60, -30, 0, 30, 60], ...}})
              A sensing add-on (it gives touch, distance, scan, heading or position) without one is
              listed as not simulated (not_simulated(); check_all.py), so a gap is seen.

**What a new variant redoes** is worked out from the impact of the add-ons it adds, removes or
reconfigures (the rule agreed in proposal 0048; each stage's "redo_when" and "big_change" in Software/stages.json
since proposal 0119 part B, read by stages_for() and redo()):

    takes a port or a channel       -> Switch on
    draws power                     -> Power
    adds weight or blocks contacts  -> Its moves, Matches its simulation, Dance, Finds its limits, Advanced moves
    gives distance, scan, heading,  -> Route, Map, Find
      position or touch
    gives grip                      -> Handles things
    gives launches                  -> Launches things (proposal 0093)
    needs a new program             -> Native program control
    a link (it drives or talks back) -> Talks to the Control Room alone (proposal 0095)

and **a big change redoes every stage**: a controller, joints, stronger or power add-on; one taking a channel a
move already uses; or add-ons that together weigh more than 5% of the robot. Standard library only.
"""

import os
import re

import jsonc
import ports as portlib       # the port format (proposal 0080); `ports` is a name used for values below

HERE = os.path.dirname(os.path.abspath(__file__))
GENERIC = os.path.join(HERE, "Addons")             # the generic add-ons, one .json each

WORDS = jsonc.load(os.path.join(GENERIC, "types.json"))   # the add-on words (proposal 0119 part C)
TYPES = tuple(WORDS["types"])                     # what an add-on may be
GIVES = tuple(WORDS["gives"])                     # what it may give
SENSING = tuple(g for g, d in WORDS["gives"].items() if d.get("mapping"))   # what Route, Map and Find use
STAGES = os.path.join(HERE, "stages.json")         # the stages, each with what redoes it (proposal 0119 part B)
KEYS = ("id", "name", "type", "part", "about", "fits", "settings", "impact", "simulate", "note", "many", "parts", "program")
PROGRAM_LANGUAGES = ("robobasic",)
PROGRAM_KEYS = ("read", "samples", "blocked", "fallen", "absent_above", "hears", "note")   # its "program" section (step E4)
IMPACT_KEYS = ("mass_g", "power_ma", "ports", "per", "once", "at", "channels", "channels_each", "mounts_each", "blocks", "gives",
               "new_program", "drives", "talks_back", "redo", "mounts", "pins", "pins_from", "off_robot_when", "provides", "pc", "baud",
               "own_link", "presses", "recentred_by_moves", "channel_names", "never_grouped")
PROVIDES_KEYS = ("ports", "supply_ma")
ONCE_KEYS = ("mass_g", "power_ma", "ports", "mounts")
SETTING_KEYS = ("default", "min", "max", "choices", "about", "unit")
SIMULATE_KEYS = ("sensor", "heading", "fix", "per", "pans_deg", "note")
_MODEL_TABLE = {"sensor": "sensors", "heading": "headings", "fix": "fixes"}     # simulate key -> sensors.json table
_models = None


def models():
    """The shared sensor models (Software/sensors.json, proposal 0091)."""
    global _models
    if _models is None:
        _models = jsonc.load(os.path.join(HERE, "sensors.json"))
    return _models


def not_simulated(a):
    """Does this add-on sense something (touch, distance, scan, heading, position) the simulator
    doesn't model (no "simulate", or null)? Listed by check_all.py, never a failure."""
    return bool(set(a.get("impact", {}).get("gives", [])) & set(SENSING)) and not a.get("simulate")


def simulate_problems(a, where):
    """What's wrong with an add-on's "simulate" section (see the format above); [] if sound."""
    sim = a.get("simulate")
    if sim is None:
        return []
    if not isinstance(sim, dict):
        return [f"{where}: simulate should be {{sensor, heading, fix, ...}} or null"]
    bad = [f"{where}: simulate {k!r} isn't one of {', '.join(SIMULATE_KEYS)}" for k in sim if k not in SIMULATE_KEYS]
    if not any(k in sim for k in _MODEL_TABLE):
        bad.append(f"{where}: simulate names no sensor, heading or fix (null if it has nothing the simulator models)")
    per = sim.get("per")
    specs = a.get("settings", {})
    if per is not None:
        if not (specs.get(per) or {}).get("list"):
            bad.append(f"{where}: simulate per {per!r} isn't one of its list settings")
        else:
            specs = specs[per].get("each", {})
    for k, table in _MODEL_TABLE.items():
        if k not in sim:
            continue
        have, v = models()[table], sim[k]
        if isinstance(v, str):
            if v not in have:
                bad.append(f"{where}: simulate {k} {v!r} isn't in Software/sensors.json's {table}")
        elif isinstance(v, dict) and set(v) == {"setting", "choose"} and isinstance(v["choose"], dict):
            choices = (specs.get(v["setting"]) or {}).get("choices")
            if choices is None:
                bad.append(f"{where}: simulate {k} is chosen by {v['setting']!r}, which isn't a setting with choices")
            else:
                bad += [f"{where}: simulate {k}: {c!r} isn't one of {v['setting']}'s choices" for c in v["choose"] if c not in choices]
            bad += [f"{where}: simulate {k}: {c} -> {m!r} isn't in Software/sensors.json's {table}"
                    for c, m in v["choose"].items() if m is not None and m not in have]
        else:
            bad.append(f"{where}: simulate {k} should be a name in sensors.json, or {{\"setting\", \"choose\"}}")
    def angles(v):
        return isinstance(v, list) and v and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)
    pd = sim.get("pans_deg")
    if "pans_deg" in sim and not angles(pd) and not (
            isinstance(pd, dict) and set(pd) == {"setting", "choose"} and isinstance(pd["choose"], dict)
            and all(angles(v) for v in pd["choose"].values())
            and set(pd["choose"]) <= set((specs.get(pd["setting"]) or {}).get("choices") or [])):
        bad.append(f"{where}: simulate pans_deg should be a list of angles, or chosen by one of its settings with choices")
    return bad


# ---------------------------------------------------------------- finding them
def load(path):
    """One add-on file."""
    a = jsonc.load(path)
    a.setdefault("_file", path)
    return a


NOT_ADDONS = ("mounts.json", "types.json")   # files in Addons/ that aren't add-ons: the places on each kind's body
#                                             (0087), the add-on words (0119 part C)


GIVES_KEYS = ("senses", "mapping", "program", "needs", "body_axis")   # what types.json says of each gives word
PROGRAM_WORDS = ("reads", "not yet")


def words_problems(w=None):
    """What's wrong with the add-on words (Software/Addons/types.json, proposal 0119 part C; check_all.py): each type
    with its words; each gives word's keys known, "senses" and "mapping" true or false (mapping only for one that
    senses), "program" reads or not yet, "needs" its words, "body_axis" one of a drawing's axes; each sign with the PC
    port that sees it (one of ports.PCS), its words and what watches it."""
    import body                                          # Software/body.py: a drawing's axes
    w = WORDS if w is None else w
    bad = []
    for t, d in (w.get("types") or {}).items():
        if not isinstance(d, dict) or not isinstance(d.get("about"), str) or not d["about"]:
            bad.append(f"types.json: the type {t!r} needs its words (about)")
    if not w.get("types") or not w.get("gives"):
        bad.append("types.json needs its types and its gives words")
    for g, d in (w.get("gives") or {}).items():
        at = f"types.json: gives {g!r}"
        if not isinstance(d, dict):
            bad.append(f"{at} should be a section")
            continue
        bad += [f"{at}: {k!r} isn't one of {', '.join(GIVES_KEYS)}" for k in d if k not in GIVES_KEYS]
        bad += [f"{at}: {k} should be true or false" for k in ("senses", "mapping") if k in d and not isinstance(d[k], bool)]
        if d.get("mapping") and not d.get("senses"):
            bad.append(f"{at}: what mapping uses must sense (senses: true)")
        if "program" in d and d["program"] not in PROGRAM_WORDS:
            bad.append(f"{at}: program should be one of {', '.join(PROGRAM_WORDS)}")
        if "needs" in d and not (isinstance(d["needs"], str) and d["needs"].startswith("needs ")):
            bad.append(f"{at}: needs should be how a greyed stage says it (\"needs a grip\")")
        if "body_axis" in d and d["body_axis"] not in body.AXES:
            bad.append(f"{at}: body_axis should be one of a drawing's axes ({', '.join(body.AXES)})")
    for k, d in (w.get("signs") or {}).items():
        if not (isinstance(d, dict) and d.get("pc") in portlib.PCS and all(isinstance(d.get(x), str) and d[x] for x in ("says", "seen_by"))):
            bad.append(f"types.json: the sign {k!r} should be {{pc: one of {', '.join(portlib.PCS)}, says, seen_by}}")
    return bad


def generic(folder=GENERIC):
    """The generic add-ons: {id: add-on} (every .json in Addons/ but NOT_ADDONS)."""
    out = {}
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if f.endswith(".json") and f not in NOT_ADDONS:
                a = load(os.path.join(folder, f))
                out[a.get("id", f[:-5])] = a
    return out


def in_folder(folder):
    """A robot's own add-ons: every Addons/<Folder>/addon.json under folder ({id: add-on})."""
    out = {}
    if os.path.isdir(folder):
        for d in sorted(os.listdir(folder)):
            p = os.path.join(folder, d, "addon.json")
            if os.path.isfile(p):
                a = load(p)
                out[a.get("id", d)] = a
    return out


def channel_named(a, name):
    """One of an add-on's channels, by its name in its impact's "channel_names" ("trigger" -> 16). KeyError if it
    has no channel by that name."""
    return (a.get("impact", {}).get("channel_names") or {})[name]


def never_grouped(adds):
    """The channels never moved or rocked with the others (each add-on's impact "never_grouped"), sorted, for every
    add-on given: a robot's makers pass all its own (in_folder), fitted or not, so a channel kept out for a part
    stays out whatever the variant (the dart launcher's trigger, hazard G1)."""
    adds = adds.values() if isinstance(adds, dict) else adds
    return tuple(sorted({c for a in adds for c in a.get("impact", {}).get("never_grouped", [])}))


def is_generic(a):
    return a.get("part") == "generic"


# ---------------------------------------------------------------- settings
def _default(spec):
    if spec.get("list"):
        if "default" in spec:
            return [_fill(spec.get("each", {}), item) for item in spec["default"]]
        return [_fill(spec.get("each", {}), {}) for _ in range(spec.get("min", 1))]
    return spec.get("default")


def _fill(specs, given):
    given = given or {}
    return {k: (_fill_list(sp, given[k]) if sp.get("list") and k in given else given.get(k, _default(sp)))
            for k, sp in specs.items()}


def _fill_list(spec, items):
    return [_fill(spec.get("each", {}), item) for item in items]


def settings(a, given=None):
    """The add-on's settings with the defaults filled in (given: what a variant sets)."""
    return _fill(a.get("settings", {}), given)


def setting_problems(a, given, where=""):
    """What's wrong with a variant's settings for this add-on: unknown names, out of range, a list too long."""
    bad, where = [], where or a.get("id", "?")

    def check(specs, vals, at):
        for k, v in (vals or {}).items():
            sp = specs.get(k)
            if sp is None:
                bad.append(f"{at}: no setting called {k!r} (it has {', '.join(specs) or 'none'})")
                continue
            if sp.get("list"):
                if not isinstance(v, list):
                    bad.append(f"{at}: {k} should be a list")
                    continue
                if len(v) < sp.get("min", 0) or len(v) > sp.get("max", 10**6):
                    bad.append(f"{at}: {k} has {len(v)}; it takes {sp.get('min', 0)} to {sp.get('max', 'any')}")
                for i, item in enumerate(v):
                    check(sp.get("each", {}), item if isinstance(item, dict) else {}, f"{at} {k}[{i}]")
                continue
            if "choices" in sp and v not in sp["choices"]:
                bad.append(f"{at}: {k} is {v!r}; it's one of {sp['choices']}")
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                if "min" in sp and v < sp["min"] or "max" in sp and v > sp["max"]:
                    bad.append(f"{at}: {k} is {v}; it's {sp.get('min', '…')} to {sp.get('max', '…')}")
    check(a.get("settings", {}), given or {}, where)
    return bad


# ---------------------------------------------------------------- what it changes
def off_robot(a, s=None):
    """True if its settings match its "off_robot_when" ({setting: value}): it isn't on the robot."""
    when = a.get("impact", {}).get("off_robot_when")
    if not when:
        return False
    s = settings(a) if s is None else s
    return all(s.get(k) == v for k, v in when.items())


def impact(a, s=None, kind=None):
    """What fitting it changes, with its settings (s: settings(a, ...)): mass_g, power_ma, ports,
    mounts, pins, provides, channels, blocks, presses, gives, new_program, drives, talks_back, redo,
    off_robot. "per" multiplies mass_g, power_ma, ports and mounts; "once" adds its own on top. kind:
    the robot's kind, for a generic add-on's mounts by kind ({} if its kind isn't listed). pins_from
    takes the pins from a setting; off_robot_when (settings that match) leaves out the weight, mounts,
    blocks and presses (see the format above)."""
    s = settings(a) if s is None else s
    im = a.get("impact", {})
    n = len(s.get(im["per"], []) or []) if im.get("per") else 1
    mounts = im.get("mounts", {})
    if any(isinstance(v, dict) for v in mounts.values()):
        mounts = mounts.get(kind, {}) if isinstance(mounts.get(kind, {}), dict) else {}
    mounts = {k: v * n for k, v in mounts.items()}
    once = im.get("once", {})
    ports = {k: v * n for k, v in im.get("ports", {}).items()}
    chans = list(im.get("channels", []))
    for item in (s.get(im["per"], []) or []) if im.get("per") else []:     # a channel per item (channels_each)
        for field, table in im.get("channels_each", {}).items():
            c = table.get(str(item.get(field))) if isinstance(item, dict) else None
            if c is not None and c not in chans:
                chans.append(c)
    for k, v in once.get("ports", {}).items():
        ports[k] = ports.get(k, 0) + v
    for item in (s.get(im["per"], []) or []) if im.get("per") else []:     # a mount per item (mounts_each)
        for field, table in im.get("mounts_each", {}).items():
            for k, v in ((table.get(str(item.get(field))) or {}) if isinstance(item, dict) else {}).items():
                mounts[k] = mounts.get(k, 0) + v
    for k, v in once.get("mounts", {}).items():
        mounts[k] = mounts.get(k, 0) + v
    pins = list(im.get("pins", []))
    if im.get("pins_from"):                                                # the pin from a setting, or one per item
        if im.get("per"):
            vals = [item.get(im["pins_from"]) for item in (s.get(im["per"], []) or []) if isinstance(item, dict)]
        else:
            vals = [s.get(im["pins_from"])]
        pins += [v for v in vals if v and v not in pins]
    off = off_robot(a, s)
    mass = im.get("mass_g", 0) * n + once.get("mass_g", 0)
    return {"mass_g": 0 if off else mass,
            "power_ma": im.get("power_ma", 0) * n + once.get("power_ma", 0),
            "ports": ports, "mounts": {} if off else mounts, "pins": pins,
            "provides": dict(im.get("provides", {})),
            "off_robot": off, "presses": {} if off else dict(im.get("presses", {})),
            "channels": chans, "blocks": [] if off else list(im.get("blocks", [])),
            "gives": list(im.get("gives", [])), "new_program": bool(im.get("new_program")),
            "drives": bool(im.get("drives")), "talks_back": bool(im.get("talks_back")), "redo": im.get("redo"),
            "pc": im.get("pc"), "baud": im.get("baud")}


def total(fitted):
    """The add-ons of a variant together: [(add-on, settings)] -> summed mass, power, ports; every
    channel, block and gift."""
    out = {"mass_g": 0, "power_ma": 0, "ports": {}, "channels": [], "blocks": [], "gives": []}
    for a, s in fitted:
        im = impact(a, s)
        out["mass_g"] += im["mass_g"]
        out["power_ma"] += im["power_ma"]
        for k, v in im["ports"].items():
            out["ports"][k] = out["ports"].get(k, 0) + v
        for k in ("channels", "blocks", "gives"):
            out[k] += [x for x in im[k] if x not in out[k]]
    return out


def _ids(items):
    return ", ".join(sorted(set(items)))


def fit(fitted, ports=None, channels=None, mounts=None, supply_ma=None, kind=None, drawn=()):
    """Whether a variant's add-ons fit the robot (proposal 0087), from plain data:
    {"used": ..., "have": ..., "problems": [...], "warnings": [...]}.

    fitted: [(add-on, settings)] (robots.Robot.fitted); ports: the controller's, {kind: count} or
    {kind: entry} (the port format; a built_in one counts as 0), None: not checked; channels: its
    channel numbers, None: not checked; mounts: the robot's places {mount: count} (body.mounts), None:
    not checked; supply_ma: the robot's supply, None: not checked; kind: the robot's kind (a generic
    add-on's mounts); drawn: the mounts its own drawing's parts already fill, one name per part.
    used and have each hold "ports", "channels" (used: a list), "mounts" and "current_ma"; have's ports
    include every add-on's provides.ports, and a provides.supply_ma replaces the supply. The one warning
    is the current over the supply."""
    bad, warn = [], []
    ims = [(a.get("id", "?"), a, impact(a, s, kind)) for a, s in fitted]
    used = {"ports": {}, "channels": [], "mounts": {}, "current_ma": 0}
    who = {"ports": {}, "mounts": {}, "channels": {}, "pins": {}}      # what took each, by add-on id
    for i, _a, im in ims:
        for k, v in im["ports"].items():
            used["ports"][k] = used["ports"].get(k, 0) + v
            who["ports"].setdefault(k, {})[i] = who["ports"].get(k, {}).get(i, 0) + v
        for k, v in im["mounts"].items():
            used["mounts"][k] = used["mounts"].get(k, 0) + v
            who["mounts"].setdefault(k, []).append(i)
        for c in im["channels"]:
            who["channels"].setdefault(c, []).append(i)
            if c not in used["channels"]:
                used["channels"].append(c)
        for p in im["pins"]:
            who["pins"].setdefault(p, []).append(i)
        used["current_ma"] += im["power_ma"]

    # have
    have = {"ports": None, "channels": None if channels is None else list(channels),
            "mounts": None if mounts is None else dict(mounts), "current_ma": supply_ma}
    names = []
    if ports is not None:
        have["ports"] = {}
        for k, e in ports.items():
            have["ports"][k] = (0 if e.get("built_in") else portlib.count(e)) if isinstance(e, dict) else e
            if isinstance(e, dict):
                names += e.get("names", [])
        for _i, _a, im in ims:
            for k, e in im["provides"].get("ports", {}).items():
                have["ports"][k] = have["ports"].get(k, 0) + (0 if e.get("built_in") else portlib.count(e))
                names += e.get("names", [])
    for _i, _a, im in ims:
        if "supply_ma" in im["provides"]:
            have["current_ma"] = im["provides"]["supply_ma"]

    # the same add-on twice
    seen = {}
    for i, _a, _im in ims:
        seen[i] = seen.get(i, 0) + 1
    for i, n in seen.items():
        a = next(a for j, a, _ in ims if j == i)
        if n > 1 and not a.get("many"):
            bad.append(f"{i} is fitted {n} times; it can only be fitted once")

    # an add-on that needs what another gives (fits.needs naming a gives word that isn't also a port kind: "display" is a port)
    for i, a, _im in ims:
        for k in a.get("fits", {}).get("needs", {}):
            if k in GIVES and k not in portlib.KINDS and not any(k in im2["gives"] for j, _b, im2 in ims if j != i):
                bad.append(f"{i} needs {k}, which no other fitted add-on gives")
    # ports
    if have["ports"] is not None:
        for k, n in used["ports"].items():
            if n <= 0:
                continue
            got = have["ports"].get(k, 0)
            if got == 0:
                for i, m in who["ports"][k].items():
                    if m > 0:
                        bad.append(f"{i} needs {m} {k} port{'s' if m != 1 else ''}; it has none")
            elif n > got:
                bad.append(f"its add-ons need {n} {k} ports; it has {got}: {_ids(who['ports'][k])}")
    # pins
    for p, ids in who["pins"].items():
        if len(ids) > 1:
            bad.append(f"pin {p} is taken by more than one add-on: {_ids(ids)}")
        if names and p not in names:
            bad.append(f"pin {p} ({_ids(ids)}) isn't one of the pins it has: {', '.join(names)}")
    # channels
    for c, ids in who["channels"].items():
        if len(ids) > 1:
            bad.append(f"channel {c} is taken by more than one add-on: {_ids(ids)}")
        if channels is not None and c not in channels:
            bad.append(f"channel {c} ({_ids(ids)}) isn't one of the controller's channels")
    # mounts
    if mounts is not None:
        filled = {}
        for m in drawn:
            filled[m] = filled.get(m, 0) + 1
        for m, n in used["mounts"].items():
            if m not in mounts:
                bad.append(f"{_ids(who['mounts'][m])} needs the {m} mount; it hasn't got one")
            elif n > mounts[m] - filled.get(m, 0):
                bad.append(f"the {m} mount holds {mounts[m]}"
                           + (f", {filled[m]} filled by its drawing," if filled.get(m) else "")
                           + f" and its add-ons need {n}: {_ids(who['mounts'][m])}")
    # current
    if have["current_ma"] is not None and used["current_ma"] > have["current_ma"]:
        warn.append(f"its add-ons draw up to {used['current_ma']:g} mA; its supply is {have['current_ma']:g} mA")
    return {"used": used, "have": have, "problems": bad, "warnings": warn}


# What in an add-on's impact each word of a stage's "redo_when" means (Software/stages.json); "gives:<word>" too.
REDO_WHEN = {"ports": lambda im: bool(im["ports"]), "channels": lambda im: bool(im["channels"]),
             "power": lambda im: bool(im["power_ma"]), "mass": lambda im: bool(im["mass_g"]),
             "blocks": lambda im: bool(im["blocks"]), "sensing": lambda im: bool(set(im["gives"]) & set(SENSING)),
             "drives": lambda im: bool(im["drives"]), "talks_back": lambda im: bool(im["talks_back"]),
             "new_program": lambda im: bool(im["new_program"])}


def _stage_rules():
    """(every stage: [(key, its "redo_when")], "big_change": {types, share}), from Software/stages.json."""
    d = jsonc.load(STAGES)
    return [(st["key"], st.get("redo_when", [])) for ph in d["phases"] for st in ph["stages"]], d["big_change"]


def redo_word_ok(w):
    """True for a word a stage's "redo_when" may hold."""
    return w in REDO_WHEN or (isinstance(w, str) and w.startswith("gives:") and w[6:] in GIVES)


def _redoes(im, w):
    return w[6:] in im["gives"] if w.startswith("gives:") else REDO_WHEN[w](im)


def stages_for(im):
    """The stages one add-on's impact asks to redo (each stage's "redo_when" in Software/stages.json), in no order."""
    return {k for k, when in _stage_rules()[0] if any(_redoes(im, w) for w in when)}


def redo(changed, robot_mass_g=None, move_channels=(), order=None):
    """What a variant redoes for the add-ons it adds, removes or reconfigures (changed: [(add-on,
    settings)]): ("all", [], [why]) for a big change, else ("some", [stage keys, in order], [why]).
    robot_mass_g: the robot's weight (the 5% rule); move_channels: the channels its moves use;
    order: every stage key in order (Software/robots.py stages())."""
    why, keys = [], set()
    big = _stage_rules()[1]
    mass = 0
    for a, s in changed:
        im = impact(a, s)
        mass += abs(im["mass_g"])                  # lighter changes the robot as much as heavier
        name = a.get("name", a.get("id", "?"))
        if im["redo"] == "all":
            why.append(f"{name}: its file says to redo every stage")
        elif a.get("type") in big["types"]:
            why.append(f"{name}: a {a['type']} add-on is a big change")
        elif set(im["channels"]) & set(move_channels):
            why.append(f"{name}: takes channel {sorted(set(im['channels']) & set(move_channels))}, which moves use")
        if isinstance(im["redo"], list):
            keys |= set(im["redo"])
        else:
            keys |= stages_for(im)
    if robot_mass_g and mass > big["share"] * robot_mass_g:
        why.append(f"{mass:g} g of add-ons is over {big['share'] * 100:g}% of the robot's {robot_mass_g:g} g")
    if why:
        return "all", [], why
    keys = sorted(keys, key=lambda k: order.index(k) if order and k in order else 99)
    return "some", keys, []


# ---------------------------------------------------------------- checking a file
def _point(v):
    """A point: three numbers (metres)."""
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)


PART_TYPES = ("servo", "stepper", "motor", "wheel", "sensor", "controller", "battery", "other")   # body.py's, but the body
PART_FIELDS = ("name", "type", "axis", "range_deg", "points", "port", "length_mm", "model", "on", "when")
POINT_WAYS = ("forward", "back", "left", "right", "up", "down")


def _points(item, d):
    """Where a part points: its own "points", else its item's direction_deg (counter-clockwise from the front,
    as the simulator turns): within 45 degrees of the front forward, then left, back, right."""
    if d.get("points"):
        return d["points"]
    deg = float((item or {}).get("direction_deg") or 0) % 360
    return "forward" if deg <= 45 or deg >= 315 else "left" if deg < 135 else "back" if deg <= 225 else "right"


def _item_mount(im, item, kind):
    """The mount an item sits on: its own (mounts_each, by a setting's value), else the add-on's first for the kind."""
    for field, table in im.get("mounts_each", {}).items():
        m = table.get(str((item or {}).get(field))) or {}
        if m:
            return next(iter(m))
    mounts = im.get("mounts", {})
    if any(isinstance(v, dict) for v in mounts.values()):
        mounts = mounts.get(kind, {}) if isinstance(mounts.get(kind), dict) else {}
    return next(iter(mounts), None)


def parts(a, s=None, kind=None):
    """The parts a fitted add-on brings to its variant's drawing (proposal 0049): [(name, its mount or None, a
    body.json part without "parent" or "at")]. Each of its "parts" once, or once per item of its "per" list
    setting (a name with "{field}" takes the item's value of it; a name that comes out more than once is
    numbered); one with "when" only for items whose settings match it. A joint, motor or stepper takes the
    add-on's channels in order ("channels", or "channels_each" by the item's setting), else null (the
    probe finds it); a sensor its "port", else null, and where it points ("points", else its item's
    direction_deg). Each part names its add-on ("addon"); "on": another of its parts it hangs from."""
    s = settings(a) if s is None else s
    defs, im = a.get("parts") or [], a.get("impact", {})
    if not defs:
        return []
    items = list(s.get(im["per"]) or []) if im.get("per") else [None]
    flat = {k: v for k, v in s.items() if not isinstance(v, (list, dict))}
    out = []
    for item in items:
        chans = []
        for field, table in im.get("channels_each", {}).items():
            if item is not None and str(item.get(field)) in table:
                chans.append(table[str(item.get(field))])
        if not im.get("channels_each"):
            chans = list(im.get("channels", []))
        mount, ci = _item_mount(im, item, kind), 0
        names = {}
        for d in defs:
            if any((item or {}).get(k, flat.get(k)) != v for k, v in (d.get("when") or {}).items()):
                continue
            name = d["name"].format(**flat, **(item or {}))
            names[d["name"]] = name
            p = {"type": d["type"], "addon": a["id"]}
            for k in ("axis", "range_deg", "length_mm", "model"):
                if k in d:
                    p[k] = d[k]
            if d["type"] in ("servo", "stepper", "motor"):
                p["channel"] = chans[ci] if ci < len(chans) else None
                ci += 1
                if d["type"] in ("servo", "stepper"):
                    p.setdefault("range_deg", [-45, 45])
                else:
                    p.setdefault("axis", "drives")
            if d["type"] == "wheel":
                p.setdefault("axis", "drives")
            if d["type"] == "sensor":
                p["port"] = d.get("port")
                p["points"] = _points(item, d)
            if d.get("on"):
                p["_on"] = names.get(d["on"], d["on"])
            out.append((name, mount, p))
    seen = {}                                     # a name that comes out twice: numbered, 1, 2, ...
    for n, _, _ in out:
        seen[n] = seen.get(n, 0) + 1
    count, numbered = {}, []
    for n, m, p in out:
        if seen[n] > 1:
            count[n] = count.get(n, 0) + 1
            n = f"{n} {count[n]}"
        numbered.append((n, m, p))
    for _, _, p in numbered:                      # "on" names follow the numbers
        if "_on" in p and seen.get(p["_on"], 0) > 1:
            p["_on"] = f"{p['_on']} {count.get(p['_on'], 1)}"
    return numbered


def parts_problems(a, where):
    """What's wrong with an add-on's "parts" (problems())."""
    bad, defs = [], a.get("parts")
    if defs is None:
        return []
    if not isinstance(defs, list):
        return [f"{where}: parts should be a list of parts"]
    seen, keys = [], set(a.get("settings", {}))
    per = (a.get("impact") or {}).get("per")
    if per:
        keys |= set(((a.get("settings") or {}).get(per) or {}).get("each", {}))
    for d in defs:
        if not isinstance(d, dict) or not isinstance(d.get("name"), str) or d.get("type") not in PART_TYPES:
            bad.append(f"{where}: each part needs a name and a type ({', '.join(PART_TYPES)})")
            continue
        bad += [f"{where}: part {d['name']!r}: {k!r} isn't one of {', '.join(PART_FIELDS)}" for k in d if k not in PART_FIELDS]
        for f in re.findall(r"{(\w+)}", d["name"]):
            if f not in keys:
                bad.append(f"{where}: part {d['name']!r} names {{{f}}}, which isn't one of its settings")
        if d["type"] in ("servo", "stepper") and not (isinstance(d.get("axis"), str) and d["axis"].lstrip("-") in ("pitch", "roll", "yaw", "grips")):
            bad.append(f"{where}: part {d['name']!r} is a joint: its axis is pitch, roll, yaw or grips (each may start with -)")
        if "points" in d and d["points"] not in POINT_WAYS:
            bad.append(f"{where}: part {d['name']!r} points one of {', '.join(POINT_WAYS)}")
        if d.get("on") and d["on"] not in seen:
            bad.append(f"{where}: part {d['name']!r} hangs from {d['on']!r}, which isn't one of its parts before it")
        for k in d.get("when") or {}:
            if k not in keys:
                bad.append(f"{where}: part {d['name']!r}: when {k!r} isn't one of its settings")
        seen.append(d["name"])
    return bad


def program_problems(prog, where):
    """What's wrong with an add-on's "program" section (or a sensor model's "robobasic"), as {language: {...}}."""
    if prog is None:
        return []
    if not isinstance(prog, dict):
        return [f"{where}: program should be {{a language: how it's read}}"]
    bad = []
    for lang, how in prog.items():
        if lang not in PROGRAM_LANGUAGES:
            bad.append(f"{where}: program language {lang!r} isn't one of {', '.join(PROGRAM_LANGUAGES)}")
            continue
        bad += read_problems(how, f"{where}: program {lang}")
    return bad


def read_problems(how, where):
    """One language's way of reading a part (an add-on's program section, a sensor model's robobasic)."""
    if not isinstance(how, dict):
        return [f"{where} should be an object"]
    bad = [f"{where}: {k!r} isn't one of {', '.join(PROGRAM_KEYS)}" for k in how if k not in PROGRAM_KEYS]
    if "read" in how and how["read"] != "AD":
        bad.append(f"{where}: read {how['read']!r}: only AD (an analog pin) so far")
    if how.get("samples", 1) not in (1, 2):
        bad.append(f"{where}: samples is 1 or 2")
    for k in ("blocked", "fallen"):
        v = how.get(k)
        if v is not None and (not isinstance(v, dict) or not v or any(s not in ("below", "above") or not isinstance(n, int) or not 0 <= n <= 255
                                                                    for s, n in v.items())):
            bad.append(f"{where}: {k} is {{\"below\"|\"above\": a raw count, 0 to 255}}")
    if "hears" in how and how["hears"] != "ir":
        bad.append(f"{where}: hears {how['hears']!r}: only ir so far")
    return bad


def problems(a):
    """What's wrong with an add-on file (check_all.py)."""
    where = a.get("_file") or a.get("id", "?")
    if "_file" in a:
        where = os.path.relpath(a["_file"], os.path.dirname(HERE)).replace(os.sep, "/")
    bad = []
    for k in ("id", "name", "type", "part"):
        if not isinstance(a.get(k), str) or not a.get(k):
            bad.append(f"{where}: needs {k!r} (text)")
    if a.get("id") and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a["id"]):
        bad.append(f"{where}: id {a['id']!r} should be lower case letters, digits and dashes")
    for k in a:
        if k not in KEYS and not k.startswith("_"):
            bad.append(f"{where}: {k!r} isn't one of {', '.join(KEYS)}")
    if a.get("type") and a["type"] not in TYPES:
        bad.append(f"{where}: type {a['type']!r} isn't one of {', '.join(TYPES)}")
    bad += simulate_problems(a, where)
    bad += program_problems(a.get("program"), where)
    bad += parts_problems(a, where)
    im = a.get("impact", {})
    for k in im:
        if k not in IMPACT_KEYS:
            bad.append(f"{where}: impact {k!r} isn't one of {', '.join(IMPACT_KEYS)}")
    for g in im.get("gives", []):
        if g not in GIVES:
            bad.append(f"{where}: gives {g!r}, not one of {', '.join(GIVES)}")
    if "mass_g" in im and not isinstance(im["mass_g"], (int, float)):
        bad.append(f"{where}: impact mass_g should be a number (less than 0 for a lighter part)")
    if "power_ma" in im and (not isinstance(im["power_ma"], (int, float)) or im["power_ma"] < 0):
        bad.append(f"{where}: impact power_ma should be a number, 0 or more")
    if im.get("per"):
        sp = a.get("settings", {}).get(im["per"])
        if not sp or not sp.get("list"):
            bad.append(f"{where}: impact per {im['per']!r} isn't one of its list settings")
    if "once" in im:
        if not im.get("per"):
            bad.append(f"{where}: impact once only means something with \"per\"")
        if not isinstance(im["once"], dict) or any(k not in ONCE_KEYS for k in im["once"]):
            bad.append(f"{where}: impact once should be {{{', '.join(ONCE_KEYS)}}}")
    if "channels_each" in im:
        each = (a.get("settings", {}).get(im.get("per") or "", {}) or {}).get("each", {})
        ok = isinstance(im["channels_each"], dict) and im.get("per") and all(
            f in each and isinstance(tb, dict) and all(isinstance(c, int) and not isinstance(c, bool) and c >= 0 for c in tb.values())
            for f, tb in im["channels_each"].items())
        if not ok:
            bad.append(f"{where}: impact channels_each should be {{a setting of each \"per\" item: {{its value: a channel}}}}")
    if "mounts_each" in im:
        each = (a.get("settings", {}).get(im.get("per") or "", {}) or {}).get("each", {})
        ok = isinstance(im["mounts_each"], dict) and im.get("per") and all(
            f in each and isinstance(tb, dict) and all(
                isinstance(m, dict) and all(isinstance(c, int) and not isinstance(c, bool) and c >= 1 for c in m.values())
                for m in tb.values())
            for f, tb in im["mounts_each"].items())
        if not ok:
            bad.append(f"{where}: impact mounts_each should be {{a setting of each \"per\" item: {{its value: {{mount: count}}}}}}")
    at = im.get("at")
    if at is not None:
        ok = isinstance(at, dict) and (
            (set(at) <= {"link", "point"} and isinstance(at.get("link"), str) and (
                "point" not in at or _point(at["point"])))
            or (set(at) == {"above_mount"} and _point(at["above_mount"])))
        if not ok:
            bad.append(f"{where}: impact at should be {{\"link\", \"point\"?}} or {{\"above_mount\": [x, y, z]}}")
    if "own_link" in im and not isinstance(im["own_link"], bool):
        bad.append(f"{where}: impact own_link should be true or false")
    if "recentred_by_moves" in im and not isinstance(im["recentred_by_moves"], bool):
        bad.append(f"{where}: impact recentred_by_moves should be true or false")
    if "presses" in im and not (isinstance(im["presses"], dict) and im["presses"]
                                and all(isinstance(k, str) and isinstance(v, str) for k, v in im["presses"].items())):
        bad.append(f"{where}: impact presses should be {{contact: what happens (text)}}")
    if "pc" in im and im["pc"] not in portlib.PCS:
        bad.append(f"{where}: impact pc {im['pc']!r} isn't one of {', '.join(portlib.PCS)}")
    if "baud" in im and (not isinstance(im["baud"], int) or isinstance(im["baud"], bool) or im["baud"] <= 0):
        bad.append(f"{where}: impact baud should be a whole number above 0")
    if "baud" in im and "pc" not in im:
        bad.append(f"{where}: impact baud only means something with \"pc\" (how the PC reaches it)")
    chans = im.get("channels", [])
    if "channel_names" in im:
        cn = im["channel_names"]
        if not (isinstance(cn, dict) and cn and all(isinstance(k, str) and k and v in chans for k, v in cn.items())):
            bad.append(f"{where}: impact channel_names should be {{a name: one of its channels}}")
    if "never_grouped" in im:
        ng = im["never_grouped"]
        if not (isinstance(ng, list) and ng and all(c in chans for c in ng)):
            bad.append(f"{where}: impact never_grouped should be a list of its channels")
    if "redo" in im and im["redo"] != "all" and not isinstance(im["redo"], list):
        bad.append(f"{where}: impact redo should be a list of stage keys, or \"all\"")

    def whole1(v):
        return isinstance(v, int) and not isinstance(v, bool) and v >= 1
    if "mounts" in im:
        m = im["mounts"]
        if not isinstance(m, dict):
            bad.append(f"{where}: impact mounts should be {{mount: count}}, or {{kind: {{mount: count}}}}")
        else:
            for k, v in m.items():
                flat = {k: v} if not isinstance(v, dict) else v
                for mk, mv in flat.items():
                    if not whole1(mv):
                        bad.append(f"{where}: impact mounts {mk!r} should be a whole number of 1 or more")
    if "pins" in im:
        p = im["pins"]
        if not (isinstance(p, list) and all(isinstance(x, str) and x for x in p) and len(set(p)) == len(p)):
            bad.append(f"{where}: impact pins should be a list of different pin names (text)")
    if "pins_from" in im:
        pf, per = im["pins_from"], im.get("per")
        specs = ((a.get("settings", {}).get(per) or {}).get("each", {}) if per else a.get("settings", {}))
        sp = specs.get(pf) if isinstance(pf, str) else None
        if not isinstance(sp, dict) or sp.get("list") or not sp.get("choices"):
            bad.append(f"{where}: impact pins_from should name a setting (of each \"per\" item, if it has one) with choices: the pins")
    if "off_robot_when" in im:
        w = im["off_robot_when"]
        if not (isinstance(w, dict) and w and all(k in a.get("settings", {}) for k in w)):
            bad.append(f"{where}: impact off_robot_when should be {{one of its settings: the value that takes it off the robot}}")
    if "provides" in im:
        pv = im["provides"]
        if not isinstance(pv, dict):
            bad.append(f"{where}: impact provides should be {{ports, supply_ma}}")
        else:
            for k in pv:
                if k not in PROVIDES_KEYS:
                    bad.append(f"{where}: impact provides {k!r} isn't one of {', '.join(PROVIDES_KEYS)}")
            if "ports" in pv:
                bad += portlib.problems(pv["ports"], f"{where}: impact provides ports")
            if "supply_ma" in pv and (isinstance(pv["supply_ma"], bool) or not isinstance(pv["supply_ma"], (int, float))
                                      or pv["supply_ma"] <= 0):
                bad.append(f"{where}: impact provides supply_ma should be a number above 0")
    if "many" in a and not isinstance(a["many"], bool):
        bad.append(f"{where}: many should be true or false")

    def check_specs(specs, at):
        for name, sp in specs.items():
            if not isinstance(sp, dict):
                bad.append(f"{at} {name}: should be {{default, min, max, ...}}")
                continue
            if sp.get("list"):
                check_specs(sp.get("each", {}), f"{at} {name}[]")
                continue
            for k in sp:
                if k not in SETTING_KEYS:
                    bad.append(f"{at} {name}: {k!r} isn't one of {', '.join(SETTING_KEYS)}")
    check_specs(a.get("settings", {}), f"{where}: setting")
    bad += setting_problems(a, settings(a), where + " (its defaults)")
    return bad

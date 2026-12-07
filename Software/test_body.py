#!/usr/bin/env python3
"""Test the body diagram's format and reader (body.py, proposal 0049): a sound drawing passes and
gives its wiring; each kind of mistake is caught (no body or two, a parent that isn't there, a loop,
a channel on a sensor or used twice, a joint with no axis or a range that doesn't hold its zero, a
sensor pointing nowhere, a part not drawn or off the drawing); a drawing and a wiring that disagree
are caught both ways; and every test robot's drawing is sound and gives its wiring exactly (each real
robot's drawings are its own check, in the Control Room: Software/checks.py, proposal 0099).

    .venv/Scripts/python.exe Software/test_body.py

Standard library only.
"""

import copy
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body    # noqa: E402
import jsonc   # noqa: E402
import robots  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mapping"))
import testbots  # noqa: E402  (the test robots: Software/Testbots/, proposal 0099)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


GOOD = {"about": "a made-up two-legged bot",
        "views": {"main": {"outline": "humanoid", "from": "front"}},
        "parts": {"torso": {"type": "body", "at": {"main": [200, 120]}},
                  "left hip": {"type": "servo", "channel": 0, "parent": "torso", "axis": "pitch", "range_deg": [-45, 45], "length_mm": 40, "documented": {"length_mm": "the maker's drawing"}, "at": {"main": [230, 210]}},
                  "left knee": {"type": "servo", "channel": None, "parent": "left hip", "axis": "pitch", "range_deg": [-10, 60], "at": {"main": [235, 290]}},
                  "eye": {"type": "sensor", "port": 2, "parent": "torso", "points": "forward", "at": {"main": [200, 60]}},
                  "foot": {"type": "other", "parent": "left knee", "at": {"main": [240, 400]}}}}


def broken(change):
    """GOOD with one change made: change(parts) edits the copy's parts."""
    b = copy.deepcopy(GOOD)
    change(b["parts"])
    return body.problems(b, "test", "humanoid")


def with_top(**top):
    """GOOD with these top-level keys added: its problems."""
    b = copy.deepcopy(GOOD)
    b.update(copy.deepcopy(top))
    return body.problems(b, "test", "humanoid")


def zero_problems(v, part="left hip", values=(10, 190)):
    """GOOD with a zero on one part: its problems (the servo's values given, or None)."""
    b = copy.deepcopy(GOOD)
    b["parts"][part]["zero"] = v
    return body.problems(b, "test", "humanoid", servo_values=values)


def new_fields():
    """The fields of proposal 0061: size_mm, power, the channels sign-off, a joint's zero."""
    r = []
    power = {"hold_a": 0.8, "max_a": 4.2, "max_step": 6, "volts_at_max": 5.9}
    good = [
        ("size_mm", with_top(size_mm=[300, 150, 100], documented={"size_mm": "the manual"})),
        ("power", with_top(power=power, measured={"power": "ramp, 2026-11-27"})),
        ("power with its steps", with_top(power={**power, "steps": [{"step": 1, "a": 0.8}]})),
        ("channels sign-off", with_top(measured={"channels": "probe, 2026-11-27"})),
    ]
    for what, bad in good:
        r.append(check(f"a good {what} passes", bad == [], "; ".join(bad)))
    bad_size = {"not a list": 300, "two numbers": [300, 150], "four numbers": [1, 2, 3, 4], "a zero": [300, 0, 100],
                "negative": [300, -1, 100], "text": [300, "150", 100], "a bool": [300, True, 100]}
    for what, v in bad_size.items():
        bad = with_top(size_mm=v)
        r.append(check(f"caught: size_mm {what}", bool(bad), "; ".join(bad) or "nothing found"))
    bad_power = {"not a dict": 4.2, "a number missing": {k: v for k, v in power.items() if k != "max_a"},
                 "an unknown key": {**power, "watts": 3}, "a negative draw": {**power, "hold_a": -1},
                 "text": {**power, "volts_at_max": "5.9"}, "a step that isn't whole": {**power, "max_step": 2.5},
                 "a step of 0": {**power, "max_step": 0}, "steps not a list": {**power, "steps": 3}}
    for what, v in bad_power.items():
        bad = with_top(power=v)
        r.append(check(f"caught: power {what}", bool(bad), "; ".join(bad) or "nothing found"))
    for what, v in {"no date": "probe", "not a string": 5, "an empty string": "", "a half date": "probe, 2026-11"}.items():
        bad = with_top(measured={"channels": v})
        r.append(check(f"caught: the sign-off with {what}", bool(bad), "; ".join(bad) or "nothing found"))
    bad = with_top(documented={"channels": "probe, 2026-11-27"})
    r.append(check("caught: the sign-off under documented", bool(bad), "; ".join(bad) or "nothing found"))
    bad = with_top(measured={"size_mm": "tape"})
    r.append(check("caught: a source for a size_mm the drawing hasn't got", bool(bad), "; ".join(bad) or "nothing found"))
    r.append(check("a good zero passes, with the servo's values or without",
                   zero_problems(100) == [] and zero_problems(100, values=None) == [], "; ".join(zero_problems(100))))
    for what, bad in {"text": zero_problems("100"), "a bool": zero_problems(True), "below the servo's values": zero_problems(5),
                      "above the servo's values": zero_problems(200), "on a sensor": zero_problems(100, "eye")}.items():
        r.append(check(f"caught: a zero {what}", bool(bad), "; ".join(bad) or "nothing found"))
    return r


def channels(stock, cur, rn):
    """The body's channels and a variant's added parts (Decision 0045), on the RoboNova's drawings."""
    import copy
    r = []
    body16 = [0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22]
    r.append(check("the body's channels: the stock drawing's joints", body.body_channels(stock) == body16))
    r.append(check("...and a variant's drawing gives the same body, its add-ons' parts apart",
                   body.body_channels(cur) == body16
                   and body.addon_channels(cur) == {"hitec-grip": [9, 15]}, str(body.addon_channels(cur))))
    ids = [f["addon"] for f in rn.variants()["current"]["addons"]]
    r.append(check("Current's drawing adds only its add-ons' parts", body.variant_problems(stock, cur, ids) == []))
    unmarked = copy.deepcopy(cur)
    del unmarked["parts"]["left grip"]["addon"]
    r.append(check("caught: a part a variant adds that names no add-on",
                   any("left grip" in x for x in body.variant_problems(stock, unmarked, ids))))
    r.append(check("caught: a part that comes with an add-on the variant hasn't got",
                   any("hitec-grip" in x for x in body.variant_problems(stock, cur, ["dart-launcher", "maxsonar-ez1"]))))
    joint = copy.deepcopy(cur)
    joint["parts"]["left grip"]["channel"] = 2
    r.append(check("caught: an add-on's part on a body channel (a new joint makes a new robot)",
                   any("channel 2" in x for x in body.variant_problems(stock, joint, ids))))
    r.append(check("caught: the robot's own drawing naming an add-on",
                   bool(body.variant_problems(None, cur, ())) and body.variant_problems(None, stock, ()) == []))
    bad = copy.deepcopy(cur)
    bad["parts"]["left grip"]["addon"] = ""
    r.append(check("caught: an empty addon", any("addon" in x for x in body.problems(bad, "test", "humanoid"))))
    return r


def mount_checks():
    """A drawn part's mount (proposal 0087, Software/Addons/mounts.json)."""
    def with_mount(m, **kw):
        b = copy.deepcopy(GOOD)
        b["parts"]["eye"]["mount"] = m
        return body.problems(b, "test", "humanoid", **kw)
    r = []
    bad = with_mount("head")
    r.append(check("a known mount (head, on a humanoid) is accepted", bad == [], "; ".join(bad)))
    bad = with_mount("nose")
    r.append(check("caught: an unknown mount, naming the part", any("'eye'" in x and "nose" in x for x in bad), "; ".join(bad) or "nothing found"))
    bad = with_mount("backpack", mounts={"backpack": 1})
    r.append(check("a robot's own place (backpack, passed as its mounts) is accepted", bad == [], "; ".join(bad)))
    bad = with_mount(3)
    r.append(check("caught: a mount that isn't text", bool(bad), "; ".join(bad) or "nothing found"))
    r.append(check("mounts('humanoid', {'inside': 3}) replaces a count and keeps the rest",
                   body.mounts("humanoid", {"inside": 3})["inside"] == 3 and body.mounts("humanoid")["inside"] == 2
                   and body.mounts("humanoid")["head"] == 1))
    r.append(check("mounts: a kind with no list gives none, and its own places stand",
                   body.mounts("submarine") == {} and body.mounts("submarine", {"hull": 1}) == {"hull": 1}))
    return r


def main():
    r = []
    testbots.register()
    r.append(check("a sound drawing has no problems", body.problems(GOOD, "test", "humanoid") == [], str(body.problems(GOOD, "test", "humanoid"))))
    r.append(check("its wiring: known channels and ports only (a null one left for the probe)",
                   body.wiring(GOOD) == {"servos": {"left hip": 0}, "sensors": {"eye": 2}}, str(body.wiring(GOOD))))
    r.append(check("its tree: the body, and what hangs from each part",
                   body.root(GOOD) == "torso" and body.children(GOOD)["torso"] == ["left hip", "eye"] and body.children(GOOD)["foot"] == []))
    cases = {
        "no body": lambda p: p["torso"].update(parent="foot"),
        "two bodies": lambda p: p["eye"].pop("parent"),
        "a parent that isn't there": lambda p: p["foot"].update(parent="right knee"),
        "a channel on a sensor": lambda p: p["eye"].update(channel=5),
        "a channel used twice": lambda p: p["left knee"].update(channel=0),
        "a servo with no channel key at all": lambda p: p["left hip"].pop("channel"),
        "a joint with no axis": lambda p: p["left knee"].pop("axis"),
        "a range not holding its zero": lambda p: p["left knee"].update(range_deg=[10, 60]),
        "a joint with no range": lambda p: p["left hip"].pop("range_deg"),
        "a sensor pointing nowhere": lambda p: p["eye"].pop("points"),
        "a part not drawn": lambda p: p["foot"].pop("at"),
        "a part off the drawing": lambda p: p["foot"].update(at={"main": [500, 10]}),
        "an unknown field": lambda p: p["foot"].update(colour="red"),
        "an unknown type": lambda p: p["foot"].update(type="tail"),
        "an axis on a part that doesn't move": lambda p: p["foot"].update(axis="yaw"),
        "documented: a field the part hasn't got": lambda p: p["left knee"].update(documented={"length_mm": "the manual"}),
        "documented: no source": lambda p: p["left hip"].update(documented={"length_mm": ""}),
        "a signed axis that isn't one": lambda p: p["left knee"].update(axis="-sideways"),
        "an offset_mm not [x, y, z]": lambda p: p["left hip"].update(offset_mm=[10, 20]),
        "an offset_mm on a part not on the body": lambda p: p["left knee"].update(offset_mm=[0, 0, -40]),
        "an offset_mm its length_mm disagrees with": lambda p: p["left hip"].update(offset_mm=[30, 0, -10]),
    }
    for what, change in cases.items():
        bad = broken(change)
        r.append(check(f"caught: {what}", bool(bad), "; ".join(bad) or "nothing found"))
    r += new_fields()
    signed = copy.deepcopy(GOOD)
    signed["parts"]["left knee"]["axis"] = "-pitch"
    signed["parts"]["left hip"]["offset_mm"] = [-24, 0, -32]       # 40 mm away, as its length_mm says
    r.append(check("a signed axis and an offset_mm that agrees with its length are sound (proposal 0049, 2026-11-29)",
                   body.problems(signed, "test", "humanoid") == [], str(body.problems(signed, "test", "humanoid"))))
    r.append(check("axis_of: the axis and its sign", body.axis_of(signed["parts"]["left knee"]) == ("pitch", -1)
                   and body.axis_of(GOOD["parts"]["left knee"]) == ("pitch", 1) and body.axis_of({}) == (None, 1)))
    r += mount_checks()
    loop = copy.deepcopy(GOOD)
    loop["parts"]["left hip"]["parent"] = "left knee"
    r.append(check("caught: parents in a loop", any("loop" in x for x in body.problems(loop, "test")), "; ".join(body.problems(loop, "test"))))
    nofront = copy.deepcopy(GOOD)
    nofront["views"] = {"second": {"photo": "side.jpg", "from": "side"}}
    r.append(check("caught: no main view, and parts drawn on a view it hasn't got", len(body.problems(nofront, "test")) >= 2))
    wrong = copy.deepcopy(GOOD)
    wrong["views"]["main"]["outline"] = "car"
    r.append(check("caught: another kind's outline", any("not a humanoid" in x for x in body.problems(wrong, "test", "humanoid"))))
    w = {"servos": {"left hip": 1, "tail": 4}, "sensors": {}}
    bad = body.wiring_problems(GOOD, w, "test")
    r.append(check("a drawing and a wiring that disagree: a channel, a part not drawn, a part not wired",
                   len(bad) == 3, "; ".join(bad)))
    for name in robots.names():
        rb = robots.robot(name)
        if not rb.data.get("example"):
            continue
        b = body.load(rb)
        bad = [] if b is None else body.problems(b, name, rb.data.get("kind")) + body.wiring_problems(b, jsonc.load(rb.path("wiring")), name)
        r.append(check(f"{name}: has a sound drawing giving its wiring exactly", b is not None and not bad, "; ".join(bad) or ("no body.json" if b is None else "")))
    rn = robots.robot(testbots.FOLDER)
    stock, cur = body.load(rn), body.load(rn, "current")
    r.append(check("RoboNova: stock and current each have a sound drawing",
                   stock is not None and cur is not None and not body.problems(stock, "stock", "humanoid") + body.problems(cur, "current", "humanoid")))
    r.append(check("RoboNova: stock is the 16 servos and no sensors, current adds the left grip, the dart launcher's aim and the chest sensor",
                   sorted(body.wiring(stock)["servos"].values()) == [0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22]
                   and body.wiring(stock)["sensors"] == {}
                   and {9, 15} <= set(body.wiring(cur)["servos"].values()) and body.wiring(cur)["sensors"] == {"chest sensor": 3}))
    r.append(check("RoboNova: another variant with no drawing file of its own: load() gives none", body.load(rn, "gyros-head") is None))
    g = body.drawing(rn, "gyros-head")
    gp = body.parts(g or {})
    r.append(check("RoboNova: Gyros-head's drawing composed: Current's body and its add-ons' parts (the head pan on 10, the left grip on 9,"
                   " the chest sensor on port 3), not the dart launcher it hasn't got",
                   g is not None and gp.get("head pan", {}).get("channel") == 10 and gp.get("left grip", {}).get("channel") == 9
                   and gp.get("chest sensor", {}).get("port") == 3 and "dart launcher aim" not in gp
                   and gp["head sensor"]["parent"] == "head pan" and not body.problems(g, "gyros-head", "humanoid"),
                   str(sorted(gp))))
    r.append(check("... a composed part names its add-on but no mount (the add-on already fills it); drawing() of a variant with a file is the file",
                   gp["head pan"].get("addon") == "scanning-head" and "mount" not in gp["head pan"] and body.drawing(rn, "current") == cur))
    ex = robots.robot(testbots.KINDS["humanoid"])
    side = body.load(ex)
    r.append(check("the example humanoid has a side view (humanoid-side), sound, the up-and-down check met",
                   (side["views"].get("second") or {}).get("outline") == "humanoid-side" and not body.problems(side, "example", "humanoid")))
    three = json.loads(json.dumps(side))                                 # a third view, from above (proposal 0111, step 2a)
    three["views"]["third"] = {"outline": "humanoid-above", "from": "above"}
    for q in three["parts"].values():
        q["at"]["third"] = [q["at"]["main"][0], 210]
    gap = json.loads(json.dumps(three))
    del gap["parts"]["left knee"]["at"]["third"]
    four = json.loads(json.dumps(three))
    four["views"]["fourth"] = {"outline": "humanoid", "from": "front"}
    r.append(check("a drawing may have a third view (front, side, above); a part with no spot on it is named, a fourth view refused",
                   not body.problems(three, "example", "humanoid")
                   and any("left knee" in x and "third" in x for x in body.problems(gap, "example", "humanoid"))
                   and any("fourth" in x for x in body.problems(four, "example", "humanoid"))))
    slip = json.loads(json.dumps(side))
    slip["parts"]["left knee"]["at"]["second"][1] = 200                  # dragged above its hip on the side view
    said = body.updown_problems(slip, "example")
    r.append(check("up and down: a knee below its hip from the front but above it from the side is named", len(said) == 1 and "left knee" in said[0], str(said)))
    ok = body.parts(body.drawing(ex, "ok"))
    r.append(check("a demo humanoid's Ok, composed: its scanner's pan servo at the head, its sensor hanging from it",
                   ok.get("scan pan servo", {}).get("parent") == "torso" and ok.get("scan sensor", {}).get("parent") == "scan pan servo", str(sorted(ok))))
    drifted = json.loads(json.dumps(cur))
    drifted["parts"]["left knee"]["length_mm"] = 99
    said = body.drift_problems(stock, drifted, "current", "stock")
    drifted["parts"]["left knee"]["measured"] = {"length_mm": "ruler, 2026-11-29"}
    r.append(check("drift: a shared part changed only in the copy is named; measured on that variant, it's its own",
                   len(said) == 1 and "left knee's length_mm" in said[0] and not body.drift_problems(stock, drifted, "current", "stock"), str(said)))
    car = robots.robot(testbots.KINDS["car"])
    r.append(check("drift: the example car's Ok, its front sensor hung on its scanner (proposal 0078), is a change, not a drift",
                   not body.drift_problems(body.load(car), body.load(car, "ok"), "ok", "stock")))
    r.append(check("RoboNova: the current drawing gives its Robot-Probe wiring.json exactly",
                   body.wiring(cur) == {k: v for k, v in jsonc.load(rn.path("wiring")).items() if k in ("servos", "sensors")}))
    with open(rn.path("joint_map"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    r.append(check("RoboNova: body.joint_map() gives every row of joint_map.csv exactly (columns as text)",
                   body.joint_map(cur) == [dict(x) for x in rows] and len(rows) == 18, f"{len(body.joint_map(cur))} rows"))
    r += channels(stock, cur, rn)
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())

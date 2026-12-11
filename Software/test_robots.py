#!/usr/bin/env python3
"""Test the shared stages, each robot's variants and their notes (robots.py), and the add-ons
(addons.py, proposal 0048): the stages' numbers and phases, where a variant is now, what a new
variant keeps and redoes, the 5% and big-change rules, and the checks on a robot's file.

    .venv/Scripts/python.exe Software/test_robots.py

Uses a made-up robot whose variants are in a temporary folder, so no robot's files are touched, and
then the test robots (Software/Testbots/, proposal 0099): never a real or demo robot, whose own checks
run in the Control Room (Software/checks.py). Standard library only.
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addons   # noqa: E402
import robots   # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mapping"))
import testbots  # noqa: E402  (the test robots: Software/Testbots/, proposal 0099)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def _made_from():
    """A robot made from another by a body change (Decision 0045): a made-up RoboNova with SwivelHips,
    made from the real RoboNova's Current, in a temporary folder."""
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        hips = fake("humanoid", {"power": {"how": "the ramp again, with two more servos", "status": "PC-tested"}}, tmp)
        hips.data["made_from"] = {"robot": testbots.FOLDER, "variant": "current"}
        nova = robots.robot(testbots.FOLDER)
        origin = hips.made_from()
        r.append(check("made from: the robot and the variant robot.json names",
                       origin is not None and origin[0].name == testbots.FOLDER and origin[1] == "current"
                       and [a.name for a in hips.ancestors()] == [testbots.FOLDER]))
        notes, theirs = hips.notes("stock"), {x["key"]: x for x in nova.stages("current")}
        mine = {x["key"]: x for x in hips.stages("stock")}
        r.append(check("stages 1 and 2 carried over from it, marked as its, as another robot's (proposal 0115: robot-tested "
                       "never carried, PC-tested is); its own note kept; nothing after carried",
                       notes.get("bringup", {}).get("from_robot") == testbots.FOLDER
                       and theirs["bringup"]["status"] == "robot-tested" and mine["bringup"]["status"] == "not started" and "run" not in notes["bringup"]
                       and notes["bringup"]["other_unit"] == {"unit": testbots.FOLDER, "status": "robot-tested", "date": theirs["bringup"]["date"]}
                       and notes["bringup"].get("how") == theirs["bringup"].get("title")
                       and mine["language"]["status"] == theirs["language"]["status"] == "PC-tested" and "other_unit" not in notes["language"]
                       and notes["bringup"].get("from") == "current"
                       and mine["power"]["status"] == "PC-tested" and "from_robot" not in notes["power"]
                       and not any(k in notes for k in ("zero", "calibrate", "moves")), str(sorted(notes))))
        r.append(check("its add-ons: the one it was made from's real parts too (the IR receiver), the generic ones",
                       "ir-receiver" in hips.addons() and "distance" in hips.addons()))
        r.append(check("a sound made_from has no problems", robots.made_from_problems(hips) == []))
        bad = {"another kind": {"robot": testbots.KINDS["car"]}, "a variant it hasn't got": {"robot": testbots.FOLDER, "variant": "x"},
               "a robot that isn't there": {"robot": "Humanoid/Nobody"}, "the wrong shape": testbots.FOLDER,
               "itself": {"robot": "Test/Fake"}}
        for what, m in bad.items():
            hips.data["made_from"] = m
            r.append(check(f"caught: made_from naming {what}", bool(robots.made_from_problems(hips))))
        hips.data["made_from"] = {"robot": testbots.FOLDER}
        r.append(check("made_from with no variant: that robot's main one", hips.made_from()[1] == nova.main()))
    r.append(check("a robot made from none has no origin, and the page is told so",
                   nova.made_from() is None and nova.summary()["made_from"] is None and isinstance(nova.summary()["made_into"], list)))
    return r


def _controller():
    """The controller section and the power beside it in robot.json (proposal 0080, step B1)."""
    r = []
    names = robots.names()
    r.append(check("every robot's controller section and power are sound",
                   all(robots.controller_problems(robots.robot(x)) == [] for x in names),
                   "; ".join(p for x in names for p in robots.controller_problems(robots.robot(x)))))
    r.append(check("no robot's variants have \"ports\" (it moved into robot.json's controller)",
                   not any("ports" in robots.robot(x).file() for x in names)))
    r.append(check("every robot's controller is a section with a name",
                   all(isinstance(robots.robot(x).data.get("controller"), dict) and robots.robot(x).controller().get("name") for x in names)))
    nova, hum = robots.robot(testbots.FOLDER), robots.robot(testbots.KINDS["humanoid"])
    r.append(check("the RoboNova (B1b): channels 0..23 from the manual, no typed servo count, its pack but no supply yet; 8 analog_in",
                   robots.portlib.count(nova.ports()["analog_in"]) == 8 and nova.controller_channels() == list(range(24))
                   and "servo" not in nova.ports() and nova.supply_ma() is None and "1,000 mAh" in nova.data["power"]["pack"]
                   and "channels" in nova.controller()["documented"] and nova.summary()["controller"] == "Hitec MR-C3024"))
    r.append(check("the RoboNova's ports (B2, 0081): ERX/ETX empty until a link add-on, the LCD port, buzzer and jack built in, AD0-AD7",
                   nova.ports()["uart"].get("empty_until") and nova.ports()["buzzer"].get("built_in") and nova.ports()["program"].get("built_in")
                   and nova.ports()["analog_in"]["names"][-1] == "AD7" and nova.ports()["display"]["pc"] == "camera"))
    r.append(check("...so Stock (no link) has no live link, and Current and gyros-head (the Bluetooth module, serial 4800) have serial",
                   nova.links("stock")[0] == [] and nova.links("current")[0] == ["serial"] and nova.links("gyros-head")[0] == ["serial"]))
    esp = nova.addons()["esp32-head"]
    nova_fitted = nova.fitted
    nova.fitted = lambda variant=None: [(esp, addons.settings(esp))]
    r.append(check("...and the ESP32 head brings serial (its USB) and websocket (its Wi-Fi)", nova.links()[0] == ["serial", "websocket"], str(nova.links())))
    nova.fitted = nova_fitted
    r.append(check("...the IR receiver takes AD7 by name", nova.addons()["ir-receiver"]["impact"].get("pins") == ["AD7"]))
    r.append(check("the example humanoid: channels 0..23, supply 3000, 8 named analog_in",
                   hum.controller_channels() == list(range(24)) and hum.supply_ma() == 3000
                   and hum.ports()["analog_in"]["names"] == [f"AD{i}" for i in range(8)]))
    r.append(check("a robot with no controller section: {}, and no ports, channels or supply",
                   all(f() in ({}, None) for f in (lambda: robots.Robot.controller(_bare()), lambda: _bare().ports(),
                                                   lambda: _bare().controller_channels(), lambda: _bare().supply_ma()))))

    def bad(controller=None, power=None):
        rb = _bare()
        if controller is not None:
            rb.data["controller"] = controller
        if power is not None:
            rb.data["power"] = power
        return robots.controller_problems(rb)
    ok = {"name": "x", "channels": [0, 3], "ports": {"uart": {"way": "both"}}}
    r.append(check("a sound section and power: no problems", bad(ok, {"pack": "p", "supply_ma": 500}) == []
                   and bad({**ok, "documented": {"channels": "the manual, p.2"}}, {"pack": "p", "documented": {"pack": "the manual"}}) == []))
    for what, got, word in [
            ("a string controller", bad("Test board"), "should be a section"),
            ("an unknown key", bad({**ok, "tx": 1}), "unknown key 'tx'"),
            ("no name", bad({"channels": [0, 1]}), "needs a name"),
            ("channels [5, 2]", bad({**ok, "channels": [5, 2]}), "channels"),
            ("channels with a negative number", bad({**ok, "channels": [-1, 2]}), "channels"),
            ("channels that aren't a pair", bad({**ok, "channels": [1]}), "channels"),
            ("a bad port", bad({**ok, "ports": {"uart": {"way": "sideways"}}}), "way"),
            ("supply_ma 0", bad(ok, {"supply_ma": 0}), "supply_ma"),
            ("a power that isn't a section", bad(ok, "6 V"), "should be a section"),
            ("an unknown power key", bad(ok, {"volts": 6}), "unknown key 'volts'"),
            ("documented naming a value it hasn't got", bad({**ok, "documented": {"about": "x"}}), "documented 'about'"),
            ("documented with no source", bad(ok, {"pack": "p", "documented": {"pack": ""}}), "documented 'pack'")]:
        r.append(check(f"caught: {what}", any(word in p for p in got), "; ".join(got)))
    return r


def _bare():
    """A Robot with no controller, power or files."""
    rb = robots.Robot.__new__(robots.Robot)
    rb.name, rb.dir, rb.data = "Test/Bare", ".", {"kind": "humanoid", "paths": {"variants": "Variants"}}
    return rb


def _simulate():
    """The shared sensor models and the add-ons' "simulate" (proposal 0091, step 1)."""
    r = []
    m = addons.models()
    sys.path.insert(0, os.path.join(robots.ROOT, "Software", "Mapping"))
    from rnmap import sim
    from rnmap.fit import fit
    kit = sim.kits_of_fit(fit(robots.robot(testbots.KINDS["car"]), "good"))[0]
    r.append(check("sensors.json: the simulator's kits are made from it (a LiDAR's 120 beams its zones, its range the part's; the IMU's noise its)",
                   len(kit["pans"]) == 120 and kit["max"] == m["sensors"]["ld06"]["max"] and sim.HEADING["imu"]["sigma"] == m["headings"]["imu"]["sigma"]))
    gen = addons.generic()
    r.append(check("simulate: every generic sensing add-on has a model", not [g for g in gen if addons.not_simulated(gen[g])]))
    nova = robots.robot(testbots.FOLDER).addons()
    r.append(check("simulate: the RoboNova's sonar, Sharps, scanning head, ESP32 head and compass have theirs; every section sound",
                   all(nova[k].get("simulate") for k in ("maxsonar-ez1", "sharp-gp2d12", "low-sharps", "scanning-head", "esp32-head", "low-tof", "cmps-compass"))
                   and not any(addons.simulate_problems(a, k) for k, a in nova.items())))
    base = {"id": "x", "name": "x", "settings": {"kind": {"default": "a", "choices": ["a", "b"]}}, "impact": {"gives": ["distance"]}}
    for what, sim_, word in [("a part that isn't in sensors.json", {"sensor": "pigeon-eye"}, "pigeon-eye"),
                             ("a choice the setting hasn't got", {"sensor": {"setting": "kind", "choose": {"c": "ld06"}}}, "'c'"),
                             ("a setting that isn't there", {"sensor": {"setting": "colour", "choose": {}}}, "colour"),
                             ("no sensor, heading or fix", {"pans_deg": [0]}, "names no sensor"),
                             ("an unknown key", {"sensor": "ld06", "range_m": 4}, "range_m")]:
        r.append(check(f"simulate: caught, {what}", any(word in p for p in addons.simulate_problems({**base, "simulate": sim_}, "x"))))
    r.append(check("simulate: a sensing add-on without one is listed as not simulated; one that senses nothing isn't",
                   addons.not_simulated(base) and not addons.not_simulated({**base, "impact": {"gives": ["grip"]}})))
    return r


def _addon_parts():
    """The parts an add-on brings to a drawing (proposal 0049): its "parts", per item, channels in order."""
    r = []
    own = addons.in_folder(os.path.join(robots.robot(testbots.FOLDER).dir, "Addons"))
    grip = own["hitec-grip"]
    both = addons.parts(grip, addons.settings(grip, {"hands": [{"side": "left"}, {"side": "right"}]}), "humanoid")
    r.append(check("parts: the grip's per hand, named by its side, each on its channel and at its hand's mount",
                   [(n, m, p["channel"]) for n, m, p in both] == [("left grip", "hand_l", 9), ("right grip", "hand_r", 15)], str(both)))
    found = addons.parts(own["as-found-electronics"], None, "humanoid")
    r.append(check("parts: \"when\": the as-found electronics bring only their MaxSonar, as the chest sensor on port 3",
                   [(n, p["port"]) for n, _, p in found] == [("chest sensor", 3)], str(found)))
    dist = addons.generic()["distance"]
    two = addons.parts(dist, addons.settings(dist, {"sensors": [{"direction_deg": 0}, {"direction_deg": 90}, {"direction_deg": -100}]}), "car")
    r.append(check("parts: a list setting gives a part each, numbered, pointing its item's way (counter-clockwise: 90 is left)",
                   [(n, p["points"]) for n, _, p in two] == [("distance sensor 1", "forward"), ("distance sensor 2", "left"), ("distance sensor 3", "right")],
                   str(two)))
    bad = {"id": "x", "name": "x", "type": "other", "part": "generic", "settings": {},
           "parts": [{"name": "{colour} arm", "type": "servo"}, {"name": "eye", "type": "sensor", "on": "nose", "points": "sideways"}]}
    said = addons.problems(bad)
    r.append(check("parts: caught: a name with a setting it hasn't, a joint with no axis, hanging from a part it hasn't, a way it can't point",
                   all(any(w in p for p in said) for w in ("{colour}", "axis is pitch", "'nose'", "points one of")), "; ".join(said)))
    every = [f"{n}: {p}" for n in robots.names() for p in sum((addons.problems(a) for a in addons.in_folder(os.path.join(robots.robot(n).dir, "Addons")).values()), [])]
    r.append(check("parts: every add-on file sound with its parts", not every and not sum((addons.problems(a) for a in addons.generic().values()), []),
                   "; ".join(every)))
    return r


def _channel_names():
    """An add-on's channels by name, and those never moved with the others (the dart trigger, hazard G1)."""
    r = []
    dart = {"id": "dart", "name": "x", "type": "grip", "part": "x",
            "impact": {"channels": [15, 16], "channel_names": {"aim": 15, "trigger": 16}, "never_grouped": [16]}}
    hips = {"id": "hips", "name": "x", "type": "joints", "part": "x", "impact": {"channels": [5, 23], "never_grouped": [23]}}
    r.append(check("channel_names: a channel found by its name; never_grouped: every add-on's, sorted, once",
                   addons.channel_named(dart, "trigger") == 16 and addons.never_grouped({"d": dart, "h": hips, "x": {}}) == (16, 23)
                   and addons.never_grouped([dart, dart]) == (16,) and addons.problems(dart) == []))
    odd = dict(dart, impact={"channels": [15], "channel_names": {"trigger": 16}, "never_grouped": [16]})
    said = addons.problems(odd)
    r.append(check("...a name or a never-grouped channel that isn't one of its channels is caught",
                   any("channel_names" in p for p in said) and any("never_grouped" in p for p in said), "; ".join(said)))
    return r


def _mounts():
    """Mounts on every add-on and drawn part (proposal 0087, 0080's step B3)."""
    import body as bodylib
    r, bad = [], []
    for n in robots.names():
        rb = robots.robot(n)
        kind = rb.data["kind"]
        for vid in rb.variants():
            d = bodylib.drawing(rb, vid)
            drawn = [p["mount"] for p in (d or {}).get("parts", {}).values() if p.get("mount")]
            f = addons.fit(rb.fitted(vid), mounts=bodylib.mounts(kind, rb.data.get("mounts")), kind=kind, drawn=drawn)
            bad += [f"{n} {vid}: {p}" for p in f["problems"]]
    r.append(check("mounts: every variant of every robot fits, its drawing's parts counted", not bad, "; ".join(bad)))
    gen = addons.generic()
    r.append(check("mounts: every generic add-on but joints and stronger has its mounts by kind",
                   all(gen[g]["impact"].get("mounts") for g in gen if g not in ("joints", "stronger"))))
    nova = robots.robot(testbots.FOLDER)
    A = nova.addons()

    def took(aid, given=None):
        return addons.impact(A[aid], addons.settings(A[aid], given), "humanoid")["mounts"]
    r.append(check("mounts_each: the grip on both hands takes hand_l and hand_r; the gyros their shoulders",
                   took("hitec-grip", {"hands": [{"side": "left"}, {"side": "right"}]}) == {"hand_l": 1, "hand_r": 1}
                   and took("gyro") == {"shoulder_l": 1, "shoulder_r": 1}))
    three = [(A["gyro"], addons.settings(A["gyro"], {"gyros": [{"number": 1, "side": "left"}, {"number": 2, "side": "left"}, {"number": 3, "side": "left"}]}))]
    r.append(check("...a third on one shoulder finds it full (a humanoid's shoulder holds 2: proposal 0094)",
                   any("shoulder_l" in p for p in addons.fit(three, mounts=bodylib.mounts("humanoid"), kind="humanoid")["problems"])))
    r.append(check("once: the as-found board takes one place inside whatever it lists, and its MaxSonar the chest",
                   took("as-found-electronics") == {"inside": 1, "chest": 1}
                   and took("as-found-electronics", {"sensors": [{"which": "tilt"}, {"which": "light"}]}) == {"inside": 1}))
    r.append(check("the compass on the RoboNova's back (the maintainer); the example car's front bumper holds 2",
                   took("cmps-compass") == {"back": 1} and robots.robot(testbots.KINDS["car"]).data["mounts"] == {"bumper_front": 2}))
    odd = {"id": "x", "name": "x", "settings": {"l": {"list": True, "each": {"s": {"choices": ["a"]}}}},
           "impact": {"per": "l", "mounts_each": {"s": {"a": {"head": 0}}}}}
    r.append(check("mounts_each with a count below 1 is caught", any("mounts_each" in p for p in addons.problems(odd))))
    return r


def _links():
    """How the PC reaches a variant (proposal 0080, step A2e): its live ports' transports, or None
    while nothing says yet (the page then offers what it always has)."""
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        spider = fake("hexapod", {}, tmp)             # its controller is unknown yet: no ports
        r.append(check("links: a robot whose ports aren't listed yet gives None, and why (the page keeps Real and Sim)",
                       spider.links()[0] is None and "B1" in spider.links()[1] and spider.summary()["links"] is None))
    bt = {"id": "bt", "name": "Bluetooth module", "impact": {"ports": {"uart": 1}, "pc": "serial", "baud": 4800}}
    esp = {"id": "esp", "name": "ESP32 head", "impact": {"ports": {"uart": 1}, "provides": {"ports": {
        "wifi": {"way": "both", "pc": "websocket", "carries": ["commands", "readings"]},
        "usb": {"way": "both", "pc": "native tool", "carries": ["programs"]}}}}}
    lcd = {"id": "lcd", "name": "LCD backpack", "impact": {"ports": {"display": 1}}}
    with tempfile.TemporaryDirectory() as tmp:
        rb = fake("humanoid", {}, tmp)

        def on(ports, *fitted):
            rb.data["controller"] = {"name": "Test board", "ports": ports} if ports is not None else {"name": "Test board"}
            rb.fitted = lambda variant=None: [(a, addons.settings(a)) for a in fitted]
            return rb.links()
        uart = {"uart": {"way": "both", "carries": ["commands", "readings"], "pc": "serial", "empty_until": "a link add-on"},
                "buzzer": {"way": "out", "carries": ["status"], "pc": "microphone", "built_in": True}}
        got = on(uart)
        r.append(check("links: ports listed, but the only transport port is empty until an add-on, and beeps aren't a link: none, and why",
                       got[0] == [] and "a link add-on" in got[1], str(got)))
        r.append(check("links: a link add-on (pc serial) gives serial", on(uart, bt, lcd)[0] == ["serial"]))
        r.append(check("links: a controller add-on's own ports give theirs (the ESP32's Wi-Fi); a native tool isn't a link",
                       on(None, esp)[0] == ["websocket"]))
        live = {"usb": {"way": "both", "carries": ["commands", "readings"], "pc": "serial"}}
        r.append(check("links: a controller's own live port, and an add-on on the same transport, listed once",
                       on(live, bt)[0] == ["serial"]))
        r.append(check("links: an add-on with no pc, on a robot that says nothing: still None", on(None, lcd)[0] is None))
    r.append(check("add-ons: a pc that isn't one of ports.PCS, or a baud without a pc, is caught",
                   any("impact pc" in p for p in addons.problems({**bt, "impact": {"pc": "carrier pigeon"}}))
                   and any("baud only" in p for p in addons.problems({**bt, "impact": {"baud": 4800}}))
                   and not any("pc" in p or "baud" in p for p in addons.problems(bt))))
    return r


def _fit():
    """addons.fit() (proposal 0087, step A5): made-up add-ons and data, nothing on disk."""
    r = []

    def ad(i, **im):
        many = im.pop("many", False)
        return {"id": i, "name": i, "type": "other", "part": "x", "impact": im, **({"many": True} if many else {})}

    def fit(items, **kw):
        return addons.fit([(a, addons.settings(a)) for a in items], **kw)
    uart = {"way": "both", "carries": ["commands"]}
    r.append(check("fit: a variant over a port fits, and says what it used and has",
                   fit([ad("a", ports={"uart": 1})], ports={"uart": 1})["problems"] == []
                   and fit([ad("a", ports={"uart": 1})], ports={"uart": 1})["used"]["ports"] == {"uart": 1}
                   and fit([ad("a", ports={"uart": 1})], ports={"uart": 1})["have"]["ports"] == {"uart": 1}))
    p = fit([ad("a", ports={"uart": 1}), ad("b", ports={"uart": 1})], ports={"uart": 1})["problems"]
    r.append(check("fit: more of a port kind than there are is caught, naming the add-ons",
                   len(p) == 1 and "need 2 uart ports; it has 1" in p[0] and "a, b" in p[0], str(p)))
    p = fit([ad("a", ports={"can": 1})], ports={"uart": 1})["problems"]
    r.append(check("fit: a port kind the controller hasn't got", p == ["a needs 1 can port; it has none"], str(p)))
    p = fit([ad("a", channels=[3]), ad("b", channels=[3])], channels=[1, 2, 3])["problems"]
    r.append(check("fit: a channel taken twice", len(p) == 1 and "channel 3" in p[0] and "a, b" in p[0], str(p)))
    p = fit([ad("a", channels=[9])], channels=[1, 2, 3])["problems"]
    r.append(check("fit: a channel outside the controller's", len(p) == 1 and "channel 9" in p[0], str(p)))
    p = fit([ad("a", pins=["AD3"]), ad("b", pins=["AD3"])])["problems"]
    r.append(check("fit: a pin taken twice", len(p) == 1 and "pin AD3" in p[0], str(p)))
    p = fit([ad("a", pins=["AD9"])], ports={"analog_in": {"way": "in", "count": 2, "names": ["AD0", "AD1"]}})["problems"]
    r.append(check("fit: a pin not among its port's names", len(p) == 1 and "AD9" in p[0], str(p)))
    pin = {"pin": {"default": "AD1", "choices": ["AD0", "AD1", "AD2"]}}
    pa = lambda i, **kw: ad(i, pins_from="pin", ports={"analog_in": 1}, **kw) | {"settings": pin}
    both = [(pa("a"), {"pin": "AD1"}), (pa("b"), {"pin": "AD1"})]
    p = addons.fit(both)["problems"]
    r.append(check("pins_from: two add-ons whose settings put them on one pin are caught, naming both",
                   len(p) == 1 and "pin AD1" in p[0] and "a, b" in p[0], str(p)))
    moved = [(pa("a"), {"pin": "AD1"}), (pa("b"), {"pin": "AD2"})]
    r.append(check("pins_from: one moved by its setting passes; the default pin is used when it isn't set",
                   addons.fit(moved)["problems"] == [] and addons.impact(pa("a"), addons.settings(pa("a")))["pins"] == ["AD1"]
                   and addons.impact(pa("a"), {"pin": "AD2"})["pins"] == ["AD2"]))
    two = {"id": "s", "name": "s", "type": "distance", "part": "x", "settings": {"sensors": {"list": True, "default": [{}, {}], "each": pin}},
           "impact": {"per": "sensors", "pins_from": "pin", "ports": {"analog_in": 1}}}
    r.append(check("pins_from with per: each item's own pin, and the file is sound; a pins_from naming no setting is caught",
                   addons.impact(two, {"sensors": [{"pin": "AD0"}, {"pin": "AD2"}]})["pins"] == ["AD0", "AD2"]
                   and addons.problems(two) == [] and bool(addons.problems(dict(two, impact={"pins_from": "nope"})))))
    lcd = ad("lcd", mass_g=45, power_ma=25, ports={"display": 1}, mounts={"back": 1}, blocks=["roll"],
             presses={"back": "lies on it"}, gives=["display"], off_robot_when={"on_robot": False}) | {
        "settings": {"on_robot": {"default": True}}}
    on, off = addons.impact(lcd, addons.settings(lcd)), addons.impact(lcd, {"on_robot": False})
    r.append(check("off_robot_when: on the robot it weighs, takes its mount, blocks and presses; off it none, but its power, port and gift stay",
                   on["mass_g"] == 45 and on["mounts"] == {"back": 1} and on["blocks"] == ["roll"] and on["presses"] == {"back": "lies on it"}
                   and off["mass_g"] == 0 and off["mounts"] == {} and off["blocks"] == [] and off["presses"] == {} and off["off_robot"]
                   and off["power_ma"] == on["power_ma"] == 25 and off["ports"] == on["ports"] and off["gives"] == ["display"]))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Simulation", "physics"))
    import weights
    stub = type("Rb", (), {"data": {"kind": "humanoid"}})()
    lcd_at = dict(lcd, impact=dict(lcd["impact"], at={"link": "torso", "point": [0, 0, 0]}))
    move = {"contacts": ["back", "roll"], "needs": []}
    w_on, w_off = weights.entries(stub, lcd_at, addons.settings(lcd_at)), weights.entries(stub, lcd_at, {"on_robot": False})
    v_on, v_off = weights.validity_of(stub, [(lcd_at, addons.settings(lcd_at))], move), weights.validity_of(stub, [(lcd_at, {"on_robot": False})], move)
    r.append(check("...only the on-robot one weighs anything, blocks a contact or warns of one pressed",
                   bool(w_on) and abs(w_on[0][1] - 0.045) < 1e-9 and w_off == [] and not v_on["valid"] and bool(v_on["warn"])
                   and v_off == {"valid": True, "why": [], "warn": []}, str((w_on, w_off, v_on, v_off))))
    r.append(check("...and a file with an off_robot_when naming no setting is caught",
                   bool(addons.problems(dict(lcd, impact=dict(lcd["impact"], off_robot_when={"nope": 1}))))
                   and addons.problems(lcd) == []))
    p = fit([ad("a", mounts={"head": 1}), ad("b", mounts={"head": 1})], mounts={"head": 1})["problems"]
    r.append(check("fit: two add-ons wanting one mount", len(p) == 1 and "head" in p[0] and "a, b" in p[0], str(p)))
    r.append(check("fit: a mount it hasn't got", "needs the nose mount" in "".join(fit([ad("a", mounts={"nose": 1})], mounts={"head": 1})["problems"])))
    r.append(check("fit: a drawn part filling the only head",
                   len(fit([ad("a", mounts={"head": 1})], mounts={"head": 1}, drawn=["head"])["problems"]) == 1
                   and fit([ad("a", mounts={"head": 1})], mounts={"head": 2}, drawn=["head"])["problems"] == []))
    hub = ad("hub", provides={"ports": {"i2c": {"way": "both", "count": 2}}})
    two = [ad("a", ports={"i2c": 1}), ad("b", ports={"i2c": 1})]
    r.append(check("fit: a controller add-on's provides makes room (two i2c add-ons fit only with it)",
                   fit(two, ports={"i2c": 1})["problems"] != [] and fit(two + [hub], ports={"i2c": 1})["problems"] == []
                   and fit(two + [hub], ports={"i2c": 1})["have"]["ports"]["i2c"] == 3))
    heavy = ad("m", power_ma=900)
    r.append(check("fit: the supply is the robot's, and a battery's provides.supply_ma replaces it",
                   fit([heavy], supply_ma=600)["have"]["current_ma"] == 600
                   and fit([heavy, ad("batt", provides={"supply_ma": 2000})], supply_ma=600)["warnings"] == []
                   and fit([heavy, ad("batt", provides={"supply_ma": 2000})], supply_ma=600)["have"]["current_ma"] == 2000))
    f = fit([heavy], supply_ma=600)
    r.append(check("fit: current over the supply is a warning, not a problem",
                   f["problems"] == [] and f["warnings"] == ["its add-ons draw up to 900 mA; its supply is 600 mA"], str(f["warnings"])))
    g = ad("g", mounts={"tool": 1})
    p = fit([g, g], mounts={"tool": 2})["problems"]
    r.append(check("fit: an add-on fitted twice is refused, and fine with many",
                   len(p) == 1 and "g is fitted 2 times" in p[0] and fit([{**g, "many": True}] * 2, mounts={"tool": 2})["problems"] == []))
    gen = ad("cam", mounts={"humanoid": {"head": 1}, "car": {"roof": 1}})
    r.append(check("fit: a generic add-on's mounts by kind (a humanoid's head, a car's roof)",
                   addons.impact(gen, kind="humanoid")["mounts"] == {"head": 1} and addons.impact(gen, kind="car")["mounts"] == {"roof": 1}
                   and addons.impact(gen, kind="arm")["mounts"] == {} and addons.impact(gen)["mounts"] == {}
                   and fit([gen], mounts={"head": 1}, kind="humanoid")["problems"] == []))
    leds = {**ad("leds", per="rows", mounts={"top": 1}), "settings": {"rows": {"list": True, "min": 1, "max": 4, "default": [{}, {}], "each": {}}}}
    r.append(check("fit: per multiplies mounts", addons.impact(leds)["mounts"] == {"top": 2}
                   and fit([leds], mounts={"top": 1})["problems"] != [] and fit([leds], mounts={"top": 2})["problems"] == []))
    counts = fit([ad("a", ports={"uart": 1})], ports={"uart": 2, "ir": 1})
    entries = fit([ad("a", ports={"uart": 1})], ports={"uart": {**uart, "count": 2}, "ir": {"way": "in"}, "buzzer": {"way": "out", "built_in": True}})
    r.append(check("fit: ports as counts and as A1 entries give the same (a built-in one counts as 0)",
                   counts["problems"] == entries["problems"] == [] and counts["have"]["ports"]["uart"] == entries["have"]["ports"]["uart"] == 2
                   and entries["have"]["ports"]["buzzer"] == 0))
    r.append(check("fit: not checked when not given (ports, channels, mounts, supply all None)",
                   fit([ad("a", ports={"can": 1}, channels=[99], mounts={"x": 1}, power_ma=5)])["problems"] == []))
    bad = ad("b", mounts={"head": 0}, pins=["a", "a"], provides={"x": 1, "supply_ma": 0})
    r.append(check("problems(): the new keys are checked (mounts, pins, provides, many)",
                   len(addons.problems(bad)) >= 4 and any("many" in x for x in addons.problems({**ad("c"), "many": "yes"}))
                   and addons.problems(ad("ok", mounts={"head": 1}, pins=["AD3"], provides={"ports": {"i2c": {"way": "both"}}, "supply_ma": 500})) == []))
    # every robot's every variant, through Robot.fit(): its controller's ports (the spare servo sockets worked out from its
    # channels), channels, mounts and drawing
    allok, shown = True, ""
    for x in robots.names():
        rb = robots.robot(x)
        for v in rb.variants():
            res = rb.fit(v)
            if res["problems"]:
                allok, shown = False, f"{x} {v}: {res['problems']}"
    r.append(check("fit: every robot's every variant has no problems (Robot.fit: ports, spare servo sockets, channels, mounts)", allok, shown))
    nova = robots.robot(testbots.FOLDER)
    r.append(check("Robot.fit on the RoboNova: 8 servo sockets spare (24 channels less the body's 16), none over, no problems in any variant",
                   all(nova.fit(v)["have"]["ports"]["servo"] == 8 and nova.fit(v)["problems"] == [] for v in nova.variants())
                   and all(nova.fit(v)["have"]["channels"] == list(range(24)) for v in nova.variants())))
    with tempfile.TemporaryDirectory() as tmp:
        rb = fake("humanoid", {}, tmp, {"stock": {"addons": [{"addon": "grip"}], "notes": {}}})
        rb.data["controller"] = {"name": "Test board", "channels": [0, 3], "ports": {"uart": {"way": "both"}}}
        rb.body_channels = lambda: [0, 1, 2, 3]
        p = rb.fit("stock")["problems"]
        r.append(check("Robot.fit: a 4-channel controller with a 4-channel body has no spare sockets: a servo add-on 'has none'",
                       any("needs 1 servo port; it has none" in x for x in p) and "servo" not in rb.fit("stock")["have"]["ports"], str(p)))
        rb.data["controller"]["channels"] = [0, 5]
        r.append(check("...and two spare sockets are counted: the grip fits", rb.fit("stock")["have"]["ports"]["servo"] == 2
                       and rb.fit("stock")["problems"] == [], str(rb.fit("stock")["problems"])))
        # problems() catches a variant over its ports, over its mounts, and a sign it hasn't got
        rb2 = fake("humanoid", {}, tmp, {"stock": {"addons": [{"addon": "link"}, {"addon": "lidar"}], "notes": {}}})
        rb2.data["controller"] = {"name": "Test board", "ports": {"uart": {"way": "both"}}}
        got = robots.problems(rb2)
        r.append(check("problems: a variant over its ports is caught, with the variant's name",
                       any("variant stock" in x and "need 2 uart ports; it has 1" in x for x in got), str(got)))
        rb2 = fake("humanoid", {}, tmp, {"stock": {"addons": [{"addon": "lidar"}, {"addon": "scanner"}], "notes": {}}})
        rb2.data["mounts"] = {"head": 1}
        got = robots.problems(rb2)
        r.append(check("problems: a variant over its mounts is caught (two add-ons for one head)",
                       any("head mount" in x for x in got), str(got)))
        for sign, word in (("lcd", "isn't one it has"), ("smoke", "should be one of")):
            rb3 = fake("humanoid", {}, tmp, {"stock": {"addons": [], "sign": sign, "notes": {}}})
            rb3.data["controller"] = {"name": "Test board", "ports": {"buzzer": {"way": "out", "built_in": True, "pc": "microphone"}}}
            got = robots.problems(rb3)
            r.append(check(f"problems: a sign {sign!r} the variant hasn't got (or that isn't one) is caught",
                           any(word in x for x in got), str(got)))
    return r


def _unlisted():
    """A made-up robot with no ports listed, no drawing and no supply (a robot just started), its variants in a
    temporary folder that stays for the run."""
    return fake("hexapod", {}, tempfile.mkdtemp())


def ran(note):
    """A fixture's note with its "status" (and "date") as its run record (proposal 0117: a note holds no status)."""
    if "status" not in note:
        return note
    out = {k: v for k, v in note.items() if k not in ("status", "date")}
    if note["status"] != "not started":
        out["run"] = {**({"date": note["date"]} if note.get("date") else {}), "status": note["status"], "how": "a test"}
    return out


def fake(kind, notes, tmp, variants=None, example=False, body=None, **top):
    """A Robot (not one of the robots) whose variants are these (or one, stock, with these notes): robots.Robot's
    methods, on a robot.json and Variants/ folders of its own in a new folder in tmp (written by save_file). A note's
    "status" and "date" become its run record (ran()). example: a demo robot, its run records standing (Decision
    0035); body: its body drawing (body.json), what its stages' statuses are judged on."""
    rb = robots.Robot.__new__(robots.Robot)
    rb.name, rb.dir, rb.data = "Test/Fake", tempfile.mkdtemp(dir=tmp), {"kind": kind, "paths": {"variants": "Variants"}}
    if example:
        rb.data["example"] = True
    if body is not None:
        rb.data["paths"]["body"] = "body.json"
        with open(os.path.join(rb.dir, "body.json"), "w", encoding="utf-8") as f:
            json.dump(body, f)
    with open(os.path.join(rb.dir, "robot.json"), "w", encoding="utf-8") as f:
        json.dump(rb.data, f, indent=2)
    vs = variants if variants is not None else {"stock": {"name": "Stock", "addons": [], "notes": notes}}
    vs = {vid: {**v, "notes": {k: ran(n) for k, n in v.get("notes", {}).items()}} for vid, v in vs.items()}
    rb.save_file({**top, "variants": vs})
    return rb


def _folders():
    """A robot's variants a folder each (proposal 0115): file() gives what save_file() wrote, a new variant gets its
    folder, robot.json's comments are kept, and a variant gone is refused, never deleted."""
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        rb = robots.Robot.__new__(robots.Robot)
        rb.name, rb.dir = "Test/Folders", tmp
        text = ('{\n  // its name\n  "name": "Folders", "kind": "humanoid",\n'
                '  "paths": {"variants": "Variants"} // where its files are\n}\n')
        with open(os.path.join(tmp, "robot.json"), "w", encoding="utf-8", newline="") as f:
            f.write(text)
        rb.data = robots.jsonc.loads(text)
        data = {"about": "two to start", "mass_g": 1200, "main": "current",
                "variants": {"stock": {"name": "Stock", "about": "as bought", "addons": [], "notes": {"bringup": {"how": "x"}}},
                             "current": {"name": "Current", "from": "stock", "addons": [{"addon": "grip"}], "body": "body-current.json", "notes": {}}}}
        rb.save_file(data)
        again = robots.Robot.__new__(robots.Robot)
        again.name, again.dir = rb.name, tmp
        again.data = robots.jsonc.load(os.path.join(tmp, "robot.json"))
        r.append(check("file() from the folders is what save_file() wrote, in its order",
                       again.file() == data and list(again.variants()) == ["stock", "current"]))
        raw = open(os.path.join(tmp, "robot.json"), encoding="utf-8").read()
        r.append(check("robot.json keeps its comments, with \"variants\": about, mass_g, main and order",
                       "// its name" in raw and "// where its files are" in raw
                       and again.data["variants"] == {"about": "two to start", "mass_g": 1200, "main": "current", "order": ["stock", "current"]}))
        r.append(check("a variant.json each, in its folder (Stock, Current), with a // comment at its top",
                       sorted(os.listdir(os.path.join(tmp, "Variants"))) == ["Current", "Stock"]
                       and open(os.path.join(tmp, "Variants", "Stock", "variant.json"), encoding="utf-8").read().startswith("//")))
        data["variants"]["gyros-head"] = {"name": "Gyros and head", "from": "current", "addons": [], "notes": {}}
        again.save_file(data)
        r.append(check("a new variant makes its folder: gyros-head in Variants/Gyros-Head/",
                       os.path.isfile(os.path.join(tmp, "Variants", "Gyros-Head", "variant.json"))
                       and list(again.file()["variants"]) == ["stock", "current", "gyros-head"]
                       and again.variant_path("gyros-head").endswith("Variants/Gyros-Head/variant.json")))
        r.append(check("a fingerprint name a variant: <robot>/Variants/<Folder>/variant.json#addons",
                       [s.rsplit("/", 3)[-3:] for s in again.addon_sections()] ==
                       [["Variants", "Stock", "variant.json#addons"], ["Variants", "Current", "variant.json#addons"], ["Variants", "Gyros-Head", "variant.json#addons"]]))
        del data["variants"]["gyros-head"]
        try:
            again.save_file(data)
            refused = False
        except ValueError:
            refused = True
        r.append(check("a variant gone is refused, its folder kept", refused and os.path.isdir(os.path.join(tmp, "Variants", "Gyros-Head"))))
        r.append(check("folder names: a capital at the start and after each dash",
                       [robots.folder_name(v) for v in ("stock", "gyros-head", "robonova-1b")] == ["Stock", "Gyros-Head", "Robonova-1b"]))
    return r


def _units():
    """Units (proposal 0115): which physical robot each variant is, what a note keeps from another robot's variant,
    a variant's own files found up its "from" line, and a hand-named folder kept in robot.json's "folders"."""
    r = []
    with tempfile.TemporaryDirectory() as tmp:
        tested = {"how": "the zero pose", "status": "robot-tested", "date": "2026-11-12",
                  "stop": {"date": "2026-11-12 10:00", "how": "ALL OFF", "sent": "x", "all_limp": True}}
        vs = {"stock": {"name": "Stock", "unit": "Nova-1B", "addons": [], "notes": {
                  "zero": tested, "language": {"how": "the probe", "program": "Probe.bas", "status": "PC-tested"},
                  "map": {"status": "simulated", "note": "by touch"}, "calibrate": {"how": "by hand"}}},
              "first": {"name": "First", "from": "stock", "unit": "Nova-1", "addons": [{"addon": "grip"}], "notes": {}},
              "later": {"name": "Later", "from": "first", "addons": [{"addon": "grip", "settings": {"hands": 2}}], "notes": {}},
              "again": {"name": "Again", "from": "stock", "addons": [{"addon": "grip"}], "notes": {}}}
        rb = fake("humanoid", {}, tmp, vs, example=True)       # its run records stand: what's carried is what's tested here
        r.append(check("unit: its own, else the one it's made from's, else (made from none, with none) the robot's name",
                       [rb.unit(v) for v in vs] == ["Nova-1B", "Nova-1", "Nova-1", "Nova-1B"]
                       and fake("humanoid", {}, tmp).unit("stock") == "Test/Fake"
                       and rb.same_unit("first", "later") and not rb.same_unit("stock", "first") and rb.same_unit("stock", "again")))
        r.append(check("a unit is checked: a name", any("unit" in p for p in robots.problems(fake("humanoid", {}, tmp, {
            "stock": {"unit": "", "addons": [], "notes": {}}}))) and robots.problems(rb) == [], "; ".join(robots.problems(rb))))
        same, other = rb.notes("again"), rb.notes("first")
        r.append(check("from the same unit: kept as it is (its robot-tested run and its record)",
                       same["zero"]["run"]["status"] == "robot-tested" and "stop" in same["zero"] and same["zero"]["from"] == "stock"))
        r.append(check("from another unit: a robot-tested run never kept, nor its record; how it's done kept; what that robot had said",
                       "run" not in other["zero"] and "stop" not in other["zero"] and "date" not in other["zero"]
                       and other["zero"]["how"] == "the zero pose" and other["zero"]["from"] == "stock"
                       and other["zero"]["other_unit"] == {"unit": "Nova-1B", "status": "robot-tested", "date": "2026-11-12", "records": ["stop"]}))
        r.append(check("...a PC-tested or simulated run kept (the design's: the program on the PC, the move in the simulator), its program too",
                       other["language"]["run"]["status"] == "PC-tested" and other["language"]["program"] == "Probe.bas" and "other_unit" not in other["language"]
                       and other["map"]["run"]["status"] == "simulated" and other["calibrate"] == {"how": "by hand", "from": "stock"}))
        st = {x["key"]: x for x in rb.stages("first")}
        r.append(check("...so its stages: not started where the other robot was robot-tested, saying so",
                       st["zero"]["status"] == "not started" and st["zero"]["other_unit"]["unit"] == "Nova-1B"
                       and {x["key"]: x for x in rb.stages("again")}["zero"]["status"] == "robot-tested"))
        later = rb.notes("later")
        lst = {x["key"]: x for x in rb.stages("later")}
        r.append(check("a variant of the same unit as its parent keeps what its parent carried, no more",
                       "run" not in later["zero"] and lst["zero"]["status"] == "not started" and lst["language"]["status"] == "PC-tested"))

        # a variant's own files (variant_file): its folder's, else the nearest up its "from" line, else the robot's own
        def put(rel, doc):
            path = os.path.join(rb.dir, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(doc, f)
            return path
        own = put("body.json", {"parts": {}})
        rb.data["paths"]["body"] = "body.json"
        first = put("Variants/First/body.json", {"parts": {}})
        z = put("Variants/First/zeros.json", [100])
        f = {v: rb.variant_file("body", v) for v in vs}
        r.append(check("variant_file: its folder's own file, with where it came from and that it's the same unit",
                       f["first"] == {"path": first, "from": "first", "same_unit": True}))
        r.append(check("...else the nearest up its \"from\" line (later: first's)",
                       f["later"] == {"path": first, "from": "first", "same_unit": True}))
        r.append(check("...else the robot's own (robot.json \"paths\"), counted as its first variant's unit",
                       f["stock"] == {"path": own, "from": None, "same_unit": True} and f["again"]["from"] is None and f["again"]["same_unit"]))
        put("Variants/Stock/zeros.json", [104])
        r.append(check("...any item by the same rule (zeros); none at all is None",
                       rb.variant_file("zeros", "later")["path"] == z and rb.variant_file("zeros", "again")["from"] == "stock"
                       and rb.variant_file("compiled", "later") is None))
        put("Variants/Stock/extra.json", {})
        r.append(check("...one up the line from another unit: same_unit false (first's from stock's; again's true)",
                       rb.variant_file("extra", "first")["from"] == "stock" and rb.variant_file("extra", "first")["same_unit"] is False
                       and rb.variant_file("extra", "again")["same_unit"] is True))
        import body as bodylib
        r.append(check("body.py: a variant's own drawing is its folder's body.json; another with none has none (drawing() composes it)",
                       bodylib.own_file(rb, "first") == first and bodylib.own_file(rb, "later") is None and bodylib.own_file(rb, "stock") == own
                       and bodylib.file_name(rb, "first") == "Variants/First/body.json" and bodylib.file_name(rb) == "body.json"))

        # a hand-named folder (RoboNova-1B): robot.json's "folders", written only for it, read back
        data = rb.file()
        data["variants"]["robonova-1b"] = {"name": "The second", "from": "stock", "addons": [], "notes": {}}
        os.makedirs(os.path.join(rb.dir, "Variants", "RoboNova-1B"))
        with open(os.path.join(rb.dir, "Variants", "RoboNova-1B", "variant.json"), "w", encoding="utf-8") as fh:
            json.dump(data["variants"]["robonova-1b"], fh)
        rb.save_file(data)
        again = rb
        again.data = robots.jsonc.load(os.path.join(rb.dir, "robot.json"))
        r.append(check("\"folders\": written by save_file only for a folder not named as its id would be, and file() gives the same",
                       again.data["variants"]["folders"] == {"robonova-1b": "RoboNova-1B"} and again.file() == data
                       and again.folder_of("robonova-1b") == "RoboNova-1B" and again.folder_of("first") == "First"
                       and again.variant_path("robonova-1b").endswith("Variants/RoboNova-1B/variant.json")
                       and robots.problems(again) == [], "; ".join(robots.problems(again))))
        put("Variants/RoboNova-1B/body.json", {"parts": {}})
        r.append(check("...and its own files are found there", rb.variant_file("body", "robonova-1b")["from"] == "robonova-1b"))
        again.data["variants"]["folders"] = {"robonova-1b": "Elsewhere"}
        r.append(check("...a \"folders\" entry not its id's name is caught", any("folders" in p for p in robots.problems(again))))
        again.data["variants"]["folders"] = {"robonova-1b": "RoboNova-1B"}
        data["variants"]["robonova-1b"]["about"] = "built from spare parts"
        rb.save_file(data)
        r.append(check("...and saving again keeps it", robots.jsonc.load(os.path.join(rb.dir, "robot.json"))["variants"]["folders"] == {"robonova-1b": "RoboNova-1B"}))
    return r


def _sensors():
    """A variant's sensors from its add-ons, and a drawn sensor held to its add-on's pin (proposal 0105)."""
    import copy
    import body
    r, nova = [], robots.robot(testbots.FOLDER)          # the test RoboNova (proposal 0099: tests on test robots only)
    cur = {x["addon"]: x for x in nova.sensors("current")}
    r.append(check("the test RoboNova's Current variant: five, each on its add-on's pin (tilt AD0, LED pair AD1, light AD2, sonar AD3, IR AD7)",
                   {k: v["port"] for k, v in cur.items()} == {"tilt-sensor": 0, "led-pair": 1, "light-sensor": 2, "maxsonar-ez1": 3, "ir-receiver": 7},
                   str({k: v["port"] for k, v in cur.items()})))
    r.append(check("...the IR receiver an input, the sonar simulated and drawn at the chest sensor, the tilt sensor's meaning from its program block",
                   cur["ir-receiver"]["input"] and cur["maxsonar-ez1"]["simulated"] and cur["maxsonar-ez1"]["at"] == "chest sensor"
                   and not cur["tilt-sensor"]["simulated"] and cur["tilt-sensor"]["read"].get("absent_above") == 250))
    r.append(check("...Stock: only the IR receiver", [x["addon"] for x in nova.sensors("stock")] == ["ir-receiver"]))
    b = copy.deepcopy(body.load(nova, "current"))
    r.append(check("a drawn sensor on its add-on's pin: no problem", robots.sensor_port_problems(nova, "current", b) == []))
    b["parts"]["chest sensor"]["port"] = 4
    r.append(check("...on another port: a problem naming both", len(robots.sensor_port_problems(nova, "current", b)) == 1
                   and "AD3" in robots.sensor_port_problems(nova, "current", b)[0]))
    return r


def _records():
    """A stage's records (proposal 0106): the stop tried and the link test, checked; stage 8's to-do starts with them."""
    r = []
    stop = {"date": "2026-12-03 14:02", "how": "ALL OFF button", "sent": "the probe's all-off (probe)", "all_limp": True}
    link = {"date": "2026-12-03 14:10", "minutes": 5, "sent": 300, "answered": 298, "round_trip_ms": {"median": 41, "p95": 88, "max": 230},
            "dropouts": 2, "link": "Bluetooth module (Promi-ESD)"}
    r.append(check("a sound stop and link record: no problems", robots.record_problems("stop", stop) == [] and robots.record_problems("link", link) == []))
    r.append(check("...a stop without all_limp, a date with no time, a count as text: each a problem",
                   robots.record_problems("stop", {k: v for k, v in stop.items() if k != "all_limp"}) != []
                   and robots.record_problems("stop", {**stop, "date": "2026-12-03"}) != []
                   and robots.record_problems("link", {**link, "sent": "300"}) != []
                   and robots.record_problems("link", {**link, "round_trip_ms": {"median": 1}}) != []))
    r.append(check("...and in a note they're allowed, checked; text elsewhere still required",
                   robots.note_problems("x", "humanoid", {"talks": {"stop": stop, "link": link}}) == []
                   and robots.note_problems("x", "humanoid", {"talks": {"stop": {"all_limp": "yes"}}}) != []))
    # proposal 0107 (Decision 0054): for a robot that talks back, the stop and the probe are stage 2's
    talks = next(s for s in robots.stages() if s["key"] == "talks")
    lang = next(s for s in robots.stages() if s["key"] == "language")
    r.append(check("stage 2's list over the link: the program, the stop (opening Control), the link test (proposal 0109), then the probe's rows, filmed, no done button (the lengths are stage 4's, after its zeros; proposal 0117: it leaves the servo setup too, stage 4 the ranges)",
                   [a["do"] for a in lang["actions"]] == ["upload", "stop", "readings", "servos", "layout", "nudge", "sensors", "film"]
                   and robots.stage_records(lang) == ["stop", "link", "servos", "layout", "nudge", "sensors"]
                   and lang["leaves"] == {"body": "ready", "servos": "ready"}
                   and next(s for s in robots.stages() if s["key"] == "zero")["leaves"] == {"zeros": "ready", "size": "documented", "ranges": "documented"}
                   and robots.ACTIONS["stop"]["page"] == "control" and all(robots.ACTIONS[k]["page"] == "control:probe" for k in robots.PROBE_RECORDS)))
    r.append(check("one list a stage (proposal 0109, Decision 0058): no stage has a second list for a robot that doesn't talk back, and stage 2 holds one with no link",
                   not any("actions_without" in s for s in robots.stages()) and lang.get("held_without") == "talks_back"
                   and [a["do"] for a in robots.fill_actions(lang, {})][:3] == ["upload", "stop", "readings"]))
    power = next(s for s in robots.stages() if s["key"] == "power")
    rmp = robots.ramp("humanoid")
    r.append(check("stage 3 over the link: the stop, then the ramp in the probe; the humanoid's ramp sound",
                   [a["do"] for a in power["actions"]] == ["none", "stop", "ramp", "film"]
                   and rmp["steps"][0]["hold"] == [] and rmp["steps"][-1].get("still") and robots.ramp_problems() == [] and robots.ramp("car") is None))
    zero = next(s for s in robots.stages() if s["key"] == "zero")
    zps = robots.zero_poses("humanoid")
    zcs = robots.zero_checks("humanoid")
    r.append(check("the humanoid's zero pose: the T pose only (moved to, nudged), with its words, angles and a picture that's there; then its position checks (arms down, arms forward, sat in the air), each with its picture; a kind with none has none",
                   [(p["key"], p["how"]) for p in zps] == [("t", "move")] and zps[0]["joints"] == {"shoulder roll": 90, "*": 0}
                   and [c["key"] for c in zcs] == ["down", "forward", "chair"] and zcs[2]["joints"] == {"hip pitch": 90, "knee": 90, "*": 0} and all(c["image"].endswith(f"humanoid-check-{c['key']}.svg") for c in zcs)
                   and robots.zero_pose_problems() == [] and robots.zero_poses("car") == [] and robots.zero_checks("car") == []))
    zrec = {"date": "2026-12-03 15:00", "pose": "T pose, hanging free", "tolerance": 6, "joints": [{"name": "left knee", "sent": 100, "read": 101}], "off": [],
            "checks": [{"name": "Arms down", "true": True}]}
    r.append(check("stage 4 over the link: the stop, the range check and the zero pose in the probe, then the lengths; its record",
                   [a["do"] for a in zero["actions"]] == ["none", "stop", "range", "zeropose", "stand", "measure", "film"]
                   and robots.record_problems("zeropose", zrec) == [] and robots.record_good("zeropose", zrec)
                   and not robots.record_good("zeropose", {**zrec, "off": ["left knee"]}) and not robots.record_good("zeropose", {**zrec, "joints": []})
                   and robots.record_good("zeropose", {**zrec, "checks": [{"name": "Arms down", "true": False}]})        # a check that isn't true is kept, not what makes it bad
                   and robots.record_problems("zeropose", {k: v for k, v in zrec.items() if k != "checks"}) == ["its zeropose needs 'checks'"]))
    rrec = {"date": "2026-12-10 10:00", "joints": [{"name": "left knee", "channel": 2, "min": 52, "max": 140}], "off": [], "narrow": ["left knee: 60 units, the drawing says 90°"]}
    r.append(check("the range check's record: good with every joint read at both ends (narrow is kept, never what makes it bad); not with one off, or none read",
                   robots.record_problems("range", rrec) == [] and robots.record_good("range", rrec) and robots.RECORD_OF["range"] == "range" and "range" in robots.PROBE_RECORDS
                   and not robots.record_good("range", {**rrec, "off": ["left knee (read nothing)"]}) and not robots.record_good("range", {**rrec, "joints": []})
                   and robots.record_problems("range", {k: v for k, v in rrec.items() if k != "narrow"}) == ["its range needs 'narrow'"]))
    srec = {"date": "2026-12-03 15:20", "stood": True, "tolerance": 6, "joints": [{"name": "left knee", "sent": 140, "read": 141}], "off": []}
    r.append(check("the standing test: the humanoid's words and picture (none for a car); its record good only when it stood true with nothing off",
                   robots.stand_test("humanoid")["image"].endswith("humanoid-stand.svg") and robots.stand_test("car") is None
                   and robots.record_problems("stand", srec) == [] and robots.record_good("stand", srec)
                   and not robots.record_good("stand", {**srec, "stood": False}) and not robots.record_good("stand", {**srec, "off": ["left knee"]})))
    ramp_rec = {"date": "2026-12-03 14:10", "rock": 3, "stopped": "", "steps": [{"name": "Everything off", "held": 0, "still": True, "volts": 6.1, "amps": 0.1}]}
    r.append(check("...its record: sound, good run to its end, not good stopped early or with no steps",
                   robots.record_problems("ramp", ramp_rec) == [] and robots.record_good("ramp", ramp_rec)
                   and not robots.record_good("ramp", {**ramp_rec, "stopped": "the volts fell"}) and not robots.record_good("ramp", {**ramp_rec, "steps": []})))
    r.append(check("...stage 8 has none of them now: the stop, the probe and the link test are stage 2's (proposals 0107, 0109)",
                   not {"stop", "probe", "servos", "readings"} & {a["do"] for a in talks["actions"]}))
    servos = {"date": "2026-12-03 14:02", "found": [0, 1, 2], "missing": [], "extra": [16]}
    nudge = {"date": "2026-12-03 14:05", "by": 5, "moved": ["left knee"], "failed": [], "unconfirmed": []}
    sensors = {"date": "2026-12-03 14:06", "read": [{"name": "MaxSonar", "port": 3, "raw": 61}], "missing": []}
    r.append(check("the probe's records: sound ones have no problems, in a note too",
                   all(robots.record_problems(k, v) == [] for k, v in (("servos", servos), ("nudge", nudge), ("sensors", sensors)))
                   and robots.note_problems("x", "humanoid", {"language": {"servos": servos, "nudge": nudge, "sensors": sensors}}) == []))
    r.append(check("...a list that's text, a nudge with no size: each a problem",
                   robots.record_problems("servos", {**servos, "missing": "none"}) != []
                   and robots.record_problems("nudge", {k: v for k, v in nudge.items() if k != "by"}) != []))
    lay = robots.layout("humanoid")
    r.append(check("the humanoid's start layout: its words, a T pose (shoulder roll 90, the rest straight), a tolerance; no problems; a kind with none has none",
                   lay["joints"] == {"shoulder roll": 90, "*": 0} and lay["say"] and lay["tolerance"] == 20 and robots.layout_problems() == []
                   and robots.layout("car") is None))
    laid = {"date": "2026-12-03 14:03", "name": lay["name"], "tolerance": 20, "off": []}
    r.append(check("...its record: sound, good with nothing off, not good with a joint off",
                   robots.record_problems("layout", laid) == [] and robots.record_good("layout", laid)
                   and not robots.record_good("layout", {**laid, "off": ["left knee (reads 30, the layout 185)"]})))
    r.append(check("a good record: the stop limp, nothing missing, failed or unconfirmed, a link test there at all",
                   robots.record_good("stop", stop) and not robots.record_good("stop", {**stop, "all_limp": False})
                   and robots.record_good("servos", servos) and not robots.record_good("servos", {**servos, "missing": ["left knee"]})
                   and robots.record_good("nudge", nudge) and not robots.record_good("nudge", {**nudge, "unconfirmed": ["left knee"]})
                   and not robots.record_good("nudge", {**nudge, "failed": ["left knee"]})
                   and robots.record_good("sensors", sensors) and robots.record_good("link", link) and not robots.record_good("link", None)))
    return r


def _statuses():
    """A stage's status, worked out (proposal 0117, Decision 0056: no done button, no status in a note): robot-tested
    once what it leaves is met by values measured on this robot and its records are good, with the latest date; a stage
    that leaves nothing by its run record; never another unit's robot-tested; the information list checked; and the
    one-off migration (Development/statuses_to_records.py) finds nothing left to do and every status as it was."""
    r = []
    st = {s["key"]: s for s in robots.stages()}
    guessed = {"parts": {"torso": {"type": "body"}}}
    weighed = {**guessed, "size_mm": [300, 180, 110], "mass_g": 1480, "measured": {"size_mm": "tape, 2026-11-27", "mass_g": "scale, 2026-11-28"}}
    r.append(check("Switch on: its size and weight measured here, no record to leave: robot-tested, dated by the latest measurement",
                   robots.stage_status(st["bringup"], {}, weighed) == ("robot-tested", "2026-11-28")))
    r.append(check("...nothing measured: not started, even with a robot-tested run record; a PC-tested one gives PC-tested",
                   robots.stage_status(st["bringup"], {"run": {"date": "2026-11-27", "status": "robot-tested"}}, guessed)[0] == "not started"
                   and robots.stage_status(st["bringup"], {"run": {"status": "PC-tested"}}, guessed)[0] == "PC-tested"))
    r.append(check("...measured on another robot (another unit): not robot-tested here", robots.stage_status(st["bringup"], {}, weighed, same_unit=False)[0] == "not started"))
    pbody = {**guessed, "power": {"max_a": 1}, "measured": {"power": "the ramp, 2026-12-03"}}
    stop = {"date": "2026-12-03 00:39", "how": "ALL OFF", "sent": "x", "all_limp": True}
    ramp = {"date": "2026-12-04 01:00", "rock": 3, "steps": [{"name": "a", "held": 0, "still": True, "volts": 6, "amps": 0.3}], "stopped": ""}
    r.append(check("Power: its power measured and its records good: robot-tested, the latest record's date",
                   robots.stage_status(st["power"], {"stop": stop, "ramp": ramp}, pbody) == ("robot-tested", "2026-12-04")))
    r.append(check("...a record missing, or a bad one, or an unmet row: not robot-tested",
                   robots.stage_status(st["power"], {"stop": stop}, pbody)[0] == "not started"
                   and robots.stage_status(st["power"], {"stop": {**stop, "all_limp": False}, "ramp": ramp}, pbody)[0] == "not started"
                   and robots.stage_status(st["power"], {"stop": stop, "ramp": ramp}, guessed)[0] == "not started"))
    r.append(check("Dance (leaves nothing, no records): its run record alone, with its date",
                   robots.stage_status(st["dance"], {"run": {"date": "2026-12-05 10:00", "status": "robot-tested"}}) == ("robot-tested", "2026-12-05")
                   and robots.stage_status(st["dance"], {}) == ("not started", "")))
    r.append(check("Its moves: which moves it can run, not collected yet, so never robot-tested on a real robot (proposal 0117)",
                   robots.stage_status(st["moves"], {"run": {"date": "2026-12-05", "status": "robot-tested"}}, weighed)[0] == "not started"))
    r.append(check("a demo robot: its run record stands (Decision 0035)",
                   robots.stage_status(st["power"], {"run": {"date": "2026-11-21", "status": "robot-tested"}}, None, example=True) == ("robot-tested", "2026-11-21")))
    with tempfile.TemporaryDirectory() as tmp:
        vs = {"stock": {"name": "Stock", "unit": "Nova-1B", "addons": [], "notes": {"bringup": {"how": "switched on"}, "dance": {"status": "robot-tested", "date": "2026-12-01"}}},
              "other": {"name": "Other", "from": "stock", "unit": "Nova-1", "addons": [], "notes": {}},
              "again": {"name": "Again", "from": "stock", "addons": [], "notes": {}}}
        rb = fake("humanoid", {}, tmp, vs, body=weighed)
        sts = {v: {x["key"]: x for x in rb.stages(v)} for v in vs}
        r.append(check("a variant: Switch on robot-tested from its drawing, Dance from its run record",
                       sts["stock"]["bringup"]["status"] == "robot-tested" and sts["stock"]["dance"]["status"] == "robot-tested"
                       and sts["stock"]["dance"]["date"] == "2026-12-01"))
        r.append(check("...the same robot (unit) made into another variant keeps both",
                       sts["again"]["bringup"]["status"] == sts["again"]["dance"]["status"] == "robot-tested"))
        r.append(check("...another robot made from it: neither (another unit's robot-tested is never carried), saying what that one had",
                       sts["other"]["bringup"]["status"] == sts["other"]["dance"]["status"] == "not started"
                       and sts["other"]["dance"]["other_unit"]["status"] == "robot-tested"))
        info = rb.information("other")
        r.append(check("...and its information says where from: the drawing another robot's, not this one's",
                       info["weight"]["same_unit"] is False and info["weight"]["unit"] == "Nova-1B" and info["weight"]["whose"] == "robot"
                       and info["sensors"]["whose"] == "design" and rb.information("again")["weight"]["same_unit"] is True))
    info = robots.information()
    r.append(check("the information list: each item with its name, whose, the stage that collects it; every key a stage leaves in it",
                   robots.information_problems() == [] and {"servos", "moves", "link", "battery", "calibration", "compiled"} <= set(info)
                   and info["ranges"]["stage"] == "zero" and info["ranges"]["under_load"] == "limits" and info["servos"]["stage"] == "language"
                   and st["moves"]["leaves"] == {"moves": "ready"}, "; ".join(robots.information_problems())))
    real_info = robots.information

    def broken(change):
        robots.information = lambda: change(json.loads(json.dumps(real_info())))
        try:
            return robots.information_problems()
        finally:
            robots.information = real_info
    r.append(check("...refuses an unknown whose, a stage that isn't one, and a stage leaving what isn't in it",
                   any("whose" in p for p in broken(lambda i: {**i, "power": {**i["power"], "whose": "mine"}}))
                   and any("isn't a stage's key" in p for p in broken(lambda i: {**i, "power": {**i["power"], "stage": "nope"}}))
                   and any("isn't in the information list" in p for p in broken(lambda i: {k: v for k, v in i.items() if k != "servos"}))))
    sys.path.insert(0, os.path.join(robots.ROOT, "Development"))
    import io
    import contextlib
    import statuses_to_records as migration
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = migration.main(write=False)
    r.append(check("the migration (statuses to run records): run again, nothing left to do and no status differs",
                   code == 0 and "0 robots with statuses" in out.getvalue() and "0 statuses differ" in out.getvalue(), out.getvalue().strip()[-200:]))
    note = {"how": "x", "status": "robot-tested", "date": "2026-11-27"}
    r.append(check("...it turns a status and date into a run record, and leaves a note without one as it is",
                   migration.migrated(note) == {"how": "x", "run": {"date": "2026-11-27", "status": "robot-tested", "how": migration.HOW}}
                   and migration.migrated({"how": "x", "status": "not started"}) == {"how": "x"} and migration.migrated({"how": "x"}) == {"how": "x"}))
    with tempfile.TemporaryDirectory() as tmp:
        old = {"stock": {"name": "Stock", "addons": [], "notes": {"dance": note}}}
        rb = fake("humanoid", {}, tmp, old)
        before = migration.old_stages(rb.with_file({"variants": {"stock": {"name": "Stock", "addons": [], "notes": {"dance": note}}}}), "stock")
        r.append(check("...and the old rule's status equals the new one's, worked out from the run record",
                       [x for x in before if x[0] == "dance"] == [x for x in migration.new_stages(rb, "stock") if x[0] == "dance"]))
    return r


def main():
    testbots.register()
    r = []
    r += _sensors()
    r += _records()
    r += _folders()
    r += _units()
    r += _statuses()
    shared = robots.stages()
    keys = [s["key"] for s in shared]
    r.append(check("18 shared stages, numbered 1-18 by their place (proposals 0093, 0095)", [s["n"] for s in shared] == [str(i) for i in range(1, 19)]))
    r.append(check("in four phases, in order", [p["name"] for p in robots.phases()] == ["Get it working", "Use it", "Use it advanced", "Hand over"]
                   and [len(p["stages"]) for p in robots.phases()] == [8, 4, 4, 2]))
    r.append(check("Use it's stages are its types: dance, route, map, find", keys[8:12] == ["dance", "route", "map", "find"]))
    r.append(check("stage 8 is Talks to the Control Room, needing nothing now a link is assumed from stage 2 (proposal 0109); Handles and Launches things need a grip and a launcher; no stage needs Talks back",
                   keys[7] == "talks" and "needs" not in shared[7] and keys[14:16] == ["handles", "launches"]
                   and [shared[14]["needs"], shared[15]["needs"]] == ["grip", "launches"] and not any(s.get("needs") == "talks_back" for s in shared)))
    r.append(check("stages 1 to 7 have no Connect row, and one to-do list each, stages 2 to 4 done over the link (proposals 0095, 0107, 0109)",
                   all(all(a["do"] != "connect" for a in s["actions"]) for s in shared[:7])
                   and not any(s.get("actions_without") for s in shared)))
    with tempfile.TemporaryDirectory() as tmp:
        rb = fake("humanoid", {"bringup": {"status": "robot-tested", "date": "2026-11-20"}, "language": {"how": "roboBASIC", "status": "simulated"}}, tmp, example=True)
        s = rb.stages()
        r.append(check("a variant's stages: every shared one, its notes on it", len(s) == 18 and s[1]["title"] == "roboBASIC" and s[1]["status"] == "simulated"))
        r.append(check("a stage with no note: not started, titled with its name", s[2]["status"] == "not started" and s[2]["title"] == s[2]["name"]))
        r.append(check("now: the first stage not robot-tested", rb.now()["n"] == "2"))
        done = fake("humanoid", {k: {"status": "robot-tested", "date": "2026-11-20"} for k in keys}, tmp, example=True)
        r.append(check("...and nothing left: now is none", done.now() is None))
        r.append(check("good notes: no problems", robots.problems(fake("humanoid", {"bringup": {"how": "x", "status": "PC-tested"}}, tmp)) == []))
        r.append(check("refuses a stage that doesn't exist", any("no stage called" in p for p in robots.problems(fake("humanoid", {"heading": {}}, tmp)))))
        r.append(check("a robot-tested run record needs a date", any("needs its date" in p for p in robots.note_problems("x", "humanoid", {"zero": {"run": {"status": "robot-tested"}}}))))
        r.append(check("only the project's status words in a run record", any("status 'done'" in p for p in robots.note_problems("x", "humanoid", {"zero": {"run": {"status": "done", "date": "2026-11-20"}}}))))
        r.append(check("a note's own status refused: a stage's status is worked out (Decision 0056)",
                       any("worked out" in p for p in robots.note_problems("x", "humanoid", {"zero": {"status": "robot-tested", "date": "2026-11-20"}}))))
        r.append(check("only the note's own fields", any("isn't one of" in p for p in robots.problems(fake("humanoid", {"zero": {"flavour": "s1"}}, tmp)))))

        # variants: what a new one keeps and redoes (the generic add-ons)
        base = {k: {"status": "robot-tested", "date": "2026-11-20"} for k in keys}
        vs = {"stock": {"addons": [], "notes": base},
              "sonar": {"from": "stock", "addons": [{"addon": "distance"}], "notes": {"map": {"status": "simulated"}}},
              "compass": {"from": "stock", "addons": [{"addon": "compass"}], "notes": {}},
              "battery": {"from": "stock", "addons": [{"addon": "battery"}], "notes": {}},
              "lidar": {"from": "stock", "addons": [{"addon": "lidar"}], "notes": {}},
              "grip": {"from": "stock", "addons": [{"addon": "grip"}], "notes": {}},
              "four": {"from": "sonar", "addons": [{"addon": "distance", "settings": {"sensors": [{"direction_deg": d} for d in (0, 90, 180, -90)]}}], "notes": {}}}
        rb = fake("humanoid", {}, tmp, vs, example=True, mass_g=1500)
        rb.data["mounts"] = {"chest": 4}          # the four distance sensors of "four" (fit() checks the mounts too)
        r.append(check("the variants pass the checks", robots.problems(rb) == [], "; ".join(robots.problems(rb))))
        how, redo, _ = rb.redo("sonar")
        r.append(check("a distance sensor redoes Switch on, Power, the moves and the uses, not Zero or Native program control",
                       how == "some" and {"bringup", "power", "moves", "simcheck", "route", "map", "find"} <= set(redo)
                       and not {"zero", "calibrate", "language", "handles", "ros2"} & set(redo), redo))
        st = {x["key"]: x for x in rb.stages("sonar")}
        r.append(check("...it keeps the rest from stock, marked where from", st["zero"]["status"] == "robot-tested" and st["zero"].get("from") == "stock"))
        r.append(check("...a stage it redoes starts again, with what it was before", st["power"]["status"] == "not started" and st["power"].get("before") == "robot-tested"))
        r.append(check("...and its own note wins", st["map"]["status"] == "simulated"))
        r.append(check("...so it's now at Switch on again", rb.now("sonar")["key"] == "bringup"))
        rb.data.pop("example")                    # a real robot's
        r.append(check("a real robot planning with a generic add-on: its part isn't chosen",
                       rb.summary()["variants"]["sonar"]["part_not_chosen"] and not rb.summary()["variants"]["stock"]["part_not_chosen"]))
        rb.data["example"] = True
        r.append(check("a compass that needs a new program redoes Native program control", "language" in rb.redo("compass")[1]))
        r.append(check("a grip redoes Handles things", "handles" in rb.redo("grip")[1]))
        im0 = {"ports": {}, "channels": [], "power_ma": 0, "mass_g": 0, "blocks": [], "gives": [], "drives": False, "talks_back": False, "new_program": False}
        r.append(check("a launcher redoes Launches things only, a grip Handles things only, a link stage 2 and Talks to the Control Room (proposals 0093, 0095, 0109)",
                       addons.stages_for({**im0, "gives": ["launches"]}) == {"launches"} and addons.stages_for({**im0, "gives": ["grip"]}) == {"handles"}
                       and addons.stages_for({**im0, "drives": True, "talks_back": True}) == {"language", "talks"}))
        import checks                                            # Software/checks.py: the shared checks
        held = {c.key: c.stops.get("stages") for c in checks.SHARED}
        r.append(check("the stage rules are stages.json's (proposal 0119 part B): sound, the checks' stops from blocked_by, "
                       "the carried stages Switch on and Native program control",
                       robots.stage_rule_problems() == [] and held["body"] == ["zero", "calibrate", "simcheck", "ros2model"]
                       and held["firmware"] == ["bringup", "language"]
                       and [st["key"] for st in robots.stages() if st.get("carries")] == ["bringup", "language"]))
        real = robots.stages
        try:
            robots.stages = lambda: [{**st, **({"redo_when": ["gives:wings"], "blocked_by": ["nothing"], "carries": "yes"}
                                               if st["key"] == "dance" else {})} for st in real()]
            wrong = robots.stage_rule_problems()
        finally:
            robots.stages = real
        w = addons.WORDS                                          # proposal 0119 part C: the add-on words in types.json
        r.append(check("the add-on words are Software/Addons/types.json's: sound, and read by addons, robots and the maker",
                       addons.words_problems() == [] and tuple(w["types"]) == addons.TYPES and tuple(w["gives"]) == addons.GIVES
                       and set(addons.SENSING) <= set(robots.SENSES) and robots.need_words("grip") == w["gives"]["grip"]["needs"]
                       and dict(robots.SIGNS) == {k: d["pc"] for k, d in w["signs"].items()}
                       and "types.json" not in {f"{x}.json" for x in addons.generic()}))
        wrong_words = addons.words_problems({**w, "gives": {**w["gives"], "smell": {"mapping": True, "program": "sniffs", "body_axis": "nose"}},
                                       "signs": {"smoke": {"pc": "nose", "says": "", "seen_by": ""}}})
        r.append(check("...and mapping without sensing, an unknown program word or axis, a sign no PC port sees are caught",
                       len(wrong_words) == 4, "; ".join(wrong_words)))
        r.append(check("...and a word no add-on gives, a check that doesn't exist or a carries that isn't true or false is caught",
                       len(wrong) == 3 and all("dance" in w for w in wrong), "; ".join(wrong)))
        r.append(check("a power add-on is a big change: every stage", rb.redo("battery")[0] == "all"
                       and all(x["status"] == "not started" for x in rb.stages("battery"))))
        r.append(check("over 5% of the robot's weight is a big change (a 190 g LiDAR on 1.5 kg)", rb.redo("lidar")[0] == "all", rb.redo("lidar")[2]))
        r.append(check("reconfiguring an add-on is a change too (one sensor to four)", rb.redo("four")[0] == "some" and "map" in rb.redo("four")[1]))
        rb2 = fake("humanoid", {}, tmp, {"stock": {"addons": [], "notes": base},
                                         "pan": {"from": "stock", "addons": [{"addon": "scanner"}], "notes": {}}},
                   mass_g=10000, move_channels=[10])
        a = dict(addons.generic()["scanner"])
        a["impact"] = {**a["impact"], "channels": [10]}
        r.append(check("an add-on taking a channel moves use is a big change",
                       addons.redo([(a, addons.settings(a))], 10000, [10])[0] == "all"))
        r.append(check("...and one that doesn't isn't", rb2.redo("pan")[0] == "some"))

        def bad(vs_, **top):
            return robots.problems(fake("humanoid", {}, tmp, vs_, **top))
        r.append(check("refuses variants without stock", any("stock" in p for p in bad({"one": {"addons": [], "notes": {}}}))))
        r.append(check("refuses a variant made from one that isn't there", any("isn't one of its variants" in p for p in bad(
            {"stock": {"notes": {}}, "x": {"from": "nope", "notes": {}}}))))
        r.append(check("refuses an add-on that doesn't exist", any("no add-on called" in p for p in bad(
            {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "warp-drive"}], "notes": {}}}))))
        r.append(check("refuses settings out of range", any("direction_deg" in p for p in bad(
            {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "distance", "settings": {"sensors": [{"direction_deg": 400}]}}], "notes": {}}}))))
        three = {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "distance", "settings": {"sensors": [{}, {}, {}]}}], "notes": {}}}
        rbp = fake("humanoid", {}, tmp, three)
        rbp.data["controller"] = {"name": "Test board", "ports": {"analog_in": {"count": 2, "way": "in"}, "buzzer": {"way": "out", "built_in": True}}}
        r.append(check("refuses more ports than its controller has (its robot.json ports, a built-in one counting 0)",
                       any("3 analog_in ports" in p and "has 2" in p for p in robots.problems(rbp)), "; ".join(robots.problems(rbp))))

        r.append(check("refuses a variant with a joints add-on, naming Decision 0045", any("adds joints" in p and "Decision 0045" in p for p in bad(
            {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "joints"}], "notes": {}}}))))
        r.append(check("a stronger add-on is accepted in a variant, and redoes every stage", not bad(
            {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "stronger"}], "notes": {}}})
            and fake("humanoid", {}, tmp, {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "stronger"}], "notes": {}}},
                     mass_g=10000).redo("x")[0] == "all"))
        rbc = fake("humanoid", {}, tmp, {"stock": {"notes": {}}, "x": {"from": "stock", "addons": [{"addon": "scanner"}], "notes": {}}})
        rbc.body_channels = lambda: [2]
        rbc.addons = lambda: {"scanner": {**addons.generic()["scanner"], "impact": {**addons.generic()["scanner"]["impact"], "channels": [2]}}}
        r.append(check("refuses a variant whose add-on takes a body channel", any("takes channel 2" in p and "body's" in p for p in robots.problems(rbc))))

        sys.path.insert(0, os.path.join(robots.ROOT, "Development"))
        import make_robot_table as table               # README.md's robot table, from the notes
        weighed = {"parts": {"torso": {"type": "body"}}, "size_mm": [300, 180, 110], "mass_g": 1480,
                   "measured": {"size_mm": "tape, 2026-11-20", "mass_g": "scale, 2026-11-20"}}
        plain = fake("humanoid", {"bringup": {"how": "switched on"}, "language": {"status": "PC-tested"},
                                  "handles": {"status": "robot-tested", "date": "2026-11-20"}}, tmp, body=weighed)
        row, can = table.where(plain), len(plain.counted())
        r.append(check("README's row: now, and how many of the stages it can do are robot-tested (a greyed one not counted, proposal 0093)",
                       row.startswith("**Now: stage 2**") and f"1 of the {can} stages it can do robot-tested" in row, row))
        ps = plain.stages()
        greyed = [st["key"] for st in ps if st.get("cant")]
        held_at = [(st["key"], st["held"]) for st in ps if st.get("held")]
        r.append(check("a variant with no add-ons and no link: only Handles and Launches things greyed, each saying what it needs; held at stage 2, counted, saying it needs a link and what would give one (proposal 0109, Decision 0058)",
                       greyed == ["handles", "launches"] and can == 16
                       and next(st for st in ps if st["key"] == "handles")["cant"] == "needs a grip"
                       and next(st for st in ps if st["key"] == "launches")["cant"] == "needs a launcher"
                       and [k for k, _ in held_at] == ["language"] and held_at[0][1].startswith("needs a link: ")
                       and "an add-on would give it one: " in held_at[0][1], f"{greyed} {held_at}"))
        nowp = fake("humanoid", {k: {"status": "robot-tested", "date": "2026-11-20"} for k in ("bringup", "language", "power", "zero", "calibrate", "moves", "simcheck",
                                                                                     "talks", "dance", "route", "map", "find", "limits", "advmoves")}, tmp, example=True)
        r.append(check("...and a greyed stage is never where it is now: past Advanced moves, with no grip or launcher, it's at Described in ROS 2",
                       nowp.now()["key"] == "ros2model"))
        ex = fake("car", {"route": {"status": "robot-tested", "date": "2026-11-21"}}, tmp, example=True)
        r.append(check("...and a demo robot says it's one, and how many stages are marked robot-tested (Decision 0035)",
                       table.where(ex).startswith("A demo robot") and f"1 of the {len(ex.counted())} stages it can do marked robot-tested" in table.where(ex)))

    # the add-ons
    g = addons.generic()
    r.append(check("the generic add-ons are in the format", all(not addons.problems(a) for a in g.values()), f"{len(g)}"))
    d = g["distance"]
    two = addons.settings(d, {"sensors": [{"direction_deg": 25}, {"direction_deg": -25}]})
    r.append(check("one add-on, set up two ways: two sensors weigh and take twice what one does",
                   addons.impact(d, two)["mass_g"] == 2 * addons.impact(d)["mass_g"] and addons.impact(d, two)["ports"]["analog_in"] == 2))
    r.append(check("...and its defaults fill in what isn't set (a height setting has none: the mount gives it)", two["sensors"][0]["kind"] == "sonar" and two["sensors"][0]["height_m"] is None))
    kit = {"id": "kit", "name": "A display with sensors", "type": "other", "part": "x",
           "settings": {"sensors": {"list": True, "min": 1, "max": 4, "default": [{}, {}], "each": {}}},
           "impact": {"per": "sensors", "mass_g": 5, "ports": {"analog_in": 1},
                      "once": {"mass_g": 30, "ports": {"display": 1}}}}
    im1, im3 = addons.impact(kit, addons.settings(kit, {"sensors": [{}]})), addons.impact(kit, addons.settings(kit, {"sensors": [{}, {}, {}]}))
    r.append(check("\"once\" is added once, however many items \"per\" counts",
                   (im1["mass_g"], im1["ports"], im3["mass_g"], im3["ports"])
                   == (35, {"analog_in": 1, "display": 1}, 45, {"analog_in": 3, "display": 1}) and not addons.problems(kit)))

    # the real robots
    n = robots.names()
    r.append(check("every robot has variants, and they pass the checks",
                   all(not robots.problems(robots.robot(x)) for x in n), f"{len(n)} robots"))
    r.append(check("every robot's first variant is stock", all("stock" in robots.robot(x).variants() for x in n)))
    r.append(check("every variant's stages are the 15 shared ones",
                   all([s["key"] for s in robots.robot(x).stages(v)] == keys for x in n for v in robots.robot(x).variants())))
    real = [x for x in n if not robots.robot(x).data.get("example")]
    own = [a for x in real for a in addons.in_folder(os.path.join(robots.robot(x).dir, "Addons")).values()]
    r.append(check("a real robot's own add-ons are real parts", own and all(a["part"] != "generic" for a in own), f"{len(own)}"))
    every = [a for x in n for a in robots.robot(x).addons().values()]
    r.append(check("no add-on anywhere has the type body, and each joints or stronger one is one of those",
                   not any(a["type"] == "body" for a in every) and robots.robot(testbots.FOLDER).addons()["swivelhips"]["type"] == "joints",
                   f"{len(every)}"))
    nova, hum = robots.robot(testbots.FOLDER), robots.robot(testbots.KINDS["humanoid"])
    tb = (nova.talks_back("stock"), nova.talks_back("gyros-head"), hum.talks_back("stock"), nova.talks_back("current"))
    r.append(check("Talks back: the test RoboNova's Stock is off (its controller), gyros-head is on (the Bluetooth module), the test humanoid's Stock is on; Current on too (its Bluetooth module)",
                   (tb[0][0], tb[1][0], tb[2][0], tb[3][0]) == (False, True, True, True) and "Bluetooth" in tb[1][1], str(tb)))
    r.append(check("Talks back: every robot says why, and the generic link and ESP32 head give it",
                   all(isinstance(robots.robot(x).talks_back()[1], str) and robots.robot(x).talks_back()[1] for x in n)
                   and addons.impact(g["link"])["talks_back"] and addons.impact(nova.addons()["esp32-head"])["talks_back"]))
    pt = {row["kind"]: row for row in nova.port_table("current")}
    r.append(check("the port table (proposal 0080, D5): Current's uart is full with the Bluetooth module, reached over serial; Stock's is empty",
                   pt["uart"]["used"] == pt["uart"]["count"] == 1 and "Bluetooth" in pt["uart"]["by"][0] and pt["uart"]["pc"] == "serial"
                   and {row["kind"]: row["used"] for row in nova.port_table("stock")}["uart"] == 0
                   and _unlisted().port_table() == [], str(pt.get("uart"))))
    body16 = [0, 1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 18, 19, 20, 21, 22]
    r.append(check("the RoboNova's body channels come from its own drawing: the 16 stock servos",
                   nova.body_channels() == body16, str(nova.body_channels())))
    r.append(check("a variant's channels: the body's, its add-ons' and its drawing's add-on parts "
                   "(Current: the grips 9 and 15; gyros-head: the head 10)",
                   nova.channels("stock") == body16 and nova.channels("current") == sorted(body16 + [9, 15])
                   and nova.channels("gyros-head") == sorted(body16 + [9, 10, 15])))
    grip = nova.addons()["hitec-grip"]
    r.append(check("a channel per item (channels_each): the Hitec grip's left hand on 9, right on 15, both on both",
                   addons.impact(grip, addons.settings(grip, {"hands": [{"side": "right"}]}))["channels"] == [15]
                   and sorted(addons.impact(grip, addons.settings(grip, {"hands": [{"side": "left"}, {"side": "right"}]}))["channels"]) == [9, 15]))
    bad_grip = {**grip, "impact": {**grip["impact"], "channels_each": {"colour": {"red": 9}}}}
    r.append(check("caught: channels_each naming a setting its items haven't got",
                   any("channels_each" in p for p in addons.problems(bad_grip))))
    r.append(check("the channels the moves drive: the body's, and ch 10 while the library still drives it",
                   nova.moved_channels() == sorted(body16 + [10])))
    r.append(check("a robot with no drawing has no body channels yet", _unlisted().body_channels() == []))
    r += _controller()
    r += _made_from()
    r += _fit()
    r += _links()
    r += _mounts()
    r += _addon_parts()
    r += _channel_names()
    r += _simulate()
    r += _same_in_the_browser()
    print(f"\n{sum(r)} of {len(r)} passed")
    return 0 if all(r) else 1


def _same_in_the_browser():
    """The Home tab works out each robot's main variant's stages in the browser
    (Control-Room/js/stages.js, its statuses worked out on the drawing it's given: Decision 0056): run it in Node on
    every robot and check it says what robots.py says (Node.js: CLAUDE.md)."""
    import shutil
    import subprocess
    import jsonc
    node = shutil.which("node")
    if not node:
        return [check("js/stages.js agrees with robots.py (skipped: no Node.js)", True)]
    import body
    robots_in = {}
    for n in robots.names():
        rb = robots.robot(n)
        main, f = rb.main(), rb.variant_file("body", rb.main())   # what the page judges its statuses on (js/variantsfile.js fetchDrawing)
        ctx = {"body": body.drawing(rb, main), "sameUnit": True if f is None else f["same_unit"], "talks": rb.talks_back(main)[0],
               "example": bool(rb.data.get("example")), "own": body.own_drawing(rb, main)}
        robots_in[n] = {"kind": rb.data.get("kind", ""), "file": rb.file(), "ctx": ctx,   # "cant": what serve.py's /api/greyed gives the Home tab
                        "cant": {s["key"]: s["cant"] for s in rb.stages() if s.get("cant")},
                        "want": {"now": (rb.now() or {}).get("n"), "stages": [[s["n"], s["title"], s["status"]] for s in rb.stages()]}}
    stages_js = os.path.join(robots.ROOT, "Software", "Control-Room", "js", "stages.js")
    script = ("import(process.argv[1]).then(m => { let s = ''; process.stdin.on('data', c => s += c); process.stdin.on('end', () => {"
              " const d = JSON.parse(s), out = {};"
              " for (const [n, rb] of Object.entries(d.robots)) { const st = m.robotStages(d.stages, m.mainNotes(rb.file), rb.kind, rb.ctx).map(x => rb.cant[x.key] ? { ...x, cant: rb.cant[x.key] } : x);"
              "   out[n] = { now: (m.now(st) || {}).n ?? null, stages: st.map(x => [x.n, x.title, x.status]) }; }"
              " process.stdout.write(JSON.stringify(out)); }); });")
    data = json.dumps({"stages": jsonc.load(robots.STAGES), "robots": robots_in})
    url = "file:///" + stages_js.replace(os.sep, "/").lstrip("/")
    p = subprocess.run([node, "--input-type=module", "-e", script, url], input=data, capture_output=True, text=True)
    if p.returncode:
        return [check("js/stages.js runs in Node", False, p.stderr.strip()[-300:])]
    got = json.loads(p.stdout)
    bad = [n for n, rb in robots_in.items() if got.get(n) != rb["want"]]
    return [check(f"js/stages.js agrees with robots.py on every robot's main variant: now, and each stage's title and status ({len(robots_in)})",
                  not bad, ", ".join(bad))]


if __name__ == "__main__":
    sys.exit(main())

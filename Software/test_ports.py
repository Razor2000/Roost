#!/usr/bin/env python3
"""Test the port format (ports.py, proposal 0080 step A3): 0080's RoboNova sketch has no problems,
and each kind of mistake is caught (an unknown kind, an unknown field, a port with no way, an
unknown carry, names not as many as the count, a baud not among its bauds, a pc not in the list).

    .venv/Scripts/python.exe Software/test_ports.py

Runs on the test robots only (Software/Testbots/, proposal 0099): the test RoboNova and the test humanoid.
"""

import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mapping"))
import testbots  # noqa: E402  (the test robots: Software/Testbots/)
import addons  # noqa: E402
import ports  # noqa: E402
import robots  # noqa: E402


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


ROBONOVA = {
    "uart": {"label": "ERX/ETX", "way": "both", "bauds": [4800, 9600], "baud": 4800,
             "carries": ["commands", "readings", "status"], "empty_until": "a link add-on"},
    "display": {"label": "LCD port", "way": "out", "baud_from": "firmware",
                "carries": ["status", "readings"], "empty_until": "a display add-on"},
    "ir": {"label": "IR receiver port", "way": "in", "carries": ["commands"],
           "empty_until": "the IR receiver add-on"},
    "analog_in": {"count": 8, "names": ["AD0", "AD1", "AD2", "AD3", "AD4", "AD5", "AD6", "AD7"],
                  "way": "in", "carries": ["readings"]},
    "buzzer": {"label": "on-board buzzer", "way": "out", "built_in": True, "carries": ["status"]},
    "program": {"label": "programming jack", "way": "in", "built_in": True,
                "carries": ["programs"], "pc": "native tool"},
}


def changed(f):
    p = copy.deepcopy(ROBONOVA)
    f(p)
    return ports.problems(p)


def robots_ports():
    """Every robot's own ports, and how its variants talk (proposal 0080, step C1: "How we'd know it works")."""
    r = []
    testbots.register()
    names = robots.names()
    bad = [f"{n}: {p}" for n in names for p in ports.problems(robots.robot(n).ports(), f"{n} ports") if robots.robot(n).ports() is not None]
    r.append(check("every robot's ports are sound", not bad, "; ".join(bad)))
    bad = []
    for n in names:
        rb = robots.robot(n)
        for aid, a in rb.addons().items():
            provided = a.get("impact", {}).get("provides", {}).get("ports")
            if provided and rb.ports() is not None and not set(a["impact"].get("ports", {})) & set(rb.ports()):
                bad.append(f"{n}: {aid} provides ports but fills none of the robot's own")
    r.append(check("each controller add-on that provides ports fills one of the robot's own (its ports)", not bad, "; ".join(bad)))

    nova = robots.robot(testbots.FOLDER)
    t = nova.talks("stock")
    r.append(check("RoboNova Stock talks in signs: the beeps, picked already",
                   (t["how"], t["signs"], t["sign"]) == ("signs", ["beeps"], "beeps") and "beeps" in t["why"], str(t)))
    A = nova.addons()
    with_lcd = nova.with_file(nova.file())
    with_lcd.fitted = lambda variant=None: [(A[i], addons.settings(A[i])) for i in ("ir-receiver", "lcd-backpack")]
    t = with_lcd.talks("stock")
    r.append(check("Stock plus the LCD backpack: signs beeps and lcd, none picked until the variant gives one",
                   (t["how"], t["signs"], t["sign"]) == ("signs", ["beeps", "lcd"], None) and "pick one" in t["why"], str(t)))
    for pick in ("beeps", "lcd"):
        data = nova.file()
        data = {**data, "variants": {**data["variants"], "stock": {**data["variants"]["stock"], "sign": pick}}}
        picked = nova.with_file(data)
        picked.fitted = with_lcd.fitted
        t = picked.talks("stock")
        r.append(check(f"...then the sign {pick!r} it gives", t["sign"] == pick and robots.problems(picked) == [], str(t)))
    t, c = nova.talks("gyros-head"), nova.talks("current")
    r.append(check("RoboNova gyros-head and Current (the Bluetooth module) are live: serial",
                   (t["how"], t["transports"]) == ("live", ["serial"]) and (c["how"], c["transports"]) == ("live", ["serial"]), f"{t} {c}"))
    t = robots.robot(testbots.KINDS["humanoid"]).talks()
    r.append(check("the example humanoid is live", t["how"] == "live" and bool(t["transports"]), str(t)))
    r.append(check("RoboNova: Stock's Talks back is off (saying why), Current's and gyros-head's on",
                   nova.talks_back("stock")[0] is False and "beeps" in nova.talks_back("stock")[1]
                   and nova.talks_back("current")[0] is True and nova.talks_back("gyros-head")[0] is True))
    r.append(check("summary() carries talks", nova.summary("stock")["talks"]["how"] == "signs"))
    return r


def main():
    results = []
    results.append(check("0080's RoboNova sketch has no problems", ports.problems(ROBONOVA) == [],
                         "; ".join(ports.problems(ROBONOVA))))
    results.append(check("an empty section is sound", ports.problems({}) == []))
    results.append(check("a section that isn't a dict is caught", len(ports.problems([])) == 1))
    results.append(check("count is 1 if left out, else the number",
                         ports.count({}) == 1 and ports.count({"count": 8}) == 8))

    def case(name, f, word):
        p = changed(f)
        results.append(check(name, len(p) == 1 and word in p[0], "; ".join(p) or "no problem found"))

    case("an unknown kind is caught", lambda p: p.update({"laser": {"way": "in"}}), "not a kind")
    case("an unknown field is caught", lambda p: p["uart"].update({"colour": "red"}), "unknown field")
    case("a port with no way is caught", lambda p: p["ir"].pop("way"), "no 'way'")
    case("a way not in WAYS is caught", lambda p: p["ir"].update({"way": "sideways"}), "way")
    case("an unknown carry is caught", lambda p: p["uart"]["carries"].append("gossip"), "carries 'gossip'")
    case("names not count long are caught", lambda p: p["analog_in"]["names"].pop(), "7 names for a count of 8")
    case("a name given twice is caught", lambda p: p["analog_in"]["names"].__setitem__(1, "AD0"), "twice")
    case("a count of 0 is caught", lambda p: p["ir"].update({"count": 0}), "'count'")
    case("a baud not in its bauds is caught", lambda p: p["uart"].update({"baud": 19200}), "not one of its bauds")
    case("a baud of 0 is caught", lambda p: p["uart"].update({"baud": 0}), "'baud'")
    case("a pc not in PCS is caught", lambda p: p["program"].update({"pc": "carrier pigeon"}), "pc")
    case("built_in that isn't true or false is caught", lambda p: p["buzzer"].update({"built_in": "yes"}), "built_in")
    case("a label that isn't text is caught", lambda p: p["uart"].update({"label": 4}), "'label'")

    results += robots_ports()
    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())

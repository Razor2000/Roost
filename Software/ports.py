"""Ports: what a controller can be plugged into, and what each carries (proposal 0080, step A3).

A controller lists its **ports** (a robot's robot.json, "controller": {"ports": {...}}): one entry
per kind of port, saying which way it goes, what it carries and how the PC reaches it. Add-ons fill
ports by kind and count; a controller add-on brings ports of its own ("provides": {"ports": {...}}),
written exactly the same way. This file is the shared list of kinds and the check of one section;
no robot's files are read here.

    import ports
    ports.problems({"uart": {"way": "both", "carries": ["commands"], "baud": 4800}})   # [] if sound
    ports.count({"count": 8})                                                         # 8 (1 if left out)

**The port format** (proposal 0080, "The port format", shared with 0087):

- One entry per kind in KINDS, with a "count" (1 if left out) and "names" for its pins where the
  robot knows them (as many names as the count, all different). An add-on asks by kind and count
  and may name its pin ("pins", Software/addons.py).
- Built-in ports (the buzzer, the programming jack) say "built_in": true: listed for what they
  carry, never counted. The IR receiver is not built in: it is an add-on that fills "ir".
- The servo channels are the controller's own ("channels", by number) and the supply is the
  robot's own "power" section; neither is a port entry.

An entry's fields (FIELDS):

    label        what it is called on the board ("ERX/ETX", "LCD port")
    count        how many there are (a whole number, 1 or more; 1 if left out)
    names        its pins' names, count of them, all different ("AD0" ... "AD7")
    way          "in", "out" or "both" (WAYS), which way things go for the controller; always given
    carries      a list of what it can carry (CARRIES): programs, commands, readings, status
    built_in     true if it is always there and nothing plugs in
    pc           how the PC reaches it (PCS): a transport (serial, ble-nus, websocket), the
                 microphone (beeps), the camera (an LCD or LEDs, seen on film), the person, or a native tool.
                 What its bytes mean (the dialect) isn't the port's: each program says it (step A2e)
    bauds        the speeds it can be set to (a list of whole numbers above 0)
    baud         the speed it is set to (above 0; one of "bauds" when both are given)
    baud_from    where the speed comes from instead ("firmware"), text
    empty_until  what must be fitted before it carries anything ("a link add-on"), text

Standard library only.
"""

KINDS = ("servo", "analog_in", "digital_in", "i2c", "uart", "display", "ir", "buzzer",
         "program", "usb", "wifi", "ble")
CARRIES = ("programs", "commands", "readings", "status")
WAYS = ("in", "out", "both")
PCS = ("serial", "ble-nus", "websocket", "microphone", "camera", "the person", "native tool")
FIELDS = ("label", "count", "names", "way", "carries", "built_in", "pc", "bauds", "baud",
          "baud_from", "empty_until")


def _whole(v):
    """A whole number (a bool is not one)."""
    return isinstance(v, int) and not isinstance(v, bool)


def count(entry):
    """How many of a port kind an entry has (1 if "count" is left out)."""
    return entry.get("count", 1)


def problems(ports, where="ports"):
    """What is wrong with a section of ports ({kind: entry}); [] if it is sound."""
    if not isinstance(ports, dict):
        return [f"{where}: should be {{kind: entry}}"]
    out = []
    for kind, e in ports.items():
        w = f"{where}.{kind}"
        if kind not in KINDS:
            out.append(f"{w}: not a kind of port (one of {', '.join(KINDS)})")
        if not isinstance(e, dict):
            out.append(f"{w}: should be a dict")
            continue
        for k in e:
            if k not in FIELDS:
                out.append(f"{w}: unknown field '{k}'")
        if "way" not in e:
            out.append(f"{w}: no 'way' (one of {', '.join(WAYS)})")
        elif e["way"] not in WAYS:
            out.append(f"{w}: way '{e['way']}' is not one of {', '.join(WAYS)}")
        if "carries" in e:
            c = e["carries"]
            if not isinstance(c, list):
                out.append(f"{w}: 'carries' should be a list")
            else:
                for x in c:
                    if x not in CARRIES:
                        out.append(f"{w}: carries '{x}', not one of {', '.join(CARRIES)}")
        n = 1
        if "count" in e:
            if not _whole(e["count"]) or e["count"] < 1:
                out.append(f"{w}: 'count' should be a whole number of 1 or more")
            else:
                n = e["count"]
        if "names" in e:
            nm = e["names"]
            if not isinstance(nm, list) or not all(isinstance(x, str) for x in nm):
                out.append(f"{w}: 'names' should be a list of text")
            elif len(set(nm)) != len(nm):
                out.append(f"{w}: 'names' has a name twice")
            elif len(nm) != n:
                out.append(f"{w}: {len(nm)} names for a count of {n}")
        if "built_in" in e and not isinstance(e["built_in"], bool):
            out.append(f"{w}: 'built_in' should be true or false")
        if "pc" in e and e["pc"] not in PCS:
            out.append(f"{w}: pc '{e['pc']}' is not one of {', '.join(PCS)}")
        bauds_ok = False
        if "bauds" in e:
            b = e["bauds"]
            if not isinstance(b, list) or not all(_whole(x) and x > 0 for x in b):
                out.append(f"{w}: 'bauds' should be a list of whole numbers above 0")
            else:
                bauds_ok = True
        if "baud" in e:
            if not _whole(e["baud"]) or e["baud"] <= 0:
                out.append(f"{w}: 'baud' should be a whole number above 0")
            elif bauds_ok and e["baud"] not in e["bauds"]:
                out.append(f"{w}: baud {e['baud']} is not one of its bauds {e['bauds']}")
        for k in ("label", "baud_from", "empty_until"):
            if k in e and not isinstance(e[k], str):
                out.append(f"{w}: '{k}' should be text")
    return out

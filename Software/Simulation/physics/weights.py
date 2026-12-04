"""A variant's weights for the physics, worked out from its add-ons (proposal 0091, step 4a).

    import weights
    weights.weights(rb, "current")   # [(link, kg, point or None)]: what to add (negative: take off) against the model
    weights.absent(rb, "gyros-head") # the links that aren't there at all (an add-on with its own link, taken off)
    weights.validity(rb, "current", move)   # {"valid", "why", "warn"}: can the variant do this library move (step 4b)

The robot's model (its URDF) weighs what it weighs: robot.json "model_includes" lists the add-ons
already in it (the RoboNova's: the left grip, the dart launcher, the four as-found sensors), at their
default settings. A variant's weights are its fitted add-ons' weights less those, summed by (link,
point), zeros dropped. Where an add-on's weight sits: its own impact "at" ({"link", "point"}), else at
its mount: robot.json "mounts_at" ({mount: {"link", "point"?}}), the "at" being only
{"above_mount": [x, y, z]} for an offset above the mount's point. A per-item weight (mounts_each) sits at
each item's mount, an add-on's "once" weight at its first mount. An add-on with weight and no place
is an error, naming it (ValueError). Nothing reads the weights yet (step 4c switches the physics to it).

A move (a library entry) says what it needs and which floor contacts it uses: "needs" is a list of what
an add-on gives ("launches", "hip_yaw"), or at a mount ({"gives": "grip", "mount": "hand_l"}); "contacts" are
back, front, hands, roll. validity() says a move is not valid when no fitted add-on gives a need, or a
fitted add-on "blocks" one of its contacts; it warns when a fitted add-on "presses" a contact, or
"recentred_by_moves" and the move sets one of its channels.
Standard library only.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import addons   # noqa: E402  (Software/addons.py)


def _place(rb, a, mount, offset=None):
    """(link, point or None) of a mount of this robot, with an offset above its point."""
    at = rb.data.get("mounts_at", {}).get(mount)
    if not at:
        raise ValueError(f"{rb.name}: add-on {a.get('id', '?')} sits at the mount {mount!r}, "
                         f"which its robot.json mounts_at doesn't place")
    point = at.get("point")
    if offset:
        point = [round(p + o, 6) for p, o in zip(point or [0, 0, 0], offset)]
    return at["link"], (tuple(point) if point else None)


def entries(rb, a, s):
    """One add-on's weight: [(link, kg, point or None)] (as many as places it sits in; [] if it weighs nothing)."""
    i = addons.impact(a, s, rb.data.get("kind"))
    im, at = a.get("impact", {}), a.get("impact", {}).get("at") or {}
    total = i["mass_g"]
    if not total:
        return []
    who = a.get("id", "?")
    if "link" in at:
        return [(at["link"], total / 1000, tuple(at["point"]) if at.get("point") else None)]
    offset = at.get("above_mount")
    out, rest = [], total
    items = (s.get(im["per"], []) or []) if im.get("per") else []
    for item in items:                                 # a weight at each item's own mount (mounts_each)
        for field, table in im.get("mounts_each", {}).items():
            mounts = (table.get(str(item.get(field))) or {}) if isinstance(item, dict) else {}
            if mounts and im.get("mass_g"):
                link, point = _place(rb, a, next(iter(mounts)), offset)
                out.append((link, im["mass_g"] / 1000, point))
                rest -= im["mass_g"]
                break
    if rest:
        once = im.get("once", {}).get("mounts") or {}
        mounts = once if (out and once) else i["mounts"]
        if not mounts:
            raise ValueError(f"{rb.name}: add-on {who} weighs {rest} g and has no \"at\" and no mount to sit at")
        link, point = _place(rb, a, next(iter(mounts)), offset)
        out.append((link, rest / 1000, point))
    return out


def _sum(rows):
    """Rows summed by (link, point), zeros dropped, in the order first met."""
    acc = {}
    for link, kg, point in rows:
        key = (link, tuple(point) if point else None)
        acc[key] = acc.get(key, 0) + kg
    return [(link, round(kg, 9), point) for (link, point), kg in acc.items() if abs(kg) > 1e-9]


def _included(rb):
    """The add-ons the robot's model already weighs (robot.json model_includes), [(add-on, settings)]: an entry is
    an add-on's id (as its default settings have it) or {"addon": id, "settings": {...}} (the RoboNova's model has a
    grip on each hand; the add-on's default is the left one)."""
    known = rb.addons()
    out = []
    for i in rb.data.get("model_includes", []):
        aid, own = (i.get("addon"), i.get("settings") or {}) if isinstance(i, dict) else (i, {})
        out.append((known[aid], addons.settings(known[aid], own)))
    return out


def weights(rb, variant=None):
    """What a variant weighs against its robot's model: [(link, kg, point or None)], a negative
    kg for what the model has and the variant doesn't."""
    rows = []
    for a, s in rb.fitted(variant):
        rows += entries(rb, a, s)
    for a, s in _included(rb):
        rows += [(link, -kg, point) for link, kg, point in entries(rb, a, s)]
    return _sum(rows)


def absent(rb, variant=None):
    """The links that aren't there in this variant: those of a model-included add-on with its own
    link ("own_link": true) that the variant doesn't fit (the dart launcher's)."""
    fitted = {a.get("id") for a, _ in rb.fitted(variant)}
    out = []
    for a, s in _included(rb):
        im = a.get("impact", {})
        if a.get("id") not in fitted and im.get("own_link"):
            out += [link for link, _, _ in entries(rb, a, s) if link not in out]
    return tuple(out)


def _word(need):
    """A need as words: 'launches', or 'grip at hand_l'."""
    return f"{need['gives']} at {need['mount']}" if isinstance(need, dict) and need.get("mount") else (
        need["gives"] if isinstance(need, dict) else need)


def validity_of(rb, fitted, move):
    """validity() for a list of fitted add-ons [(add-on, settings)] (a variant's, or one made up)."""
    kind = rb.data.get("kind")
    have = [(a, s, addons.impact(a, s, kind)) for a, s in fitted]
    why, warn = [], []
    for need in move.get("needs", []):
        word = need["gives"] if isinstance(need, dict) else need
        mount = need.get("mount") if isinstance(need, dict) else None
        if not any(word in im["gives"] and (not mount or mount in im["mounts"]) for _, _, im in have):
            why.append(f"needs: {_word(need)}")
    ordered = sorted(have, key=lambda h: h[0].get("id", ""))
    contacts = move.get("contacts", [])
    why += [f"{a.get('name', a.get('id', '?'))} is in the way ({c})" for a, _, im in ordered
            for c in contacts if c in im["blocks"]]
    warn += [im["presses"][c] for a, _, im in ordered for c in contacts if c in im["presses"]]
    for a, _, im in ordered:
        if a.get("impact", {}).get("recentred_by_moves") and any(
                f["servos"][c] is not None for f in move.get("frames", []) for c in im["channels"]):
            warn.append(f"re-centres: {a.get('name', a.get('id', '?'))}")
    return {"valid": not why, "why": why, "warn": warn}


def validity(rb, variant, move):
    """Can a variant do a library move: {"valid", "why", "warn"} (see the top). The move is a library
    entry: "needs", "contacts" and "frames" (each with "servos")."""
    return validity_of(rb, rb.fitted(variant), move)

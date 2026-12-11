"""What decides one cell of the physics results (one move on one variant of a robot): its fingerprint.

matrix.py saves each cell's fingerprint in results.json; the Control Room's freshness check
(Software/Mapping/freshness.py) works it out again to tell which cells are out of date. No
MuJoCo needed here, so the check works without it.

A cell depends on the physics code (physics.py), the robot's settings, model, meshes and joint
map (the robot.json sections physics.py reads, ROBOT_SECTIONS below; the URDF, its meshes,
joint_map.csv), the balance check physics.py borrows from the robot, and the move itself: its frames,
whether it's a floor move, how it starts and ends, and whether it's valid for that variant. And on the
variant: its add-on list (its variant.json, Decision 0044: only that variant's cells) and its weights, worked
out from its add-ons (weights.py: so a change to an add-on's mass, place or what it takes makes them stale). A move's
notes, status or the programs that use it don't count, and nor does any part of robot.json the
physics doesn't read (its warnings, programming settings, notes: Decision 0031).
"""

import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))   # Software/
import fingerprint   # noqa: E402  (a file's content without its comments)
import robots        # noqa: E402  (robots.ROOT: names are saved relative to the repository)
import kinds         # noqa: E402  (Software/kinds.py: each kind's physics engine, proposal 0119)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weights       # noqa: E402  (a variant's weights from its add-ons, proposal 0091)
PHYSICS = os.path.join(HERE, "physics.py")
FLIGHT = os.path.join(HERE, "flight.py")
MOVE_KEYS = ("name", "frames", "floor", "start", "end", "targets", "steps", "carries")   # a flight's targets, a drive's steps, an arm's payload
# The robot.json sections physics.py's use_robot() reads (besides "paths", which only say where the
# other files are: those files are fingerprinted themselves). If physics.py starts reading another
# section, add it here, or its results won't go out of date when it changes: test_physics.py
# checks that use_robot() reads nothing else.
ROBOT_SECTIONS = ("standard_pose", "servo", "physics", "electrics")
# A flying robot's (robot.json paths.flights: flight.py, proposal 0083): its flights are its moves, and flight.py
# reads these sections (with its drawing, for where its motors are).
FLIGHT_SECTIONS = ("physics", "electrics", "flight_limits")   # its thrust is its drawing's (body.json, Decision 0057)
# A wheeled robot's (robot.json paths.drives: drive.py, proposal 0084): its drives are its moves; drive.py reads
# these sections, its drawing (where its wheels are) and its mapper's profile (the verdict's circle and stop).
DRIVE = os.path.join(HERE, "drive.py")
DRIVE_SECTIONS = ("physics",)                    # its drive's numbers are its drawing's (body.json, Decision 0057)
# An arm's (robot.json paths.arm_moves with a model: arm_physics.py, proposal 0085): its moves as they are (the arm
# engine's, read through ../../Arm/arm_moves.py for where each starts); arm_physics.py reads these sections.
ARM = os.path.join(HERE, "arm_physics.py")
ARM_ENGINE = os.path.normpath(os.path.join(HERE, "..", "..", "Arm", "arm_moves.py"))
ARM_SECTIONS = ("arm", "controller", "physics")   # its margin, its G-code (feed), its servos
# The mapper's moves, measured (measure.py, proposal 0089): every robot with a profile also depends on it (each
# move's "physics" field) and on measure.py.
MEASURE = os.path.join(HERE, "measure.py")


def engine(rb):
    """The physics module its kind's moves are checked by (Software/kinds.json "engine"): physics, flight, drive or
    arm_physics. A kind not in the file is a ValueError."""
    return kinds.get(rb.data.get("kind", ""))["engine"]


def flying(rb):
    """Is this a flying robot (its kind's engine is flight.py, and it has flights to fly)?"""
    return engine(rb) == "flight" and rb.has("flights")


def driving(rb):
    """Is this a wheeled robot (its kind's engine is drive.py, and it has drives to drive)?"""
    return engine(rb) == "drive" and rb.has("drives")


def arming(rb):
    """Is this an arm with a model (its kind's engine is arm_physics.py, and it has arm moves and a model)?"""
    return (engine(rb) == "arm_physics" and rb.has("arm_moves") and "arm" in rb.data
            and "gcode" in (rb.data.get("controller") or {}) and rb.has("urdf"))


def checks_hash(rb, field):
    """A walker's measured mapper move's fingerprint: the library moves it ran (its "physics" field: a name or names),
    as they are now (MOVE_KEYS), so a rebuilt library makes its measurements out of date (proposal 0089, 0098). None
    for a car's or a quadcopter's (their drive steps and flight targets are in the profile, fingerprinted already)."""
    if not rb.has("library") or flying(rb) or driving(rb) or not isinstance(field, (str, list)):
        return None
    import jsonc     # noqa: E402  (Software/jsonc.py)
    lib = {m["name"]: m for m in jsonc.load(rb.path("library"))["moves"]}
    names = [field] if isinstance(field, str) else list(field)
    part = [{k: lib.get(n, {}).get(k) for k in MOVE_KEYS} for n in names]
    return hashlib.sha256(json.dumps(part, sort_keys=True).encode()).hexdigest()[:16]


def moves(rb):
    """What the move check runs for this robot: its library's moves, a flying robot's flights or a wheeled one's drives."""
    import jsonc     # noqa: E402  (Software/jsonc.py)
    if flying(rb):
        return jsonc.load(rb.path("flights"))["flights"]
    if driving(rb):
        return jsonc.load(rb.path("drives"))["drives"]
    if arming(rb):
        return jsonc.load(rb.path("arm_moves"))["moves"]
    return jsonc.load(rb.path("library"))["moves"]
_hashes: dict = {}


def file_hash(path):
    """A file's fingerprint, without its comments (Software/fingerprint.py: rewording a comment
    doesn't make the physics results out of date); worked out again only when it changes."""
    st = os.stat(path)
    key = (os.path.abspath(path), st.st_mtime_ns, st.st_size)
    if key not in _hashes:
        _hashes[key] = hashlib.sha256(fingerprint.content(path)).hexdigest()[:16]
    return _hashes[key]


def section_hash(path, key):
    """One section of a JSON file's fingerprint (Software/fingerprint.py), worked out again only
    when the file changes."""
    st = os.stat(path)
    k = (os.path.abspath(path), key, st.st_mtime_ns, st.st_size)
    if k not in _hashes:
        _hashes[k] = hashlib.sha256(fingerprint.section(path, key)).hexdigest()[:16]
    return _hashes[k]


def common_files(rb):
    """The files every cell of this robot depends on, the model's meshes included (robot.json
    isn't one: only the sections the physics reads count, made_from() below)."""
    urdf = rb.path("urdf")
    if flying(rb):
        files = [FLIGHT, urdf, rb.path("body")]
    elif driving(rb):
        files = [DRIVE, urdf, rb.path("body")]            # its profile too (below): the verdict's circle and stop
    elif arming(rb):
        files = [ARM, ARM_ENGINE, urdf, rb.path("body")]
    else:
        files = [PHYSICS, urdf, rb.path("joint_map")]
        files += [rb.path("balance_check")] if rb.has("balance_check") else []
    if rb.has("profile"):
        files += [MEASURE, rb.path("profile")]
    with open(urdf, encoding="utf-8") as f:
        meshes = sorted(set(re.findall(r'filename="([^"]+)"', f.read())))
    here = os.path.dirname(urdf)
    return files + [os.path.normpath(os.path.join(here, m)) for m in meshes if os.path.isfile(os.path.join(here, m))]


def made_from(rb):
    """Each of those files with its fingerprint, relative to the repository (saved with the results),
    and each robot.json section the physics reads, named "<robot>/robot.json#<section>"."""
    root = robots.ROOT
    out = {os.path.relpath(f, root).replace(os.sep, "/"): file_hash(f) for f in common_files(rb)}
    manifest = os.path.join(rb.dir, "robot.json")
    rel = os.path.relpath(manifest, root).replace(os.sep, "/")
    for key in (FLIGHT_SECTIONS if flying(rb) else DRIVE_SECTIONS if driving(rb) else ARM_SECTIONS if arming(rb)
                else ROBOT_SECTIONS):
        out[fingerprint.section_name(rel, key)] = section_hash(manifest, key)
    for name in _stand_names(rb):                       # the variants' add-ons (Decision 0044)
        file, key = fingerprint.split(name)
        out[name] = section_hash(os.path.join(root, file), key)
    return out


def _stand_names(rb, variant=None):
    """The add-on lists of the robot's variants (or the one), as fingerprint names (robots.Robot.addon_sections)."""
    return rb.addon_sections(variant=variant)


def common_hash(rb):
    """What every cell of this robot depends on: made_from() without the variants' add-ons, which
    count only for that variant's cells (stands())."""
    stand = set(_stand_names(rb))                       # each variant's variant.json#addons (proposal 0115)
    common = {k: v for k, v in made_from(rb).items() if k not in stand}
    return hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()[:16]


def stands(rb, variant):
    """A variant's share of a cell's fingerprint: its add-on list (so changing it makes its cells out of
    date, Decision 0044, though the physics doesn't read it) and its weights worked out from its
    add-ons (weights.weights and weights.absent)."""
    root = robots.ROOT
    parts = {n: section_hash(os.path.join(root, fingerprint.split(n)[0]), fingerprint.split(n)[1])
             for n in _stand_names(rb, variant)}
    parts["weights"] = [[l, round(kg, 9), list(p) if p else None] for l, kg, p in weights.weights(rb, variant)]
    parts["absent"] = list(weights.absent(rb, variant))
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def valid(rb, move, variant):
    """Can this variant do this library move (weights.validity: what the move needs, what is in the way),
    worked out now from its add-ons, so a variant the library's "variants" doesn't list yet has it too."""
    return weights.validity(rb, variant, move)["valid"]


def cell(common, move, variant, stood="", valid=True):
    """One cell's fingerprint: common_hash(rb), the move's library entry, whether the variant can do it
    (valid(rb, move, variant)), a variant's id and what it stands for (stands(rb, variant))."""
    part = {k: move.get(k) for k in MOVE_KEYS}
    part["valid"] = valid
    h = hashlib.sha256(common.encode())
    h.update(json.dumps([part, variant] + ([stood] if stood else []), sort_keys=True).encode())
    return h.hexdigest()[:16]

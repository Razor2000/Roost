"""What a file *means*, for fingerprints: its content with the comments taken out.

Saved results (the simulation experiments, the physics runs, the player's data) each record a
fingerprint (a hash) of the code and data they were made from; when a fingerprint no longer
matches, the result is out of date and has to be run again (Software/Mapping/freshness.py).

This project is meant to teach, so its code and its hand-edited JSON are full of comments
(Development/Coding-Standards.md, Decision 0029). Rewording a comment changes nothing a
simulation does, so it shouldn't make thousands of runs out of date. This module gives each file's
fingerprint input with the comments removed:

- **Python (.py):** the program's syntax tree (Python's own `ast` module), with docstrings
  removed. Comments, blank lines, docstrings and layout don't count; any change to the code does.
- **JSON (.json):** the data itself (Software/jsonc.py reads it, comments and all), written out
  again in one fixed way. Comments and layout don't count; any value does, and so does the
  order of keys (the order a profile lists its moves can decide which one wins a tie).
- **Anything else** (URDF, CSV, roboBASIC, meshes): the bytes, with Windows line ends made Unix
  ones, so a checkout's line endings don't count.
- **One section of a JSON file** (section(), named()): a result that reads only some of a robot's
  robot.json saves a fingerprint for each section it reads, as "robot.json#servo", so editing a
  section it doesn't read marks nothing out of date (Decision 0031).

    import fingerprint
    fingerprint.content("Software/Mapping/rnmap/sim.py")   # bytes to hash

The syntax tree is printed by the Python running it, and a new Python version may print it a
little differently: results would then show as out of date once. The project pins its Python
(3.13, pyproject.toml) so that only happens on purpose. Standard library only.
"""

import ast
import json

import jsonc


def _drop_docstrings(tree: ast.AST) -> ast.AST:
    """Remove the docstring (a string on its own as the first statement) of the module and of
    every class and function: it's documentation, not code."""
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body
                and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            node.body = body[1:] or [ast.Pass()]       # a body can't be empty: a docstring-only function becomes `pass`
    return tree


def meaning(name: str, raw: bytes) -> bytes:
    """The part of a file's content that matters, given its name (for its type) and its bytes."""
    data = raw.replace(b"\r\n", b"\n")
    try:
        if name.endswith(".py"):
            # ast.dump without line numbers: moving code down a line (adding a comment above it) doesn't count
            return ast.dump(_drop_docstrings(ast.parse(data.decode("utf-8")))).encode()
        if name.endswith(".json"):
            return json.dumps(jsonc.loads(data.decode("utf-8-sig")), separators=(",", ":"),
                              ensure_ascii=False).encode()
    except (SyntaxError, ValueError, UnicodeDecodeError):
        pass                                           # a file that doesn't parse: its bytes, so it still counts
    return data


def content(path: str) -> bytes:
    """A file's fingerprint input: meaning() of what's in it."""
    with open(path, "rb") as f:
        return meaning(path, f.read())


# ---------------------------------------------------------------- one section of a JSON file
# A robot's robot.json holds many settings, and most results read only a few of them (the physics
# reads "servo", "physics", "standard_pose" and "electrics"; nothing reads "warnings" or a note).
# So a result fingerprints only the sections it reads (Decision 0031), each saved under a name of
# its own, "<file>#<section>" ("Humanoid/RoboNova1/robot.json#servo"), so the freshness check can
# say which section changed.

SECTION = "#"   # between a file's name and a section's, in a fingerprint's name


def section_name(file: str, key: str) -> str:
    """The name a section's fingerprint is saved under: "robot.json#servo"."""
    return f"{file}{SECTION}{key}"


def split(name: str) -> tuple:
    """("robot.json", "servo") from "robot.json#servo"; (name, None) for a whole file."""
    file, _, key = name.partition(SECTION)
    return file, key or None


def section(path: str, key: str) -> bytes:
    """A section's fingerprint input: that one value of a JSON file, written out in one fixed way
    (comments and layout don't count). The key is a top-level name ("servo"), or a dotted path to
    one further in ("controller.ports"); a variant's add-ons are its variant.json's "addons" (Decision 0044, proposal 0115). A section that
    isn't there is `null`, so adding it later counts as a change."""
    with open(path, "rb") as f:
        data = jsonc.loads(f.read().decode("utf-8-sig"))
    for part in key.split("."):
        data = data.get(part) if isinstance(data, dict) else None
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()


def named(path: str) -> bytes:
    """The fingerprint input for a saved name: a section ("robot.json#servo") or a whole file."""
    file, key = split(path)
    return section(file, key) if key else content(file)

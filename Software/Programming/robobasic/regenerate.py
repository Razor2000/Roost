"""The shared part of every roboBASIC robot's program maker (proposal 0119 part F): which programs each variant's
folder holds, the plain Get-It-Working.bas made from the robot's own files, and writing the made programs (CRLF,
latin-1, like every .bas file) in place or into a folder for the checks. A robot's own regenerate_all.py (robot.json
"programming": "regenerate") keeps only what's its own: its templates, its listings, its rules, and calls these.

    import regenerate
    regenerate.for_variants(rb)                     # {variant: [program names]}
    regenerate.probe_program(rb, made_by)           # (Get-It-Working.bas's text, what it was made from)
    regenerate.regenerate(rb, make_program, out_dir=None, changed=CHANGED)   # [(written path, where it lives)]
    regenerate.main(its_regenerate, changed=CHANGED)                          # its command line

Standard library only.
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))   # Software/
sys.path.insert(0, HERE)
import addons   # noqa: E402  (Software/addons.py: a robot's add-ons, and the channels they keep out)
import probe    # noqa: E402  (Get-It-Working.bas's maker)


def for_variants(rb):
    """{variant: [program names]}: what each variant's folder holds (robot.json "programming": "for_variants": "every"
    variant's, then "talks_back" for one that talks back, or "no_link" for one that doesn't)."""
    rule = rb.data["programming"]["for_variants"]
    return {v: list(rule.get("every", [])) + list(rule.get("talks_back" if rb.talks_back(v)[0] else "no_link", []))
            for v in rb.variants()}


def probe_program(rb, made_by):
    """Get-It-Working.bas with nothing of a robot's own but its files: its servo directions (robot.json
    "programming": "dirs") and the channels its add-ons keep out ("never_grouped"). (text, what it was made from)."""
    never = addons.never_grouped(addons.in_folder(os.path.join(rb.dir, "Addons")))
    return probe.text(never=never, dirs=probe.dirs_of(rb.data), made_by=made_by), "probe.py, with its robot.json's servo directions"


def crlf(text):
    """A made program's bytes: CRLF line ends, latin-1, like every .bas file."""
    return text.replace("\n", "\r\n").encode("latin-1")


def write(files, out_dir=None, changed=None):
    """Write [(path under the programs' folder or a listing's name, where it lives, text)]: into out_dir, else in
    place, only where its bytes changed (each one written added to changed). Returns [(written path, where it lives)]."""
    made = []
    for rel, home, text in files:
        data = crlf(text)
        if out_dir:
            out = os.path.join(out_dir, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)
            made.append((out, home))
        else:
            if not os.path.isfile(home) or open(home, "rb").read() != data:
                os.makedirs(os.path.dirname(home), exist_ok=True)
                with open(home, "wb") as f:
                    f.write(data)
                if changed is not None:
                    changed.append(home)
            made.append((home, home))
    return made


def regenerate(rb, make_program, out_dir=None, changed=None, listings=(), once=lambda name: False):
    """Every program each variant's folder holds, made by make_program(name, variant, rb) and written (write()).
    listings: [(name, where it lives, text)] kept with the sources, written first; once(name): True for a program
    the same for every variant (made once). A program that can't be made stops it, saying why."""
    programs_dir = os.path.join(rb.dir, rb.data["programming"]["programs"])
    files, same = list(listings), {}
    for v, names in for_variants(rb).items():
        for name in names:
            try:
                if once(name):
                    if name not in same:
                        same[name] = make_program(name, v, rb)[0]
                    text = same[name]
                else:
                    text = make_program(name, v, rb)[0]
            except ValueError as e:
                sys.exit(f"FAILED: {e}")
            files.append((os.path.join(v, name + ".bas"), os.path.join(programs_dir, v, name + ".bas"), text))
    return write(files, out_dir, changed)


def main(its_regenerate, changed, root):
    """A robot's command line: in place (printing what changed, relative to root, its folder), or --out-dir D."""
    out_dir = sys.argv[sys.argv.index("--out-dir") + 1] if "--out-dir" in sys.argv else None
    with tempfile.TemporaryDirectory():
        made = its_regenerate(out_dir)
    for path in ([p for p, _ in made] if out_dir else changed):
        print("wrote", path if out_dir else os.path.relpath(path, root))
    if not out_dir:
        print(f"{len(made)} programs, {len(changed)} changed")
    return made

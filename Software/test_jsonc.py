#!/usr/bin/env python3
"""Test the project's handling of comments (Decision 0029):
- the JSON-with-comments readers, Software/jsonc.py (Python) and its twin
  Software/Control-Room/js/jsonc.js (JavaScript, run by Node.js if it's installed). Both get the
  same tricky cases and must give the same answers, since the PC and the browser read the same files;
- Software/fingerprint.py: a comment or docstring never makes saved results out of date, while a
  real change to the code or data always does.

    python Software/test_jsonc.py
"""

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jsonc         # noqa: E402
import fingerprint   # noqa: E402

# (what it tests, the text, what it should read as; None: it should be refused)
CASES = [
    ("plain JSON is unchanged", '{"a": 1, "b": [true, null]}', {"a": 1, "b": [True, None]}),
    ("a whole-line comment", '{\n  // the step\n  "step_cm": 4.5\n}', {"step_cm": 4.5}),
    ("a comment after a value", '{"port": "COM5"   // the Bluetooth module\n}', {"port": "COM5"}),
    ("// inside a string is text, not a comment", '{"url": "https://example.com"}', {"url": "https://example.com"}),
    ("an escaped quote doesn't end the string", '{"say": "a \\"quoted // word\\""} // end', {"say": 'a "quoted // word"'}),
    ("a block comment", '{/* several\n lines */ "a": 1}', {"a": 1}),
    ("/* inside a string is text", '{"glob": "*/x/*"}', {"glob": "*/x/*"}),
    ("an unclosed block comment is refused", '{"a": 1 /* oops', None),
    ("trailing commas are still refused (JSON, not JSON5)", '{"a": 1,}', None),
]


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    return bool(ok)


def py_reads(text):
    try:
        return jsonc.loads(text)
    except ValueError:
        return None


def js_reads():
    """Every case through jsonc.js in Node.js: a list of answers (None if refused), or None without Node."""
    node = shutil.which("node") or shutil.which("node.exe")
    if not node:
        return None
    url = "file:///" + os.path.join(HERE, "Control-Room", "js", "jsonc.js").replace("\\", "/").lstrip("/")
    script = (f'import {{ parseJsonc }} from "{url}";\n'
              "const cases = JSON.parse(process.argv[1]);\n"
              "console.log(JSON.stringify(cases.map(t => { try { return parseJsonc(t); } catch (e) { return null; } })));")
    r = subprocess.run([node, "--input-type=module", "-e", script, json.dumps([c[1] for c in CASES])],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return json.loads(r.stdout)


def fingerprint_checks():
    """Comments don't change a file's fingerprint input; code and values do."""
    m = fingerprint.meaning
    code = b"def step(d):\n    return d * 2\n"
    commented = (b'"""How far a step goes."""\n# a comment\n\ndef step(d):\n'
                 b'    """Twice the distance."""\n    return d * 2   # doubled\n')
    data = b'{"step_cm": 4.5, "turn_deg": 30}'
    data_commented = b'{\n  // measured 2009\n  "step_cm": 4.5,\n  "turn_deg": 30   /* about */\n}'
    return [
        check("fingerprint: comments and docstrings in Python don't count", m("a.py", code) == m("a.py", commented)),
        check("fingerprint: a change to the code does", m("a.py", code) != m("a.py", code.replace(b"2", b"3"))),
        check("fingerprint: comments and layout in JSON don't count", m("a.json", data) == m("a.json", data_commented)),
        check("fingerprint: a changed value does", m("a.json", data) != m("a.json", data.replace(b"4.5", b"4.6"))),
        check("fingerprint: the order of keys does", m("a.json", data) != m("a.json", b'{"turn_deg": 30, "step_cm": 4.5}')),
        check("fingerprint: Windows line ends don't count (other files)", m("a.bas", b"A\r\nB") == m("a.bas", b"A\nB")),
    ]


def main():
    r = []
    for name, text, want in CASES:
        got = py_reads(text)
        r.append(check("Python: " + name, got == want, f"read {got!r}"))
    r.append(check("line numbers are kept (comments become spaces)",
                   jsonc.strip_comments('{ // x\n"a": 1}').count("\n") == 1 and len(jsonc.strip_comments("// abc")) == 6))
    r.append(check("has_comments", jsonc.has_comments('{"a": 1} // x') and not jsonc.has_comments('{"u": "a//b"}')))
    r += fingerprint_checks()
    js = js_reads()
    if js is None:
        print("SKIP  JavaScript: needs Node.js")
    else:
        for (name, _, want), got in zip(CASES, js, strict=True):
            r.append(check("JavaScript: " + name, got == want, f"read {got!r}"))
    print(f"\n{sum(r)} of {len(r)} passed")
    sys.exit(0 if all(r) else 1)


if __name__ == "__main__":
    main()

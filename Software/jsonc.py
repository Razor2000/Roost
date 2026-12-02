"""Read JSON files that have comments in them ("JSON with comments", JSONC).

Plain JSON allows no comments. This project is meant to teach, so the JSON files that people
edit by hand (robot profiles, arenas, stages, moves, settings) can explain themselves with
`//` comments, the same way VS Code's own settings files do:

    {
      // How far one step goes, measured on the robot (2009).
      "step_cm": 4.5,
      "port": "COM5"    // a comment can also follow a value
    }

This module removes the comments and hands the rest to Python's own `json` module, so
everything else about the file is ordinary JSON. Use it wherever the project reads a JSON file:

    import jsonc
    data = jsonc.load("Software/Mapping/fits.json")    # a path, like json.load(open(...))
    data = jsonc.loads(text)                              # text you already have

How it works (worth reading if you've never written a parser): it walks the text one character
at a time, remembering whether it's inside a string. Inside a string, `//` is just two
characters (think of "https://example.com"), so it's kept. Outside one, `//` starts a comment
that runs to the end of the line, and `/* ... */` is a block comment; both are replaced with
spaces, so line and column numbers in any error message still point at the right place.

Rules (Development/Coding-Standards.md, section 6, and Decision 0029):
- Comments only in files people edit. A file a program writes (results, moves.json, the
  records the Control Room saves) is plain JSON: writing it again would lose the comments.
- Nothing else beyond JSON: no trailing commas, no single quotes.

The same rules in JavaScript: Software/Control-Room/js/jsonc.js. Standard library only.
"""

import json


def strip_comments(text: str) -> str:
    """The text with every comment replaced by spaces (newlines are kept)."""
    out = []                       # the characters we keep, joined at the end (faster than adding strings)
    i, n = 0, len(text)
    in_string = False              # are we between a pair of double quotes?
    while i < n:
        c = text[i]
        if in_string:
            out.append(c)
            if c == "\\" and i + 1 < n:          # a backslash escapes the next character: \" doesn't end the string
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_string = False
            i += 1
            continue
        if c == '"':
            in_string = True
            out.append(c)
            i += 1
        elif text.startswith("//", i):          # a line comment: skip to the end of the line
            end = text.find("\n", i)
            end = n if end == -1 else end
            out.append(" " * (end - i))
            i = end
        elif text.startswith("/*", i):          # a block comment: skip to */, keeping its newlines
            end = text.find("*/", i + 2)
            if end == -1:
                raise ValueError("a /* comment is never closed with */")
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:end + 2]))
            i = end + 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def loads(text: str):
    """Like json.loads, but comments are allowed."""
    return json.loads(strip_comments(text))


def load(path: str):
    """Read a JSON file (UTF-8; a byte-order mark is tolerated), comments allowed."""
    with open(path, encoding="utf-8-sig") as f:
        return loads(f.read())


def has_comments(text: str) -> bool:
    """True if the text has any comment in it (check_all.py uses this: generated files must not)."""
    return strip_comments(text) != text

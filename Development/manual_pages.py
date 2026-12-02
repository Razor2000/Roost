#!/usr/bin/env python3
"""Turn a scanned manual (a PDF with no text in it) into page images and searchable text.

    .venv/Scripts/python.exe Development/manual_pages.py <manual.pdf> [<manual.pdf> ...]

Next to each PDF it writes a folder `<name>.pages/` with one image per PDF page (`p001.png`, ...),
the text Tesseract reads off it (`p001.txt`, ...), and `all.txt`, every page's text in order under
`=== PDF page N ===` lines, for searching. Pages already done are skipped, so it can be run again.
Manuals are other people's files, so their PDFs and these folders stay in the robot's `Third-Party/`
(kept out of git). OCR makes mistakes: check a number against the page image before relying on it.

Needs the `manuals` dependency group (PyMuPDF: `uv sync --all-groups`) and Tesseract OCR
(Windows: `winget install UB-Mannheim.TesseractOCR`; macOS: `brew install tesseract`;
Linux: `apt install tesseract-ocr`), found on the PATH, at `TESSERACT`, or where its Windows
installer puts it.
"""

import os
import shutil
import subprocess
import sys

DPI = 200   # sharp enough for Tesseract on these scans, small enough to open one page at a time


def tesseract():
    """Where the tesseract program is, or None."""
    for found in (os.environ.get("TESSERACT"), shutil.which("tesseract"),
                  os.path.join(os.environ.get("PROGRAMFILES", ""), "Tesseract-OCR", "tesseract.exe")):
        if found and os.path.isfile(found):
            return found
    return None


def convert(pdf, tess):
    """Write pdf's page images and text; return how many pages it has."""
    import pymupdf   # the `manuals` group; imported here so --help works without it

    out = os.path.splitext(pdf)[0] + ".pages"
    os.makedirs(out, exist_ok=True)
    texts = []
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc, start=1):
            png, txt = (os.path.join(out, f"p{i:03d}.{ext}") for ext in ("png", "txt"))
            if not os.path.isfile(png):
                page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY).save(png)
            if not os.path.isfile(txt):
                read = subprocess.run([tess, png, "stdout", "-l", "eng"], capture_output=True,
                                      text=True, encoding="utf-8", errors="replace", check=True)
                with open(txt, "w", encoding="utf-8", newline="\n") as f:
                    f.write(read.stdout)
            with open(txt, encoding="utf-8") as f:
                texts.append(f"=== PDF page {i} ===\n{f.read().strip()}\n")
            print(f"\r{os.path.basename(pdf)}: page {i} of {len(doc)}", end="", flush=True)
        n = len(doc)
    with open(os.path.join(out, "all.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(texts))
    print()
    return n


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    tess = tesseract()
    if tess is None:
        print("Tesseract OCR isn't installed (see --help).", file=sys.stderr)
        return 1
    for pdf in argv:
        if not os.path.isfile(pdf):
            print(f"No such file: {pdf}", file=sys.stderr)
            return 1
        convert(pdf, tess)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

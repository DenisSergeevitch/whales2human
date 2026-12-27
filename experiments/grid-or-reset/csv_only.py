"""Run one script here on the two CSV files, without the May 2018 worksheets.

usage: python -I csv_only.py SCRIPT EXPECTED DATA [ARCHIVE]

Compares the output with EXPECTED after removing its May lines and stops on
any difference. The closing certificate line of check.py covers fewer panels
without May, so it is printed instead of compared. The CSV digests in ../duet/inputs.tsv are still checked.
"""

import contextlib
import io
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

here = Path(__file__).resolve().parent
load = runpy.run_path
SUMMARY = " certificates: "


def without_may(path, *args, **kwargs):
    ns = load(path, *args, **kwargs)
    source = Path(path).resolve()
    if source.parent.name != "duet":
        return ns
    scope = ns["data" if source.name == "duet.py" else "run"].__globals__
    if source.name == "duet.py":
        read = scope["data"]

        class Manifest(type(source)):
            def read_text(self, *a, **k):
                text = super().read_text(*a, **k)
                rows = text.splitlines(keepends=True)
                return "".join(r for r in rows if r.split("\t")[1].endswith(".csv"))

        def csv_panels(root):
            panels = read(root)
            if panels.pop("may"):
                raise ValueError("May rows without worksheets")
            return panels

        # Only duet.verified reads a manifest through this name.
        scope["Path"] = Manifest
        ns["data"] = csv_panels
    elif source.name == "check.py":
        blank = SimpleNamespace(nrows=0)
        book = SimpleNamespace(sheets=lambda: [blank])
        scope["xlrd"] = SimpleNamespace(open_workbook=lambda _: book)
    return ns


def drop_may(text):
    kept = []
    skip = False
    for line in text.splitlines():
        if line == "--- may" or line.startswith("--- may "):
            break
        if not line.startswith(" "):
            skip = line.startswith("may ")
        if not skip:
            kept.append(line)
    return kept


def main(script, expected, *paths):
    runpy.run_path = without_may
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        without_may(str(here / script))["run"](*map(Path, paths))
    got = out.getvalue().splitlines()
    want = drop_may((here / expected).read_text())
    if got and want and all(SUMMARY in x[-1] for x in (got, want)):
        print(got.pop())
        want.pop()
    if got != want:
        pairs = zip(got + [None], want + [None], strict=False)
        line = next(i for i, (a, b) in enumerate(pairs, 1) if a != b)
        raise SystemExit(f"{script}: first difference at line {line}")
    total = len((here / expected).read_text().splitlines())
    print(f"{script}: {len(got)} of {total} lines identical")


if __name__ == "__main__":
    main(*sys.argv[1:])

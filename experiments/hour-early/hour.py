#!/usr/bin/env python3
"""Runs a finished program as if the starting times of seven tags off Dominica were right.

    python3 -I experiments/hour-early/hour.py run  PROGRAM [ARGUMENTS ...]    the program with an hour added to these times
    python3 -I experiments/hour-early/hour.py diff PROGRAM [ARGUMENTS ...]    both ways, prints the lines that differ (- as written, + put right)

`TagOnTime` of 078a, 090b, 091a, 091b, 097a, 100a and 100b is an hour early (theories/current/dive-order.md, "Camera clocks for ten tag days").
No file is changed, so a program that checks the SHA-256 of its table still runs. The hour is added while the rows are read, by csv.DictReader,
by pandas.read_csv or by openpyxl (iter_rows with values_only), in any table with the columns `Tag` and `TagOnTime`. Rows that a program reads
in another way stay as they are: look at the number of rows put right, which comes last on stderr. If it is 0, nothing was changed."""
import csv, datetime, difflib, os, re, runpy, subprocess, sys

LATE = {"sw078a", "sw090b", "sw091a", "sw091b", "sw097a", "sw100a", "sw100b"}
done = [0]


def later(t):
    """The same time of day an hour later. Empty cells and anything that is no time of day stay."""
    if isinstance(t, datetime.time):
        done[0] += 1
        return t.replace(hour=t.hour + 1)
    m = re.fullmatch(r"\s*(\d\d?):(\d\d:\d\d(?:\.\d+)?)\s*", t) if isinstance(t, str) else None
    if not m:
        return t
    done[0] += 1
    return f"{int(m[1]) + 1:02d}:{m[2]}"


def by_csv():
    old = csv.DictReader.__next__

    def new(self):
        r = old(self)
        if r.get("Tag") in LATE and "TagOnTime" in r:
            r["TagOnTime"] = later(r["TagOnTime"])
        return r
    csv.DictReader.__next__ = new


def by_pandas():
    import pandas
    old = pandas.read_csv

    def new(*a, **k):
        d = old(*a, **k)
        if hasattr(d, "columns") and {"Tag", "TagOnTime"} <= set(d.columns):
            d["TagOnTime"] = [later(t) if g in LATE else t for g, t in zip(d["Tag"], d["TagOnTime"])]
        return d
    pandas.read_csv = new


def by_openpyxl():
    import openpyxl
    old = openpyxl.load_workbook

    class Sheet:
        def __init__(self, sheet):
            self.sheet = sheet

        def __getattr__(self, name):
            return getattr(self.sheet, name)

        def iter_rows(self, *a, **k):
            rows = self.sheet.iter_rows(*a, **k)
            head = next(rows)
            yield head
            if not k.get("values_only") or not {"Tag", "TagOnTime"} <= set(head):
                yield from rows
                return
            g, on = head.index("Tag"), head.index("TagOnTime")
            for r in rows:
                yield (*r[:on], later(r[on]), *r[on + 1:]) if r[g] in LATE else r

    class Book:
        def __init__(self, book):
            self.book = book

        def __getattr__(self, name):
            return getattr(self.book, name)

        def __getitem__(self, name):
            return Sheet(self.book[name])
    openpyxl.load_workbook = lambda *a, **k: Book(old(*a, **k))


def run(program, args):
    for change in (by_csv, by_pandas, by_openpyxl):
        try:
            change()
        except ImportError:                                    # a program that needs the module will say so itself
            pass
    sys.argv = [program, *args]
    sys.path.insert(0, os.path.dirname(os.path.abspath(program)))
    try:
        runpy.run_path(program, run_name="__main__")
    finally:
        sys.stdout.flush()
        print(f"rows put right: {done[0]}", file=sys.stderr)


def diff(program, args):
    flags = ["-I"] if sys.flags.isolated else []
    both = [subprocess.Popen([sys.executable, *flags, *c, program, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for c in ([], [os.path.abspath(__file__), "run"])]
    (a, ea), (b, eb) = (p.communicate() for p in both)
    for name, p, err in (("as written", both[0], ea), ("put right", both[1], eb)):
        if p.returncode:
            sys.exit(f"{name}: the program stopped with {p.returncode}\n{err[-2000:]}")
    for line in difflib.unified_diff(a.splitlines(), b.splitlines(), "as written", "put right", n=0, lineterm=""):
        if not line.startswith("@@"):
            print(line)
    print(eb.strip().splitlines()[-1], file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("run", "diff"):
        print(__doc__)
        sys.exit(0 if sys.argv[1:] == ["--help"] else 2)
    (run if sys.argv[1] == "run" else diff)(sys.argv[2], sys.argv[3:])

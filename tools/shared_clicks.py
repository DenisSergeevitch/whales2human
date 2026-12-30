"""Which rows of the Dominica coda tables share a mark with the row of another whale? The list is shared-clicks.csv.

One mark can stand for one click, listed twice, or for two clicks that came too close together. The tables do not say which. Most are
probably two clicks: experiments/shared-click/README.md.

  In a program:   sys.path.insert(0, "tools"); import shared_clicks
                  shared_clicks.rows("S19A")      {line, ...} of the 446 rows that share a mark. The header of the file is line 1
                  shared_clicks.clicks("S19A")    {line: {click: [(line, click) of the other whale, ...]}}, clicks count from 1
  With pandas:    d = d[~(d.index + 2).isin(shared_clicks.rows("S19A"))]          right after read_csv, before any sorting
                  The columns past_codas, codas_history and *overlap_pair keep the old row numbers: use d.loc and not d.iloc with them
  Another version of a table, such as S19A with rows repaired (#4592): the list does not fit, even if its totals do. Count from the file:
                  shared_clicks.rows_of("repaired.csv")   {line, ...} by the marks of this file, both whales of a pair
  The list again: python3 -I tools/shared_clicks.py find S19A.csv DIALOGUES.csv > tools/shared-clicks.csv

To time one voice against another, KEEP the rows: all but three pairs overlap, so without them overlaps are lost first (T-2538). Give the result as
published, with the mark taken out of either coda, and with the two clicks a little apart (`shared_click.py make INPUTS OUT 1 apart` there).
For the rhythm, the clicks or the pulse interval of single codas leave the rows out, give both results, and look whether leaving them out changes
the mix of calls.

"S19A" is dswp-2014-2016-retagged-maor-2025.csv, "dialogues" is sperm-whale-dialogues.csv of S01. The lines belong to these versions of the files.
In the repaired table of #4592 four rows move while 446 rows and 226 pairs stay (found by @vivogf in #5019), so do not compare totals only.
Python 3.11 or later, standard library only."""

import csv
import hashlib
import io
import pathlib
import sys
from collections import defaultdict
from decimal import Decimal

LIST = pathlib.Path(__file__).resolve().with_name("shared-clicks.csv")
FILES = {
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "S19A",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "dialogues",
}
SAME = 1  # ms. Two marks nearer than this are one mark (T-2524), marks exactly this far apart are two. Nearly all are nearer than 0.1 ms, the rounding of TsTo
GAPS = [f"ICI{k}" for k in range(1, 41)]
COLUMNS = "table", "tag", "line", "click", "other_line", "other_click", "ms_apart", "overlap"  # 0: the two codas only touch


def read(raw):
    """(header, rows as lists of text, lines as they stand) of the bytes of a table"""
    lines = raw.decode("utf-8", "surrogateescape").splitlines(keepends=True)
    head, *rows = csv.reader([x.lstrip("\ufeff") for x in lines])
    return head, rows, lines


def marks(head, row, number=float):
    """Click times of a row in s: the start, then the gaps added up, as many as nClicks says. A gap of 0 is a click too.
    With number=Decimal they are exact, as the table prints them"""
    at = {k: n for n, k in enumerate(head)}
    out = [number(row[at["TsTo"]]) if "TsTo" in at else number(0)]
    for g in [number(row[at[k]] or 0) for k in GAPS if k in at][: int(float(row[at["nClicks"]])) - 1]:
        out.append(out[-1] + g)
    return out


def shared(head, rows, ms=SAME):
    """([(row, click, row, click, ms apart), ...], [(row, row), ...]): marks of two whales of one tag that are the same, and all pairs
    of rows that overlap. The first row of each starts earlier, on a tie it stands earlier. Rows and clicks count from 0.
    Times are compared as decimals: as binary fractions 10.000 and 10.001 s lie less than 1 ms apart (found by @vivogf in #5019).
    Only the ms apart that we print come from binary sums, so their last digit can be off by one"""
    limit = Decimal(str(ms)) / 1000
    at = {k: n for n, k in enumerate(head)}
    tags = defaultdict(list)
    for n, r in enumerate(rows):
        tags[r[at["Tag"]] if "Tag" in at else r[at["REC"]][:6]].append((marks(head, r, Decimal), n, marks(head, r)))  # S01 names the tag in REC only
    found, pairs = [], []
    for calls in tags.values():
        calls.sort(key=lambda x: (x[0][0], x[1]))
        for i, (a, m, x) in enumerate(calls):
            for b, n, y in calls[i + 1 :]:
                if b[0] >= a[-1] + limit:
                    break
                if rows[m][at["Whale"]] == rows[n][at["Whale"]]:
                    continue
                if b[0] < a[-1]:  # the overlaps. Codas that only touch can share a mark too, see below
                    pairs.append((m, n))
                found += [(m, j, n, k, abs(x[j] - y[k]) * 1e3) for j, s in enumerate(a) for k, t in enumerate(b) if abs(s - t) < limit]
    return found, pairs


def clicks(table="S19A"):
    out = defaultdict(lambda: defaultdict(list))
    with open(LIST, newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == table:
                a, b = (int(r["line"]), int(r["click"])), (int(r["other_line"]), int(r["other_click"]))
                out[a[0]][a[1]].append(b)
                out[b[0]][b[1]].append(a)
    if not out:
        raise ValueError(f"no table {table!r}: {', '.join(FILES.values())}")
    return {line: dict(c) for line, c in out.items()}


def rows(table="S19A"):
    return set(clicks(table))


def rows_of(file):
    """The rows that share a mark in this file, counted from its own marks. For any version of S19A or of the dialogues"""
    head, r, _ = read(pathlib.Path(file).read_bytes())
    return {n + 2 for m, _, k, _, _ in shared(head, r)[0] for n in (m, k)}


def main(what, *files):
    if what != "find" or not files:
        sys.exit(__doc__)
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(COLUMNS)
    for f in files:
        raw = pathlib.Path(f).read_bytes()
        name = FILES.get(hashlib.sha256(raw).hexdigest()) or sys.exit(f"{f} is not one of the two files that this list was made for. In a program: shared_clicks.rows_of(file)")
        head, r, _ = read(raw)
        tag = head.index("Tag") if "Tag" in head else head.index("REC")
        found, pairs = shared(head, r)
        for m, j, n, k, ms in found:
            w.writerow([name, r[m][tag][:6], m + 2, j + 1, n + 2, k + 1, f"{ms:.3f}", int((m, n) in set(pairs))])
    print(b.getvalue(), end="")


if __name__ == "__main__":
    main(*(sys.argv[1:] or [""]))

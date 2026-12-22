#!/usr/bin/env python3
"""Independent recount of four whale-coda transfer tests (stdlib + xlrd).

Usage: python3 transfer_check.py DATA_ROOT
DATA_ROOT holds S88A/dswp-2014-2016-retagged-maor-2025.csv and S04/*.xls.
Prints, per test and per date, the eligible case count and the outcome summary
(binary: count of 1s; continuous: mean to 3 decimals). No model is fitted here.
"""
import csv
import glob
import math
import os
import sys
from collections import Counter, namedtuple

import xlrd

CSV_REL = os.path.join("S88A", "dswp-2014-2016-retagged-maor-2025.csv")
CSV_TAG = "sw103a"
MAY_TAGS = ("sw140b", "sw143a")
EXCLUDE_STEMS = {"sw140b_Coda_27", "sw143a_Coda_8"}
DATES = [("sw103a", "2016-04-12"), ("sw140b", "2018-05-20"), ("sw143a", "2018-05-23")]

Coda = namedtuple("Coda", "rec row role start end n dur valid")


def make_coda(rec, row, role, start, end, gaps, n):
    valid = n >= 3 and all(0 < g <= 1.0 for g in gaps)
    return Coda(rec, row, role, start, end, n, sum(gaps), valid)


def load_csv(path):
    """REC -> codas for tag CSV_TAG. Gaps are ICI1..ICI(n-1); n from nClicks."""
    recs = {}
    with open(path, newline="") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            if r["Tag"] != CSV_TAG:
                continue
            n = int(float(r["nClicks"]))
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
            start = float(r["TsTo"])
            c = make_coda(r["REC"], i, r["Whale"], start, start + sum(gaps), gaps, n)
            recs.setdefault(r["REC"], []).append(c)
    return recs


def load_xls(path):
    """One file = one REC. Returns (codas, '') or (None, reason) if Focal is not all 0/1."""
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    focal = [sh.cell(i, 1) for i in range(1, sh.nrows)]
    if any(c.ctype != xlrd.XL_CELL_NUMBER or c.value not in (0.0, 1.0) for c in focal):
        return None, "Focal column has blanks or values other than 0/1"
    rec = os.path.splitext(os.path.basename(path))[0]
    codas = []
    for i in range(1, sh.nrows):
        times = []
        for j in range(4, sh.ncols):
            cell = sh.cell(i, j)
            if cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
                continue
            if cell.ctype != xlrd.XL_CELL_NUMBER:
                raise ValueError(f"{path} row {i} col {j}: non-numeric click time")
            times.append(cell.value)
        if not times:
            continue
        gaps = [b - a for a, b in zip(times, times[1:])]
        role = str(int(focal[i - 1].value))
        codas.append(make_coda(rec, i, role, times[0], times[-1], gaps, len(times)))
    codas.sort(key=lambda c: (c.start, c.row))  # worksheet rows are not in time order
    return codas, ""


def overlaps(cue, codas):
    """Reply tests (corrected after review): another role's coda overlaps the cue at any point."""
    return any(c.role != cue.role and c.start <= cue.end and c.end > cue.start for c in codas)


def busy(cue, codas):
    """Another role starts in [cue start, cue end], or starts before cue end and ends after it."""
    for c in codas:
        if c.role == cue.role:
            continue
        if cue.start <= c.start <= cue.end:
            return True
        if c.start < cue.end and c.end > cue.end:
            return True
    return False


def first_other(cue, codas, lo, hi):
    """First other-role coda (codas are sorted by start) with lo < start <= hi."""
    for c in codas:
        if c.role != cue.role and lo < c.start <= hi:
            return c
    return None


def recipient_last(cue, codas, role):
    """Latest coda of `role` with cue start - 60 <= start < cue start."""
    for c in reversed(codas):
        if c.role == role and cue.start - 60 <= c.start < cue.start:
            return c
    return None


def quick_cue_gap(cue, codas):
    """Seconds from the latest other-role coda end to cue start (0, 10], or None."""
    if any(c.role != cue.role and c.start < cue.start < c.end for c in codas):
        return None
    ends = [c.end for c in codas if c.role != cue.role and c.end <= cue.start]
    if not ends:
        return None
    d = cue.start - max(ends)
    return d if 0 < d <= 10 else None


def reply_pairs(codas, why):
    """Yield (cue, reply) for reply tests: valid cue, no busy, reply within 10 s, valid reply,
    recipient's last coda within 60 s before cue and valid."""
    for cue in codas:
        if not cue.valid:
            why["cue invalid"] += 1
            continue
        if overlaps(cue, codas):
            why["cue busy"] += 1
            continue
        reply = first_other(cue, codas, cue.end, cue.end + 10)
        if reply is None:
            why["no reply within 10 s"] += 1
            continue
        if not reply.valid:
            why["reply invalid"] += 1
            continue
        rl = recipient_last(cue, codas, reply.role)
        if rl is None:
            why["no recipient coda in 60 s before cue"] += 1
            continue
        if not rl.valid:
            why["recipient last coda invalid"] += 1
            continue
        yield cue, reply


def floor_holding(codas, latest, why):
    """Binary: 1 = no other role starts a coda in 10 s after cue end. Horizon 10 s."""
    out = []
    for cue in codas:
        if not cue.valid:
            why["cue invalid"] += 1
        elif busy(cue, codas):
            why["cue busy"] += 1
        elif cue.end + 10 > latest:
            why["horizon 10 s"] += 1
        else:
            out.append(int(first_other(cue, codas, cue.end, cue.end + 10) is None))
    return out


def quick_answer(codas, latest, why):
    """Binary: 1 = another role starts a coda within 2.0 s after cue end. Horizon 2 s."""
    out = []
    for cue in codas:
        if not cue.valid:
            why["cue invalid"] += 1
        elif busy(cue, codas):
            why["cue busy"] += 1
        elif quick_cue_gap(cue, codas) is None:
            why["no other coda ended 0-10 s before cue, or one in progress"] += 1
        elif cue.end + 2.0 > latest:
            why["horizon 2 s"] += 1
        else:
            out.append(int(first_other(cue, codas, cue.end, cue.end + 2.0) is not None))
    return out


def long_pause(codas, latest, why):
    """Continuous: ln(seconds from cue last click to reply first click)."""
    return [math.log(reply.start - cue.end) for cue, reply in reply_pairs(codas, why)]


def tempo(codas, latest, why):
    """Continuous: ln(mean gap) of reply, plus a valid coda (not the cue) in [cue start - 30, cue start)."""
    out = []
    for cue, reply in reply_pairs(codas, why):
        if not any(c is not cue and c.valid and cue.start - 30 <= c.start < cue.start for c in codas):
            why["no valid coda in 30 s before cue"] += 1
            continue
        out.append(math.log(reply.dur / (reply.n - 1)))
    return out


TESTS = [
    ("floor-holding", "binary", floor_holding),
    ("long-coda-long-pause", "continuous", long_pause),
    ("quick-answer-quick-return", "binary", quick_answer),
    ("tempo-following", "continuous", tempo),
]


def run(fn, recs, why):
    vals = []
    for codas in recs.values():
        latest = max(c.start for c in codas)
        vals += fn(codas, latest, why)
    return vals


def summary(kind, vals):
    if kind == "binary":
        return f"eligible={len(vals)} ones={sum(vals)}"
    if not vals:
        return "eligible=0 mean=n/a"
    return f"eligible={len(vals)} mean={sum(vals) / len(vals):.3f}"


def main():
    root = sys.argv[1]
    datasets = {tag: {} for tag, _ in DATES}
    datasets[CSV_TAG] = load_csv(os.path.join(root, CSV_REL))
    notes = []
    for path in sorted(glob.glob(os.path.join(root, "S04", "*.xls"))):
        if os.path.basename(path) in ("sw140b_Coda_19.xls", "sw140b_Coda_21.xls", "sw140b_Coda_26.xls"):
            continue  # overlapping views omitted by experiments/README.md
        stem = os.path.splitext(os.path.basename(path))[0]
        tag = stem.split("_")[0]
        if tag not in MAY_TAGS:
            continue
        if stem in EXCLUDE_STEMS:
            notes.append(f"  {stem}: excluded (named disputed file)")
            continue
        codas, reason = load_xls(path)
        if codas is None:
            notes.append(f"  {stem}: excluded ({reason})")
            continue
        if codas:
            datasets[tag][stem] = codas
            notes.append(f"  {stem}: used, codas={len(codas)}")
    print(f"data root: {root}")
    print("inputs:")
    for tag, date in DATES:
        recs = datasets[tag]
        codas = [c for cs in recs.values() for c in cs]
        print(f"  {tag} {date}: recs={len(recs)} codas={len(codas)} valid={sum(c.valid for c in codas)}")
    print("May files:")
    print("\n".join(notes))
    for name, kind, fn in TESTS:
        print(f"\n## {name} ({kind})")
        for tag, date in DATES:
            why = Counter()
            vals = run(fn, datasets[tag], why)
            print(f"  {tag} {date}: {summary(kind, vals)}")
            print(f"      dropped: {dict(sorted(why.items())) or 'none'}")


if __name__ == "__main__":
    main()

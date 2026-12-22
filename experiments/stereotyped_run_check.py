#!/usr/bin/env python3
"""Independent recount: stereotyped-run (plan 9 of 20). Stdlib only.

Usage: python3 -I stereotyped-run_check.py <sperm-whale-dialogues.csv>
"""
import csv
import math
import sys
from collections import defaultdict
from types import SimpleNamespace

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
ALL = DEV + LATER
KIND = "binary"
INTERP = ("INTERPRETATION: cue = 1 only if the caller two latest prior codas both start in [TsTo-30, TsTo) and both have the cue click count (fewer = 0); coverage = REC latest onset >= cue end+10; outcome = 1 if no other-role onset in (cue end, cue end+10]; valid = nClicks>=3 and gaps in (0,1.0].")


def evaluate(cue, codas):
    if not cue.valid or busy(cue, codas) or latest_onset(codas) < cue.end + 10.0:
        return None
    prior = [c for c in codas if c.role == cue.role and c.start < cue.start][-2:]
    same = len(prior) == 2 and all(c.n == cue.n and c.start >= cue.start - 30.0 for c in prior)
    return int(same), int(reply(cue, codas, 10.0) is None)


def load(path):
    files = defaultdict(list)
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        ix = {h: i for i, h in enumerate(next(rd))}
        for row_no, row in enumerate(rd, start=2):  # header is row 1
            rec = row[ix["REC"]]
            if rec[:6] not in ALL:
                continue
            n = int(row[ix["nClicks"]])
            gaps = [float(row[ix["ICI%d" % k]]) for k in range(1, n)]
            start = float(row[ix["TsTo"]])
            dur = sum(gaps)
            files[rec].append(SimpleNamespace(
                rec=rec, role=row[ix["Whale"]], row=row_no, n=n, start=start,
                dur=dur, end=start + dur,
                valid=n >= 3 and all(0 < g <= 1.0 for g in gaps)))
    for codas in files.values():
        codas.sort(key=lambda c: (c.start, c.row))
    return files


def busy(cue, codas):
    """Another role starts in [cue start, cue end], or starts before cue end and ends after it."""
    for o in codas:
        if o.role != cue.role and (cue.start <= o.start <= cue.end or o.start < cue.end < o.end):
            return True
    return False


def reply(cue, codas, horizon):
    """First coda of a different role with cue end < start <= cue end + horizon."""
    for o in codas:
        if o.role != cue.role and cue.end < o.start <= cue.end + horizon:
            return o
    return None


def last_before(codas, role, t, pred=lambda c: True):
    """Latest coda of role with t-60 <= start < t (and pred)."""
    found = None
    for c in codas:
        if c.role == role and t - 60.0 <= c.start < t and pred(c):
            found = c
    return found


def latest_onset(codas):
    return max(c.start for c in codas)


def summarize(rs):
    n = len(rs)
    if n == 0:
        return 0, "-", "-"
    cue_mean = sum(v for v, _ in rs) / n
    if KIND == "binary":
        out = str(sum(o for _, o in rs))
    else:
        out = "%.3f" % (sum(o for _, o in rs) / n)
    return n, out, "%.3f" % cue_mean


def main():
    files = load(sys.argv[1])
    res = defaultdict(list)
    for codas in files.values():
        for cue in codas:
            r = evaluate(cue, codas)
            if r is not None:
                res[cue.rec[:6]].append(r)
    print(INTERP)
    print("kind=%s file=%s recs=%d" % (KIND, sys.argv[1], len(files)))
    print("tag group eligible outcome mean_cue")
    for group, tags in (("dev", DEV), ("later", LATER)):
        pooled = []
        for t in tags:
            pooled += res[t]
            print(t, group, *summarize(res[t]))
        print("TOTAL", group, *summarize(pooled))


if __name__ == "__main__":
    main()

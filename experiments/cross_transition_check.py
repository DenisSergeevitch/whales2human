#!/usr/bin/env python3
"""Independent recount for cross-transition (plan 16 of 21). Stdlib only.

Usage: python3 -I cross_transition_check.py <csv>
"""
import csv
import statistics
import sys
from collections import defaultdict

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TAGS = DEV + LATER
WINDOW = 60.0
REPLY_S = 10.0
MIN_CLICKS = 3

NOTES = [
    "Interpretation: cue and outcome are click-count classes 0..4 = (<=3, 4, 5, 6-9, >=10); mean cue is the mean class index 0..4.",
    "Interpretation: outcome = class of the reply's click count (reply needs no valid gaps); reply counts 0..4 are printed.",
    "Interpretation: eligible = cues with >=3 clicks and gaps in (0,1], no other role busy, reply in (cue end, cue end+10], recipient own coda within 60 s.",
]


class Coda:
    def __init__(self, rec, role, start, n, gaps, row):
        self.rec, self.role, self.start, self.n, self.gaps, self.row = rec, role, start, n, gaps, row
        self.dur = sum(g for g in gaps if g is not None)
        self.end = start + self.dur

    def valid(self, minn=MIN_CLICKS):
        return self.n >= minn and all(g is not None and 0.0 < g <= 1.0 for g in self.gaps)


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def cclass(n):
    if n <= 3:
        return 0
    if n == 4:
        return 1
    if n == 5:
        return 2
    return 3 if n <= 9 else 4


def load(path):
    recs = defaultdict(list)
    with open(path, newline="") as f:
        for row_no, row in enumerate(csv.DictReader(f), start=2):  # header is row 1
            rec = row["REC"]
            if rec[:6] not in TAGS:
                continue
            n = int(row["nClicks"])
            gaps = [num(row.get("ICI%d" % k)) for k in range(1, n)]
            recs[rec].append(Coda(rec, row["Whale"], float(row["TsTo"]), n, gaps, row_no))
    for codas in recs.values():
        codas.sort(key=lambda c: (c.start, c.row))
    return recs


def busy(cue, codas):
    for o in codas:
        if o.role == cue.role:
            continue
        if o.start <= cue.end and o.end > cue.start:
            return True
    return False


def reply_of(cue, codas):
    for o in codas:
        if o.role != cue.role and cue.end < o.start <= cue.end + REPLY_S:
            return o
    return None


def prev_of(role, t, codas):
    found = None
    for o in codas:
        if o.role == role and t - WINDOW <= o.start < t:
            found = o
    return found


def cases(recs):
    for rec, codas in recs.items():
        for c in codas:
            if not c.valid() or busy(c, codas):
                continue
            r = reply_of(c, codas)
            if r is None:
                continue
            if prev_of(r.role, c.start, codas) is None:
                continue
            yield rec[:6], cclass(c.n), cclass(r.n)


def main():
    recs = load(sys.argv[1])
    stats = defaultdict(lambda: {"cue": [], "counts": [0] * 5})
    for tag, cue, out in cases(recs):
        stats[tag]["cue"].append(cue)
        stats[tag]["counts"][out] += 1
    for n in NOTES:
        print(n)
    for grp, tags in (("dev", DEV), ("later", LATER)):
        te = to = 0
        for t in tags:
            s = stats[t]
            mc = "NA" if not s["cue"] else f"{statistics.fmean(s['cue']):.3f}"
            print(f"{t} {grp:5s} eligible={len(s['cue']):4d} outcome_n={sum(s['counts']):4d} "
                  f"reply_class_0..4={s['counts']} mean_cue={mc}")
            te += len(s["cue"])
            to += sum(s["counts"])
        print(f"TOTAL {grp}: eligible={te} outcome_n={to}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Independent recount for fast-invites (plan 2 of 21). Stdlib only.

Usage: python3 -I fast_invites_check.py <csv>
"""
import csv
import math
import statistics
import sys
from collections import defaultdict

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TAGS = DEV + LATER
HORIZON = 2.0      # reply window and coverage horizon (s)
MIN_CLICKS = 3

NOTES = [
    "Interpretation: cue = tempo = -ln(mean gap), mean gap = duration/(nClicks-1); cue must have >=3 clicks and gaps in (0,1].",
    "Interpretation: the plan's abstain rules are the busy rule (other role starts in [cue start, cue end] or spans cue end) and coverage: the last onset in the REC must be >= cue end + 2.0 s.",
    "Interpretation: outcome = 1 if any other-role coda starts in (cue end, cue end + 2.0]. No recipient or 60 s rule applies (not in this plan).",
    "Interpretation: 'last annotated onset in the file' = latest TsTo over all codas of the same REC.",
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
        if cue.start <= o.start <= cue.end or (o.start < cue.end and o.end > cue.end):
            return True
    return False


def cases(recs):
    for rec, codas in recs.items():
        last_onset = codas[-1].start  # codas are sorted by onset
        for c in codas:
            if not c.valid() or busy(c, codas):
                continue
            if last_onset < c.end + HORIZON:
                continue
            tempo = -math.log(c.dur / (c.n - 1))
            out = int(any(o.role != c.role and c.end < o.start <= c.end + HORIZON for o in codas))
            yield rec[:6], tempo, out


def main():
    recs = load(sys.argv[1])
    stats = defaultdict(lambda: {"cue": [], "out": []})
    for tag, cue, out in cases(recs):
        stats[tag]["cue"].append(cue)
        stats[tag]["out"].append(out)
    for n in NOTES:
        print(n)
    print("Outcome summary: ones = cases with another role starting within 2.0 s after the cue's last click.")
    for grp, tags in (("dev", DEV), ("later", LATER)):
        te = to = 0
        for t in tags:
            s = stats[t]
            mc = "NA" if not s["cue"] else f"{statistics.fmean(s['cue']):.3f}"
            print(f"{t} {grp:5s} eligible={len(s['cue']):4d} ones={sum(s['out']):4d} mean_cue={mc}")
            te += len(s["cue"])
            to += sum(s["out"])
        print(f"TOTAL {grp}: eligible={te} ones={to}")


if __name__ == "__main__":
    main()

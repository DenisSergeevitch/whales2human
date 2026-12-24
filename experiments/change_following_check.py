#!/usr/bin/env python3
"""Independent recount for change-following (plan 20 of 21). Stdlib only.

Usage: python3 -I change_following_check.py <csv>
Counts eligible cues per tag and the outcome summary, plus mean cue value.
"""
import csv
import math
import statistics
import sys
from collections import defaultdict

DEV = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
TAGS = DEV + LATER
WINDOW = 60.0      # look-back for previous codas (s)
REPLY_S = 10.0     # reply window after cue end (s)
MIN_CLICKS = 3

NOTES = [
    "Interpretation: cue = ln(cue duration / caller's previous coda duration); the caller's previous coda must be within 60 s and have duration > 0, otherwise the cue is undefined and the case is not eligible.",
    "Interpretation: outcome = ln(reply duration / recipient's last coda duration) within 60 s before the cue; defined only if both durations > 0 (reply need not have valid gaps).",
    "Interpretation: eligible = cues with a defined cue value that pass the common rules (valid cue >=3 clicks, no other role busy, reply in (cue end, cue end+10], recipient own coda within 60 s).",
    "Interpretation: coverage is not applied; a reply must exist in the file, so absence is not an issue for the 10 s window.",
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
            gaps = [num(row.get("ICI%d" % k)) for k in range(1, n)]  # only nClicks-1 gaps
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
            found = o  # sorted, so the last match is the latest
    return found


def common_cases(codas):
    out = []
    for c in codas:
        if not c.valid() or busy(c, codas):
            continue
        r = reply_of(c, codas)
        if r is None:
            continue
        p = prev_of(r.role, c.start, codas)  # recipient's own coda in the 60 s before cue
        if p is not None:
            out.append((c, r, p))
    return out


def cases(recs):
    for rec, codas in recs.items():
        for c, r, p in common_cases(codas):
            pc = prev_of(c.role, c.start, codas)  # caller's previous coda within 60 s
            if pc is None or pc.dur <= 0:
                continue
            cue = math.log(c.dur / pc.dur)
            out = math.log(r.dur / p.dur) if (r.dur > 0 and p.dur > 0) else None
            yield rec[:6], cue, out


def fmt(xs):
    return "NA" if not xs else f"{statistics.fmean(xs):.3f}"


def main():
    recs = load(sys.argv[1])
    stats = defaultdict(lambda: {"cue": [], "out": []})
    for tag, cue, out in cases(recs):
        stats[tag]["cue"].append(cue)
        if out is not None:
            stats[tag]["out"].append(out)
    for n in NOTES:
        print(n)
    print("Outcome summary: mean outcome (continuous). Mean cue = mean of ln cue value.")
    for grp, tags in (("dev", DEV), ("later", LATER)):
        te = to = 0
        for t in tags:
            s = stats[t]
            print(f"{t} {grp:5s} eligible={len(s['cue']):4d} outcome_n={len(s['out']):4d} "
                  f"mean_outcome={fmt(s['out'])} mean_cue={fmt(s['cue'])}")
            te += len(s["cue"])
            to += len(s["out"])
        print(f"TOTAL {grp}: eligible={te} outcome_n={to}")


if __name__ == "__main__":
    main()

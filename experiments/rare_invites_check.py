#!/usr/bin/env python3
"""Independent recount for plan rare-invites (stdlib only).

Interpretation (one line):
  cue = rarity -ln(share of codas with the cue click count on other dev tags); eligible = valid
  gaps (>=3 clicks, gaps in (0,1]), not busy, coverage max TsTo >= cue end + 2.0; outcome = 1 if
  another role starts in (cue end, cue end + 2.0]. Click-count class not used.
"""
import csv
import math
import sys
from collections import Counter, defaultdict

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATER = ['sw091b', 'sw097a', 'sw100b', 'sw115b', 'sw133b', 'sw134a']
ALL = set(DEV) | set(LATER)
MIN_N = 3
H = 2.0
INTERP = ("Interpretation: cue = -ln(rarity share of cue click count on other dev tags); "
          "eligible = valid gaps (>=3 clicks, gaps in (0,1]), not busy, max TsTo >= cue end + 2.0; "
          "outcome = other role starts in (cue end, cue end + 2.0].")


class Coda:
    def __init__(self, tag, role, n, start, gaps, row):
        self.tag, self.role, self.n, self.start, self.gaps, self.row = tag, role, n, start, gaps, row
        self.end = start + sum(gaps)
        self.valid = n >= MIN_N and all(0 < g <= 1.0 for g in gaps)


def load(path):
    recs = defaultdict(list)
    counts = defaultdict(Counter)
    totals = Counter()
    with open(path, newline='') as f:
        rd = csv.reader(f)
        ix = {h: i for i, h in enumerate(next(rd))}
        for row, x in enumerate(rd, start=2):  # header is row 1
            rec = x[ix['REC']]
            tag = rec[:6]
            if tag not in ALL:
                continue
            n = int(x[ix['nClicks']])
            if tag in DEV:
                counts[tag][n] += 1
                totals[tag] += 1
            gaps = [float(x[ix['ICI%d' % k]]) for k in range(1, n)]
            recs[rec].append(Coda(tag, x[ix['Whale']], n, float(x[ix['TsTo']]), gaps, row))
    for L in recs.values():
        L.sort(key=lambda c: (c.start, c.row))
    return recs, counts, totals


def share(n, tag, counts, totals):
    others = [t for t in DEV if t != tag]
    return (sum(counts[t][n] for t in others) + 1) / (sum(totals[t] for t in others) + 1)


def cases_for_rec(L, counts, totals):
    out = []
    maxon = max(c.start for c in L)
    for c in L:
        if not c.valid:
            continue
        others = [o for o in L if o.role != c.role]
        if any(c.start <= o.start <= c.end or (o.start < c.end < o.end) for o in others):
            continue
        if maxon < c.end + H:
            continue
        outcome = int(any(c.end < o.start <= c.end + H for o in others))
        cue = -math.log(share(c.n, c.tag, counts, totals))
        out.append((c.tag, outcome, cue))
    return out


def report(cases):
    print('tag     group  eligible  outcome')
    for group, tags in (('dev', DEV), ('later', LATER)):
        grp = [c for c in cases if c[0] in tags]
        for t in tags:
            cs = [c for c in cases if c[0] == t]
            el = len(cs)
            cue = sum(c[2] for c in cs) / el if el else float('nan')
            print(f'{t}  {group:5s}  {el:8d}  events={sum(c[1] for c in cs):<6d} cue_mean={cue:.3f}')
        print(f'TOTAL {group}: eligible={len(grp)} outcome events={sum(c[1] for c in grp)}')
        print()


def main():
    print(INTERP)
    recs, counts, totals = load(sys.argv[1])
    cases = []
    for L in recs.values():
        cases.extend(cases_for_rec(L, counts, totals))
    report(cases)


if __name__ == '__main__':
    main()

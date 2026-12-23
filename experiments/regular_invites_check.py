#!/usr/bin/env python3
"""Independent recount for plan regular-invites (stdlib only).

Interpretation (one line):
  cue = -CV of cue gaps (population std / mean), cue needs >= 4 clicks and valid gaps (0,1];
  not busy; coverage max TsTo >= cue end + 2.0; outcome = other role starts in (cue end, cue end + 2.0].
"""
import csv
import math
import sys
from collections import defaultdict

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATER = ['sw091b', 'sw097a', 'sw100b', 'sw115b', 'sw133b', 'sw134a']
ALL = set(DEV) | set(LATER)
MIN_N = 4
H = 2.0
INTERP = ("Interpretation: cue = -CV of cue gaps (pop std/mean), cue needs >=4 clicks with gaps in (0,1]; "
          "not busy; max TsTo >= cue end + 2.0; outcome = other role starts in (cue end, cue end + 2.0].")


def cv(gaps):
    m = sum(gaps) / len(gaps)
    var = sum((g - m) ** 2 for g in gaps) / len(gaps)
    return math.sqrt(var) / m


class Coda:
    def __init__(self, tag, role, n, start, gaps, row):
        self.tag, self.role, self.n, self.start, self.gaps, self.row = tag, role, n, start, gaps, row
        self.end = start + sum(gaps)
        self.valid = n >= MIN_N and all(0 < g <= 1.0 for g in gaps)


def load(path):
    recs = defaultdict(list)
    with open(path, newline='') as f:
        rd = csv.reader(f)
        ix = {h: i for i, h in enumerate(next(rd))}
        for row, x in enumerate(rd, start=2):  # header is row 1
            rec = x[ix['REC']]
            tag = rec[:6]
            if tag not in ALL:
                continue
            n = int(x[ix['nClicks']])
            gaps = [float(x[ix['ICI%d' % k]]) for k in range(1, n)]
            recs[rec].append(Coda(tag, x[ix['Whale']], n, float(x[ix['TsTo']]), gaps, row))
    for L in recs.values():
        L.sort(key=lambda c: (c.start, c.row))
    return recs


def cases_for_rec(L):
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
        out.append((c.tag, outcome, -cv(c.gaps)))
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
    recs = load(sys.argv[1])
    cases = []
    for L in recs.values():
        cases.extend(cases_for_rec(L))
    report(cases)


if __name__ == '__main__':
    main()

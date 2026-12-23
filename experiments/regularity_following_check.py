#!/usr/bin/env python3
"""Independent recount for plan regularity-following (stdlib only).

Interpretation (one line):
  cue = CV of cue gaps (cue needs >=4 clicks, gaps in (0,1], not busy). Reply = first other-role
  coda starting in (cue end, cue end + 10]; recipient = reply role, needs own coda in
  [cue start-60, cue start). Outcome = CV of reply gaps; defined only if the reply also has >=4
  clicks with gaps in (0,1] (eligible count includes replies without a defined CV; outcome mean
  uses only defined cases, n reported). No coverage rule in this plan.
"""
import csv
import math
import sys
from collections import defaultdict

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATER = ['sw091b', 'sw097a', 'sw100b', 'sw115b', 'sw133b', 'sw134a']
ALL = set(DEV) | set(LATER)
MIN_N = 4
INTERP = ("Interpretation: cue = CV of cue gaps (>=4 clicks, gaps in (0,1]), not busy; reply = first "
          "other-role coda in (cue end, cue end+10], recipient needs own coda in [cue start-60, cue start); "
          "outcome = CV of reply gaps, only where reply has >=4 clicks with gaps in (0,1]; no coverage rule.")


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
    for c in L:
        if not c.valid:
            continue
        others = [o for o in L if o.role != c.role]
        if any(o.start <= c.end and o.end > c.start for o in others):
            continue
        after = [o for o in others if c.end < o.start <= c.end + 10]
        if not after:
            continue
        rep = min(after, key=lambda o: (o.start, o.row))
        if not any(p.role == rep.role and c.start - 60 <= p.start < c.start for p in L):
            continue
        outcome = cv(rep.gaps) if (rep.n >= MIN_N and all(0 < g <= 1.0 for g in rep.gaps)) else None
        out.append((c.tag, outcome, cv(c.gaps)))
    return out


def report(cases):
    print('tag     group  eligible  outcome')
    for group, tags in (('dev', DEV), ('later', LATER)):
        grp = [c for c in cases if c[0] in tags]
        for t in tags:
            cs = [c for c in cases if c[0] == t]
            el = len(cs)
            cue = sum(c[2] for c in cs) / el if el else float('nan')
            oc = [c[1] for c in cs if c[1] is not None]
            osum = f'mean={sum(oc) / len(oc):.3f} (n={len(oc)})' if oc else 'mean=nan (n=0)'
            print(f'{t}  {group:5s}  {el:8d}  {osum:24s} cue_mean={cue:.3f}')
        oc = [c[1] for c in grp if c[1] is not None]
        osum = f'mean={sum(oc) / len(oc):.3f} (n={len(oc)})' if oc else 'mean=nan (n=0)'
        print(f'TOTAL {group}: eligible={len(grp)} outcome {osum}')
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

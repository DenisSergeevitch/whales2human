#!/usr/bin/env python3
"""Independent recount for plan quick-answer-quick-return (stdlib only).

Interpretation (one line):
  cue = -ln(gap), gap = cue start - end of the latest-ending other-role coda that ends
  at or before cue start (gap must be > 0 and <= 10 s); an other-role coda in progress at
  cue start -> not eligible; busy (plan abstain rule) -> not eligible; coverage: max TsTo in
  REC >= cue end + 2.0; outcome = 1 if another role starts in (cue end, cue end + 2.0].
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
INTERP = ("Interpretation: cue = -ln(gap to latest-ending other-role coda, 0 < gap <= 10); "
          "in-progress other coda at cue start -> ineligible; busy -> ineligible; "
          "coverage max TsTo >= cue end + 2.0; outcome = other role starts in (end, end+2.0].")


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
        # busy: another role starts in [cue start, cue end], or starts before cue end and ends after it
        if any(c.start <= o.start <= c.end or (o.start < c.end < o.end) for o in others):
            continue
        # nothing from another role still in progress at cue start
        if any(o.start <= c.start < o.end for o in others):
            continue
        prev = [o for o in others if o.end <= c.start]
        if not prev:
            continue
        last = max(prev, key=lambda o: o.end)
        gap = c.start - last.end
        if not (0 < gap <= 10):
            continue
        if maxon < c.end + H:
            continue
        outcome = int(any(c.end < o.start <= c.end + H for o in others))
        out.append((c.tag, outcome, -math.log(gap)))
    return out


def report(cases, kind):
    print('tag     group  eligible  outcome')
    for group, tags in (('dev', DEV), ('later', LATER)):
        grp = [c for c in cases if c[0] in tags]
        for t in tags:
            cs = [c for c in cases if c[0] == t]
            el = len(cs)
            cue = sum(c[2] for c in cs) / el if el else float('nan')
            oc = [c[1] for c in cs]
            summ = f'events={sum(oc)}' if kind == 'binary' else f'mean={sum(oc)/len(oc):.3f}'
            print(f'{t}  {group:5s}  {el:8d}  {summ:12s} cue_mean={cue:.3f}')
        el = len(grp)
        oc = [c[1] for c in grp]
        summ = f'events={sum(oc)}' if kind == 'binary' else (f'mean={sum(oc)/len(oc):.3f}' if oc else 'mean=nan')
        print(f'TOTAL {group}: eligible={el} outcome {summ}')
        print()


def main():
    print(INTERP)
    recs = load(sys.argv[1])
    cases = []
    for L in recs.values():
        cases.extend(cases_for_rec(L))
    report(cases, 'binary')


if __name__ == '__main__':
    main()

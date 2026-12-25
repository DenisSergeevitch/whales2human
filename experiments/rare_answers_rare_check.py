#!/usr/bin/env python3
"""Independent recount for plan rare-answers-rare (stdlib only).

Interpretation (one line):
  cue = -ln(rarity share of cue click count on other dev tags); reply = first other-role coda
  starting in (cue end, cue end + 10]; recipient = reply role, must have a coda in [cue start-60,
  cue start); busy -> ineligible; outcome = 1 if reply click count share < 0.10 (other dev tags,
  relative to the reply's tag); no coverage rule in this plan.
"""
import csv
import math
import sys
from collections import Counter, defaultdict

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATER = ['sw091b', 'sw097a', 'sw100b', 'sw115b', 'sw133b', 'sw134a']
ALL = set(DEV) | set(LATER)
MIN_N = 3
INTERP = ("Interpretation: cue = -ln(rarity share of cue click count, other dev tags); "
          "reply = first other-role coda in (cue end, cue end+10]; recipient needs own coda in "
          "[cue start-60, cue start); busy -> ineligible; outcome = reply click-count share < 0.10 "
          "(other dev tags); no coverage rule.")


class Coda:
    def __init__(self, tag, role, n, start, gaps, row):
        self.tag, self.role, self.n, self.start, self.gaps, self.row = tag, role, n, start, gaps, row
        self.end = start + sum(gaps)
        self.valid = n >= MIN_N and all(0 < g <= 1.0 for g in gaps)


def load(path):
    recs = defaultdict(list)
    counts = defaultdict(Counter)   # dev tag -> nClicks -> rows
    totals = Counter()              # dev tag -> rows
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
    k = sum(counts[t][n] for t in others)
    tot = sum(totals[t] for t in others)
    return (k + 1) / (tot + 1)


def cases_for_rec(L, counts, totals):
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
        cue = -math.log(share(c.n, c.tag, counts, totals))
        outcome = int(share(rep.n, rep.tag, counts, totals) < 0.10)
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

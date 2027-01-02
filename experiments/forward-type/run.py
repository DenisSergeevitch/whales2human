"""Which parts of the fixed #5615 panel supply its excess matches?"""
import csv
import sys
from decimal import Decimal
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'coherent-dialogues'))
from events import OTHER, TYPES, panels


def part(p):
    a, b, h = p
    if not h or h.kind == OTHER:
        return 'unknown'
    if h.end >= a.t:
        return 'late-H'
    if b.t <= a.end:
        return 'late-A'
    return 'agree' if h.kind == a.kind else 'conflict'


def orders(counts, n):
    if not n:
        yield ()
        return
    for k in counts:
        if counts[k]:
            counts[k] -= 1
            for rest in orders(counts, n-1):
                yield (k,) + rest
            counts[k] += 1


def assignments(panel, allowed, show=False):
    locked = {c.line for p in panel for c in (p.a, p.h) if c}
    groups = defaultdict(list)
    for p in panel:
        if p in allowed and p.b.line not in locked:
            groups[p.stratum].append(p)
    choices = []
    variable = 0
    for group in groups.values():
        counts = Counter(p.b.kind for p in group)
        if len(counts) == 1:
            continue
        if len({p.a.kind for p in group}) > 1:
            variable += len(group)
        if show:
            print('group', group[0].stratum, 'H/A/B lines, types, part')
            for p in group:
                seq = p.h, p.a, p.b
                print([c.line if c else None for c in seq],
                      [(TYPES + ('other',))[c.kind] if c else '-' for c in seq], part(p))
        choices.append([dict(zip(group, order)) for order in orders(counts, len(group))])
    draws = [{p: k for g in combo for p, k in g.items()} for combo in product(*choices)]
    print('variable slots, assignments', variable, len(draws))
    return draws, variable


def report(label, sample, draws, panel, allowed):
    observed = sum(p.a.kind == p.b.kind for p in sample)
    scores = [sum(d.get(p, p.b.kind) == p.a.kind for p in sample) for d in draws]
    mean = Fraction(sum(scores), len(scores))
    # Independent first moment by scanning possible donors, without generating draws.
    fixed = {c for a, b, h in panel for c in (a, h)}
    check = Fraction()
    for a, b, h in sample:
        donors = [y.kind for x, y, z in allowed if y not in fixed and
                  (y.file, y.role) == (b.file, b.role) and
                  (b.role == '1' or y.bout == b.bout) and
                  (z and z.kind) == (h and h.kind)] if b not in fixed and (a,b,h) in allowed else [b.kind]
        check += Fraction(donors.count(a.kind), len(donors))
    assert check == mean
    tail = Fraction(sum(s >= observed for s in scores), len(scores))
    print(label, len(sample), observed, mean, observed-mean, min(scores), max(scores), tail)
    return observed, mean


def main():
    _, pairs, _, clean, _ = panels(*sys.argv[1:])
    full = set(pairs)
    draws, n = assignments(pairs, full, True)
    print('sample N hits mean difference min max upper')
    assert n == 8
    obs, mean = report('all', pairs, draws, pairs, full)
    assert (len(pairs), obs, mean) == (1095, 955, Fraction(2855, 3))
    for label in ('unknown', 'late-H', 'late-A', 'agree', 'conflict'):
        sample = [p for p in pairs if part(p) == label]
        report(label, sample, draws, pairs, full)
    target = [p for p in pairs if part(p) == 'conflict']
    disagreements = [p for p in pairs if p.h and p.h.kind != OTHER and p.a.kind != p.h.kind]
    with open(sys.argv[1], encoding='utf-8-sig') as source:
        raw = dict(enumerate(csv.DictReader(source), 2))

    def bounds(c):
        row = raw[c.line]
        start = Decimal(row['TsTo'])
        return start, start + Decimal(row['Duration'])

    shown_miss = False
    for p in disagreements:
        a, b, h = p
        gap1 = bounds(a)[0] - bounds(h)[1]
        gap2 = bounds(b)[0] - bounds(a)[1]
        assert (gap1 > 0 and gap2 > 0) == (p in target)
        assert (gap2 > 0) == (a.end < b.t)
        assert (bounds(h)[1] < bounds(a)[1]) == (h.end < a.end)
        if p in target and (a.kind == b.kind or not shown_miss):
            print('cue' if a.kind == b.kind else 'miss', h.line, a.line, b.line)
            shown_miss |= a.kind != b.kind
    early = [p for p in disagreements if p.a.end < p.b.t]
    report('H-by-A-end', [p for p in early if p.h.end < p.a.end], draws, pairs, full)
    report('any-H-end', early, draws, pairs, full)
    report('unfinished-A', [p for p in disagreements if p not in early], draws, pairs, full)
    print('conflict outcomes', Counter('own' if p.b.kind == p.h.kind else
          'cue' if p.b.kind == p.a.kind else 'neither' for p in target))
    for day in sorted({p.b.day for p in pairs}):
        report(day, [p for p in target if p.b.day == day], draws, pairs, full)
    for block in '106 114 119 061 078 085 090+091 097+100 115 133+134'.split():
        report('omit-'+block, [p for p in target if p.b.day not in block.split('+')],
               draws, pairs, full)
    strict = [p for p in target if p in clean and p.a.bout is not None
              and p.a.bout == p.b.bout == p.h.bout]
    for label, panel, subset in [('freeze', pairs, target), ('clean', pairs, strict),
                                  ('rebuild', strict, strict)]:
        draws, _ = assignments(panel, set(subset))
        report(label, subset, draws, panel, set(subset))


if __name__ == '__main__':
    main()

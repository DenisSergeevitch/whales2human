"""Explore the joint shortening in #1224. See shape-plan.md."""
import argparse
import sys
from collections import Counter
from itertools import pairwise
from math import comb
from pathlib import Path
from statistics import fmean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DEV, MS, contested, groups, read, trials


def regular(t):
    if len(t) < 3:
        return False
    lo, hi = sorted((t[1]-t[0], t[2]-t[1]))
    return 30*MS <= lo and hi <= 300*MS and 5*hi <= 6*lo


def long(p, q):
    return min(p, q) >= 200*MS


def split(t):
    if len(t) != 5:
        return False
    p, q, r, s = (b-a for a, b in pairwise(t))
    return (long(p, q) and max(p, q) <= 320*MS and
            100*MS <= min(r, s) <= max(r, s) <= 200*MS and
            5*(p+q) >= 7*(r+s))


def short(p, q, r, strong=False):
    return 5*r <= 2*(p+q) if strong else 2*r < p+q


def joint(pair, strong=False):
    return all(short(x.first, x.last, x.actual, strong) for x in pair)


def reciprocal(issued):
    ok = {(x.b, x.a): x for x in issued if x.status == "ok"}
    return [(x, ok[a, b]) for (b, a), x in ok.items() if x.sign == 1 and (a, b) in ok]


def shape(pair):
    return ''.join('L' if long(x.first, x.last) else 'O' for x in pair)


def conditional(pairs, key, strong):
    # Count permutations of the binary later outcomes by their joint successes.
    dist = {0: 1}
    variable, dates = 0, set()
    blocks = groups(pairs, key)
    for block in blocks.values():
        n = len(block)
        a, b = [sum(short(x.first, x.last, x.actual, strong) for x in col)
                for col in zip(*block)]
        lo, hi = max(0, a+b-n), min(a, b)
        if lo < hi:
            variable += n
            dates.update(x.tag for x, _ in block)
        new = Counter()
        for k in range(lo, hi+1):
            ways = comb(a, k)*comb(n-a, b-k)
            for old, count in dist.items():
                new[old+k] += ways*count
        dist = new
    total = sum(dist.values())
    obs = sum(joint(p, strong) for p in pairs)
    print("blocks", len(blocks), "variable", variable, len(dates), "dates",
          "range", min(dist), max(dist), "E", sum(k*v for k, v in dist.items())/total,
          "tail", sum(v for k, v in dist.items() if k >= obs)/total)


def donors(records):
    counts = Counter()
    for rec, rows in records.items():
        for i, (_, t) in rows.items():
            if not regular(t):
                counts['prefix'] += 1
            elif len(t) < 4 or t[3]-t[2] > 500*MS:
                counts['fourth'] += 1
            elif any(j != i and abs(t[0]-u[0]) <= 250*MS for j, (_, u) in rows.items()):
                counts['near'] += 1
            elif any(contested(rows, i, x, t[3]+2*MS) for x in t[:4]):
                counts['conflict'] += 1
            else:
                yield rec, i, t[1]-t[0], t[2]-t[1], t[3]-t[2]
    print("reference exclusions", counts)


def rate(refs, x, mode, strong, omit):
    base, matched = [], []
    for rec, _, p, q, r in refs:
        if rec[2:6] == omit:
            continue
        if mode == 'local':
            if rec == x.rec or rec[2:6] != x.tag:
                continue
        elif rec[2:6] == x.tag:
            continue
        y = short(p, q, r, strong)
        base.append(y)
        if mode == 'close':
            match = all(20*max(u, v) <= 23*min(u, v)
                        for u, v in [(p, x.first), (q, x.last)])
        else:
            match = long(p, q) == long(x.first, x.last)
        if match:
            matched.append(y)
    if len(matched) >= 10:
        return fmean(base), fmean(matched), len(matched)


def evaluate(label, scores, verbose=False):
    # Columns are date, event indicator, baseline and proposed probability.
    if not scores:
        print(label, "no scores")
        return
    days = groups(scores, lambda z: z[0])
    def losses(rows):
        return [fmean((row[1]-row[k])**2 for row in rows) for k in (2, 3)]
    def totals(rows):
        return [round(sum(col), 6) for col in list(zip(*rows))[1:]]
    a, b = map(fmean, zip(*(losses(day) for day in days.values())))
    print(label, len(scores), len(days), "observed/base/model", totals(scores),
          "Brier", round(a, 6), round(b, 6), "gain", round(a-b, 6))
    if verbose:
        for tag, day in sorted(days.items()):
            print(tag, len(day), totals(day), *map(lambda v: round(v, 6), losses(day)))


def independent(pairs, refs, mode='class', strong=False, omit=None, details=False):
    scores = []
    for pair in pairs:
        x, y = pair
        if x.tag == omit:
            continue
        rates = [rate(refs, z, mode, strong, omit) for z in pair]
        if details:
            print("pair", mode, strong, x.tag, x.b, y.b, shape(pair),
                  int(joint(pair, strong)), rates)
        if None not in rates:
            a, b = rates
            scores.append((x.tag, joint(pair, strong), a[0]*b[0], a[1]*b[1]))
    evaluate(f"{mode} strong={strong} omit={omit}", scores, omit is None)


def cue(rows, a, cutoff, future=False):
    t = rows[a][1]
    if len(t) < 4 or (t[3]-cutoff if future else cutoff-t[3]) < 50*MS:
        return None
    if not regular(t) or t[3]-t[2] > 500*MS:
        return None
    end = t[3]+2*MS if future else cutoff
    if any(contested(rows, a, m, end) for m in t[:4]):
        return None
    return 2*(t[3]-t[2]) < t[2]-t[0]


def directed(records, issued, refs, future=False, omit=None, details=False):
    scores, counts = [], Counter()
    for x in issued:
        if x.tag == omit:
            continue
        rows = records[x.rec]
        if future and x.status != 'ok':
            continue
        cutoff = rows[x.b][1][3 if future else 2]
        signal = cue(rows, x.a, cutoff, future)
        if not future and omit is None:
            prefix = {i: (r, tuple(t for t in ts if t <= cutoff))
                      for i, (r, ts) in rows.items() if ts[0] <= cutoff}
            assert cue(prefix, x.a, cutoff) == signal
        if signal is None:
            counts['unavailable'] += 1
            continue
        result = rate(refs, x, 'class', False, omit)
        if result is None:
            counts['unsupported'] += 1
            continue
        counts[signal, x.status] += 1
        p = result[1]
        if details:
            print("cue", future, x.tag, x.a, x.b, signal, x.status, p,
                  x.actual is not None and x.actual < x.base)
        if x.status == 'ok':
            scores.append((x.tag, x.actual < x.base, p, .8*p+.2*signal))
    if omit is None:
        print(counts)
    evaluate(f"future={future} omit={omit}", scores, omit is None)


def diagnose(records, pairs, details):
    # Descriptions chosen after seeing the primary scores.
    blocks = groups(pairs, lambda p: p[0].rec)
    for rec, block in sorted(blocks.items()):
        k = sum(map(joint, block))
        print("REC", rec, k, len(block))
        if len(block) == max(map(len, blocks.values())):
            print("without", rec, sum(map(joint, pairs))-k, len(pairs)-len(block))
    for key, block in groups(pairs, lambda p: shape(p).count('L')).items():
        smaller = [min(1-x.actual/x.base for x in p) for p in block]
        print("long openings", key, len(block), "median smaller decrease", median(smaller))
    counts = Counter()
    for pair in pairs:
        if not joint(pair):
            continue
        a, b = [records[x.rec][x.b][1] for x in pair]
        ahead = max(a[2]-b[3], b[2]-a[3])/MS
        both = split(a) and split(b)
        counts[both, joint(pair, True), ahead >= 50] += 1
        if details:
            print("joint", pair[0].b, pair[1].b, "both split", both,
                  "strong", joint(pair, True), "best lead ms", ahead)
    print("joint by both split, strong, mark early enough", counts)


def panel(records, refs, dev, details):
    issued = trials(records)
    pairs = reciprocal(issued)
    assert len({x.b for pair in pairs for x in pair}) == 2*len(pairs)
    diagnose(records, pairs, details)
    for strong in (False, True):
        print("strong", strong, "margins", [sum(short(x.first, x.last, x.actual, strong)
              for x in col) for col in zip(*pairs)], "joint", sum(joint(p, strong) for p in pairs))
        print(Counter((shape(p), joint(p, strong)) for p in pairs))
        for key in [lambda p: 0, lambda p: p[0].tag, lambda p: (p[0].tag, shape(p)),
                    lambda p: (p[0].rec, p[0].role, p[1].role, shape(p))]:
            conditional(pairs, key, strong)
        independent(pairs, refs, strong=strong, details=details)
    print("joint W03 split fives", sum(all(split(records[x.rec][x.b][1]) for x in p)
                                       for p in pairs))
    independent(pairs, refs, mode='close', details=details)
    if dev:
        independent(pairs, refs, mode='local', details=details)
    directed(records, issued, refs, details=details)
    directed(records, issued, refs, future=True, details=details)
    if dev:
        for tag in DEV:
            independent(pairs, refs, omit=tag)
            independent(pairs, refs, strong=True, omit=tag)
            directed(records, issued, refs, omit=tag)
    for shift in (-2, 2):
        changed = reciprocal(trials(records, shift=shift))
        print("shift", shift, sum(joint(p) for p in changed), len(changed))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    dev = read(args.s01, DEV)
    refs = list(donors(dev))
    print("references by tag, long opening, shortening")
    print(Counter((rec[2:6], long(p, q), short(p, q, r)) for rec, _, p, q, r in refs))
    print("reference counts by long opening, shortening, strong")
    print(Counter((long(p, q), short(p, q, r), short(p, q, r, True))
                  for _, _, p, q, r in refs))
    if args.details:
        for rec, i, p, q, r in refs:
            print("reference", rec, i, long(p, q), short(p, q, r), short(p, q, r, True))
    panel(dev, refs, True, args.details)
    panel(read(args.s19a, ['103a']), refs, False, args.details)

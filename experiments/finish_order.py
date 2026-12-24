"""Forecast which of two overlapping annotated rows ends first. See finish-order-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from statistics import mean

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
MS = 10**6


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    rec: str
    role: int
    focal: str
    clicks: tuple
    complete: bool

    @property
    def t(self):
        return self.clicks[0]

    @property
    def g(self):
        return self.clicks[1]-self.t


def load(path, tags):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check S19A version')
    days = {t[2:5] for t in tags}  # unique in this version
    with path.open(encoding='utf8', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r['Tag'][2:5] not in days:
                continue
            n = int(r['nClicks'])
            gaps = []
            for j in range(1, n):
                v = round(D(r.get(f'ICI{j}') or 0)*10**9)
                if v <= 0:
                    break
                gaps.append(v)
            t = round(D(r['TsTo'])*10**9)
            yield Call(i, r['Tag'], r['REC'], int(r['Whale']), r['Focal'],
                       tuple(accumulate(gaps, initial=t)), len(gaps)+1 == n)


def disputed(rows):
    # Only a retrospective screen. Primary target uses local numbers, not credited callers.
    groups = defaultdict(list)
    bad = set()
    for m in rows:
        if m.focal == '1.0' and m.complete:
            groups[m.tag[2:5], len(m.clicks)].append(m)
    for g in groups.values():
        for a, b in combinations(g, 2):
            if a.tag == b.tag:
                continue
            offsets = [u-v for u, v in zip(a.clicks, b.clicks)]
            if all(abs(u-v) <= 2*MS for u, v in zip(offsets, offsets[1:])):
                bad.update((a.row, b.row))
    return bad


def group(d):
    return 0 if d < -25*MS else 2 if d > 25*MS else 1


@dataclass
class Pair:
    a: Call
    b: Call
    x: tuple
    labels: tuple
    y: int
    audits: tuple
    shift: int | None = None
    local: int | None = None


def eligible(seq, bad, dropped):
    counts = Counter(m.t for m in seq)
    used = set()
    for a, b in zip(seq, seq[1:]):
        if a.role == b.role:
            dropped['same role'] += 1
            continue
        if counts[a.t] != 1 or counts[b.t] != 1:
            dropped['tied'] += 1
            continue
        if min(len(a.clicks), len(b.clicks)) < 2 or b.t >= a.clicks[1]:
            dropped['no opening overlap'] += 1
            continue
        cut = max(a.clicks[1], b.clicks[1])
        if any(len(m.clicks) > 2 and m.clicks[2] <= cut for m in (a, b)):
            dropped['third click'] += 1
            continue
        if any(a.t <= t <= cut for r in seq if r not in (a, b) for t in r.clicks):
            dropped['other marks'] += 1
            continue
        if min(a.g, b.g) < 30*MS or max(a.g, b.g) > 400*MS:
            dropped['gap'] += 1
            continue
        if any(abs(u-v) <= 2*MS for u in a.clicks[:2] for v in b.clicks[:2]):
            dropped['near marks'] += 1
            continue

        def past(m):
            old = [r for r in seq if r.role == m.role and 0 < a.t-r.t <= 10000*MS]
            known = [r for r in old if len(r.clicks) >= 2 and r.clicks[1] < a.t]
            return len(old), known[-1].g if known else 100*MS

        h = b.t-a.t
        j = b.clicks[1]-a.clicks[1]
        # Integers in a common unit of 1/(300 million) for exact distance ties.
        x = (3*h, 3*j, 300*MS*(a.role == 1), 300*MS*(b.role == 1),
             *(v for m in (a, b) for count, gap in [past(m)] for v in (100*MS*count, 3*gap)))
        labels = group(h), group(j), group(h+4*(b.g-a.g))
        # Follow-up, never used to set x or labels.
        if not a.complete or not b.complete:
            dropped['incomplete'] += 1
            continue
        end_a, end_b = a.clicks[-1], b.clicks[-1]
        fresh = not {a.row, b.row}.intersection(used)
        if fresh:
            used.update((a.row, b.row))
        clear = all(abs(u-v) > 2*MS for u in a.clicks for v in b.clicks)
        flags = (min(end_a, end_b)-cut >= 50*MS, fresh, clear,
                 bad.isdisjoint((a.row, b.row)), abs(a.g-b.g) > 2*MS,
                 len(a.clicks) == len(b.clicks), len(a.clicks) != len(b.clicks),
                 labels[1] != labels[2], {a.focal, b.focal} == {'1.0', '0.0'}, '_' in a.rec)
        yield Pair(a, b, x, labels, group(end_b-end_a), flags)


def sample(path, tags):
    rows = list(load(path, tags))
    bad = disputed(rows)
    recs = defaultdict(list)
    for m in rows:
        if m.tag in tags:
            recs[m.rec].append(m)
    drops = Counter()
    pairs = []
    for key, members in sorted(recs.items()):
        block = list(eligible(sorted(members, key=lambda s: (s.t, s.row)), bad, drops))
        if len(block) >= 2:
            for i, p in enumerate(block):
                p.shift = block[i-1].labels[2]
        runs = []
        for p in block:
            if not runs or p.a.t-runs[-1][-1].a.t > 60000*MS:
                runs.append([])
            runs[-1].append(p)
        for run in runs:
            if len(run) > 1:
                for j, p in enumerate(run):
                    p.local = run[j-1].labels[2]
        pairs.extend(block)
    all_times = defaultdict(list)
    for r in rows:
        for t in r.clicks:
            all_times[r.tag].append((t, r.row))
    crowded = set()
    for times in all_times.values():
        seq = sorted(times)
        for i, (t, row) in enumerate(seq):
            for j in range(i+1, len(seq)):
                u, other = seq[j]
                if u-t > 2*MS:
                    break
                if other != row:
                    crowded.update((row, other))
    for p in pairs:
        p.audits += (crowded.isdisjoint((p.a.row, p.b.row)),)
    marks = {m for p in pairs for m in (p.a, p.b)}
    print('input rows, excerpts, incomplete, adjacent, exclusions',
          sum(map(len, recs.values())), len(recs), sum(not m.complete for g in recs.values() for m in g),
          len(pairs)+sum(drops.values()), dict(drops))
    print('pairs, excerpts, distinct rows, clicks', len(pairs), len({p.a.rec for p in pairs}),
          len(marks), sum(len(m.clicks) for m in marks))
    return pairs


def lead(p, n):
    return p.b.t-p.a.t+(n-1)*(p.b.g-p.a.g)


def forecast(test, train, short=False):
    for p in test:
        pool = [q for q in train if q.a.tag != p.a.tag]
        assert len(pool) >= (1 if short else 25)

        def distance(q):
            return sum(abs(x-y) for x, y in zip(p.x, q.x)), q.a.row

        votes = Counter(q.y for q in sorted(pool, key=distance)[:25])
        base = tuple(1+votes[i] for i in range(3))
        scores = []
        by_lead = sorted(pool, key=lambda q: (abs(lead(p, 5)-lead(q, 5)), q.a.row))
        hist = Counter(q.y for q in by_lead[:25])
        simple = tuple(1+hist[i] for i in range(3))
        choices = (None, *p.labels, p.shift, 'tie', group(lead(p, 4)), None, p.labels[2], p.local)
        for j, label in enumerate(choices):
            source = simple if j in (7, 8) else base
            weights = [n*(1+(i == label)) for i, n in enumerate(source)]
            if label == 'tie':
                weights = [0, 1, 0]
            loss = sum((w/sum(weights)-(p.y == i))**2 for i, w in enumerate(weights))
            wins = [i for i, w in enumerate(weights) if w == max(weights)]
            scores.append((loss, (p.y in wins)/len(wins), int(len(wins) > 1)))
        yield p, base, scores


def report(name, out):
    if not out:
        print(name, 'empty')
        return
    days = Counter(p.a.tag for p, _, _ in out)
    y = Counter(p.y for p, _, _ in out)
    losses = [sum(s[j][0]/days[p.a.tag] for p, _, s in out)/len(days) for j in range(10)]
    print(name, 'N dates', len(out), len(days), 'B/tie/A', *(y[i] for i in range(3)),
          'history first second fifth shifted* tie fourth simple boosted local*', *(round(z, 7) for z in losses),
          'gain', round(losses[0]-losses[3], 7))
    if name == 'all':
        print('hard hits (split ties)', *[sum(s[j][1] for _, _, s in out) for j in range(4)],
              'plural maxima', *[sum(s[j][2] for _, _, s in out) for j in range(4)])


def panel(rows, train, tags, details):
    out = list(forecast(rows, train))
    for tag in tags:
        report(tag, [r for r in out if r[0].a.tag == tag])
    report('all', out)
    print('projection confusion truth, prediction', dict(Counter((p.y, p.labels[2]) for p in rows)))
    print('*compare shifts only on matching rotation subsets')
    report('local', [r for r in out if r[0].local is not None])
    report('near predecessor', [r for r in out if r[0].local is not None and
           any(q.a.rec == r[0].a.rec and 0 < r[0].a.t-q.a.t <= 60000*MS for q in rows)])
    for tag in tags:
        report('fixed omit '+tag, [r for r in out if r[0].a.tag != tag])
    report('rotatable', [r for r in out if r[0].shift is not None])
    for i, name in enumerate('future disjoint clear undisputed different equal-count unequal-count disagree focal complete-rec isolated'.split()):
        report(name, [r for r in out if r[0].audits[i]])
    if details:
        for p, base, scores in out:
            print('case', p.a.tag, p.a.row, p.b.row, p.y, *p.labels, p.shift, *base,
                  ''.join(str(int(z)) for z in p.audits), *[round(z[0], 8) for z in scores])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', type=Path)
    parser.add_argument('--later', action='store_true')
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    dev = sample(args.table, DEV)
    panel(dev, dev, DEV, args.details)
    for omit in DEV:
        part = [r for r in dev if r.a.tag != omit]
        minimum = len(part)-max(Counter(p.a.tag for p in part).values())
        report(f'refit omit {omit} min {minimum}', list(forecast(part, part, short=True)))
    if args.later:
        panel(sample(args.table, LATER), dev, LATER, args.details)

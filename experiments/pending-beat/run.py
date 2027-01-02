"""At the first intervening B, forecast the remaining wait for A."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from math import exp, log
from pathlib import Path
from statistics import NormalDist, mean, median
from typing import NamedTuple

TAGS = '106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a'.split()
Z = NormalDist()
D = Decimal


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Expected the pinned S19A table')
    groups = defaultdict(list)
    t, role, clicks = {}, {}, {}
    with path.open(encoding='utf-8') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row['Tag'][2:]
            if tag not in TAGS:
                continue
            groups[tag, row['REC'], row['Bout']].append(i)
            role[i] = int(row['Whale'])
            t[i] = D(row['TsTo'])
            clicks[i] = [t[i]]
            for k in range(1, 41):
                gap = D(row['ICI'+str(k)] or '0')
                if gap > 0:
                    clicks[i].append(clicks[i][-1]+gap)
    ties, suspect = set(), set()
    for seq in groups.values():
        seq.sort(key=t.get)
        freq = Counter(t[i] for i in seq)
        ties.update(i for i in seq if freq[t[i]] > 1)
        for k, i in enumerate(seq):
            if i-2 in (899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799):
                suspect.add(i)
            for j in seq[k+1:]:
                if t[j]-clicks[i][-1] >= D('.001'):
                    break
                if role[i] != role[j] and any(abs(x-y) < D('.001') for x in clicks[i] for y in clicks[j]):
                    suspect.update((i, j))
    return groups, t, role, ties, suspect


def history(ids, t):
    used = ids[-1:]
    intervals = []
    for i in ids[-6:-1][::-1]:
        gap = t[used[-1]]-t[i]
        if gap > 30:
            break
        intervals.append(gap)
        used.append(i)
    if len(intervals) >= 2 and D('1.5') <= median(intervals) <= 8:
        return median(intervals), used


class Beat(NamedTuple):
    key: tuple
    anchor: int
    d: Decimal
    p: Decimal
    q: Decimal
    steady: bool
    both: bool
    a: int | None
    b: int | None

    @property
    def group(self):
        tag = self.key[0]
        return {'091b': '090b', '134a': '133a'}.get(tag, tag)


def project(groups, t, role, bad, flow):
    beats = []
    for key, seq in groups.items():
        past = defaultdict(list)
        for k, i in enumerate(seq):
            a = role[i]
            past[a].append(i)
            ah = history(past[a], t)
            if not ah:
                flow['no period'] += 1
                continue
            p, ai = ah
            d = t[i]+p
            first_a = next((j for j in seq[k+1:] if role[j] == a), None)
            if first_a and t[first_a] < d:
                flow['early'] += 1
                continue
            last = next((j for j in reversed(seq) if role[j] != a and t[j] < d), None)
            if last is None or d-t[last] > 10:
                flow['no recent B'] += 1
                continue
            b = role[last]
            bs = [j for j in seq if role[j] == b]
            bh = history([j for j in bs if t[j] < d], t)
            if not bh:
                flow['no B history'] += 1
                continue
            q, bi = bh
            if bad.intersection(ai+bi):
                flow['history flag'] += 1
                continue

            def steady(ids, m):
                return all(abs(t[x]-t[y]-m) <= D('.5') for x, y in zip(ids, ids[1:]))

            sa = steady(ai, p)
            first_b = next((j for j in bs if t[j] >= d), None)
            beats.append(Beat(key+(a, b), i, d, p, q, sa, sa and steady(bi, q), first_a, first_b))
    return beats


def issue(c, t, bad):
    if not c.b or t[c.b]-c.d >= c.p/2:
        return 'no B in window'
    if c.a and t[c.a] <= t[c.b]:
        return 'A first or tied'
    return 'B flag' if c.b in bad else 'issued'


def outcome(c, x, t, bad):
    if not c.a or t[c.a]-c.d-x > 10:
        return 'missing'
    return 'A flag' if c.a in bad else 'scored'


def clock(p, u, weight=1):
    def f(s):
        return Z.cdf(log((u+s)/p)/.35)
    start, cut, end = f(0), f(1), f(10)
    mass = weight*(cut-start)
    half = (mass+end-cut)/2
    level = start+half/weight if half <= mass else cut+(half-mass)
    return p*exp(.35*Z.inv_cdf(level))-u


def stats(c, x, t):
    y = float(t[c.a]-c.d-x)
    p, u = float(c.p), float(c.p+x)
    shared, fixed = float((c.p+c.q)/2), 4.2865875
    base = [clock(p, u), clock(p, u, 2), clock(shared, u), clock(fixed, u),
            clock(p, u, .5), .5, clock(shared, u, 2), clock(fixed, u, 2)]
    loss = [abs(m-y) for m in base]
    return [int(y<=1), loss[0]-loss[1], *loss]


def old_probability(c, x):
    u = float(c.p+x)
    lo, hi = max(0, .5-float(x)), float(c.p/2-x)

    def f(s):
        return Z.cdf(log((u+s)/float(c.p))/.35)
    return (f(min(1, hi))-f(lo))/(f(hi)-f(lo))


def report(label, rows, t):
    if not rows:
        print(label, 0)
        return
    by = defaultdict(list)
    for c, x in rows:
        by[c.group].append(stats(c, x, t))
    means = [[mean(v) for v in zip(*values)] for values in by.values()]
    omit = [mean(z[1] for z in means if z is not r) for r in means if len(means)>1]
    obs = [z for vs in by.values() for z in vs]
    print(label, len(rows), len(by), sum(z[0] for z in obs), sum(z[1]>0 for z in obs),
          *(round(mean(v), 6) for v in zip(*means)),
          'omit', (min(omit), max(omit)) if omit else '-')


def bin_wait(c, x, t):
    y = t[c.a]-c.d-x
    return 0 if y <= D('.15') else 1 if y <= 1 else 2


def probability(label, rows, t):
    values = defaultdict(list)
    for c, x in rows:
        def f(s):
            return Z.cdf(log(float((c.p+x+s)/c.p))/.35)

        r = (f(1)-f(0))/(f(10)-f(0))
        hit = int(bin_wait(c, x, t)<2)
        values[c.group].append(((hit-r)**2, (hit-2*r/(1+r))**2))
    print('probability', label, Counter(bin_wait(c, x, t) for c, x in rows),
          [mean(mean(v[j] for v in group) for group in values.values()) for j in (0, 1)] if rows else [])


def audit(scored, paired, controls, issued, t):
    # Descriptive comparison restricted to groups containing both offsets.
    common = {c.group for c, x in scored if x>D('.5')} & {c.group for c, x in scored if x<=D('.5')}
    for cut in (False, True):
        sample = [(c, x) for c, x in scored if (x>D('.5')) == cut]
        report('common groups '+str(cut), [z for z in sample if z[0].group in common], t)
        n = sum((x>D('.5')) == cut for x in issued)
        hit = sum(bin_wait(c, x, t)<2 for c, x in sample)
        print('bounds', cut, n, hit, hit+n-len(sample))
        if not cut:
            report('early entry', sample, t)
        probability('late' if cut else 'early', sample, t)
    probability('all', scored, t)
    for name, keep in [('150ms', lambda c, x: t[c.a]-t[c.b]>D('.15')),
                       ('late', lambda c, x: x>D('.5'))]:
        remaining = {c.group for c, x in scored if keep(c, x)}
        report('same groups '+name, [z for z in scored if z[0].group in remaining], t)
    for late in (False, True):
        pairs = [(r, s) for r, s in zip(paired, controls) if not late or r[1]>D('.5')]
        print('paired table', late, len({v.anchor for _, (v, x) in pairs}),
              Counter((bin_wait(*r, t), bin_wait(*s, t)) for r, s in pairs))
        for j, name in enumerate(('real', 'control')):
            rows = [z[j] for z in pairs]
            probability(name, rows, t)
            if late:
                report('late '+name, rows, t)
        by = defaultdict(list)
        for (c, x), (v, y) in pairs:
            a, b = stats(c, x, t), stats(v, y, t)
            by[c.group].append((a[0]-b[0], a[1]-b[1]))
        for g in sorted(by):
            rest = [r for k, r in by.items() if k != g]
            if rest:
                print('pair omit', g, [mean(mean(v[j] for v in r) for r in rest) for j in (0, 1)])


def run(groups, t, role, bad):
    flow = Counter()
    beats = project(groups, t, role, bad, flow)
    scored, old, upper, disjoint, paired, controls = [], [], [], [], [], []
    end, issued = {}, []
    for c in sorted(beats, key=lambda v: (t.get(v.b, D('Infinity')), v.anchor)):
        status = issue(c, t, bad)
        flow[status] += 1
        if status != 'issued':
            continue
        x = t[c.b]-c.d
        # Reconstruct the issue using only the prefix, keeping QC frozen.
        key = c.key[:3]
        prefix = {key: [j for j in groups[key] if t[j]<=t[c.b]]}
        assert c._replace(a=None) in project(prefix, t, role, bad, Counter())
        issued.append(x)
        result = outcome(c, x, t, bad)
        flow['A', result] += 1
        print('issue', c.key[0], c.anchor, c.b, c.a, x, result, c.steady, c.both,
              t[c.a]-t[c.b] if c.a else '-')
        if result != 'scored':
            continue
        scored.append((c, x))
        if t[c.a]-c.d < c.p/2:
            upper.append((c, x))
            if t[c.a]-c.d > D('.5'):
                old.append((c, x))
                print('selected', c.b, c.a, c.p/2-x, old_probability(c, x))
        block = c.key[:3]
        if block not in end or t[c.b] > end[block]:
            disjoint.append((c, x))
            end[block] = t[c.a]
        pool = [v for v in beats if v.key == c.key and v != c and x < v.p/2
                and (not v.a or t[v.a] > v.d+x) and (not v.b or t[v.b] > v.d+x)]
        if pool:
            v = min(pool, key=lambda z: (abs(z.d-c.d), z.anchor))
            state = outcome(v, x, t, bad)
            flow['control', state] += 1
            print('match', c.b, v.anchor, v.a, state)
            if state == 'scored':
                paired.append((c, x))
                controls.append((v, x))
        else:
            flow['no control'] += 1
    audit(scored, paired, controls, issued, t)
    print('flow', len(beats), flow)
    print('caps and expected', sum(c.p/2-x<=1 for c, x in old), sum(old_probability(*z) for z in old))
    report('all', scored, t)
    for g in sorted({c.group for c, x in scored}):
        subset = [z for z in scored if z[0].group == g]
        report(g, subset, t)
        print('split', g, Counter((x>D('.5'), t[c.a]-t[c.b]<=1) for c, x in subset))
    report('already late', [(c, x) for c, x in scored if x>D('.5')], t)
    report('old', old, t)
    report('other', [z for z in scored if z not in old], t)
    report('upper', upper, t)
    report('outside', [z for z in scored if z not in upper], t)
    report('paired', paired, t)
    report('controls', controls, t)
    report('150ms', [(c, x) for c, x in scored if t[c.a]-t[c.b]>D('.15')], t)
    report('steady', [z for z in scored if z[0].steady], t)
    report('both', [z for z in scored if z[0].both], t)
    report('disjoint', disjoint, t)
    for skip in [('061b',), ('119b', '090b', '091b')]:
        report('without '+str(skip), [z for z in scored if z[0].key[0] not in skip], t)


if __name__ == '__main__':
    groups, t, role, ties, suspect = load(Path(sys.argv[1]))
    print('marks, blocks, ties, suspect', len(t), len(groups), len(ties), len(suspect))
    run(groups, t, role, ties | suspect)
    print('ties only')
    run(groups, t, role, ties)

"""Signed timing forecasts on pinned S19A annotations. No packages needed."""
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


class Case(NamedTuple):
    block: tuple
    d: Decimal
    cue: int
    b: int
    after: int | None
    p: float
    q: float
    elapsed: float
    e: float
    steady: bool
    both: bool

    @property
    def group(self):
        tag = self.block[0]
        return {'091b': '090b', '134a': '133a'}.get(tag, tag)


def collect(groups, t, role, bad):
    flow = Counter()
    cases = []
    for key, seq in groups.items():
        past = defaultdict(list)
        for k, i in enumerate(seq):
            a = role[i]
            past[a].append(i)
            ah = history(past[a], t)
            if not ah:
                flow['no A history'] += 1
                continue
            p, ai = ah
            d = t[i]+p
            cue = next((j for j in seq[k+1:] if role[j] == a), None)
            if cue and t[cue] < d:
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
            if not cue:
                flow['no A'] += 1
                continue
            if t[cue]-d >= p/2 or t[cue]-t[i] > 12:
                flow['outside'] += 1
                continue
            if cue in bad:
                flow['A flag'] += 1
                continue
            e = t[cue]-d
            kind = 'late' if e > D('.5') else 'near'
            target = next((j for j in bs if d <= t[j] <= d+10), None)
            after = next((j for j in bs if t[cue] < t[j] <= d+10), None)
            for name, row in [('first', target), ('after', after)]:
                status = 'missing' if not row else 'flag' if row in bad else 'scored'
                flow[kind, name, status] += 1
            if not target or target in bad:
                continue

            def steady(ids, m):
                return all(abs(t[x]-t[y]-m) <= D('.5') for x, y in zip(ids, ids[1:]))

            sa = steady(ai, p)
            cases.append(Case(key+(a, b), d, cue, target, None if after in bad else after,
                              float(p), float(q), float(d-t[last]), float(e),
                              sa, sa and steady(bi, q)))
    print('flow', sum(map(len, groups.values())), flow)
    return sorted(cases, key=lambda x: (x.d, x.cue))


def wait(m, u, h):
    def cdf(x):
        return Z.cdf(log(x/m)/.35) if x else 0
    return m*exp(.35*Z.inv_cdf((cdf(u)+cdf(u+h))/2))-u


def stats(c, t, mode='first'):
    y = float(t[c.after if mode == 'replace' else c.b]-c.d)
    offset = c.e if mode == 'live' else 0
    u, h = c.elapsed+offset, 10-offset
    own, fixed, shared = (wait(m, u, h) for m in (c.q, 4.2865875, (c.p+c.q)/2))
    predictions = own, own+c.e/2, fixed, shared, own+.5, own-c.e/2
    loss = [abs(y-offset-min(h, max(0, v))) for v in predictions]
    return loss+[y-offset-own, y+c.elapsed-c.q]


def average(cases, values):
    by = defaultdict(list)
    for c in cases:
        by[c.group].append(values[c])
    return mean(map(mean, by.values()))


def hindsight(rows, t, mode):
    # Between a crossing and a clip, each absolute loss is linear.
    cuts = {0., 1.}
    terms = {}
    for c in rows:
        residual = stats(c, t, mode)[6]
        end = float(t[c.after if mode == 'replace' else c.b]-c.d)
        headroom = 10-end+residual
        terms[c] = residual, headroom
        cuts.update(x/c.e for x in (residual, headroom) if 0 < x < c.e)

    def gain(f):
        return average(rows, {c: abs(r)-abs(r-min(h, f*c.e)) for c, (r, h) in terms.items()})

    return max((gain(f), f) for f in cuts)


def report(label, rows, t, mode='first'):
    if not rows:
        print(label, 0)
        return
    by = {c: stats(c, t, mode) for c in rows}
    groups = Counter(c.group for c in rows)
    gains = {c: v[0]-v[1] for c, v in by.items()}
    leave = [average([c for c in rows if c.group != g], gains) for g in groups if len(groups)>1]
    losses = [average(rows, {c: v[i] for c, v in by.items()}) for i in range(7)]
    print('audit', label, 'best gain, fraction', hindsight(rows, t, mode),
          'pooled', mean(v[0] for v in by.values()), mean(v[1] for v in by.values()))
    print(label, len(rows), len(groups), sum(v[6]>0 for v in by.values()),
          sum(v[7]>.5 for v in by.values()), sum(x>0 for x in gains.values()),
          'losses', *(round(x, 6) for x in losses), 'omit', (min(leave), max(leave)) if leave else '-')


def run(cases, t):
    late = [c for c in cases if c.e > .5]
    near = [c for c in cases if c.e <= .5]
    common = [c for c in late if c.after]
    live = [c for c in late if c.b == c.after]
    print('before and >150ms', len(late)-len(live), sum(t[c.cue]-t[c.b]>D('.15') for c in late))
    for c in late:
        print('case', c.block[0], c.cue, c.b, c.after, c.e, float(t[c.b]-t[c.cue]),
              c.steady, c.both, *stats(c, t))
        if c.b != c.after:
            print('change', c.cue, float(t[c.b]-c.d), stats(c, t)[6],
                  stats(c, t, 'replace')[6] if c.after else None)
    print('before threshold', sum(t[c.b]-c.d <= D('.5') for c in late))
    report('all', late, t)
    report('common', common, t)
    report('replaced', common, t, 'replace')
    report('live', live, t, 'live')
    report('live150', [c for c in live if t[c.b]-t[c.cue]>D('.15')], t, 'live')
    report('steady', [c for c in late if c.steady], t)
    report('both', [c for c in late if c.both], t)
    report('near', near, t)
    for g in sorted({c.group for c in late}):
        report(g, [c for c in late if c.group == g], t)
    for skip in [('061b',), ('119b', '090b', '091b')]:
        report('without '+str(skip), [c for c in late if c.block[0] not in skip], t)

    ends, sub, matches, rotated = {}, [], {}, {}
    for c in late:
        key = c.block[:3]
        if key not in ends or ends[key] < c.d:
            sub.append(c)
            ends[key] = t[c.b]
        controls = [x for x in near if x.block == c.block and x.b != c.b]
        if controls:
            x = min(controls, key=lambda x: (abs(x.d-c.d), x.cue))
            matches[c] = stats(c, t)[6]-stats(x, t)[6]
            print('match', c.cue, x.cue, matches[c])
        rotated[c] = mean(stats(c._replace(e=x.e), t)[1] for x in late if x.block == c.block)
    report('disjoint', sub, t)
    print('matched', len(matches), average(matches, matches) if matches else None)
    for g in sorted({c.group for c in matches}):
        rest = [c for c in matches if c.group != g]
        if rest:
            print('match omit', g, average(rest, matches))
    print('rotated', average(late, rotated) if late else None)


if __name__ == '__main__':
    groups, t, role, ties, suspect = load(Path(sys.argv[1]))
    print('blocks, ties, suspect', len(groups), len(ties), len(suspect))
    run(collect(groups, t, role, ties | suspect), t)
    print('ties only')
    run(collect(groups, t, role, ties), t)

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


class Case(NamedTuple):
    block: tuple
    cue: int
    end: int
    error: float
    wait: float
    periods: tuple
    elapsed: float
    target: float


def group(c):
    tag = c.block[0]
    return {'091b': '090b', '134a': '133a'}.get(tag, tag)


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


def collect(groups, t, role, bad):
    flow = Counter()
    panels = defaultdict(list)
    for key, seq in groups.items():
        flow['marks'] += len(seq)
        past = defaultdict(list)
        for k, i in enumerate(seq):
            if not k:
                past[role[i]].append(i)
                continue
            b = seq[k-1]
            a_role, b_role = role[i], role[b]
            a = history(past[a_role], t)
            prev = history(past[b_role], t)
            past[a_role].append(i)
            if a_role == b_role or t[i]-t[b] > 10:
                continue
            flow['switch'] += 1
            if not a or not prev:
                continue
            pa, ha = a
            pb, hb = prev
            flow['histories'] += 1
            gap = t[i]-t[ha[0]]
            e = gap-pa
            if gap > 12 or abs(e) <= D('.5') or 2*abs(e) >= pa:
                continue
            flow['offbeat'] += 1
            if bad.intersection(ha+hb+[i]):
                continue
            sign = 'late' if e > 0 else 'early'
            flow['issued', sign] += 1
            tail = seq[k+1:]
            bs = [j for j in tail if role[j] == b_role]
            other = next((j for j in tail if role[j] == a_role), None)

            def usable(j, start, label):
                if j is None or t[j]-t[start] > 10:
                    flow[label, sign, 'missing'] += 1
                elif j in bad:
                    flow[label, sign, 'flagged'] += 1
                else:
                    return True
                return False

            if not usable(bs[0] if bs else None, i, 'B1'):
                continue
            first = bs[0]
            block = key+(a_role, b_role)
            args = (float(e), float(t[first]-t[i]))
            periods = (float(pb), float((pa+pb)/2), 4.2865875)
            c = Case(block, i, first, *args, periods, float(t[i]-t[b]), args[1])
            panels['B1'].append(c)
            if usable(bs[1] if len(bs) > 1 else None, first, 'B2'):
                panels['matched'].append(c)
                panels['B2'].append(Case(block, i, bs[1], *args, periods, 0, float(t[bs[1]]-t[first])))
            if usable(other, i, 'A1'):
                panels['A1'].append(Case(block, i, other, *args, (float(pa), *periods[1:]), 0,
                                         float(t[other]-t[i])))
    print('flow', dict(flow))
    return panels


def forecast(m, u):
    lo = Z.cdf(log(u/m)/.35) if u else 0
    hi = Z.cdf(log((u+10)/m)/.35)
    return m*exp(.35*Z.inv_cdf((lo+hi)/2))-u


def adjust(x, e):
    return min(10, max(0, x+e/2))


def score(cases, detail):
    blocks = defaultdict(list)
    for c in cases:
        blocks[c.block].append(c.error)
    result = []
    for c in cases:
        own, shared, fixed = [forecast(m, c.elapsed) for m in c.periods]
        pred = [own, shared, fixed, adjust(own, c.error), adjust(own, -c.error)]
        loss = [abs(x-c.target) for x in pred]
        loss.extend(mean(abs(adjust(own, s*e)-c.target) for e in blocks[c.block]) for s in (1, -1))
        if detail:
            print('case', c.block[0], c.cue, c.end, c.error, c.target, *pred)
        result.append((group(c), c.error, loss))
    return result


def summarize(key, scores):
    by_group = defaultdict(list)
    for g, _, loss in scores:
        by_group[g].append(loss)
    if not scores:
        return
    avg = [list(map(mean, zip(*rows))) for rows in by_group.values()]
    vals = list(map(mean, zip(*avg)))
    print(key, len(scores), len(by_group), *(round(1000*x, 3) for x in vals),
          'gain', *(round(1000*(vals[0]-x), 3) for x in vals[3:5]))


def report(name, cases, t, detail):
    print('panel', name)
    rows = score(cases, detail)
    summarize('all', rows)
    if not detail:
        return
    for g in sorted(set(r[0] for r in rows)):
        summarize(g, [r for r in rows if r[0] == g])
        summarize('omit '+g, [r for r in rows if r[0] != g])
    for sign in (-1, 1):
        summarize('sign '+str(sign), [r for r in rows if r[1]*sign > 0])
    summarize('later', score([c for c in cases if c.wait > .15], False))
    separate, last = [], {}
    for c in cases:
        key = c.block[:3]
        if key not in last or t[c.cue] > last[key]:
            separate.append(c)
            last[key] = t[c.end]
    summarize('disjoint', score(separate, False))


def challenge(groups, t, role, bad, panels):
    # Reconstruct each predictor from the strictly earlier prefix.
    refs = {c.cue: c for c in panels['A1']}
    partner = {c.cue: c for c in panels['B1']}
    matched, all_a = [], []
    for key, seq in groups.items():
        free = None
        for k, i in enumerate(seq):
            if k == 0 or i in bad:
                continue
            b = seq[k-1]
            if role[b] == role[i] or t[i]-t[b] > 10:
                continue
            a = history([j for j in seq[:k] if role[j] == role[i]], t)
            prev = history([j for j in seq[:k] if role[j] == role[b]], t)
            if not a or not prev or bad.intersection(a[1]+prev[1]):
                continue
            pa, ha = a
            gap = t[i]-t[ha[0]]
            e = gap-pa
            if gap > 12 or not D('.5') < abs(e) < pa/2:
                continue
            if i in partner:
                c = partner[i]
                assert (float(e), float(prev[0]), float(t[i]-t[b])) == (c.error, c.periods[0], c.elapsed)
            other = next((j for j in seq[k+1:] if role[j] == role[i]), None)
            if other is None or other in bad or t[other]-t[i] > 10:
                continue
            earlier = [t[j]-t[h] for j, h in zip(ha, ha[1:])]
            stable = max(abs(x-pa) for x in earlier) <= D('.5')
            y = float(t[other]-t[i])
            own = forecast(float(pa), 0)
            fixed = D('4.2865875')
            centers = [gap, median([gap]+earlier[:4]), (pa+fixed)/2, (gap+fixed)/2]
            preds = [own, adjust(own, float(e))]+[forecast(float(x), 0) for x in centers]
            losses = [abs(p-y) for p in preds]
            g = {'091b': '090b', '134a': '133a'}.get(key[0], key[0])
            all_a.append((g, losses))
            if i not in refs:
                continue
            c = partner[i]
            assert refs[i].end == other and refs[i].target == y
            base = forecast(c.periods[0], c.elapsed)
            b_losses = [abs(p-c.target) for p in (base, adjust(base, c.error))]
            keep = free is None or t[i] > free
            if keep:
                free = max(t[other], t[c.end])
            matched.append((g, losses+b_losses, min(y, c.wait) > .15, keep, stable))
    assert len(matched) == len(refs)

    def compare(label, rows, pooled=False):
        by_group = defaultdict(list)
        for g, loss, *_ in rows:
            by_group['pooled' if pooled else g].append(loss)
        if rows:
            means = [list(map(mean, zip(*v))) for v in by_group.values()]
            vals = list(map(mean, zip(*means)))
            gains = [vals[0]-vals[1]]
            if len(vals) == 8:
                gains += [vals[6]-vals[7], gains[0]-(vals[6]-vals[7])]
            print('check', label, len(rows), len(by_group), *(round(1000*v, 3) for v in vals),
                  'gains', *(round(1000*x, 3) for x in gains))

    compare('all-A', all_a)
    compare('paired', matched)
    compare('pooled', matched, True)
    for idx, label in enumerate(('later', 'separate', 'steady'), 2):
        compare(label, [row for row in matched if row[idx]])
    compare('irregular', [row for row in matched if not row[4]])
    for g in sorted(set(row[0] for row in matched)):
        compare(g, [r for r in matched if r[0] == g])
        compare('omit-'+g, [r for r in matched if r[0] != g])
    for name, cases in panels.items():
        values = defaultdict(set)
        for c in cases:
            values[c.block].add(c.error)
        print('rotations', name, len(values), sum(len(x) > 1 for x in values.values()),
              sum(len(values[c.block]) > 1 for c in cases))


if __name__ == '__main__':
    groups, t, role, ties, suspect = load(Path(sys.argv[1]))
    print('groups', len(groups), 'tied marks', len(ties), 'other flags', len(suspect-ties))
    for strict in (True, False):
        print('screen', strict)
        bad = ties | suspect if strict else ties
        panels = collect(groups, t, role, bad)
        for name, cases in panels.items():
            report(name, cases, t, strict)
        challenge(groups, t, role, bad, panels)

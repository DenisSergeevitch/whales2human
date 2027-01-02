"""Rank marked starts without looking ahead to choose eligible waits."""
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'join-end-audit'))
import run as prior

U = prior.U
DAY = prior.LARGEST
MODELS = {'baseline': [0, 1, 2, 3], 'restart': [0, 1, 2, 3, 4],
          'shift': [0, 1, 2, 3, 5], 'click': [0, 1, 2, 3, 6]}


def restarts(clicks):
    return [t for j, t in enumerate(clicks) if not j or t-clicks[j-1] > U]


def history(a, b):
    return (a, restarts(a), restarts(b),
            [p for p, q in zip(a, a[1:]) if q-p > U])


def features(t, h):
    a, ar, br, ended = h

    def n(seq, lo, hi):
        return bisect_left(seq, t-lo*U) - bisect_left(seq, t-hi*U)

    # Only a run followed by another *visible* restart can be closed for good.
    # Handle the current visible run separately, even if the table ends here.
    q = bisect_left(ar, t)
    last = a[bisect_left(a, t)-1] if q else None
    settled = max(0, q-1)
    recent = settled > 0 and ended[settled-1] >= t-2*U
    count = (bisect_left(ended, t-2*U, 0, settled)
             - bisect_left(ended, t-60*U, 0, settled))
    if last is not None:
        recent |= U//4 < t-last <= 2*U
        count += 2*U < t-last <= 60*U
    return [math.log1p(n(br, 0, 60)), math.log1p(n(ar, 1, 60)),
            math.log1p(count), int(recent), int(n(ar, 0, 1) > 0),
            int(n(ar, 10, 11) > 0), int(n(a, 0, 1) > 0)]


@dataclass
class Risk:
    day: str
    tag: str
    line: int
    time: int
    origins: list
    x: np.ndarray
    old: np.ndarray
    target: bool

    def original(self):
        assert self.target and self.old[0]
        return Risk(self.day, self.tag, self.line, self.time,
                    [p for p, use in zip(self.origins, self.old) if use],
                    self.x[self.old], np.ones(sum(self.old), dtype=bool), True)


def panels(root, drop_copies=False):
    waits, old_sets, _ = prior.cohort(root, verbose=False)
    targets = {(waits[i]['tag'], waits[i]['E'], waits[i]['E']+e):
               {waits[j]['E'] for j in risk} for i, risk, e in old_sets}
    assert len(targets) == 959 and sum(map(len, targets.values())) == 100565
    original = {(w['tag'], w['E']): w['L'] for w in waits}
    assert len(original) == len(waits)
    rows = prior.old.load(root, prior.old.manifest())
    dates = prior.old.tag_dates(rows)
    by_tag = defaultdict(list)
    for r in rows:
        if r['focal'] in (0, 1):
            by_tag[r['tag']].append(r)
    first = {}
    data = []
    summary = Counter()
    for tag in sorted(by_tag):
        group = by_tag[tag]
        b = sorted({x for r in group if r['focal'] == 1 for x in r['clicks']})
        if not b:
            continue
        day = dates[tag]
        first.setdefault(day, tag)
        other = [r for r in group if r['focal'] == 0]
        if drop_copies:
            good = [r for r in other if not prior.old.shared_click(r, b)]
            summary['deleted A rows'] += len(other)-len(good)
            other = good
        a = sorted({x for r in other for x in r['clicks']})
        h = history(a, b)
        starts = {}
        for r in group:
            if r['focal'] == 1:
                starts.setdefault(r['start'], r['line'])
                summary['B rows'] += 1
        summary.update({'B times': len(b), 'B starts': len(starts), 'A times': len(a)})
        dur = [min(q-p, 60*U) for p, q in zip(b, b[1:])] + [60*U]
        for k, t in enumerate(b):
            if not k:
                summary['no prior'] += int(t in starts)
                continue
            if t-b[k-1] > 60*U:
                summary['over horizon'] += int(t in starts)
                continue
            if t not in starts:
                summary['continuations'] += 1
                continue
            e, p = t-b[k-1], b[k-1]
            origins = [p] + [v for v, d in zip(b, dur) if d >= e and v != p]
            old = np.array([original.get((tag, v), -1) >= e for v in origins])
            key = tag, p, t
            target = key in targets
            if target:
                assert {v for v, yes in zip(origins, old) if yes} == targets.pop(key)
            x = np.array([features(v+e, h) for v in origins])
            data.append(Risk(day, tag, starts[t], t, origins, x, old, target))
            summary['events'] += 1
            summary['old events'] += target
            summary['competitors past last mark'] += sum(
                v+e > max(b[-1], a[-1] if a else b[-1]) for v in origins)
            summary['entries at original events'] += target*len(origins)
            summary['entries'] += len(origins)
    assert not targets
    assert summary['events'] + summary['no prior'] + summary['over horizon'] == summary['B starts']
    print(dict(summary))
    return data, set(first.values())


def held_scores(data):
    """Return event and competitor scores on each omitted date."""
    n = np.array([len(s.x) for s in data])
    days = np.array([s.day for s in data])
    X = np.vstack([s.x for s in data])
    scores = np.empty((len(X), len(MODELS)))
    for d in sorted(set(days)):
        keep = days != d
        n_train = n[keep]
        idx = np.cumsum(n_train)-n_train
        mask = keep.repeat(n)
        for j, cols in enumerate(MODELS.values()):
            Z = X[:, cols]
            coef = prior.fit(Z[mask], idx, n_train)
            scores[~mask, j] = Z[~mask] @ coef
    return np.split(scores, np.cumsum(n)[:-1])


def limits(block, old):
    """All subsets of optional alternatives. Retain the target in either case."""
    required = old.copy()
    required[0] = True
    fixed = np.exp(block[required, :2]).sum(0)
    extra = block[~required, :2]
    order = np.argsort(extra[:, 0] - extra[:, 1])

    def best(keys, choose):
        terms = np.vstack((fixed, np.exp(extra[keys])))
        sums = np.cumsum(terms, axis=0)
        return block[0, 1] - block[0, 0] + choose(np.log(sums[:, 0]/sums[:, 1]))
    return best(order, min), best(order[::-1], max)


def with_events(vals, fixed, minimize):
    optional = np.sort(vals[~fixed])
    sums = np.cumsum(np.r_[vals[fixed].sum(), optional if minimize else optional[::-1]])
    means = sums / (fixed.sum() + np.arange(len(sums)))
    i = np.argmin(means) if minimize else np.argmax(means)
    return means[i], int(i)


def coupled(data, blocks):
    """Group choices by tag. All scored waits must survive to their own start."""
    totals = {0: (np.zeros(2), [])}
    fixed = np.zeros(2)
    for tag in sorted({s.tag for s in data}):
        panel = [(s, z) for s, z in zip(data, blocks) if s.tag == tag]
        origins = {s.origins[0] for s, z in panel}
        assert len(origins) == len(panel)
        new = np.zeros(2)
        original = np.zeros(2)
        n = 0
        for s, z in panel:
            locked = s.old | np.array([t in origins for t in s.origins])
            new += limits(z, locked)
            if s.target:
                n += 1
                original += limits(z, s.old)
        fixed += new
        next_totals = {}
        for count, (sums, tags) in totals.items():
            for size, gain, restored in [(n, original, tags), (len(panel), new, tags+[tag])]:
                c, g = count+size, sums+gain
                if c not in next_totals:
                    next_totals[c] = g, restored
                else:
                    prev, old_tags = next_totals[c]
                    next_totals[c] = (np.array([min(g[0], prev[0]), max(g[1], prev[1])]),
                                      restored if g[0] < prev[0] else old_tags)
        totals = next_totals
    low, count, tags = min((g[0]/n, n, tags) for n, (g, tags) in totals.items())
    high = max(g[1]/n for n, (g, _) in totals.items())
    return fixed/len(data), (low, high), count, tags


def summary(data, title, bound=False):
    blocks = held_scores(data)
    days = np.array([s.day for s in data])
    old = np.array([s.target for s in data])
    score = np.array([prior.logp(z) for z in blocks])
    gain = score[:, 1:] - score[:, :1]
    print(f'\n{title}: {len(data)} events, {old.sum()} original, {sum(len(s.x) for s in data)} entries')
    print('baseline, restart, shift, any click:', *(f'{v:+.8f}' for v in score.mean(0)))
    daily = np.array([gain[days == d].mean(0) for d in sorted(set(days))])
    for i, name in enumerate(list(MODELS)[1:]):
        g = gain[:, i]
        j = int(g.argmin())
        print(f'{name}: gain {g.mean():+.8f}, equal day {daily[:,i].mean():+.8f}, '
              f'original {g[old].mean():+.8f}, win/tie/loss '
              f'{sum(g>1e-10)}/{sum(abs(g)<=1e-10)}/{sum(g< -1e-10)}, '
              f'worst {data[j].tag} line {data[j].line} {g[j]:+.8f}')
    if bound:
        print(f'added events alone {gain[~old,0].mean():+.8f}')
        bits = np.array([s.x[0, 4] for s in data])
        print('restart exposure at observed event, equal-weights expected:',
              int(bits.sum()), f'{sum(s.x[:,4].mean() for s in data):.4f}')
        print('date events old exposed restart shift any_click')
        for d, row in zip(sorted(set(days)), daily):
            m = days == d
            print(d, m.sum(), sum(m & old), int(bits[m].sum()), *(f'{v:+.7f}' for v in row))
        ranges = np.array([limits(z, s.old) for z, s in zip(blocks, data)])
        assert np.all(ranges[:,0] <= gain[:,0]+1e-10) and np.all(gain[:,0] <= ranges[:,1]+1e-10)
        print('competitor bounds at original events:', *(f'{v:+.8f}' for v in ranges[old].mean(0)))
        print('competitor bounds at all events:', *(f'{v:+.8f}' for v in ranges.mean(0)))
        for j, side in enumerate(['min', 'max']):
            val, count = with_events(ranges[:, j], old, j == 0)
            print(f'{side} varying competitors and added events {val:+.8f}, keeping {count} extras')
        required, optional, n, tags = coupled(data, blocks)
        print('require scored waits, all events:', *(f'{v:+.8f}' for v in required))
        print('require scored waits, restore by tag:', *(f'{v:+.8f}' for v in optional),
              'min n', n, 'restored', tags)
        print('date gains positive:', (daily[:, 0] > 0).sum(), 'of', len(daily))
        if '--cases' in sys.argv:
            print('case tag line original n_risk cue gain low high')
            for s, g, r in zip(data, gain, ranges):
                print('case', s.tag, s.line, int(s.target), len(s.x), int(s.x[0, 4]),
                      *(f'{v:+.9f}' for v in [g[0], *r]))
    g, shift, click = gain.mean(0)
    return min(g, g-shift, g-click, gain[old,0].mean())


def run(root):
    data, first = panels(root)
    margins = []
    for active in [data, [s for s in data if s.day != DAY]]:
        summary([s.original() for s in active if s.target], 'Original waits')
        margins.append(summary(active, 'Every B click', True))
    print('\nFirst labels', sorted(first))
    summary([s for s in data if s.tag in first], 'One tag per date')
    cleaned, _ = panels(root, drop_copies=True)
    summary(cleaned, 'Remove A rows with shared clicks')
    result = min(margins)
    print('Decision:', 'pass' if result > 1e-9 else 'fail' if result < -1e-9 else 'inconclusive')


if __name__ == '__main__':
    run(Path(sys.argv[1]))

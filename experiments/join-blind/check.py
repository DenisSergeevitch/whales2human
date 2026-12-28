"""Independent enumeration, cutoff mutation and optimization from verified CSVs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import gc
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import exp, log, log1p, fsum
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

SEC = 10**22


def read(rootdir):
    dates, votes, times, starts = {}, defaultdict(list), {}, defaultdict(dict)
    for key, filename in [('S01', 'DominicaCodas.csv'),
                          ('S19A', 'dswp-2014-2016-retagged-maor-2025.csv')]:
        src = rootdir/key/filename
        assert f'{sha256(src.read_bytes()).hexdigest()}  {key}/{filename}' in (
            Path(__file__).resolve().parents[1]/'wearer-join.sha256').read_text().splitlines()
        with src.open(newline='', encoding='utf-8-sig') as f:
            lines = csv.reader(f)
            fields = next(lines)
            for i, row in enumerate(lines, 2):
                num = row[fields.index('codaNUM2018')]
                if key == 'S01':
                    d = row[1].strip().replace('-', '/')
                    dates[num] = str(datetime.strptime(d, '%d/%m/%Y').date())
                    continue
                tag = row[0]
                if num in dates:
                    votes[tag].append(dates[num])
                if not row[4].strip():
                    continue
                gaps = []
                for dt in row[16:16+min(40, int(row[15])-1)]:
                    if Fraction(dt) <= 0:
                        break
                    gaps.append(Fraction(dt))
                marks = [x*SEC for x in accumulate([Fraction(row[1])]+gaps)]
                assert all(m.denominator == 1 for m in marks)
                b = int(float(row[4]))
                times.setdefault(tag, [set(), set()])[b].update(map(int, marks))
                if b:
                    starts[tag].setdefault(int(marks[0]), i)
    for tag, val in votes.items():
        c = Counter(val)
        assert run.EXPECTED[tag] == max(val, key=c.get)
    return {tag: (sorted(a), sorted(b), sorted(a|b), starts[tag])
            for tag, (a,b) in times.items() if b}


def slice_at(xs, l, r):
    return xs[bisect_left(xs, l):bisect_left(xs, r)]


def gaps(xs):
    return [v for u, v in zip([-10**35] + xs, xs) if v-u > SEC]


def inspect(a, b, u, onsets, ends, v, t, delay):
    split = t-SEC
    cut = t-delay
    start = t-60*SEC
    # Rebuild from finite prefixes and group the A runs directly.
    old_a, old_b = (slice_at(z, start-SEC, cut) for z in (a,b))
    early = [x for x in gaps(old_a) if start <= x < split]
    b_starts = [x for x in gaps(old_b) if start <= x]
    finishes = [x for x, y in zip(old_a, old_a[1:]+[cut+SEC])
                if y-x > SEC and cut-x > SEC//4 and x >= start]
    h = [log1p(len(b_starts)), log1p(len(early)),
         log1p(sum(f < t-2*SEC for f in finishes)), any(f >= t-2*SEC for f in finishes)]
    now = slice_at(u, split, t)
    bins = Counter((q-split)*5//SEC for q in now)
    h += [log1p(bins[k]) for k in range(5)]
    h += [bool(now), (t-now[0])/SEC if now else 0, (t-now[-1])/SEC if now else 0]

    def pulse(seq, end):
        return any(tick >= end-SEC for tick in gaps(slice_at(seq, end-2*SEC, end)))

    guessed = slice_at(a, t-2*SEC, split)+now
    h += [pulse(u,t), pulse(u,t-10*SEC), pulse(guessed,t), pulse(a,t),
          bool(slice_at(b,split,t)), ends[bisect_left(ends,v)] < t,
          bool(slice_at(onsets, split, t))]
    if delay:
        # Move all unseen roles to B, delete the future, put marks right at t.
        mutated = run.predictors(old_a + [t], old_b + now + [t, t+1],
                                 slice_at(u,start-SEC,t) + [t,t+1], True)(v,t-v)
        assert h[:15] == mutated[:15]
    return h


def audit(source, sets, delay):
    todo = {s.line:s for s in sets}
    n = 0
    for tag, (a,b,u,starts) in source.items():
        ends = [x for x, y in zip(u,u[1:]) if y-x>30*SEC] + [u[-1]]
        onsets = sorted(starts)
        for start, line in starts.items():
            past = slice_at(b, start-60*SEC, start-delay)
            if not past:
                continue
            s = todo.pop(line)
            assert s.tag == tag and s.date == run.EXPECTED[tag]
            assert s.e == start-past[-1]
            # Each candidate is the last *known* B mark before its own cutoff.
            vs = [v for v in b if bisect_right(b,v) == bisect_left(b,v+s.e-delay)]
            vs.remove(past[-1])
            assert s.anchors == [past[-1]] + vs
            h = np.array([inspect(a,b,u,onsets,ends,v,v+s.e,delay) for v in s.anchors])
            np.testing.assert_allclose(s.x, h, rtol=0, atol=2e-15)
            n += len(h)
    assert not todo
    print('rebuilt', len(sets), 'events', n, 'entries', 'label delay', delay//SEC,
          'mutations', n if delay else 0)


def solve(x, sizes):
    """Solve the conditional score equations by numerical Jacobian."""
    member = np.repeat(np.arange(len(sizes)), sizes)
    observed = x[np.cumsum(sizes)-sizes].sum(axis=0)

    def score(w):
        rate = np.exp(x @ w)
        expected = rate / np.bincount(member, weights=rate)[member]
        return observed - x.T @ expected - w

    result = root(score, np.zeros(x.shape[1]), method='hybr', tol=1e-10)
    g = np.max(np.abs(score(result.x)))
    assert g < 1e-7, (g, result.message)
    return result.x


def interval(a, b, opt):
    # Bisect the possible ratio with optional terms picked by their sign.
    x, y = np.exp(a-a[0]), np.exp(b-b[0])
    low, high = (x/y).min(), (x/y).max()

    def extreme(sign):
        lo, hi = low, high
        for _ in range(55):
            mid = (lo+hi)/2
            rem = x - mid*y
            accept = (~opt) | (sign*rem>0)
            if rem[accept].sum() > 0:
                lo = mid
            else:
                hi = mid
        return log(hi)
    return extreme(-1), log(x[~opt].sum()/y[~opt].sum()), extreme(1)


def lp(s):
    return -log(fsum(exp(float(x-s[0])) for x in s))


def refit(data, models, verify_bounds, daily=False):
    fitted = run.fit(data, models, daily)
    groups = np.array([s.date if daily else s.group for s in data])
    sizes = np.array([len(s.x) for s in data])
    worst = 0
    coefs = {}
    for name, cols in models.items():
        X = np.vstack([s.x[:,cols] for s in data])
        for group in sorted(set(groups)):
            train = groups != group
            beta = solve(X[train.repeat(sizes)], sizes[train])
            gc.collect()  # release previous solver callbacks and their design matrices
            coefs[name, group] = beta
            for i in np.flatnonzero(~train):
                new = lp(data[i].x[:,cols] @ beta)
                old = run.logp(fitted[name][1][i])
                worst = max(worst, abs(old-new))
    assert worst < 1e-7
    print('models', ','.join(models), 'events', len(data), 'absolute logp difference <1e-7')
    if verify_bounds:
        lohi = []
        for s in data:
            if s.x[0,17]:
                continue
            a,b = (s.x[:,models[n]] @ coefs[n,s.group] for n in ('K','KP'))
            vals = interval(a,b,s.x[:,17].astype(bool))
            np.testing.assert_allclose(vals, run.region(a,b,s.x[:,17].astype(bool)), atol=1e-11, rtol=0)
            lohi.append(vals)
        print('bounded cases', len(lohi), *(f'{x:+.8f}' for x in np.mean(lohi, axis=0)))
    return coefs


def restoration(data, coefs, source):
    vals = []
    bounds = defaultdict(list)
    for s in data:
        if s.x[0,16]:
            continue
        a = s.x[:,:12] @ coefs['K',s.group]
        b = s.x[:,:13] @ coefs['KP',s.group]
        order = [2 if row[18] else 1 if row[16] else 0 for row in s.x]
        diffs, limits = [], []
        for mask in [(0,), (0,2), (0,1), (0,1,2)]:
            use = [i for i, code in enumerate(order) if code in mask]
            diffs.append(lp(b[use])-lp(a[use]))
            if not s.x[0,17]:
                limits.append(interval(a[use],b[use],s.x[use,17].astype(bool)))
        if s.line == 3588:
            assert s.tag == 'sw119a'
            _, _, _, lines = source[s.tag]
            onset, = [t for t, line in lines.items() if line == 3574]
            assert any(0 < (v+s.e-onset) < SEC and abs((v+s.e-onset)/SEC-.051492)<.0000005
                       and row[12] and row[18] and not row[17]
                       for v, row in zip(s.anchors, s.x))
            print('trimmed example validated', s.tag, 3588, 3574,
                  *(f'{v[1]:+.8f}' for v in limits[:2]))
        vals.append(diffs)
        if limits:
            for omit in range(1 + (s.date != '2015-03-02')):
                for long in range(1 + (s.e > 2*SEC)):
                    bounds[omit,long].append(limits)
    for key, matrix in sorted(bounds.items()):
        print('independent bounds', *key,
              *(f'{v[0]:+.8f}/{v[2]:+.8f}' for v in np.mean(matrix,axis=0)))
    print('survivor, add start, add continuation, add both',
          *(f'{x:+.8f}' for x in np.mean(vals, axis=0)))


def main(d):
    source = read(d)
    first = {}
    for tag in sorted(source):
        first.setdefault(run.EXPECTED[tag], tag)
    instant = run.panel(d, False)
    audit(source, instant, 0)
    H, K = list(range(4)), list(range(12))
    refit(instant, {'H': H, 'HR': H+[15], 'HP': H+[12]}, False, True)
    data = run.panel(d, True)
    audit(source, data, SEC)
    models = {'K': K, 'KP': K+[12], 'KD': K+[13]}
    refit(data, dict(models, H=H, HP=H+[12], KQ=K+[14], KI=K+[16], KIP=K+[16,12]), True)
    refit([s for s in data if s.date != '2015-03-02'], models, True)
    refit([s for s in data if first[s.date]==s.tag], models, True)
    survivors = run.survivors(data, instant)
    fits = refit(survivors, {'K': K,'KP': K+[12]}, False)
    restoration(data, fits, source)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

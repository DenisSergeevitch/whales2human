"""Exact first moments for adjacent starts. Standard library only, see ratio-phase.md."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import random
from statistics import mean, stdev
import sys


DIGEST = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
PAD = (F(4), F('0.0001'), F(30))
# Count and total lag for same, other with return by cap, later return,
# no later return after a repeated label, no later return after a singleton.
NAMES = ['same', 'preempted', 'late', 'last', 'one-off']


def load(root):
    path = root/'S01/sperm-whale-dialogues.csv'
    if not __debug__ or path.is_symlink() or path.stat().st_size > 5_000_000:
        raise ValueError('Check input')
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Check release')
    recordings = defaultdict(list)
    for i, row in enumerate(DictReader(raw.decode('utf-8-sig').splitlines()), 2):
        recordings[row['REC']].append((F(row['TsTo']), int(row['Whale']), i))
    bouts = []
    for key, rows in recordings.items():
        current = []
        for t, r, _ in sorted(rows):
            if current and t-current[-1][0] > 30:
                bouts.append((key, current))
                current = []
            current.append((t, r))
        bouts.append((key, current))
    print('rows, recordings, bouts, role counts', i-1, len(recordings), len(bouts),
          dict(sorted(Counter(len(set(r for t, r in rows)) for key, rows in bouts).items())))
    assert all(len(set(rows)) == len(rows) for key, rows in bouts)
    return bouts


def observed(rows):
    result = [0]*10
    freq = Counter(r for t, r in rows)
    last = {rows[-1][1]: rows[-1][0]}
    for (t, r), (u, s) in reversed(list(pairwise(rows))):
        if 0 < u-t <= 30:
            if r == s:
                k = 0
            elif r in last:
                k = 1 if last[r]-t <= 30 else 2
            else:
                k = 3 if freq[r] > 1 else 4
            result[2*k] += 1
            result[2*k+1] += u-t
        last[r] = t
    return result


def moments(own, rivals, length):
    """Return V(h), integral t (-dV) and integral t² (-dV), from 0 to h."""
    ends = set(own) | {min(F(30), length)}
    cuts = sorted({F(0)} | ends | {d for seq in rivals for d in seq})
    denominator = length**len(rivals)
    result = {}
    area = first = F(0)
    for a, b in pairwise(cuts):
        # V(a+u) is a product of affine functions on this interval.
        coeff = [F(1)]
        for seq in rivals:
            gaps = [d-a for d in seq if d > a]
            mass, slope = sum(gaps), -len(gaps)
            coeff = [mass*x+slope*y for x, y in zip(coeff+[0], [0]+coeff)]
        step = b-a
        terms = [z*step**i/denominator for i, z in enumerate(coeff)]
        v = sum(terms)
        inc = step*sum(z/(i+1) for i, z in enumerate(terms))
        first += a*inc+step**2*sum(z/(i+2) for i, z in enumerate(terms))
        area += inc
        if b in ends:
            result[b] = v, area-b*v, 2*first-b*b*v
    return result


def expected(rows, padding):
    """Return the cut and full-circle quantities plus closure diagnostics."""
    cut, ring, closure = [0]*10, [0]*4, [0]*4
    fixed = [0]*4
    if len(rows) == 1:
        return cut, ring, closure, fixed
    length = rows[-1][0]-rows[0][0]+padding
    times = defaultdict(list)
    for t, role in rows:
        times[role].append(t)
    cyclic = {r: [b-a for a, b in pairwise(ts+[ts[0]+length])] for r, ts in times.items()}
    all_lags = seam_probability = terminal = 0
    for role, own in cyclic.items():
        rivals = [v for r, v in cyclic.items() if r != role]
        lookup = moments(own, rivals, length)
        for j, d in enumerate(own):
            survival, lag, _ = lookup[d]
            # With no cap the circular lags sum to L. Exactly one edge crosses
            # the cut, and all but the last role have an edge after their last start.
            all_lags += d*survival+lag
            seam_probability += (d*survival+lag)/length
            terminal += (d*(1-survival)-lag)/length
            v, m1, m2 = lookup[min(d, F(30))]
            same = v if d <= 30 else 0
            if j < len(own)-1 and d <= 30:
                fixed[0] += v
                fixed[1] += d*v
                fixed[2] += 1-v
                fixed[3] += m1
            ring[0] += same
            ring[1] += same*d
            ring[2] += 1-v
            ring[3] += m1
            k = 2 if d <= 30 else 4
            z = 6 if len(own)>1 else 8
            for i, (hit, mass, higher) in enumerate(((same, 1-v, m1), (same*d, m1, m2))):
                cut[i] += hit*(1-d/length)
                cut[k+i] += mass*(1-d/length)
                cut[z+i] += (d*mass-higher)/length
                if j == len(own)-1 and d <= 30:
                    closure[i] += hit*(1-d/length)
                    closure[2+i] += mass*(1-d/length)
    assert all_lags == length and seam_probability == 1 and terminal == len(cyclic)-1
    assert min(cut) >= 0 and sum(cut[::2]) <= len(rows)-1
    if padding == 30:
        # Only roles spanning the entire bout can close at the cap.
        spanning = sum(ts[0] == rows[0][0] and ts[-1] == rows[-1][0]
                       for ts in times.values())
        assert closure[0]+closure[2] == spanning*(1-30/length)
        assert closure[1] == 30*closure[0]
    elif padding > 30:
        assert not any(closure)
    return cut, ring, closure, fixed


def combine(items):
    return [sum(col) for col in zip(*items)]


def four(v, near=False):
    return v[:4] if near else [v[0], v[1], sum(v[2::2]), sum(v[3::2])]


def ratio(v):
    s, a, d, b = v
    return float((a*d)/(s*b)) if s and b else float('nan')


def composition(tables, near):
    # Decompose the normalized mean difference without imputing a missing side.
    parts = [four(v, near) for v in tables]
    s, a, d, b = combine(parts)
    cross = inside = 0.
    for n, x, m, y in parts:
        if n+m:
            cross += float((n/s-m/d)*((x+y)/(n+m)))
            inside += float((1/s+1/d)*((m*x-n*y)/(n+m)))
    denominator = float(b/d)
    r = ratio([s, a, d, b])
    assert abs(r-1-(cross+inside)/denominator) < 1e-10
    return r, cross/denominator, inside/denominator


def report(label, tables):
    totals = combine(tables)
    print(label)
    for name, n, lag in zip(NAMES, totals[::2], totals[1::2]):
        print(name, fmt([n, lag, lag/n if n else 0]))
    for near in (False, True):
        print('near' if near else 'all', 'ratio, composition, within', fmt(composition(tables, near)))


def fmt(v):
    return ' '.join(f'{float(z):.8f}' for z in v)


def random_check(bouts, target):
    # Directly sort simulated starts and find the next occurrence of each role.
    rng = random.Random(1288)
    grids = []
    for key, rows in bouts:
        length = float(rows[-1][0]-rows[0][0]+4)
        roles = sorted(set(r for t, r in rows))
        grids.append((length, roles, [(float(t-rows[0][0]), r) for t, r in rows]))
    trials = []
    for _ in range(1000):
        result = [0]*10
        for length, roles, rows in grids:
            phase = {r: rng.random()*length for r in roles}
            seq = sorted(((u+phase[r]) % length, r) for u, r in rows)
            remaining = Counter(r for t, r in seq)
            earlier = set()
            for j, ((a, r), (b, s)) in enumerate(pairwise(seq)):
                remaining[r] -= 1
                if b-a <= 30+1e-10:
                    if r == s:
                        k = 0
                    elif remaining[r]:
                        t = next(u for u, z in seq[j+1:] if z == r)
                        k = 1 if t-a <= 30+1e-10 else 2
                    else:
                        k = 3 if r in earlier else 4
                    result[2*k] += 1
                    result[2*k+1] += b-a
                earlier.add(r)
        trials.append(result)
    deviations = []
    for exact, values in zip(target, zip(*trials)):
        error = abs(mean(values)-float(exact))
        se = stdev(values)/len(values)**.5
        assert error <= 7*se+1e-8
        deviations.append(error/se if se else 0)
    print('1000 rotations, maximum absolute error in Monte Carlo SE', fmt([max(deviations)]))


def main(root):
    bouts = load(root)
    data = [observed(rows) for key, rows in bouts]
    counts = combine(data)
    assert four(counts)[::2] == [1379, 2225]
    dates = sorted(set(key[2:5] for key, rows in bouts))
    assert len(dates) == 13
    tied = [i for i, (k, rows) in enumerate(bouts) if len(set(t for t, r in rows)) < len(rows)]
    multivoice = [i for i, (k, rows) in enumerate(bouts) if len(set(r for t, r in rows)) > 1]
    print('single-row bouts, tied bouts, zero edges',
          sum(len(rows)==1 for k, rows in bouts), len(tied),
          sum(len(rows)-1 for k, rows in bouts)-sum(counts[::2]))
    print('bouts with both classes', sum(v[0]>0 and sum(v[2::2])>0 for v in data))
    report('observed', data)
    for pad in (*PAD, F('29.9999'), F('30.0001')):
        before = [expected(rows, pad) for key, rows in bouts]
        cut, ring, closure, fixed = zip(*before)
        report('cut, padding '+str(pad), cut)
        print('wrapped counts and lags, ratio', fmt(combine(ring)), fmt([ratio(combine(ring))]))
        print('cut surviving closures, same and preempted', fmt(combine(closure)))
        no_closure = [[x-y for x, y in zip(v[:4], extra)] for v, extra in zip(cut, closure)]
        print('without closure and anchored, near counts and lags, ratio')
        for variant in (no_closure, fixed):
            total = combine(variant)
            print(fmt(total), fmt([ratio(total)]))
        differences = []
        for key in ['no ties', 'multiple roles']+(dates if pad in PAD else []):
            if key == 'no ties':
                use = [i for i in range(len(data)) if i not in tied]
            elif key == 'multiple roles':
                use = multivoice
            else:
                use = [i for i, (rec, _) in enumerate(bouts) if rec[2:5] != key]
            pairs = []
            for near in (False, True):
                pairs += [ratio(four(combine(v[i] for i in use), near)) for v in (data, cut)]
            if key == 'no ties':
                for i in use:
                    assert sum(data[i][:4:2]) == sum(fixed[i][::2])
            pairs += [ratio(combine(v[i] for i in use)) for v in (no_closure, fixed)]
            if key in dates:
                differences.append([pairs[2]-r for r in pairs[3:]])
            print('subset or omitted day', key,
                  'all and near, observed vs cut, then near without closure and anchored',
                  fmt(pairs))
        if differences:
            print('near, date omission residual ranges, cut, no closure, anchored',
                  fmt(z for col in zip(*differences) for z in (min(col), max(col))))
        if pad == 4:
            random_check(bouts, combine(cut))


if __name__ == '__main__':
    main(Path(sys.argv[1]))

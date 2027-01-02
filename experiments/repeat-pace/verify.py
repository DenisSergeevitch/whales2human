"""Independent recount of the matches from clall.txt, then alignment diagnostics."""
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from itertools import permutations
from statistics import median
import sys
import numpy as np

M = 10**6
clocks = {'sw03_253': dict(a=0, b=582.55, c=2363.91), 'sw18_140': dict(a=0, b=2093.46),
          'sw19_241': dict(a=0, b=4230.11), 'sw19_255': dict(b=0, c=3092),
          'sw19_259': dict(a=0, b=3804)}
raw = {k+c: [] for k in clocks for c in clocks[k]}
with open(sys.argv[1], 'rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == (
        '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    f.seek(0)
    for line in f:
        if line.split()[2][1:-1].decode() in raw:
            _, t, k, z = line.decode().replace('"', '').split()
            raw[k].append((round(Decimal(t)*M), float(z if z != 'NA' else 'nan')))
streams = {}
for k, rows in raw.items():
    t, z = zip(*sorted(rows, key=lambda x: x[0]))
    t = np.array(t, dtype=np.int64)
    gaps = np.diff(t)
    breaks = np.r_[0, np.flatnonzero((gaps >= 50000) | (gaps <= 0))+1, len(t)]
    onset = t[breaks[:-1][np.diff(breaks) >= 11]]
    streams[k] = t, np.asarray(z), onset


def section(stream, x):
    t, z, _ = stream
    lo, hi = t.searchsorted([x-20*M, x+13*M+1])
    times, depth = t[lo:hi]-x, z[lo:hi]
    gap = np.diff(times)
    rapid = times[1:][(gap > 0) & (gap < 50000)]

    def med(start):
        test = (times[:-1] >= start*M) & (times[1:] < (start+10)*M)
        keep = gap[test & (gap >= 250000) & (gap <= 1500000)]
        return int(2*np.median(keep)) if len(keep) >= 5 else 0

    recent = (times >= -10*M) & (times < 0)
    if not recent.any() or times[recent][-1] < -2*M or not depth[recent][-1] >= 300:
        return None
    d = depth[recent]
    return (med(-10), med(-20), med(3), d[-1], d[-1]-d[0],
            any((-5*M <= rapid) & (rapid <= M)), any(rapid > M))


def eligibility(a, b, delta):
    t, _, onsets = a
    available = -1
    groups = [[], []]
    for k, x in enumerate(onsets):
        if x < available:
            continue
        available = x+30*M
        l, r = t.searchsorted([x-90*M, x], side='right')
        if not l or np.max(np.diff(t[l-1:r])) > 10*M:
            continue
        if k and x-onsets[k-1] < 30*M:
            continue
        earlier = bool(k and x-onsets[k-1] <= 90*M)
        sender = section(a, x)
        recipient = section(b, x+delta)
        if not sender or not sender[0] or not recipient:
            continue
        p, q, y, z, v, veto, late = recipient
        if p and q and np.isfinite(v) and not veto:
            groups[int(earlier)].append((k+1, x, p, q, y, z, v, late))
    return groups


def reconstruct(date, shift):
    found = {}
    for c, d in permutations(clocks[date], 2):
        delta = round((clocks[date][c]-clocks[date][d])*M)+(1 if c > d else -1)*shift*M
        singles, repeats = eligibility(streams[date+c], streams[date+d], delta)
        # Repeatedly remove the nearest edge and both endpoints.
        weights = {}
        for r in repeats:
            for s in singles:
                distance = [abs(r[i]-s[i])/limit for i, limit in
                            [(1, 1800*M), (5, 150), (2, 300000), (6, 15)]]
                if max(distance) <= 1 and abs(r[1]-s[1]) >= 30*M:
                    weights[r, s] = sum(distance)
        while weights:
            r, s = min(weights, key=lambda rs: (weights[rs], rs[0][0], rs[1][0]))
            weights = {k: v for k, v in weights.items() if k[0] != r and k[1] != s}
            lead = s[2]/s[3]-r[2]/r[3]
            missing = ('R' if not r[4] else '')+('S' if not s[4] else '')
            row = dict(lead_pp=lead*100, rapid=int(r[-1] or s[-1]), missing=missing,
                       motion=(r[6], s[6]))
            if not missing:
                post = s[4]/s[2]-r[4]/r[2]
                row.update(shorter=(r[4] < r[2], s[4] < s[2]), post_pp=post*100,
                           win=0.5 if not post else int(post > 0),
                           rival=0.5 if not post*lead else int(post*lead > 0))
            found[c+d, r[0], s[0]] = row
    return found

with open('matches.csv') as f:
    published = {(r['date'], r['direction'], int(r['repeat']), int(r['single'])): r
                 for r in csv.DictReader(f)}
with open('results.csv') as f:
    results = list(csv.DictReader(f))
for date in clocks:
    complete = []
    for shift in (0, 1):
        audit = reconstruct(date, shift)
        if not shift:
            for k, row in audit.items():
                ref = published.pop((date, *k))
                assert row['missing'] == ref['missing']
                for field in ('lead_pp', 'post_pp', 'rapid', 'win', 'rival'):
                    if field in row:
                        assert abs(row[field]-float(ref[field])) < 0.00000051, (date, k, field)
        ok = {k: v for k, v in audit.items() if not v['missing']}
        ref = next(r for r in results if r['date'] == date and r['shift'] == str(shift)
                   and r['clean'] == '0')
        assert len(ok) == int(ref['n']) and len(audit) == int(ref['matched'])
        assert sum(v['win'] for v in ok.values()) == float(ref['wins'])
        complete.append(ok)
    real, moved = complete
    shared = real.keys() & moved.keys()
    changed = sorted(k for k in shared if real[k]['win'] != moved[k]['win'])
    rematched = len({k[:2] for k in real} & {k[:2] for k in moved})-len(shared)
    print(date, 'n, lost, added, switched single', len(real), len(real)-len(shared),
          len(moved)-len(shared), rematched, 'shared n, wins at 0/+1', len(shared),
          [sum(g[k]['win'] for k in shared) for g in complete], 'flips', changed)
    if real:
        print('shorter R/S', [sum(r['shorter'][i] for r in real.values()) for i in [0, 1]],
              'wins while R did not shorten',
              sum(v['win'] and not v['shorter'][0] for v in real.values()))
        print('directions', sorted(Counter((k[0], v['win']) for k, v in real.items()).items()),
              'median depth changes R/S', [round(float(median(v['motion'][i] for v in real.values())), 2)
                                            for i in [0, 1]])
assert not published

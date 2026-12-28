"""Independent checks of the published and simulated steering counts.

No imports from either analysis program. Rebuild pairs from the eight source
tables, using integer hundredths for the timing geometry and scalar donor draws.
"""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import sys

for var in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[var] = '1'
import numpy as np


def check_files(folder):
    for line in (Path(__file__).parent/'inputs.sha256').read_text().splitlines():
        digest, filename = line.split()
        with (folder/filename).open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digest


def timing(times, onset):
    # A least-squares slope is the mean of slopes over pairs of centres
    # weighted by squared time separation. Use integer hundredths of a second.
    top = bottom = 0
    for start, stop in combinations(times, 2):
        top += (stop-start) * max(0, stop-max(onset, start))
        bottom += (stop-start)**2
    return Fraction(top, bottom)


def delta(x):
    return (x+18000) % 36000 - 18000


def scale(s):
    return int(100 * Decimal(s))


def time_id(name):
    d = datetime.strptime(name.split('.')[1][:13], '%Y%m%dT%H%M')
    return (d-datetime(1970,1,1)).days*1440 + d.hour*60 + d.minute


def rebuild(folder):
    tracks = defaultdict(lambda: defaultdict(list))
    for filename in ('sides-tracks.csv.gz', 'last-tracks.csv.gz'):
        with gzip.open(folder/filename, 'rt') as f:
            for a in csv.DictReader(f):
                if a['tilt'] == '0':
                    tracks[a['recording']][int(a['whale'])].append(
                        (scale(a['second']), scale(a['bearing'])))
    bouts, drifts = {}, []
    for season in ('2022', '2024'):
        with (folder/(season+'-bouts.csv')).open() as f:
            for j, a in enumerate(csv.DictReader(f)):
                bouts.setdefault(a['recording'], []).append(
                    (scale(a['begin']), scale(a['bearing']), j))
        with (folder/(season+'-drifts.csv')).open() as f:
            drifts.extend(csv.DictReader(f))
    pairs, grouped = [], {}
    for name, calls in bouts.items():
        for i, d in enumerate(drifts):
            if d['recording'] != name:
                continue
            for onset, caller, j in calls:
                gap = delta(caller - scale(d['bearing']))
                if not 1500 <= abs(gap) <= 16500:
                    continue
                found = []
                for key, path in tracks[name].items():
                    x, y = zip(*sorted(path))
                    if (x[0],x[-1]) != (scale(d['begin']),scale(d['end'])):
                        continue
                    err = abs(delta(Fraction(sum(y),len(y))-scale(d['bearing'])))
                    if err <= 6:
                        found.append((err,key,x,y))
                _, key, x, y = min(found)
                frac = timing(x,onset)
                side = 1 if gap > 0 else -1
                pairs.append((i, time_id(name)//10080, side, float(d['z']), frac,
                              (name,key), onset, caller))
                track = grouped.setdefault((name,key), [i, x, y, []])
                assert track[0] == i
                track[3].append((onset,j,side))
    return pairs, drifts, grouped


def donor_sample(pairs, drifts):
    when = np.array([time_id(d['recording']) for d in drifts])
    b = np.array([scale(d['bearing']) for d in drifts])
    z = np.array([float(d['z']) for d in drifts])
    # Use the reference algorithm's binary floating-point angular cut when an
    # eligible boundary is exactly 20 degrees apart in printed decimal values.
    deg = b/100
    groups = []
    for i, *_ in pairs:
        day_ok = abs(when-when[i]) > 4320
        bearing_ok = abs((deg - deg[i]+180) % 360-180) < 20
        groups.append(np.where(day_ok & bearing_ok)[0])
    r = np.random.default_rng(1)
    ids = np.array([[g[r.integers(len(g))] for g in groups] for _ in range(2000)])
    return z, ids


def summaries(numer, denom, idx):
    nearby = numer[idx].sum(1) / denom[idx].sum(1)
    # The default linear 2.5th percentile interpolates two order statistics.
    k, s = divmod((len(idx)-1)*25, 1000)
    two = np.partition(nearby, [k,k+1])[k:k+2]
    return (1000-s)*two[0] + s*two[1] > 0


def recount(pairs, donors):
    z = np.array([p[3] for p in pairs])
    weights = np.array([float(p[4]) for p in pairs])
    slots = np.unique([p[1] for p in pairs], return_inverse=True)[1]
    k = max(slots)+1
    idx = np.random.default_rng(0).integers(k, size=(4000,k))
    drift = donors / abs(donors).sum(axis=1, keepdims=True)
    replay = {}
    for seed,count in [(3,300),(2038,2000)]:
        gen = np.random.default_rng(seed)
        hits = np.zeros((2,3), int)
        maximum = 0
        tests = [np.random.default_rng(6813) for _ in range(2)]
        alternatives = np.zeros(3, int)
        if seed == 3:
            for share in (0,.10):
                for _ in range(count):
                    gen.integers(2, size=len(z))
                    gen.standard_normal(int((gen.uniform(size=len(z)) < share).sum()))
        for _ in range(count):
            d = 2*gen.integers(2,size=len(z))-1
            assignment = gen.uniform(size=len(z)) < .2
            target = z.copy()
            target[assignment] = np.clip(
                (np.abs(z)*d)[assignment] + gen.standard_normal(sum(assignment)), -3, 3)
            other = drift @ d
            center = other.mean()
            tail = np.abs(other-center)
            full = d*target
            after = d*z*(1-weights) + weights*full
            for j, u in enumerate((full,after)):
                num = np.bincount(slots, weights=u)
                den = np.bincount(slots, weights=abs(u))
                hits[j,0] += summaries(num,den,idx[:500])
                positive = summaries(num,den,idx)
                hits[j,1] += positive
                exceed = np.count_nonzero(tail >= abs(sum(num)/sum(den)-center))
                hits[j,2] += positive and exceed < 100
            strongest = np.maximum(d*z, after)
            maximum += summaries(np.bincount(slots, weights=strongest),
                                 np.bincount(slots, weights=abs(strongest)),idx)
            if seed == 2038:
                base = d*z
                models = [base + weights*(abs(z)-base)*assignment]
                for j, test in enumerate(tests):
                    eligible = [k for k in range(len(z))
                                if base[k] < 0 and (j == 0 or weights[k] > 0)]
                    selected = test.choice(eligible, size=71, replace=False)
                    alt = base.copy()
                    alt[selected] *= (1-2*weights[selected])
                    models.append(alt)
                for j, model in enumerate(models):
                    num = np.bincount(slots, weights=model)
                    den = np.bincount(slots, weights=abs(model))
                    if summaries(num,den,idx):
                        alternatives[j] += (np.count_nonzero(
                            tail >= abs(sum(num)/sum(den)-center)) < 100)
        replay[str(count)] = dict(full=hits[0].tolist(), timed=hits[1].tolist(),
                                  ceiling=int(maximum))
        if seed == 2038:
            replay[str(count)]['clean_and_selected_reversals'] = alternatives.tolist()
    return replay

def path_counts(pairs, grouped, donor_z, donor_ids):
    # Independent fits use an explicit intercept column in a least-squares solve.
    keys, files = sorted(grouped), sorted({key[0] for key in grouped})
    lookup = {k:i for i,k in enumerate(keys)}
    source_ix = np.array([grouped[k][0] for k in keys])
    pair_ix = np.array([lookup[p[5]] for p in pairs])
    file_ix = np.array([files.index(key[0]) for key in keys])
    side = np.array([p[2] for p in pairs])
    calendar = np.unique([p[1] for p in pairs], return_inverse=True)[1]
    nw = max(calendar)+1
    idx = np.random.default_rng(0).integers(nw, size=(4000,nw))
    fits = np.empty((len(keys), 2, 3))
    for j,key in enumerate(keys):
        _, x, y, calls = grouped[key]
        onset, _, direction = min(calls)
        t, b = np.array(x)/6000, np.array(y)/100
        design = np.column_stack([np.ones(len(t)), t])
        for hand in (0,1):
            obs = b if hand else 2*b.mean()-b
            trend = np.linalg.lstsq(design, obs, rcond=None)[0][1]
            change = direction * abs(trend)-trend
            for mode, time in enumerate([0*t, t-t.min(), np.clip(t-onset/6000, 0, None)]):
                alt = obs + change*time
                fit = np.linalg.lstsq(design, alt, rcond=None)[0]
                var = np.sum((alt-design@fit)**2)/(len(t)-2)
                se = np.sqrt(2 * max(0.0025, var) * np.linalg.inv(design.T@design)[1,1])
                fits[j,hand,mode] = max(-3, min(3, fit[1]/se))
    # Check all 2,000 draws by direct donor substitution, without matrix updates.
    gen = np.random.default_rng(2570)
    for _ in range(4000):
        gen.integers(2,size=len(files))
        gen.uniform(size=len(keys))
    hits = [0,0]
    donors = donor_z.copy()
    for _ in range(2000):
        hand = gen.integers(2,size=len(files))[file_ix]
        selected = gen.uniform(size=len(keys)) < .20
        for j in (0,1):
            simulated = fits[np.arange(len(keys)), hand, selected*(j+1)]
            u = simulated[pair_ix] * side
            num = np.bincount(calendar, weights=u)
            den = np.bincount(calendar, weights=abs(u))
            if not summaries(num, den, idx):
                continue
            donors[source_ix] = simulated
            others = donors[donor_ids]
            null = (others @ side) / abs(others).sum(axis=1)
            center = null.mean()
            hits[j] += int(np.count_nonzero(abs(null-center) >= abs(sum(num)/sum(den)-center)) < 100)
    return hits


def verify(folder):
    check_files(folder)
    pairs, drifts, grouped = rebuild(folder)
    z, ids = donor_sample(pairs, drifts)
    assert len(pairs) == 356
    assert len(grouped) == 304
    denom = sum(abs(round(100*p[3])) for p in pairs)
    score = sum(p[2]*round(100*p[3]) for p in pairs)/denom
    weight = sum(abs(round(100*p[3]))*p[4] for p in pairs)/denom
    parts = [sum(p[4]==0 for p in pairs), sum(0<p[4]<1 for p in pairs),
             sum(p[4]==1 for p in pairs)]
    print('Pairs, local tracks:', len(pairs), len(grouped))
    print('Score and weighted post fraction:', round(score, 9), round(float(weight), 9))
    print('Zero, partial and full transfer:', parts)
    assert abs(score-.000096103946)<1e-12 and abs(float(weight)-.52050232566)<1e-11
    assert parts == [102,132,122]
    out = recount(pairs, z[ids])
    print('Pair detections [500-draw CI, 4000-draw CI, both gates]:', json.dumps(out))
    assert out['300']['full'][::2] == [253,234]
    assert out['300']['timed'][::2] == [108,97]
    assert out['2000']['full'] == [1635,1630,1580]
    assert out['2000']['timed'] == [703,687,625]
    assert out['2000']['ceiling'] == 857
    assert out['2000']['clean_and_selected_reversals'] == [716,1765,1995]
    hits = path_counts(pairs, grouped, z, ids)
    print('Full decisions after path refit [whole, timed]:', hits)
    assert hits == [1506,648]
    print('All checks passed.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))

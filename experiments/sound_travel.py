"""T02. Do sound-travel estimates predict restarts? See sound-travel-plan.md."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import datetime
from hashlib import sha256
from itertools import pairwise
import json
from math import ceil, cos, dist, isfinite, log1p, nan, radians, sin
from pathlib import Path

import numpy as np

DIGEST = '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
ORIGIN = {'182a': 60953, '182b': 62236, '186a': 61431, '186b': 83338}
# UTC seconds since July 1 or July 5. Joint windows, NS and active approaches.
WINDOWS = {'182': (62236, 108052), '186': (83338, 128792)}
NS = {'182': (80280, 82681), '186': (101520, 103921)}
ACTIVE = {'182': [(89640, 92041), (98880, 101299), (106740, 109141)],
          '186': [(117120, 119521), (124380, 126799), (131820, 134221)]}
FIXED = {'182': 30, '186': 38}
CLOCKS = ('sound', 'instant', 'fixed', 'slow', 'fast', 'c1400', 'c1600',
          'early', 'late', 'quality')


@dataclass(frozen=True)
class Mark:
    key: int
    tag: str
    t: int
    end: int
    rc: bool
    depth: float
    pitch: float
    unit: tuple
    clicks: int

    def point(self, depth=None):
        return tuple((6371000-(self.depth if depth is None else depth))*x for x in self.unit)


def bounds(day, margin):
    lo, hi = WINDOWS[day]
    return (lo+margin)*1000, (hi-margin)*1000


def read(path, margin):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Unexpected bytes for S299R')
    marks = {tag: {} for tag in ORIGIN}
    audit = {tag: Counter() for tag in ORIGIN}
    with path.open(encoding='utf8', newline='') as stream:
        for r in csv.DictReader(stream):
            tag = r['ind'].removeprefix('sw17_')
            if tag not in marks:
                continue
            day = tag[:3]
            a = audit[tag]
            a['raw'] += 1
            t = ORIGIN[tag]*1000 + round(1000*float(r['sfromtot']))
            midnight = datetime(2017, 7, 1 if day=='182' else 5)
            if t//1000 != (datetime.fromisoformat(r['GMTtime'])-midnight).total_seconds():
                raise ValueError('Unexpected time origin')
            width = round(1000*float(r['duration']))
            clicks = int(float(r['ClickN']))
            if width == clicks == 0:
                a['empty'] += 1
                continue
            if width <= 0 or r['label'] not in ('RC', 'BUZZ'):
                raise ValueError('Unexpected train')
            depth, pitch, lat, lon = [float(r[k]) if r[k] not in ('', 'NA') else nan
                                      for k in ('depth_first', 'pitch_first', 'Lat_whale', 'Lon_whale')]
            p, q = radians(lat), radians(lon)
            unit = (cos(p)*cos(q), cos(p)*sin(q), sin(p))
            m = Mark(int(r['']), tag, t, t+width, r['label']=='RC', depth, pitch, unit, clicks)
            if t in marks[tag]:
                old = marks[tag][t]
                if repr(replace(m, key=old.key)) != repr(old):
                    raise ValueError('Competing onset')
                a['duplicate'] += 1
                continue
            marks[tag][t] = m
            a[r['label']] += 1
    for tag in marks:
        seq = sorted(marks[tag].values(), key=lambda m: m.t)
        if any(x.end > y.t for x, y in pairwise(seq)):
            raise ValueError('Within-tag overlap')
        lo, hi = bounds(tag[:3], margin)
        keep = [m for m in seq if lo <= m.t < hi]
        marks[tag] = keep
        audit[tag].update(kept=len(keep), outside=len(seq)-len(keep),
                          rc_kept=sum(m.rc for m in keep),
                          no_xyz=sum(not isfinite(sum(m.point())) for m in keep))
        fixes = [m for m in keep if isfinite(sum(m.unit))]
        if any(dist(x.point(0), y.point(0)) > 2000+.01*(y.t-x.t) for x, y in pairwise(fixes)):
            raise ValueError('Position jump')
    return marks, audit


def delays(distance, day):
    tau = distance/1500
    return (tau, 0, FIXED[day], 2*tau, tau/2, distance/1400, distance/1600,
            tau-2, tau+2, tau)


def warnings(day, a, b):
    times = [m.t for m in b]
    flags, counts, ranges = defaultdict(set), Counter(), []
    for m in a:
        if not m.rc:
            continue
        counts['rc'] += 1
        j = bisect_right(times, m.t) - 1
        if j < 0 or m.t-b[j].t > 120000:
            counts['no_prior_fix_in_time'] += 1
            continue
        distance = dist(m.point(), b[j].point())
        if not isfinite(distance):
            counts['missing_xyz'] += 1
            continue
        counts['usable'] += 1
        ranges.append(distance)
        for name, delay in zip(CLOCKS, delays(distance, day)):
            if name == 'quality' and not (5 <= m.clicks <= .005*(m.end-m.t)):
                continue
            if delay < 0:
                raise ValueError('Inadmissible negative delay')
            flags[5000*ceil((m.t+1000*delay)/5000)].add(name)
    return flags, counts, ranges


def grid(day, marks, margin, broad):
    lo, hi = bounds(day, margin)
    rows, counts, ranges, cues = [], Counter(), [], Counter()
    for src, dst in ('ab', 'ba'):
        a, b = marks[day+src], marks[day+dst]
        flags, audit, ds = warnings(day, a, b)
        ranges.extend(ds)
        cues.update(audit)
        ta, tb = [[m.t for m in seq] for seq in (a, b)]
        ra, rb = [[m.t for m in seq if m.rc] for seq in (a, b)]
        for t in range(ceil((lo+120000)/5000)*5000, hi-5000, 5000):
            counts['grid'] += 1
            i, j = bisect_right(ta, t)-1, bisect_right(tb, t)-1
            if broad and (j < 0 or t-b[j].t > 120000):
                counts['no_recent_B'] += 1
            elif not broad and (j < 0 or b[j].end <= t or not b[j].rc):
                counts['no_active_RC'] += 1
            elif not broad and t-b[j].t < 2000:
                counts['young'] += 1
            elif i < 0 or t-a[i].t > 120000:
                counts['no_recent_A'] += 1
            else:
                counts['eligible'] += 1
                k = bisect_right(rb, t)
                last = min(120, (rb[k-1]-rb[k-2])/1000) if k >= 2 else 120
                age = log1p((t-b[j].t)/1000)
                nb = k-bisect_right(rb, t-120000)
                na = bisect_right(ra, t)-bisect_right(ra, t-120000)
                ns = NS[day][0]*1000 <= t < NS[day][1]*1000
                active = any(l*1000 <= t < h*1000 for l, h in ACTIVE[day])
                x = [age, age**2, b[j].depth, b[j].pitch, nb,
                     j+1-bisect_right(tb, t-120000)-nb, log1p(last)]
                if broad:
                    gap = log1p(max(0, (t-b[j].end)/1000))
                    x.extend([t < b[j].end and b[j].rc, t < b[j].end and not b[j].rc,
                              gap, gap**2, not b[j].rc])
                x.extend([na, i+1-bisect_right(ta, t-120000)-na, log1p((t-a[i].t)/1000),
                          not a[i].rc, a[i].depth, ns, active])
                y = int(k < len(rb) and rb[k] <= t+5000)
                rows.append((dst, t, b[j].key, x, y, [int(c in flags[t]) for c in CLOCKS]))
    return rows, dict(selection=counts, cues=cues,
                      range_km=np.round(np.percentile(ranges, [0, 50, 100])/1000, 4).tolist())


def fit(train, test, p):
    u, v = [np.array([r[3][:p] for r in data], float) for data in (train, test)]
    y = np.array([r[4] for r in train])
    median = np.nanmedian(u, axis=0)
    u, v = [np.where(np.isnan(a), median, a) for a in (u, v)]
    sd, mu = u.std(0), u.mean(0)
    u, v = [np.column_stack([np.ones(len(a)), (a-mu)/np.where(sd==0, 1, sd)]) for a in (u, v)]
    reg = np.diag([0]+[5]*p)
    beta = np.zeros(p+1)
    for _ in range(100):
        q = 1/(1+np.exp(-u@beta))
        score = u.T@(q-y) + reg@beta
        if np.max(np.abs(score)) < 1e-8:
            return 1/(1+np.exp(-v@beta))
        beta -= np.linalg.solve((u.T*(q*(1-q)))@u+reg, score)
    raise ArithmeticError('No fit')


def stat(y, q, w):
    gain = (q-y)**2-(np.minimum(1, q+.025*w)-y)**2
    return dict(n=len(y), outcomes=int(y.sum()), flags=int(w.sum()), hits=int(w@y),
                brier=float(((q-y)**2).mean()-gain.mean()), gain=float(gain.mean()),
                expected=float(w@q))


def check_clocks(rows, q, y, f, rng, sim):
    groups = defaultdict(list)
    for k, (dst, t, *_) in enumerate(rows):
        groups[dst, t//3600000].append(k)
    w = f[:, 0]
    delta = (q-y)**2-(np.minimum(q+.025, 1)-y)**2
    shifted = np.zeros(999)
    for ids in groups.values():
        seq = w[ids]
        offsets = rng.integers(0, len(ids), 999)
        scores = np.correlate(np.r_[delta[ids], delta[ids][:-1]], seq, mode='valid')
        shifted += scores[offsets]/len(rows)
    observed = (w@delta)/len(rows)
    controls = dict(shift_p95=float(np.percentile(shifted, 95)),
                    shift_ge=int(np.sum(shifted >= observed-1e-14)),
                    shift_mean=float(shifted.mean()))
    for effect in (.025, .10):
        artificial = sim.random((500, len(q))) < np.minimum(1, q+effect*w)
        gain = ((q-artificial)**2-(np.minimum(q+.025, 1)-artificial)**2)@f[:, :5]
        controls[str(effect)] = dict(positive=int(sum(gain[:, 0] > 0)),
                                     beats_all=int(sum(gain[:, 0] > np.maximum(0, gain[:, 1:].max(1)))))
    return controls


def score(train, test, rng, sim, details=None):
    p = len(train[0][3])
    q, own = fit(train, test, p), fit(train, test, p-7)
    y = np.array([r[4] for r in test])
    f = np.array([r[5] for r in test])
    w = f[:, 0]
    hours = np.array([r[1]//3600000 for r in test])
    dst = np.array([r[0] for r in test])
    off = np.array([not any(r[3][-2:]) for r in test])
    def sub(mask):
        return stat(y[mask], q[mask], w[mask])
    out = dict(context=float(((q-y)**2).mean()), own=float(((own-y)**2).mean()),
               clocks={c: stat(y, q, f[:, j]) for j, c in enumerate(CLOCKS)},
               discordant={c: int(sum(f[:, j] != w)) for j, c in enumerate(CLOCKS)},
               no_run=sub(off), by_B={b: sub(dst == b) for b in 'ab'},
               omit_hour={str(h): sub(hours != h)['gain'] for h in sorted(set(hours))},
               controls=check_clocks(test, q, y, f, rng, sim))
    if details:
        for row, prob, solo in zip(test, q, own):
            details.writerow(['grid', row[0], row[1], row[2], row[4], solo, prob, *row[5]])
    return out


def path_test(u, v, first, second):
    """Gap seconds, chord metres. A clock offset adds to first and subtracts from second."""
    out = dict(n=1, nominal_fail=int(first*1500 < u or second*1500 < v),
               sum_nominal=int((first+second)*1500 < u+v))
    for km in (1, 3, 5):
        a, b = [max(0, d-2000*km)/1600 for d in (u, v)]
        low, high = a-first, second-b
        out['sum_'+str(km)] = int(low > high)
        out['bounded_'+str(km)] = int(max(low, -2) > min(high, 2))
        if km == 1:
            out['extra_2s'] = int(low > high+2)
    return out


def alignments(day, marks):
    """Shift b relative to a. Keep marks together with their original estimated positions."""
    lo, hi = bounds(day, 150)
    def rates(offset):
        seq = sorted((m.t+offset*(k=='b'), k, m.point())
                     for k in 'ab' for m in marks[day+k]
                     if m.rc and lo <= m.t+offset*(k=='b') < hi)
        tests = Counter()
        for a, b, c in zip(seq, seq[1:], seq[2:]):
            f, g = (b[0]-a[0])/1000, (c[0]-b[0])/1000
            if a[1] == b[1] or b[1] == c[1] or not (0 < f <= 90 and 0 < g <= 90):
                continue
            u, v = dist(a[2], b[2]), dist(b[2], c[2])
            if isfinite(u+v):
                tests.update(path_test(u, v, f, g))
        return [tests['n'], tests['n']-tests['sum_1'], tests['n']-tests['bounded_1']]
    actual = rates(0)
    fake = np.array([rates(i*1000) for i in range(-120, 121) if abs(i) >= 20])
    stats = dict(n=actual[0], shifts=len(fake))
    for i, label in enumerate(('sum', 'bounded'), 1):
        pct = np.percentile(fake[:, i]/fake[:, 0], [5, 50, 95])
        stats[label] = dict(pass_count=actual[i], fraction=actual[i]/actual[0],
                            quantiles=pct.tolist(),
                            ge=int(sum(fake[:, i]*actual[0] >= actual[i]*fake[:, 0])))
    return stats


def chains(day, marks, details=None):
    series = sorted((m for tag in 'ab' for m in marks[day+tag] if m.rc), key=lambda m: (m.t, m.tag))
    counts = Counter(starts=len(series))
    groups = defaultdict(Counter)
    last, deficits, offsets = -1, [], []
    for index, (a, b, c) in enumerate(zip(series, series[1:], series[2:])):
        if a.tag == b.tag or b.tag == c.tag:
            counts['nonalternating'] += 1
            continue
        first, second = (b.t-a.t)/1000, (c.t-b.t)/1000
        if not (0 < first <= 90 and 0 < second <= 90):
            counts['gaps'] += 1
            continue
        counts['eligible'] += 1
        u, v = dist(a.point(), b.point()), dist(b.point(), c.point())
        if not isfinite(u+v):
            counts['missing'] += 1
            u, v = dist(a.point(3000), b.point(3000)), dist(b.point(3000), c.point(3000))
            if isfinite(u+v):
                groups['extra_lower_bound'].update(path_test(u, v, first, second))
            continue
        result = path_test(u, v, first, second)
        if all(5 <= m.clicks <= .005*(m.end-m.t) for m in (a, b, c)):
            groups['quality'].update(result)
        low = max(0, u-2000)/1600-first
        high = second-max(0, v-2000)/1600
        if a.tag.endswith('b'):
            low, high = -high, -low
        offsets.append((max(-2, low), min(2, high)))
        groups['all'].update(result)
        groups[a.tag].update(result)
        if index > last:
            groups['disjoint'].update(result)
            last = index+2
        if result['sum_1']:
            deficits.append((max(0, u-2000)+max(0, v-2000))/1600-first-second)
        if details:
            details.writerow(['chain', a.key, b.key, c.key, first, second, u, v,
                              result['nominal_fail'], result['bounded_1'], result['sum_1']])
    best = max(sum(l <= x <= h for l, h in offsets) for x, _ in offsets if x <= 2)
    return dict(selection=counts, tests=groups, most_at_one_offset=best,
                deficit_seconds=np.round(np.percentile(deficits, [0, 50, 100]), 5).tolist())


def run(path, margin=30, broad=False, details=None):
    marks, audit = read(path, margin)
    data, results = {}, {'inputs': audit}
    rng, sim = np.random.default_rng(2112), np.random.default_rng(2113)
    for day in WINDOWS:
        data[day], results[day] = grid(day, marks, margin, broad)
        if not broad:
            results[day]['chains'] = chains(day, marks, details)
            if margin == 30:
                results[day]['alignments'] = alignments(day, marks)
    for day, other in [('182','186'), ('186','182')]:
        results[day]['forecast'] = score(data[other], data[day], rng, sim, details)
    return results


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('csv', type=Path)
    arg.add_argument('--details', type=Path, help='New local file OUTSIDE the repository')
    args = arg.parse_args()
    output = {}
    stream = args.details.open('x', newline='') if args.details else None
    try:
        writer = csv.writer(stream) if stream else None
        for label, margin, broad in [('primary',30,False), ('expanded',30,True),
                                     ('no_trim',0,False), ('expanded_no_trim',0,True)]:
            if writer:
                writer.writerow(['run', label])
            output[label] = run(args.csv, margin, broad, writer)
    finally:
        if stream:
            stream.close()
    print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

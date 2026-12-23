"""Retest T-952 Single against all training endings on the original external panels."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from math import lcm, log
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def encode(gaps):
    a, b, c = gaps[:3]
    s = a + b + c
    u, v, w = a / s, b / s, c / s
    shares = [u, v, w, *sorted((u, v, w))]
    features = [log(z) for z in (a, b, c, s)] + list(map(float, shares))
    features += [(p > q) - (p < q) for p, q in ((a, b), (b, c), (c, a))]
    distances = list(map(float, (abs(u-v), abs(v-w), abs(w-u))))
    features += [z*z for z in features] + distances
    unit = lcm(*(p.denominator for p in gaps))
    ticks = [int(p * unit) for p in gaps]
    x, y = ticks[:3], ticks[3:]
    costs = [sum(abs(i * sum(y) - j * sum(x)) for i, j in zip(order, y))
             for order in permutations(x)]
    return features + [min(distances)], int(costs.count(min(costs)) == 1), x, y


def read(key, path, calendar):
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    counts, blocked, table = Counter(), set(), []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            counts['total'] += 1
            try:
                stamp = r['Date'].replace('-', '/') if key == 'S01' else r['date']
                day = datetime.strptime(stamp.strip(), fmt).date().isoformat()
            except ValueError:
                counts['invalid'] += 1
                continue
            if key in ('S01', 'S02'):
                calendar.add(day)
            elif day in calendar:
                counts['overlap'] += 1
                continue
            if key == 'S02' and r['loc'].strip() in ('', 'GAL'):
                blocked.add(day)
            table.append((day, i, r))

    def panel(label, excluded):
        tally = counts.copy()
        raw = []
        for day, line, r in table:
            if day in excluded:
                tally['excluded-date'] += 1
                continue
            if key != 'S03' and int(r['nClicks' if key == 'S01' else 'nclicks']) < 7:
                tally['short'] += 1
                continue
            try:
                g = [Fraction(r[f'ICI{j}']) for j in range(1, 7)]
                if min(g) <= 0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                tally['bad'] += 1
                continue
            raw.append((day, line, *encode(g)))
        n = Counter(r[0] for r in raw)
        kept = [r for r in raw if n[r[0]] > 1]
        tally['singleton'] = len(raw) - len(kept)
        tally['kept'] = len(kept)
        dates, lines, x, t, before, after = zip(*kept)
        print('panel', label, dict(tally), 'dates', len(set(dates)),
              'events', sum(t), 'excluded dates', len(excluded))
        return dates, lines, np.asarray(x), np.asarray(t), before, after

    result = {key: panel(key, set())}
    if key == 'S02':
        result['noGAL'] = panel('noGAL', blocked)
    return result


def all_endings(train, test):
    # T-952 strict overlap test. For distinct sorted triples, each
    # middle share must lie strictly between the other triple's extremes.
    groups = defaultdict(list)
    for day, y in zip(train[0], train[-1]):
        groups[day].append((*sorted(y), sum(y)))
    n = [len(group) for group in groups.values()]
    clean = [[r for r in group if r[0] < r[1] < r[2]] for group in groups.values()]
    out = []
    for x in test[-2]:
        a, b, c = sorted(x)
        total = a + b + c
        if a == b or b == c:
            out.append((0., 0.))
            continue
        hits = [sum(u*total < b*s < w*total and a*s < v*total < c*s
                    for u, v, w, s in group) for group in clean]
        # Tied training endings remain in both denominators.
        out.append((np.mean(np.array(hits) / n), sum(hits) / sum(n)))
    return np.asarray(out)


def forecasts(train, test):
    def fit(x, t, z):
        mu, sd = x.mean(0), x.std(0)
        sd[sd < 1e-12] = 1
        w = (x - mu) / sd
        beta = np.linalg.solve(w.T @ w + 10*np.eye(w.shape[1]), w.T @ (t - t.mean()))
        p = t.mean() + ((z - mu) / sd) @ beta
        return p.clip(0, 1), beta[-1]
    x, t = train[2:4]
    z = test[2]
    base, _ = fit(x[:, :-1], t, z[:, :-1])
    cue, slope = fit(x, t, z)
    return np.c_[base, cue, all_endings(train, test)], slope


def supported(data):
    dates, _, x, y, *_ = data
    return (len(dates) >= 30 and len(set(dates)) >= 5 and
            len(y) - max(Counter(x[:, -1]).values()) >= 8 and min(sum(y), len(y)-sum(y)) >= 8)


def compare(src, dst, train, test, details):
    p, slope = forecasts(train, test)
    d, lines, _, y, *_ = test
    loss = (p - y[:, None])**2
    daily = []
    for day in sorted(set(d)):
        ix = np.flatnonzero(np.array(d) == day)
        daily.append(loss[ix].mean(0))
        if details:
            print('date', src, dst, day, len(ix), *np.round(daily[-1], 10))
    scores = np.stack(daily)
    enough = supported(train) and supported(test)
    print('mean', src, dst, 'support', enough, 'slope', round(slope, 9),
          *np.round(scores.mean(0), 10))
    boot = np.random.default_rng(44952).integers(len(scores), size=(9999, len(scores)))
    wins = slope > 0
    strong = True
    for k, name in ((0, 'history'), (2, 'equal-date'), (3, 'equal-case')):
        gain = scores[:, k] - scores[:, 1]
        lo, hi = np.quantile(gain[boot].mean(1), [.025, .975])
        omit = (gain.sum() - gain)/(len(scores)-1)
        print('gain', src, dst, name, *np.round(
            [gain.mean(), lo, hi, min(omit), max(omit)], 10), sum(gain > 0))
        i = np.argmax(loss[:, 1] - loss[:, k])
        print('miss', src, dst, name, d[i], lines[i], y[i], *np.round(p[i, [1, k]], 9))
        if k != 3:
            wins &= gain.mean() > 0
            strong &= min(omit) > 0 and lo > 0 and gain.mean() >= .01 * scores[:, k].mean()
        else:
            strong &= gain.mean() > 0
    return 'sparse' if not enough else 'retire' if not wins else 'pass' if strong else 'open'


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument('paths', type=Path, nargs=4)
    parser.add_argument('--dates', action='store_true')
    return parser.parse_args()


def panels(paths):
    calendar, data = set(), {}
    for key, path in zip(FILES, paths):
        data.update(read(key, path, calendar))
    return data


if __name__ == '__main__':
    args = arguments()
    data = panels(args.paths)
    decisions = [compare(src, dst, data[src], data[dst], args.dates)
                 for src in ('S01', 'S02', 'noGAL') for dst in ('S782M', 'S03')]
    primary, repeats = decisions[:4], decisions[4:]
    if 'retire' in primary:
        verdict = 'retire'
    elif primary == ['pass']*4 and 'retire' not in repeats:
        verdict = 'advance'
    else:
        verdict = 'open'
    print('transfers', *primary, 'sensitivities', *repeats, 'decision', verdict)

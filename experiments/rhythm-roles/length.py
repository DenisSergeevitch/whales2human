"""Mask different intervals of the same known-type calls on the same dates."""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from math import log, sqrt
from statistics import fmean

TYPES = ['6i', '7i', '8i', '9i']


def mean(rows):
    return tuple(map(fmean, zip(*rows)))


def show(title, scores):
    print(title, *(round(x, 6) for x in scores))


def history(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'):
        raise ValueError(path)
    copies, rows = Counter(), []
    with path.open(encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if not 2005 <= int(r['Date'][-4:]) <= 2010:
                continue
            d = datetime.strptime(r['Date'], '%d/%m/%Y').date().isoformat()
            n, u, w, typ = int(r['nClicks']), r['Unit'], r['IDN'], r['CodaType']
            g = tuple(float(r[f'ICI{k}']) for k in range(1, n))
            copies[d, g] += 1
            if (len(w) == 4 and w.isdigit() and int(w) and len(u) == 1 and u.isalpha()
                    and typ and 'NOISE' not in typ and 3 <= n <= 10 and min(g) > 0
                    and float(r['Duration']) > 0):
                rows.append((i, d, u, w, typ, g))
    calls, five = defaultdict(list), defaultdict(list)
    for i, d, u, w, typ, g in rows:
        if copies[d, g] != 1:
            continue
        logs = tuple(map(log, g))
        calls[typ].append((i, d, u, w, logs))
        if len(g) == 4:
            five[typ].append(logs)
    print('historical', sum(map(len, calls.values())), 'five', {t: len(v) for t, v in five.items()})
    return calls, {t: mean(v) for t, v in five.items()}


def credit(costs, positions, who):
    gaps = {w: sqrt(sum(v[k] for k in positions)) for w, v in costs.items()}
    best = min(gaps.values())
    winners = sorted(w for w, x in gaps.items() if x-best <= 1e-10)
    rank = 1 + sum(x < gaps[who]-1e-10 for x in gaps.values())
    rank += (sum(abs(x-gaps[who]) <= 1e-10 for x in gaps.values())-1)/2
    return (who in winners)/len(winners), rank, ','.join(winners)


def identify(rows, typ, within=False, drop=None, details=False):
    groups, unit = defaultdict(list), {}
    for i, d, u, w, x in rows:
        if drop not in (d, u):
            groups[w, d].append((i, x))
            unit[w] = u
    profiles = defaultdict(dict)
    for (w, d), examples in groups.items():
        profiles[w][d] = mean(x for _, x in examples)
    names = {w for w, dates in profiles.items() if len(dates) >= 2}
    daily, hits, count = defaultdict(list), Counter(), 0
    for (w, d), examples in groups.items():
        peers = sorted(k for k in names if not within or unit[w] == unit[k])
        if w not in peers or len(peers) < 2:
            continue
        ref = {k: mean(v for day, v in profiles[k].items() if day != d) for k in peers}
        one_day = []
        for i, x in examples:
            costs = {k: [(a-b)**2 for a, b in zip(x, v)] for k, v in ref.items()}
            n = len(x)
            prefix = [credit(costs, range(m), w) for m in range(1, n+1)]
            start, finish = prefix[3], prefix[-1]
            tail = credit(costs, range(n-4, n), w)[0]
            subset = fmean(credit(costs, comb, w)[0] for comb in combinations(range(n), 4))
            one_day.append([start[0], finish[0], tail, subset, 1/len(peers),
                            start[1], finish[1], *(r[0] for r in prefix)])
            hits['first'] += start[0]
            hits['full'] += finish[0]
            hits['rescued'] += finish[0] > start[0]
            hits['lost'] += finish[0] < start[0]
            count += 1
            if details:
                print('id', typ, i, d, unit[w], w, start[2], finish[2], *one_day[-1])
        daily[w].append(mean(one_day))
    if daily:
        scores = mean(mean(v) for v in daily.values())
        if drop is None:
            show(f'length {typ} within={within} {count} calls {len(daily)} names {dict(hits)}', scores)
        return scores[:7], count


def length(calls, details):
    days = {d for typ in TYPES for _, d, _, _, _ in calls[typ]}
    units = {u for typ in TYPES for _, _, u, _, _ in calls[typ]}
    print('input dates', len(days), 'units', sorted(units))
    for drop in [None, *sorted(days | units)]:
        for within in ([False, True] if drop is None else [False]):
            kept = {}
            for typ in TYPES:
                result = identify(calls[typ], typ, within, drop, details and not drop and not within)
                if result:
                    kept[typ] = result
            if kept:
                n = sum(k[1] for k in kept.values())
                show(f'macro {drop} within={within} {len(kept)} types {n} calls',
                     mean(v[0] for v in kept.values()))

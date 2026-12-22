"""Reconstruct the decisions from the public CSV and independently test recency."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import hashlib
from pathlib import Path
import sys
import warnings

import rdata

H = 3600000
D = Path(sys.argv[1])


def ms(s):
    return round(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)


def expand(u, v):
    return range(u//H, (v-1)//H+1)


def inventory():
    p = D/'AllDetections_wGPS.csv'
    assert hashlib.sha256(p.read_bytes()).hexdigest() == (
        '4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386')
    with p.open() as f:
        marks = [(r['DriftName'], r['call'], ms(r['UTC']), ms(r['end']))
                 for r in csv.DictReader(f)
                 if r['species'] == 'Pm' and r['DriftName'].startswith('ADRIFT_')]
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Missing constructor for R class')
        data = rdata.read_rda(D/'pmBin_adrift.rdata')['pmBin_adrift']
        raw = rdata.read_rds(D/'ADRIFT_pmLogs.rds')
        noise = rdata.read_rds(D/'PmMasking.rds')
    ref = [(d, call, round(1000*t), round(1000*e))
           for d, call, t, e in zip(raw.DriftName, raw.call, raw.UTC, raw.end)]
    print('intervals', len(marks), len(ref), sum((Counter(ref)-Counter(marks)).values()))
    assert Counter(ref) == Counter(marks)
    available = {(d, int(t/3600)) for d, t, w in zip(data.DriftName, data.UTC, data.pctEff)
                 if w == 1}
    for d, u, v in zip(noise.DriftName, noise.UTC, noise.end):
        available.difference_update((d, h) for h in expand(round(1000*u), round(1000*v)))
    regular, slow = defaultdict(list), defaultdict(list)
    for d, call, u, v in marks:
        for h in expand(u, v):
            (regular if call == 'Clicks' else slow)[d, h].append((u, v))
    published = set(zip(data.DriftName, (data.UTC//3600).astype(int)))
    for category in (regular, slow):
        missing = category.keys()-published
        print('off grid', len(missing), sum(len(category[k]) for k in missing))
    for k in sorted(regular.keys() & slow.keys()):
        # Positive signed gap means slow first. Negative means regular first.
        signed = min((max(0, x-v, u-y), x-v if x >= v else y-u)
                     for x, y in regular[k] for u, v in slow[k])
        d, h = k
        print('order', d, signed[1]/1000,
              [i for i in [-1, 0, 1] if (d, h+i) not in available])
    for d, h in sorted(regular.keys() & slow.keys()):
        for j in (h-1, h, h+1):
            if (d, j) not in available:
                eff = data.loc[(data.DriftName == d) & (data.UTC == j*3600), 'pctEff']
                mask = sum(e > j*3600 and u < (j+1)*3600 for name, u, e in
                           zip(noise.DriftName, noise.UTC, noise.end) if name == d)
                print('unavailable', d, j-h, list(eff), mask)
    for margin in (0, 5000):
        nearest = []
        for d, call, a, b in sorted(marks):
            if call != 'Slow Clicks':
                continue
            distances = [max(u-b, a-v)-2*margin for tag, kind, u, v in marks
                         if tag == d and kind == 'Clicks']
            nearest.append(min(distances)/1000 if distances else None)
        print('nearest', margin, nearest)
    totals = Counter()
    for offset in range(0, H, 60000):
        bins = defaultdict(set)
        for d, call, a, b in marks:
            bins[call].update((d, h) for h in expand(a-offset, b-offset))
        totals[len(bins['Clicks'] & bins['Slow Clicks'])] += 1
    print('shared', sorted(totals.items()))
    return regular, slow, available


def average(values):
    return round(float(sum(values)/len(values)), 8)


def compare(regular, slow, available, window):
    held = {d for d, h in slow}
    ready = [(d, h) for d, h in sorted(regular)
             if {(d, h-1), (d, h), (d, h+1)} <= available]
    dates = {i//24 for d, h in ready if d in held for i in range(h-1, h+2)}

    def recent(k):
        if window is None:
            return False
        low = k[1]*H+window*60000
        return any(max(x, low) < min(y, low+300000) for x, y in regular[k])

    cells = defaultdict(list)
    test = {}
    for d, h in ready:
        key = (d, h-1) in regular, h % 24 >= 12, recent((d, h))
        y = int((d, h+1) not in regular)
        if d in held:
            test[d, h] = (key, y)
        elif all(i//24 not in dates for i in (h-1, h, h+1)):
            cells[key].append(y)
    gains = {}
    actual = sorted(set(test) & set(slow))
    errors = {}
    for k, (key, y) in test.items():
        obs = cells[key]
        p = Fraction(sum(obs)+1, len(obs)+2)
        q = min(p+Fraction(1, 10), 1)
        errors[k] = (p-y)**2
        gains[k] = errors[k]-(q-y)**2
        if k in actual:
            print('risk', window, k[0], int(key[-1]), len(obs), sum(obs), p, y)
    gain = sum(gains[k] for k in actual)
    print('score', window, sum(len(v) for v in cells.values()), len(test), len(actual),
          average(list(errors.values())), average([errors[k]-int(k in slow)*gains[k] for k in test]),
          average([errors[k] for k in actual]), average([errors[k]-gains[k] for k in actual]))
    for restrict in ([False, True] if window is not None else [False]):
        options = [[gains[j] for j in test if j[0] == k[0]
                    and (not restrict or recent(j) == recent(k))] for k in actual]
        counts = Counter(sum(p) >= gain for p in product(*options))
        print('placements', window, restrict, list(map(len, options)), counts[True],
              sum(counts.values()), counts[True]/sum(counts.values()))


if __name__ == '__main__':
    source = inventory()
    for window in (None, 55, 50):
        compare(*source, window)

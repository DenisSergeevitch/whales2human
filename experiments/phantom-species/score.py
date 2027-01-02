"""Six-channel spectral measurements and the predeclared abstention test."""
import csv
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as m

RATE, MS = 500000, 500
SHIFTS = (0, -90, -60, -35, 35, 60, 90)
PIVOTS = {29120657, 29135585, 29143344}
METRICS = ('score', 'front', 'rear', 'upper', 'lower_only')
# The channel order is A near 5 and far 0,1. B near 3 and far 2,4.
OFFSETS = np.array([0, -20, 20, -40, 40, -60, 60])[:, None]*MS + np.arange(-400, 400)


def paired(folder, name, band, p):
    cfg = p.config(name)
    a, b = p.inputs(folder/band, name)
    links = [p.join(a, b, cfg, shift) for shift in SHIFTS]
    print(band, 'A,B, links and shifts', len(a), len(b), *map(len, links))
    return links


def centers(folder, name, links, band='low'):
    with (folder/band/(name+'.csv')).open() as f:
        lag = {(r['set'], int(r['t'])): int(r['l2']) for r in csv.DictReader(f)}
    return {a.t: np.array([a.t+a.lag, a.t+lag['A', a.t], b.t+b.lag,
                           b.t, b.t+lag['B', b.t], a.t]) for a, b in links}


def features(raw, positions):
    # Shape is channel x patch x sample. Promote before checking -32768.
    ix = positions[:, None, None] + OFFSETS
    if ix.min() < 0 or ix.max() >= len(raw):
        return None
    x = raw[ix, np.arange(6)[:, None, None]].astype(float)
    if np.max(abs(x)) >= 32767:
        return None
    x -= x.mean(axis=2, keepdims=True)
    power = abs(np.fft.rfft(x*np.hanning(800), n=1000, axis=-1))**2

    def excess(start, stop):
        total = 1+power[:, :, start:stop].sum(axis=2)
        return 10*np.log10(total[:, 0]/np.median(total[:, 1:], axis=1))

    lower, upper = excess(5, 16), excess(38, 56)
    ends = np.median((upper-lower).reshape(2, 3), axis=1)
    upper_min = min(np.median(upper.reshape(2, 3), axis=1))
    lower_only = min(np.median(-lower.reshape(2, 3), axis=1))
    total = 1+power[:, :, 38:56].sum(axis=2)
    rotations = [10*np.log10(total[:, i]/np.median(np.delete(total, i, axis=1), axis=1))
                 for i in range(7)]
    both = np.median(np.array(rotations).reshape(7, 2, 3), axis=2).min(axis=1) >= 6
    return np.array([min(ends), *ends, upper_min, lower_only, *both])


def read_audio(path, points):
    # Read each minute in time order. 100 ms of padding covers all six cuts.
    out = {}
    with sf.SoundFile(path) as f:
        for start in range(0, len(f), 5*RATE):
            keys = [t for t in points if start <= t < start+5*RATE]
            if not keys:
                continue
            origin = max(0, start-RATE//10)
            f.seek(origin)
            raw = f.read(min(start+5*RATE+RATE//10, len(f))-origin, dtype='int16')
            for t in keys:
                value = features(raw, points[t]-origin)
                if value is not None:
                    out[t] = value
    return out


def coincidence(low, high):
    return [sum(any(abs(a.t-c.t-shift*MS) <= MS and abs(a.d-c.d) <= .20
                    for c, _ in high) for a, _ in low) for shift in SHIFTS]


def targets(low, high, values, p):
    groups = []
    for t, sizes in [(43.25, [5, 4, 3]), (57., [6, 5, 6])]:
        w, = [v for v in p.scan(low) if v.time == t]
        assert list(map(len, w.groups)) == sizes
        for i, g in enumerate(w.groups, 1):
            ids = [a.t for a, _ in g if a.t in values]
            z = [values[u][0] for u in ids]
            if len(z) < 3:
                print(t, i, 'unscorable', len(z))
                continue
            loo = [median(z[:j]+z[j+1:]) for j in range(len(z))]
            rows = np.array([values[u] for u in ids])
            ablated = [median(np.delete(rows[:, 4], j)) for j in range(len(z))]
            print('case', t, i, round(w.delays[i-1], 3), 'coincidence', coincidence(g, high),
                  'median', np.median(rows[:, :5], axis=0).round(3),
                  'upper hits', rows[:, 5:].sum(axis=0).astype(int),
                  'omission range', np.round([min(loo), max(loo)], 3),
                  'lower only range', np.round([min(ablated), max(ablated)], 3))
            for u, omitted in zip(ids, loo):
                print('mark', u/RATE, values[u][:5].round(4),
                      f'critical, other median {omitted:.4f}' if u in PIVOTS else '')
            groups.append((t, i, [median(z), *loo]))
    return groups


def gate(data, k):
    by_id = {i: [x[k] for label, x in data.values() if label == i] for i in (59, 60, 76, 121)}
    if min(map(len, by_id.values())) < 2:
        return 'insufficient', None
    d, s = (median(by_id[i]) for i in (76, 121))
    mid = (d+s)/2
    if d-s < 6:
        return 'separation', mid
    if not max(by_id[60]) < mid < min(by_id[59]):
        return 'local', mid
    return 'pass', mid


def summary(data, names, groups):
    for k, metric in enumerate(METRICS):
        for d, s in [(59, 60), (76, 121)]:
            x, y = [[float(v[k]) for tag, v in data.values() if tag == j] for j in (d, s)]
            wins = sum((a > b)+.5*(a == b) for a, b in product(x, y))
            print(metric, d, s, 'wins', wins, 'of', len(x)*len(y), 'medians',
                  *(round(median(z), 3) if z else None for z in (x, y)))
        print('gate', metric, *gate(data, k))
    for name in names:
        if name != m.TARGET:
            subset = {n: z for n, z in data.items() if n != name}
            print('omit', name, *gate(subset, 0), 'lower only', *gate(subset, 4))
    status, mid = gate(data, 0)
    for t, i, z in groups:
        result = 'abstain'
        if status == 'pass':
            result = 'dolphin side' if min(z) > mid else 'whale side' if max(z) < mid else 'abstain'
        print('decision', t, i, result)


def run(folder, selected=None):
    names = m.labels(folder)
    _, p = m.parent(folder)
    data, groups = {}, []
    # Rows: linked arrivals in either band, co-detections, upper hits on each set.
    totals = {tag: np.zeros((5, 7), dtype=int) for tag in names.values()}
    for name, tag in names.items():
        if selected and name not in selected:
            continue
        print('file', name, tag, flush=True)
        path = m.download(folder, name+'.flac')
        pairs = [paired(folder, name, band, p) for band in ('low', 'high')]
        low, high = [links[0] for links in pairs]
        totals[tag][:2] += [[len(x) for x in links] for links in pairs]
        values = read_audio(path, centers(folder, name, low))
        co = coincidence(low, high)
        totals[tag][2] += co
        print('coincidence', *co)
        high_values = read_audio(path, centers(folder, name, high, 'high'))
        for label, marks, scored in [('low', low, values), ('high', high, high_values)]:
            rows = np.array(list(scored.values())).reshape(-1, 12)
            hits = rows[:, 5:].sum(axis=0).astype(int)
            totals[tag][3 if label == 'low' else 4] += hits
            print(label, 'scores', len(scored), 'dropped', len(marks)-len(scored),
                  'upper hits', hits,
                  'medians', np.median(rows[:, :5], axis=0).round(3) if scored else None)
        if name == m.TARGET:
            groups = targets(low, high, values, p)
        elif len(values) >= 3:
            data[name] = tag, np.median(list(values.values()), axis=0)[:5]
            print('minute', name, tag, data[name][1].round(3), flush=True)
    if not selected:
        for tag, rows in totals.items():
            print('detection', tag, 'low, high, co, upper hits on low and high', rows, sep='\n')
        summary(data, names, groups)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), sys.argv[2:])

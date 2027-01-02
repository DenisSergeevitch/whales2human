"""Sequential path and interval audit conditional on T-3786's published fits."""
import ast
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'echo-ears'
PINS = {
    'arrivals_practice.csv': '0a6cb133c4bacfdfeafd0acba557fe7c358f591fadd00c9dd30702fecb9a3779',
    'places_practice.csv': '93a1eb9dc7534c25da927b786538212cd8f9c17d137a42846d58da31e3a5a18b',
    'arrivals_several.csv': '704c3f94efc9b448161842b173244ff411390d25f323f5b3528bb145302263dc',
    'ways.csv': '093d853b8fecf5e6ff2ac7a6fe8445709ec0f8325b3e34dd12efadcae2d92584',
    'count.py': '8533ea327b691e3ee857307262846f494ac0be522453fe5ba6fe6cd3b79c1613',
    'after.py': '30c4732548d076b03f304c305011d4c31133c66c631fa55e93357834e8906b41',
}


def read(name):
    data = (BASE / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f'Unexpected revision of {name}')
    return data.decode()


def inputs(day):
    single = day == 30
    file, key = ('count.py', 'MICROPHONES') if single else ('after.py', 'SEVERAL')
    # Read constants only. Neither upstream program is imported or executed.
    node = next(n.value for n in ast.parse(read(file)).body if isinstance(n, ast.Assign)
                and getattr(n.targets[0], 'id', '') == key)
    phones = {k.arg: ast.literal_eval(k.value)[-3:] for k in node.keywords}
    peaks, tracks = defaultdict(list), defaultdict(list)
    name = 'arrivals_practice.csv' if single else 'arrivals_several.csv'
    for row in csv.DictReader(read(name).splitlines()):
        peaks[row['microphone']].append(round(10000 * float(row['s'])))
    for row in csv.DictReader(read('places_practice.csv' if single else 'ways.csv').splitlines()):
        if single and (row['microphones'], row['how']) != ('GHIJ', 'echoes as ears'):
            continue
        tracks[int(row.get('whale', 1))].append(tuple(float(row[k]) for k in ('s', 'east', 'north', 'depth')))
    return phones, peaks, tracks, (600 if single else 1200) * 10000


def emission(t, phone, knots, echo):
    u = t
    for _ in range(3):
        i = min(max(1, bisect_right(knots, (u,))), len(knots) - 1)
        a, b = knots[i-1:i+1]
        f = min(1., max(0., (u - a[0]) / (b[0] - a[0])))
        x, y, z = (v + f * (w - v) for v, w in zip(a[1:], b[1:]))
        u = t - math.dist(phone, (x, y, -z if echo else z)) / (1514 if echo else 1495)
    return u


def project(phones, peaks, tracks, mic, offset):
    for tick in peaks[mic]:
        t = tick + offset
        labels = {}
        for track, knots in tracks.items():
            for route in (track, -track):  # negative for the surface
                u = emission(t / 10000, phones[mic], knots, route < 0)
                if knots[0][0] <= u <= knots[-1][0]:
                    labels[route] = u
        yield t, mic, labels


def group(events):
    """Match only against earlier peaks, keyed by route, sensor and 8 ms bin."""
    bins = defaultdict(list)
    used, streams = set(), defaultdict(list)
    ambiguous = 0

    def nearby(k, m, u):
        b = math.floor(u / .008)
        for j in (b-1, b, b+1):
            for v, num in bins.get((k, m, j), ()):
                if num not in used and abs(v - u) < .008:
                    yield v, num

    sensors = {m for _, m, _ in events}
    for num, (t, mic, labels) in enumerate(events):
        matches = []
        for route, u in labels.items():
            for (v, i), (w, j) in product(*(nearby(route, m, u) for m in sensors - {mic})):
                if abs(v - w) < .008:
                    matches.append((route, i, j))
        if len(matches) == 1:
            route, i, j = matches[0]
            used.update((i, j, num))
            streams[route].append(t)
        elif matches:
            ambiguous += 1
        else:
            for k, u in labels.items():
                bins[k, mic, math.floor(u / .008)].append((u, num))
    return streams, (len(events), len(used), ambiguous, len(events) - len(used) - ambiguous)


def predict(a, b, i):
    t = a[i]
    n = bisect_left(b, t)
    if i < 2 or n < 3:
        return 'short'
    x, y, z = b[n-3:n]
    prev, new = a[i-1] - a[i-2], t - a[i-1]
    if t-z > 20000 or not all(2500 <= g <= 20000 for g in (y-x, z-y, prev, new)):
        return 'gap'
    lags = [q-p for p, q in zip(a[max(0, i-3):i], (x, y, z))]
    veto = i >= 3 and 0 < min(lags) and max(lags) <= 15000 and max(lags)-min(lags) <= 200
    times = tuple(min(t+20000, max(t, z+g)) for g in (z-y, (z-x)/2, new, prev))
    return veto, times


def decisions(streams, tracks, end, triple, counts):
    for sender, other in product(tracks, repeat=2):
        recipient = -sender if sender == other else other
        a, b = streams[sender], streams[recipient]
        for i, t in enumerate(a):
            pred = predict(a, b, i) if 0 <= t < end-20000 else 'edge'
            if isinstance(pred, str):
                counts[recipient < 0, pred] += 1
                continue
            before = b[:bisect_left(b, t)]
            assert predict(a[:i+1], before, i) == predict(a[:i+1], before+[t], i) == pred
            veto, times = pred
            j = bisect_right(b, t)
            target = b[j] if j < len(b) and b[j] <= t+20000 else None
            hits = tuple(int(target is not None and abs(p-target) <= 200) for p in times)
            yield (triple, sender, t, recipient, veto, times, target, hits)


def report(tag, rows):
    n = len(rows)
    resolved = sum(r[6] is not None for r in rows)
    hits = [sum(r[7][j] for r in rows) for j in range(4)]
    vetoed = [r for r in rows if r[4]]
    gain = hits[2] - max(hits[0], hits[1], hits[3])
    removed = [sum(r[7][j] for r in vetoed) for j in range(4)]
    print(tag, 'issued/resolved', n, resolved, 'B mean A prior', *hits,
          'vetoed', len(vetoed), 'removed-hits', *removed,
          'A-minus-each', *(hits[2]-hits[i] for i in (0, 1, 3)),
          'gain_pp', round(100 * gain/n, 3) if n else 'NA')


def run(day, cases):
    phones, peaks, tracks, end = inputs(day)
    cache = {}
    for shift in (0, 5000, 60, -60):
        rows, counts, marks = [], Counter(), 0
        for mics in combinations(sorted(phones), 3):
            triple = ''.join(mics)
            events = []
            for m in mics:
                key = m, shift if m == mics[-1] else 0
                if key not in cache:
                    cache[key] = list(project(phones, peaks, tracks, *key))
                events.extend(cache[key])
            streams, audit = group(sorted(events))
            marks += audit[1] // 3
            if not cases:
                print(day, shift, triple, 'input used ambiguous leftover', *audit)
            rows.extend(decisions(streams, tracks, end, triple, counts))
        if cases:
            for m, a, t, b, veto, times, target, hits in rows:
                print(day, shift, m, a, t, b, int(veto), *times, target, *hits)
            continue
        print(day, shift, 'marks', marks)
        split = [r for r in rows if r[3] < 0]
        other = [r for r in rows if r[3] > 0]
        for flag, group_rows in [(True, split), (False, other)]:
            if day == 30 and not flag:
                continue
            label = 'surface' if flag else 'distinct'
            print(label, 'edge short gap', *(counts[flag, k] for k in ('edge', 'short', 'gap')))
            report(label, group_rows)
            if shift == 0:
                for m in sorted(phones):
                    report('drop-'+m, [r for r in group_rows if m not in r[0]])
        if day == 25:
            by_cue = {r[:3]: r for r in split}
            matched = [r for r in other if r[:3] in by_cue]
            report('matched-surface', [by_cue[r[:3]] for r in matched])
            report('matched-distinct', matched)


if __name__ == '__main__':
    cases = '--cases' in sys.argv
    if cases:
        print('March shift triple A t B veto B_last B_mean A_new A_prior next hit1 hit2 hit3 hit4')
    for day in (30, 25):
        run(day, cases)

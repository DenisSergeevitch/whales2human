"""Reproduce the registered two-direction forecast using only Python 3.12."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'slow-listeners'
SEED = 27482038


def verify():
    for line in (HERE / 'input.sha256').read_text().splitlines():
        expected, file = line.split()
        if sha256((DATA / file).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Input mismatch {file}')


def read(season, name):
    with (DATA / f'{season}-{name}.csv').open() as stream:
        yield from csv.DictReader(stream)


def inventory():
    records, bouts, listeners = {}, defaultdict(list), defaultdict(list)
    weeks = defaultdict(set)
    forbidden = set()
    for season in (2022, 2023, 2024):
        for r in read(season, 'recordings'):
            name, length = r['recording'], int(r['seconds'])
            moment = datetime.strptime(name.split('.')[-1], '%Y%m%dT%H%M%SZ')
            end = moment + timedelta(seconds=length-1)
            monday = moment.date()-timedelta(days=moment.weekday())
            weeks[monday].add(season)
            if (end.date()-monday).days >= 7:
                forbidden.update([monday, monday+timedelta(days=7)])
            assert (season, name) not in records
            records[season, name] = (monday.isoformat(), length)
        for b in read(season, 'bouts'):
            bouts[season, b['recording']].append((float(b['end']), float(b['begin'])))
        for r in read(season, 'listeners'):
            if r['who'] == 'listener':
                listeners[season, r['recording']].append(
                    (float(r['bearing']), tuple(int(x, 36) for x in r['clicks_in_5s'])))
    forbidden.update(w for w in weeks if len(weeks[w]) > 1)
    return records, bouts, listeners, {w.isoformat() for w in forbidden}


def select(data, separation=30):
    records, bouts, listeners, excluded = data
    counts, decisions = Counter(), []
    for key, (week, length) in sorted(records.items()):
        counts['files'] += 1
        if key not in bouts:
            counts['no_bout'] += 1
            continue
        if week in excluded:
            counts['week'] += 1
            continue
        candidates = [(a, b) for (x, a), (y, b) in combinations(listeners[key], 2)
                      if abs((x-y+180) % 360-180) >= separation]
        if not candidates:
            counts['no_pair'] += 1
            continue

        def clean(t):
            return 30 <= t <= length-30 and all(
                end < t-35 or begin > t+35 for end, begin in bouts[key])

        has_real = False
        for end, _ in sorted(bouts[key]):
            t = (int(end)//5+8)*5
            if not clean(t):
                continue
            has_real = True
            control = next((v for v in (t-150, t+150) if clean(v)), None)
            if control is not None:
                counts['earlier' if control < t else 'later'] += 1
                decisions.append((key[0], week, t//5, control//5, candidates))
                break
        else:
            counts['no_control' if has_real else 'no_real'] += 1
    return counts, decisions


def separation36(x, y):
    """Integer units, 36 per unit of excess separation."""
    assert len(x) == len(y) == 6
    return sum(x)*sum(y)-6*sum(a*b for a, b in zip(x, y))


def segment(x, y, i, threshold):
    a, b = [tuple(int(z >= threshold) for z in v[i-6:i+6]) for v in (x, y)]
    assert len(a) == len(b) == 12
    h = separation36(a[:6], b[:6])
    values = tuple(separation36(a[6:], b[6+j:]+b[6:6+j]) for j in range(6))
    assert sum(values) == 0
    return h, values


def evaluate(decisions, threshold=2):
    out = []
    for season, week, t, u, pairs in decisions:
        values = []
        for x, y in pairs:
            (h, a), (k, b) = [segment(x, y, i, threshold) for i in (t, u)]
            for i, history in ((t, h), (u, k)):
                xx, yy = [v[:i]+tuple(0 if z >= threshold else threshold for z in v[i:])
                          for v in (x, y)]
                assert segment(xx, yy, i, threshold)[0] == history
            values.append((h, a, k, b))
        out.append((season, week, u < t, values))
    return out


def statistics(rows):
    by_week = defaultdict(list)
    support = Counter()
    for _, week, _, pairs in rows:
        file = []
        for h, a, k, b in pairs:
            dr, dc = (a[0]-h)/36, (b[0]-k)/36
            move_r, move_c = min(a) != max(a), min(b) != max(b)
            support.update(pairs=1, real=move_r, control=move_c, either=move_r or move_c)
            file.append((dr-dc, dr, dc, (a[0]-b[0])/36,
                         dr**2, (dr-1/60)**2, dc**2, (dc-1/60)**2,
                         (max(a)-h)/36-dc))
        by_week[week].append(tuple(map(mean, zip(*file))))
    weeks = {w: tuple(map(mean, zip(*v))) for w, v in sorted(by_week.items())}
    return support, weeks, by_week


def interval(ds):
    rnd = Random(SEED)
    n = len(ds)
    dist = sorted(sum(ds[rnd.randrange(n)] for _ in range(n))/n for _ in range(10000))
    return dist[249], dist[9749]


def rotations(rows, observed, files):
    rnd = Random(SEED)
    bigger = 0
    for _ in range(2000):
        total = 0
        for _, w, _, pairs in rows:
            total += sum(a[rnd.randrange(6)]-h-b[rnd.randrange(6)]+k
                         for h, a, k, b in pairs)/(len(pairs)*len(files[w]))
        bigger += total/(36*len(files)) >= observed-1e-14
    return bigger


def summary(label, rows):
    if not rows:
        print(label, 'empty')
        return None
    support, weeks, files = statistics(rows)
    d, r, c, raw, br, sr, bc, sc, ceiling = map(mean, zip(*weeks.values()))
    lo, hi = interval([v[0] for v in weeks.values()])
    print(label, 'files', len(rows), 'weeks', len(weeks), dict(support))
    print(f'  D {d:+.7f} [{lo:+.7f}, {hi:+.7f}] real {r:+.7f} sham {c:+.7f} '
          f'raw {raw:+.7f} ceiling {ceiling:+.7f}')
    print(f'  real MSE {br:.8f} -> {sr:.8f} gain {br-sr:+.8f} '
          f'sham {bc:.8f} -> {sc:.8f} gain {bc-sc:+.8f}')
    return d, lo, br-sr, bc-sc


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert separation36([1]*3+[0]*3, [0]*3+[1]*3) == 9
    assert separation36([1]*3+[0]*3, [1]*3+[0]*3) == -9
    assert separation36([1]*6, [0]*3+[1]*3) == 0
    verify()
    data = inventory()
    print('excluded UTC weeks', len(data[-1]))
    counts, cases = select(data)
    print(dict(counts))
    all_rows = evaluate(cases)
    primary = [x for x in all_rows if x[0] != 2023]
    summary('rehearsal', [x for x in all_rows if x[0] == 2023])
    d, lo, gain, sham = summary('primary', primary)
    _, weeks, files = statistics(primary)
    largest = min(files, key=lambda w: (-len(files[w]), w))
    tests = [summary(str(s), [x for x in primary if x[0]==s]) for s in (2022, 2024)]
    tests += [summary('earlier' if earlier else 'later',
                      [x for x in primary if x[2] == earlier]) for earlier in (True, False)]
    tests.append(summary('drop largest', [x for x in primary if x[1] != largest]))
    print('largest', largest, len(files[largest]))
    n = rotations(primary, d, files)
    print('rotations >= D', n, f'of 2000, p {(n+1)/2001:.6f}')
    print('candidate', len(weeks) >= 20 and len(primary) >= 50 and d >= 1/60
          and lo > 0 and gain > max(0, sham) and all(t and t[0] > 0 for t in tests))
    summary('45 degrees', evaluate([x for x in select(data, 45)[1] if x[0]!=2023]))
    summary('3 detections', evaluate([x for x in cases if x[0]!=2023], 3))
    print('week files D')
    for w in weeks:
        print(w, len(files[w]), f'{weeks[w][0]:+.9f}')


if __name__ == '__main__':
    main()

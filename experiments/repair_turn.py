"""Position-specific fidelity of a marked gap. See repair-turn-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked import T, DAYS, data, matches


def shares(call):
    return [100 * (y-x) / (call.us[-1]-call.start)
            for x, y in zip(call.us, call.us[1:])]


def collect(records):
    groups = defaultdict(list)
    counts = Counter()
    for (day, rec), seq in records.items():
        counts.update(rec=1, calls=len(seq), clicks=sum(len(a.us) for a in seq))
        crowded = {a.key for a, b in product(seq, repeat=2)
                   if a.role != b.role and b.start <= a.us[-1]+2000
                   and a.start <= b.us[-1]+2000
                   and any(abs(x-y) <= 2000 for x, y in product(a.us, b.us))}
        for i, a in enumerate(seq):
            b = next((c for c in seq if c.role != a.role
                      and a.start < c.start < a.us[-1]), None)
            if not b:
                continue
            counts['entered'] += 1
            p = next((c for c in reversed(seq[:i]) if c.role == a.role), None)
            if not p or not 0 < a.start-p.us[-1] <= 10*T:
                counts['history'] += 1
                continue
            if len(a.us) < 4 or len(p.us) != len(a.us):
                counts['prior count'] += 1
                continue
            if not all(c.good for c in (p, a, b)) or matches(a, b, 3, 2000):
                counts['quality or copy'] += 1
                continue
            if min(abs(t-b.start) for t in a.us) <= 2000:
                counts['boundary'] += 1
                continue
            j = sum(t < b.start for t in a.us)-1
            n = next((c for c in seq[i+1:] if c.role == a.role), None)
            if not n or n.start-a.us[-1] > 10*T:
                counts['missing'] += 1
            elif n.start <= a.us[-1]:
                counts['early'] += 1
            elif len(n.us) != len(a.us):
                counts['changed count'] += 1
            elif not n.good or any(c.key in crowded for c in (p, a, n)):
                counts['return quality or collision'] += 1
            else:
                counts['eligible'] += 1
                groups[day, rec, a.role, len(a.us)].append((j, p, a, b, n))
    print(counts)
    return groups


def check(raw, p, a, b, n, j, expected):
    # Second calculation on source rows with unrounded ICI columns.
    def source(c):
        return raw[int(c.key.split(':')[1])-2]

    def gaps(c):
        r = source(c)
        return [float(r[f'ICI{k}']) for k in range(1, int(r['nClicks']))]

    offset = float(source(b)['TsTo']) - float(source(a)['TsTo'])
    assert sum(gaps(a)[:j]) < offset < sum(gaps(a)[:j+1])
    for c, error in zip((n, p), expected):
        for k, v in enumerate(error):
            delta = gaps(a)[k]/sum(gaps(a)) - gaps(c)[k]/sum(gaps(c))
            assert abs(100*abs(delta)-v) < .002


def report(groups, raw):
    dates = defaultdict(list)
    for key, rows in groups.items():
        indexes = [r[0] for r in rows]
        if len(set(indexes)) < 2:
            continue
        for j, p, a, b, n in rows:
            errors = [[abs(x-y) for x, y in zip(shares(a), shares(c))] for c in (n, p)]
            check(raw, p, a, b, n, j, errors)
            f, r = errors
            fm, rm = (mean(e[k] for k in indexes) for e in errors)
            score = f[j], fm, r[j], rm, fm-f[j], rm-r[j], fm-f[j]-rm+r[j]
            dates[key[0]].append(score)
            print(*key, p.key, a.key, b.key, n.key, j+1, *map(lambda x: round(x, 5), score))
    days = []
    for day in DAYS:
        rows = dates[day]
        print(day, len(rows), *map(mean, zip(*rows)))
        if rows:
            days.append(tuple(map(mean, zip(*rows))))
    print('equal dates', *map(mean, zip(*days)))
    if len(days) > 1:
        for i in range(len(days)):
            print('omit', i, *map(mean, zip(*(days[:i]+days[i+1:]))))


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    groups = collect(data(folder, False))
    with (folder/'S01/sperm-whale-dialogues.csv').open() as f:
        report(groups, list(csv.DictReader(f)))

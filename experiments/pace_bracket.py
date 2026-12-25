"""T-1542. Times in microseconds. Only the outcome uses X's gap."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def decision(rows, t, guard):
    prior = [r for r in rows if r[0] < t]
    b = [r for r in prior if r[1] == '1.0']
    if len(b) < 2 or t - b[-2][0] > 30000000:
        return 'history'
    if any(g <= 0 or s + g >= t for s, _, g, i in b[-2:]):
        return 'unfinished'
    u, v = b[-2][2], b[-1][2]
    if abs(u-v) < 10000:
        return 'close'
    a = [r for r in prior if r[1] == '0.0' and r[0] > b[-1][0]]
    if not a:
        return 'no_A'
    s, _, h, i = a[-1]
    if h <= 0 or t-s-h < guard:
        return 'late'
    return u, v, h, i, t-s-h


def losses(row, h):
    u, v, y = row
    m = (u+v)/2
    p = m + ((h > m)-(h < m))*abs(u-v)/4
    return [abs(x-y)/1000 for x in (m, v, p)]


def score(group, shuffle=None):
    gaps = [h for row, h in group]
    if shuffle:
        shuffle.shuffle(gaps)
    return tuple(map(mean, zip(*(losses(row, h) for (row, _), h in zip(group, gaps)))))


def run(records, guard):
    counts = Counter()
    groups = defaultdict(list)
    for (day, tag, rec), rows in sorted(records.items()):
        rows.sort()
        for t, role, y, idx in rows:
            if role != '1.0':
                continue
            d = decision(rows, t, guard)
            assert d == decision([r for r in rows if r[0] < t], t, guard)
            # Erase second marks still unavailable at decision time.
            prefix = [(s, f, g if s+g < t else 0, i)
                      for s, f, g, i in rows if s < t]
            assert d == decision(prefix, t, guard)
            if isinstance(d, str):
                counts[d] += 1
                continue
            u, v, h, i, margin = d
            side = (2*h > u+v)-(2*h < u+v)
            if not 0 < y <= 1000000:
                counts['missing'+str(side)] += 1
                continue
            counts['scored'+str(side)] += 1
            counts['closer_last'] += abs(h-v) < abs(h-u)
            groups[day].append(((u,v,y),h))
            print('case', tag, i, idx, margin, *losses((u,v,y),h))
    print(guard, counts)
    if not groups:
        return
    scores = []
    for day, group in groups.items():
        scores.append(score(group))
        print(day, len(group), *scores[-1])
    m, v, p = map(mean, zip(*scores))
    print('mean', m,v,p)
    # Post hoc diagnostic only. Choose the better of the two allowed
    # non-tie forecasts after seeing the outcome. Never used for prediction.
    best = []
    for group in groups.values():
        assert all(2*h != u+v for (u, v, y), h in group)
        best.append(mean(abs(abs(y - (u+v)/2) - abs(u-v)/4)/1000
                         for (u, v, y), _ in group))
    print('best possible side MAE', mean(best))
    print('wins vs midpoint and latest', *(
        sum(losses(row, h)[2] < losses(row, h)[j]
            for group in groups.values() for row, h in group)
        for j in (0, 1)))
    if len(scores)>1:
        for j in (0,1):
            drops = [mean(s[j]-s[2] for k,s in enumerate(scores) if k!=i)
                     for i in range(len(scores))]
            print('drop', min(drops), max(drops))
    rng = random.Random(1542)
    null = [mean(score(g,rng)[2] for g in groups.values()) for _ in range(2000)]
    print('null MAE, as good or better', mean(null), sum(x<=p for x in null))


if __name__ == '__main__':
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA:
        sys.exit('wrong S19A')
    views = defaultdict(list)
    for i,r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()),2):
        day = r['Date'].replace('מרץ','03').replace('מאי','05')
        t = round(float(r['TsTo'])*1e6)
        g = round(float(r['ICI1'] or 0)*1e6)
        views[day,r['Tag']].append((r['REC'],t,r['Focal'],g,i))
    records = defaultdict(list)
    seen = set()
    for (day,tag), rows in sorted(views.items()):
        use = tag not in ('sw114a','sw133b') and day not in seen
        times = [r[1] for r in rows]
        print('view',day,tag,use,len(rows),min(times),max(times),Counter(r[2] for r in rows))
        if use:
            seen.add(day)
            for rec,*row in rows:
                records[day,tag,rec].append(row)
    for guard in (300000,600000):
        run(records,guard)

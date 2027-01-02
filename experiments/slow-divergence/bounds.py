"""Recount independently using bit sets and exact rational weights."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent


def read(year, kind):
    with (HERE.parent/'slow-listeners'/f'{year}-{kind}.csv').open() as f:
        return list(csv.reader(f))[1:]


def cases():
    booked = defaultdict(set)
    dates = {}
    files = {}
    for year in [2022, 2023, 2024]:
        for name, length, *_ in read(year, 'recordings'):
            t = datetime.fromisoformat(name.split('.')[1])
            week = t.date() - timedelta(days=t.weekday())
            assert (t+timedelta(seconds=int(length)-1)).date() < week+timedelta(days=7)
            booked[week].add(year)
            dates[name] = str(week)
            files[name] = int(length)
    assert all(len(years)==1 for years in booked.values())
    for year in [2022, 2024]:
        bouts, tracks = defaultdict(list), defaultdict(list)
        for name, left, right, *_ in read(year, 'bouts'):
            bouts[name].append((Decimal(right), Decimal(left)))
        for name, role, angle, bits, _ in read(year, 'listeners'):
            if role == 'listener':
                tracks[name].append((float(angle), bits))
        for name, spans in sorted(bouts.items()):
            xy = tracks[name]
            pairs = [(i,j) for i in range(len(xy)) for j in range(i)
                     if 30 <= abs(xy[i][0]-xy[j][0]) <= 330]
            if not pairs:
                continue
            available = {t for t in range(30,files[name]-29,5)
                         if not any(t+35 >= l and t-35 <= r for r,l in spans)}
            for end, _ in sorted(spans):
                d = 5*(1+int((end+35)//5))
                choices = [c for c in sorted(available) if abs(c-d)==150]
                if d in available and choices:
                    yield dates[name], [b for _,b in xy], pairs, d//5, choices[0]//5
                    break


def rotations(v):
    return [(v>>s | v<<(6-s)) & 63 for s in range(6)]


def overlap(a, b):
    return a.bit_count()*b.bit_count()-6*(a&b).bit_count()


def total(bits, pairs):
    return sum(overlap(bits[i],bits[j]) for i,j in pairs)


def check(threshold):
    data = list(cases())
    weeks = Counter(c[0] for c in data)
    by_week = defaultdict(Fraction)
    rng = Random(5721)
    joint = loose = real_gain = Fraction()
    active = [Fraction() for _ in range(4)]
    designs = []
    for week, tracks, pairs, t, u in data:
        weight = Fraction(1,36*len(pairs)*weeks[week])
        blocks = []
        for n,start in enumerate([t-6,t,u-6,u]):
            v = [sum(1<<j for j in range(6) if int(b[start+j],36)>=threshold)
                 for b in tracks]
            blocks.append(v)
            active[n] += 3*weight*sum(v[i].bit_count()+v[j].bit_count() for i,j in pairs)
        h, a, k, b = [total(v,pairs) for v in blocks]
        by_week[week] += weight*(a-h-b+k)
        real_gain += weight*(a-h)/30
        x, y = [list(map(rotations, blocks[i])) for i in (1,3)]
        possible = [[x[0][0]]] + [sorted(set(z)) for z in x[1:]]
        best = max(total(bits, pairs) for bits in product(*possible))
        counts = [v.bit_count() for v in blocks[1]]
        upper = sum(counts[i]*counts[j]-6*max(0,counts[i]+counts[j]-6) for i,j in pairs)
        assert a <= best <= upper
        joint += weight*(best-h-b+k)
        loose += weight*(upper-h-b+k)
        designs.append((float(weight),pairs,x,y,a-b))
    if threshold == 2:
        rows = (HERE/'results.txt').read_text().split('week files D\n')[1].splitlines()
        assert len(rows)==len(by_week)
        for line in rows:
            w, num, result = line.split()
            assert weeks[w]==int(num) and abs(float(by_week[w])-float(result)) < 5.1e-10
    print('threshold', threshold, 'weeks', len(weeks), 'files', len(data),
          'pairs',sum(len(row[2]) for row in data))
    def display(v):
        return f'{float(v/len(weeks)):+.9f}'
    print('D', display(sum(by_week.values())), 'MSE gain',
          display(real_gain-Fraction(len(weeks),3600)))
    print('joint rotation max',display(joint),'any order upper',display(loose))
    print('active fractions H Y H_control Y_control', *map(display,active))
    ge = 0
    for _ in range(2000):
        dif = 0.
        for w,pairs,x,y,observed in designs:
            r,s = [total([row[rng.randrange(6)] for row in bank],pairs) for bank in (x,y)]
            dif += w*(r-s-observed)
        ge += dif >= -1e-13
    print('shared rotations >= observed',ge,'of 2000, p',round((ge+1)/2001,6))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check(2)
    check(3)

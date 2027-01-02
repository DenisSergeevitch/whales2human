"""Exact clock-origin sweep on the Hawaiian H2.2 comparison, #5005."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[1]


def read(key, digest):
    raw = (BASE / key).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(key)
    return list(csv.DictReader(raw.decode().splitlines()))


class Pair(NamedTuple):
    field: str
    first: int
    second: int
    t: Q
    u: Q
    delay: Q
    # 0 separated, 1 close, 2 unresolved
    code: int


def candidates(table, fields, likely=False, cutoff=Q(1), july=True):
    streams = defaultdict(list)
    for i, r in enumerate(table, 2):
        name = r['encounter']
        if not july and name.startswith('2017-07'):
            continue
        if set(r['flags'].split()) & {'endfire','double','echo'}:
            continue
        eligible = Q(r['likely']) >= Q(1,2) if likely else Q(r['sharp_db']) >= 12
        if not eligible:
            continue
        streams[name].append((Q(r['start']), Q(r['end']), i, Q(r['delay_ms'])))
    print('marks, streams, fields:', sum(map(len, streams.values())), len(streams),
          len({fields[k] for k in streams}))
    print('selected:', ' '.join(sorted(streams)))
    pairs = []
    for name in sorted(streams):
        long = sorted(row for row in streams[name] if row[1]-row[0] >= 1)
        for j, (t, end, first, left) in enumerate(long):
            for u, _, second, right in long[j+1:]:
                if u-t >= 1:
                    break
                assert u < end
                delta = abs(right - left)
                code = 0 if delta >= cutoff else 1 if delta <= Q(2,5) else 2
                pairs.append(Pair(fields[name], first, second, t, u, delta, code))
    return pairs


def counts(pairs, offset):
    hits = [0,0,0]
    for p in pairs:
        hits[p.code] += ((p.t+offset)//1 == (p.u+offset)//1)
    return tuple(hits)


def intervals(pairs):
    edges = sorted({-x % 1 for p in pairs for x in (p.t, p.u)} | {Q(0),Q(1)})
    return [(a,b,counts(pairs,a)) for a,b in zip(edges, edges[1:])]


def distribution(pairs):
    mass = Counter()
    for a,b,hits in intervals(pairs):
        mass[hits] += b-a
    return mass


def independent(groups):
    mass = Counter({(0,0,0): Q(1)})
    for group in groups.values():
        joint = Counter()
        for x, a in distribution(group).items():
            for y, b in mass.items():
                joint[tuple(i+j for i,j in zip(x,y))] += a*b
        mass = joint
    return mass


def fmt(x):
    return 'NA' if x is None else f'{float(x):.6f}'


def ratio(c,s):
    return Q(c,c+s) if c+s else None


def totals(mass):
    return tuple(sum(h[k]*w for h,w in mass.items()) for k in range(3))


def summarize(label, mass):
    assert sum(mass.values()) == 1
    rates = Counter()
    for (c,s,_),w in mass.items():
        if c+s:
            rates[ratio(c,s)] += w
    covered = sum(rates.values())
    passed = sum(w for rate,w in rates.items() if rate >= Q(19,20))
    mean = sum(k*v for k,v in rates.items()) / covered if covered else None
    values = [ratio(*totals(mass)[:2]), mean, min(rates, default=None),
              max(rates, default=None), passed, covered-passed, 1-covered]
    print(label, *(fmt(k) for k in values))


def examine(label, pairs, primary=False):
    print(label, 'separated, close, unresolved')
    groups = defaultdict(list)
    for p in pairs:
        groups[p.field].append(p)
    print('union', tuple(sum(p.code == i for p in pairs) for i in range(3)))
    print('zero', counts(pairs,Q(0)))
    grid = [sum(y) for y in zip(*(counts(pairs, Q(k,100)) for k in range(100)))]
    print('grid hits', grid, fmt(ratio(*grid[:2])))
    if primary and round(ratio(*grid[:2]),4) != Q('0.9724'):
        raise ArithmeticError('check parent binary grid before interpretation')
    overall = distribution(pairs)
    by_pair = tuple(sum(1-(p.u-p.t) for p in pairs if p.code==k) for k in range(3))
    assert totals(overall) == by_pair
    print('integrated counts', *map(fmt,by_pair))
    print('model: pooled mean min max pass fail empty')
    summarize('shared', overall)
    if primary:
        separate = independent(groups)
        assert totals(separate) == by_pair
        summarize('independent', separate)
        for field, group in sorted(groups.items()):
            summarize('only '+field, distribution(group))
            summarize('omit '+field, distribution([p for p in pairs if p.field!=field]))
        print('field, CSV lines, lag(s), delay difference(ms), class')
        for p in pairs:
            print(p.field,p.first,p.second,fmt(p.u-p.t),fmt(p.delay),('separated','close','unresolved')[p.code])
        print('shared intervals [left, right), separated, close, unresolved')
        for a,b,hits in intervals(pairs):
            print(fmt(a),fmt(b),*hits)
        for name,mass in [('shared', overall), ('independent', separate)]:
            print(name, 'counts and phase mass')
            for h,w in sorted(mass.items()):
                print(*h,w)


def main():
    example = Pair('x',1,2,Q('.8'),Q('1.2'),Q(2),0)
    assert distribution([example]) == Counter({(1,0,0):Q('.6'),(0,0,0):Q('.4')})
    assert distribution([example._replace(u=example.t)]) == Counter({(1,0,0):Q(1)})
    marks = read('hawaii-codas.csv','04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
    lookup = read('hawaii-codas-encounters.csv','5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')
    fields = {r['encounter']:r['field_encounter'] for r in lookup}
    print('raw rows',len(marks))
    for name,options in [('A',{}), ('A wide',dict(cutoff=Q('3.5'))),
                         ('C',dict(likely=True)), ('A without July',dict(july=False))]:
        print()
        examine(name, candidates(marks,fields,**options), name=='A')


if __name__ == '__main__':
    main()

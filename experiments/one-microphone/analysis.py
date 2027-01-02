"""One coherent sensor per minute, fixed #2686 comparison set."""
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

FILE = Path(__file__).resolve().parents[1] / 'who-clicks' / 'voices.csv.gz'
DIGEST = 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'
SENSORS = ('', 'A1', 'A2', 'A3', 'B1', 'B2', 'B3', 'C')
CHOICES = tuple(range(len(SENSORS)))


class Train(NamedTuple):
    line: int
    minute: int
    way: int
    readings: tuple
    available: tuple
    gap: int | None
    level: int | None


def units(s):
    x = 1000 * Decimal(s)
    if x.is_finite():
        assert x == int(x)
        return int(x)
    return None


def arc(x, y):
    d = abs(x.way - y.way)
    return min(d, 360000 - d)


def nearer(a, b, c):
    return None not in (a, b, c) and abs(a-c) < abs(b-c)


def cases():
    assert sha256(FILE.read_bytes()).hexdigest() == DIGEST
    data = defaultdict(list)
    with gzip.open(FILE, 'rt') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if units(r['share']) >= 300:
                continue
            val = tuple(units(r['voice'+s]) for s in SENSORS)
            ok = tuple((x or 0) > 5750 and units(r['quality'+s]) >= 2000
                       for x, s in zip(val, SENSORS))
            if not ok[0]:
                continue
            t, remainder = divmod(int(r['time']), 60)
            assert remainder == 30
            use = tuple(x if yes else val[0] for x, yes in zip(val, ok))
            data[t, r['site']].append(Train(line, t, units(r['way']), use, ok,
                                            units(r['gap']), units(r['level'])))
    nights = defaultdict(list)
    for (t, site), rows in sorted(data.items()):
        date = datetime.fromtimestamp(t*60 - 72000, timezone.utc).date().isoformat()
        for i, j in permutations(rows, 2):
            if arc(i, j) < 5000 or abs(i.readings[0] - j.readings[0]) < 100:
                continue
            for dt in (1, 2, 3):
                for m in data.get((t+dt, site), ()):
                    if arc(i, m) <= 2000 and arc(j, m) >= 3000:
                        nights[date].append((i, j, m))
    return nights


def wins(triple, x, y):
    i, j, m = triple
    return nearer(i.readings[x], j.readings[x], m.readings[y])


def solve(edges, dom):
    """Eliminate minutes left to right. Store scores and witnesses for the frontier."""
    times = sorted(dom)
    incoming = defaultdict(list)
    for a, b in edges:
        incoming[b].append(a)
    states = {(): (0, ())}
    front = []
    for t in times:
        past = [(front.index(a), edges[a, t]) for a in incoming[t]]
        keep = [k for k, u in enumerate(front + [t]) if u > t-3]
        new = {}
        for key, (cost, path) in states.items():
            for s in dom[t]:
                values = key + (s,)
                next_key = tuple(values[k] for k in keep)
                score = cost + sum(w[key[k], s] for k, w in past)
                item = score, path + (s,)
                if next_key not in new or item < new[next_key]:
                    new[next_key] = item
        states = new
        front = [u for u in front if u > t-3] + [t]
    score, path = min(states.values())
    return score, dict(zip(times, path))


def backward(edges, dom):
    """Independent recursion from the right, retaining three future choices."""
    times = sorted(dom)
    future = defaultdict(list)
    index = {t: k for k, t in enumerate(times)}
    for a, b in edges:
        future[a].append((index[b]-index[a]-1, edges[a, b]))

    @lru_cache(None)
    def visit(k, tail):
        if k < 0:
            return 0, 0
        t = times[k]
        lo, hi = [], []
        for s in dom[t]:
            add = sum(w[s, tail[d]] for d, w in future[t])
            x, y = visit(k-1, (s,) + tail[:2])
            lo.append(x+add)
            hi.append(y+add)
        return min(lo), max(hi)
    bounds = visit(len(times)-1, ())
    visit.cache_clear()
    return bounds


def extrema(edges, dom):
    low, path = solve(edges, dom)
    negative = {k: {p: -s for p, s in m.items()} for k, m in edges.items()}
    high, other = solve(negative, dom)
    assert (low, -high) == backward(edges, dom)
    return low, -high, path, other


def test():
    d = {t: (0, 1) for t in range(3)}
    for second, expected in ((1, (1, 1)), (0, (0, 2))):
        m = {(0, 1): {(i, j): int(j == 0) for i, j in product(range(2), repeat=2)},
             (1, 2): {(i, j): int(i == second) for i, j in product(range(2), repeat=2)}}
        assert extrema(m, d)[:2] == expected


def by_night(rows, allowed):
    trains = sorted({r for c in rows for r in c})
    # Coalesce schedules with identical readings in this minute. Prefer pooled.
    vals = defaultdict(list)
    for r in trains:
        vals[r.minute].append(r)
    dom = {t: tuple({tuple(r.readings[s] for r in rs): s for s in reversed(allowed)}.values())
           for t, rs in vals.items()}
    edges = defaultdict(Counter)
    separate = 0
    for triple in rows:
        a, b = triple[0].minute, triple[-1].minute
        scores = {(x, y): int(wins(triple, x, y)) for x, y in product(dom[a], dom[b])}
        separate += min(scores.values())
        edges[a, b].update(scores)
    low, high, path, other = extrema(edges, dom)
    out = Counter(n=len(rows), low=low, high=high, separate=separate,
                  pair=sum(min(m.values()) for m in edges.values()),
                  rows=len(trains), minutes=len(dom))
    for s in allowed:
        out[SENSORS[s] or 'pool'] = sum(wins(c, s, s) for c in rows)
    out['constant'] = min(out[SENSORS[s] or 'pool'] for s in allowed)
    assert separate <= out['pair'] <= low <= out['constant'] <= high
    for attr in ('gap', 'level'):
        out[attr] = sum(nearer(*(getattr(r, attr) for r in c)) for c in rows)
    for r in trains:
        s = path[r.minute]
        out['pool_choice' if not s else 'sub' if r.available[s] else 'fallback'] += 1
        out['different'] += int(r.readings[s] != r.readings[0])
    examples = []
    for schedule, score in ((path, low), (other, high)):
        total = 0
        for c in rows:
            pick = [schedule[r.minute] for r in c]
            a, b, z = (r.readings[s] for r, s in zip(c, pick))
            hit = (a-z)**2 < (b-z)**2
            total += hit
            if schedule is path and hit != wins(c, 0, 0):
                out['gain' if hit else 'loss'] += 1
                if not hit and not examples:
                    examples.append([(r.line, SENSORS[s] or 'pool', r.readings[0], r.readings[s])
                                     for r, s in zip(c, pick)])
        assert total == score
    return out, examples


def main():
    test()
    nights = cases()
    assert sum(map(len, nights.values())) == 2473
    assert len({c[2] for rs in nights.values() for c in rs}) == 1298
    assert sum(wins(c, 0, 0) for rs in nights.values() for c in rs) == 2078
    counts = {}
    print('evening n pool pace level constant separate pair low high low_without_B3')
    for d, rows in nights.items():
        c, examples = by_night(rows, CHOICES)
        reduced, _ = by_night(rows, tuple(x for x in CHOICES if SENSORS[x] != 'B3'))
        c['noB3'] = reduced['low']
        counts[d] = c
        print(d, *(c[k] for k in 'n pool gap level constant separate pair low high noB3'.split()))
        if examples:
            print('  lost (line, choice, pooled, used in us)', examples[0])
    total = sum(counts.values(), Counter())
    print('totals', sorted(total.items()))
    print('equal nights', mean(c['low']/c['n'] for c in counts.values()))
    busiest = sorted(counts, key=lambda d: (-counts[d]['n'], d))[:3]
    for removed in [[d] for d in counts] + [busiest]:
        keep = total - sum((counts[d] for d in removed), Counter())
        print('omit', *removed, keep['low'], keep['n'], round(keep['low']/keep['n'], 6),
              'without B3', keep['noB3'])


if __name__ == '__main__':
    main()

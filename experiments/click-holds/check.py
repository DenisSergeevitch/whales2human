"""Second solver by ordered zone assignment, with independent critical times."""
from itertools import pairwise
from pathlib import Path
from random import Random
from sys import argv

from cost import ALLOWANCES, HIGH, LOW, REF, atoms, envelope, profiles, rectangles
from panel import MS, Entry, panel


def improve(table, key, value):
    if key not in table or value < table[key]:
        table[key] = value


def zone(state, starts, w, left, right, step, deletions):
    """Match a suffix in reverse. Each previous accepted mark moves
    the upper deadline left by step. Skipping a mark always costs one.
    """
    now = {i: {0: q} for i, q in state.items()}
    out = {}
    for i in range(len(starts), -1, -1):
        for k, price in now.get(i, {}).items():
            improve(out, i, price)
            if not i:
                continue
            row = now.setdefault(i-1, {})
            if deletions:
                improve(row, k, price+1)
            x, upper = starts[i-1], right-step*k
            if left < upper and x+w > left and x <= upper:
                improve(row, k+1 if step else 0, price)
    return out


def match(own, marks, g, w, r, d, last=False, disable=False):
    """Assign to admissible zones. A disabled gap accepts every arrival."""
    starts = [x+g for x in marks]
    high, low = max(own[-1], starts[-1]+w)+1, min(own[0], starts[0])-1
    state = zone({len(starts): 0}, starts, w, own[-1], high, 0, not disable)
    for v, u in pairwise(reversed(own)):
        late = zone(state, starts, w, max(u, v-r), v, 0, not disable)
        active = zone(late, starts, w, u, v-r-d, 0 if last else d, not disable)
        if disable:
            for i, p in zone(state, starts, w, u, v, 0, False).items():
                improve(active, i, p+1)
        state = active
    return zone(state, starts, w, low, own[0], 0, not disable)[0]


def breakpoints(z, m, w, d):
    constants = {-m, m-w}
    parallel = set()
    latency = {LOW, HIGH, REF}
    for t in z.own:
        for x in z.external:
            constants.update((t-x, t-x-w))
    for u, v in pairwise(z.own):
        latency.update(v-u-j*d for j in range(len(z.external)+1))
        for x in z.external:
            parallel.add(v-x-w)
            parallel.update(v-x-j*d for j in range(1, len(z.external)+1))
    constants = {t for t in constants if -m <= t <= m-w}
    parallel = {t for t in parallel if LOW-m <= t <= HIGH+m-w}
    latency.update(s-g for s in parallel for g in constants)
    return constants, parallel, sorted(r for r in latency if LOW <= r <= HIGH)


def probes(points):
    yield from points
    for a, b in pairwise(points):
        assert (b-a) % 2 == 0
        yield (a+b)//2


def direct(z, m, w, r, d, c, p):
    def one(g):
        args = z.own, z.external, g, w, r, d
        return (match(*args), match(*args, last=True),
                match(z.own, z.external[:1], g, w, r, d),
                match(*args, disable=True))
    values = c | {s-r for s in p if -m <= s-r <= m-w}
    return tuple(map(min, zip(*(one(g) for g in values))))


def comparison(z, m, w, d):
    m, w, d = (v*MS for v in (m, w, d))
    c, p, times = breakpoints(z, m, w, d)
    cells = list(rectangles(z, m, w, d))
    times = sorted(set(times) | set(atoms([cells])))
    where = {t: 2*j for j, t in enumerate(times)}
    curve = list(envelope(cells, where))
    for j, r in enumerate(probes(times)):
        index = 2*j if j < len(times) else 2*(j-len(times))+1
        assert curve[index] == direct(z, m, w, r, d, c, p)
    return len(curve)


def artificial(own, marks):
    return Entry(0, 0, tuple(t*MS for t in own), tuple(t*MS for t in marks),
                 False, False, False)


def synthetic():
    def at(own, marks, m=0, w=0, r=100):
        z = artificial(own, marks)
        comparison(z, m, w, 100)
        c, p, _ = breakpoints(z, m*MS, w*MS, 100*MS)
        return direct(z, m*MS, w*MS, r*MS, 100*MS, c, p)

    assert at([0, 260], [40, 60]) == (1, 0, 0, 1)
    assert at([0, 250], [40, 80]) == (1, 1, 0, 1)
    assert at([0, 140], [40]) == (1, 1, 1, 1)
    assert at([0, 139], [40]) == (0, 0, 0, 0)
    assert at([0, 240], [40]) == (0, 0, 0, 0)
    assert at([0, 170], [40], r=30) == (0, 0, 0, 0)
    assert at([0, 190], [40], r=150) == (1, 1, 1, 1)
    assert at([0], [40, 60]) == (0, 0, 0, 0)
    assert at([0, 170, 390], [100, 220, 360], 36, 0)[0] == 1
    assert at([0, 170, 390], [100, 220, 360], 36, 5)[0] == 0
    rng = Random(4478)
    total = 0
    for _ in range(120):
        own = [0]
        for j in range(rng.randint(1, 4)):
            own.append(own[-1]+rng.randint(2, 60)*10)
        marks = sorted(rng.sample(range(40, 610, 20), rng.randint(1, 6)))
        z = artificial(own, marks)
        total += comparison(z, *rng.choice(ALLOWANCES), rng.choice((15, 50, 100)))
    print('10 named checks and 120 additional artificial trains. Random-case atoms', total)


def deletions(roster, m, w, d, total):
    from score import scores
    where, matrix = profiles(roster, m, w, d)
    subsets = (None, 'isolated', 'both_external', 'paired') if d == 100 else (None,)
    checks = 0
    for name in subsets:
        idx = [j for j, z in enumerate(roster) if name is None or getattr(z, name)]
        if not idx:
            continue
        rows = [roster[j] for j in idx]
        for col in zip(*(matrix[j] for j in idx)):
            for charges in zip(*col):
                n, g, c, *drops = scores(rows, total, charges)
                assert n == sum(charges)
                for attr, expected in (('group', g), ('cluster', c)):
                    assert len({getattr(z, attr) for z, k in zip(rows, charges) if k}) == expected
                for j, v in enumerate(drops):
                    assert sum(k for k, z in zip(charges, rows) if z.group != j) == v
                checks += total
    return checks


def main(source, root):
    synthetic()
    entries, tally = panel(source, root)
    live = [z for z in entries if len(z.own) > 1]
    count, delete = 0, 0
    for m, w in ALLOWANCES:
        for d in (100, 50, 15):
            count += sum(comparison(z, m, w, d) for z in live)
            delete += deletions(live, m, w, d, tally['groups'])
    print('Pair-level endpoint and open-interval comparisons', count)
    print('Group deletion comparisons on full roster and subsets', delete)


if __name__ == '__main__':
    main(argv[1], Path(__file__).resolve().parents[2])

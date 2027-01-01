"""Score fixed archived forecasts. No training or raw data needed."""
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from math import lcm, prod
from pathlib import Path
from typing import NamedTuple

SOURCE = Path(__file__).resolve().parents[1] / 'rise-clock/results.txt'
SHA = 'ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808'
UNIT = 10**7


class Case(NamedTuple):
    tag: str
    tick: int
    marked: int
    up: int
    prior: int
    probs: tuple

    def losses(self):
        return tuple((p - UNIT * self.up)**2 for p in self.probs)


def load():
    data = SOURCE.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    groups = defaultdict(list)
    for line in data.decode().splitlines():
        if line.startswith('case sw'):
            _, tag, tick, mark, side, _, prior, b, c, older, _ = line.split()
            probs = tuple(int(Decimal(p)*UNIT) for p in (b, c, older))
            groups[tag].append(Case(tag, int(tick), int(mark), int(side == '1'),
                                    int(prior), probs))
    assert sum(map(len, groups.values())) == 194
    assert len({(r.tag, r.tick) for g in groups.values() for r in g}) == 194
    return {t: sorted(groups[t]) for t in sorted(groups)}


def earliest(rows, gap):
    chosen = []
    for r in rows:
        if not chosen or r.tick - chosen[-1].tick >= gap:
            chosen.append(r)
    return tuple(chosen)


def layouts(rows, gap):
    """Enumerate only maximum-size sets. A greedy suffix gives its capacity."""
    capacity = [len(earliest(rows[i:], gap)) for i in range(len(rows)+1)]

    def walk(i, need, prefix):
        if not need:
            yield prefix
            return
        while capacity[i] >= need:
            j = i + 1
            while j < len(rows) and rows[j].tick < rows[i].tick + gap:
                j += 1
            yield from walk(j, need-1, prefix + (rows[i],))
            i += 1

    return walk(0, capacity[0], ())


def frontier(points):
    """Keep both gains high. Discard a point only if a single rival dominates."""
    best = None
    for a, b, path in sorted(points, key=lambda p: (-p[0], -p[1], p[2])):
        if best is None or b > best:
            yield a, b, path
            best = b


def factors(roster):
    tags_per_day = Counter(t[:-1] for t in roster)
    sizes = {t: len(g)*tags_per_day[t[:-1]] for t, g in roster.items()}
    common = lcm(*sizes.values())
    return {t: common//n for t, n in sizes.items()}, common*UNIT**2*len(tags_per_day)


def options(rows, gap, fixed):
    marks = sum(r.marked for r in earliest(rows, gap))
    for layout in layouts(rows, gap):
        if fixed and sum(r.marked for r in layout) != marks:
            continue
        b, c, older = map(sum, zip(*(r.losses() for r in layout)))
        yield b-c, older-c, layout


def optimize(tags, choices, weights):
    points = [(0, 0, ())]
    for tag in tags:
        w = weights[tag]
        points = list(frontier((x+w*a, y+w*b, path+layout)
                               for x, y, path in points
                               for a, b, layout in choices[tag]))
    a, b, path = max(points, key=lambda p: (min(p[:2]), p[0], p[1]))
    return (min(a, b), a, b, points[0][0], points[-1][1]), path


def show(name, rows):
    roster = defaultdict(list)
    for r in rows:
        roster[r.tag].append(r)
    w, scale = factors(roster)
    losses = [sum(r.losses()[i]*w[r.tag] for r in rows)/scale for i in range(3)]
    print(name, len(rows), sum(r.marked for r in rows), sum(r.up for r in rows),
          sum(r.prior for r in rows), *(f'{v:.9f}' for v in losses))
    for i, model in enumerate('BCL'):
        pairs = Counter((r.probs[i]*2 >= UNIT, r.up) for r in rows)
        print(model, pairs[1, 1], pairs[1, 0], pairs[0, 1], pairs[0, 0])
    return losses


def audit(groups, gap, fixed):
    print('spacing', gap, 'fixed_marks', fixed)
    first = {t: earliest(rows, gap) for t, rows in groups.items()}
    print('tag total kept earliest_marks schedules')
    sizes, choices = {}, {}
    for t, rows in groups.items():
        points = list(options(rows, gap, fixed))
        sizes[t] = len(points)
        choices[t] = list(frontier(points))
        print(t, len(rows), len(first[t]), sum(r.marked for r in first[t]), sizes[t])
    print('joint schedules', prod(sizes.values()))
    days = sorted({t[:-1] for t in groups})
    print('subset optimum B-C L-C max_B-C max_L-C')
    subsets = [('all', days)] + [(d, [d]) for d in days]
    subsets += [('omit-'+d, [k for k in days if k != d]) for d in days]
    for name, dates in subsets:
        roster = {t: v for t, v in first.items() if t[:-1] in dates}
        w, scale = factors(roster)
        values, path = optimize(roster, choices, w)
        print(name, *(f'{v/scale:+.9f}' for v in values))
        if name == 'all':
            winner = path
    greedy = sum(first.values(), ())
    show('earliest', greedy)
    show('best-joint', winner)
    return set(greedy), set(winner)


if __name__ == '__main__':
    data = load()
    cases = [r for g in data.values() for r in g]
    print('sample ticks marked rises pre_gain B C L / model hits false_alarms misses correct_negatives')
    full = show('full', cases)
    assert all(abs(a-b) <= 1e-6 for a, b in zip(full, (.304658, .317519, .305540)))
    kept = []
    for spacing in (3, 4):
        online, best = audit(data, spacing, False)
        same, matched = audit(data, spacing, True)
        assert online == same
        kept.extend((online, best, matched))
    print('tag tick marked up pre_gain decisions_BCL earliest3 best3 matched3 earliest4 best4 matched4')
    for row in cases:
        decisions = ''.join(str(int(2*p >= UNIT)) for p in row.probs)
        print(*row[:5], decisions, *(int(row in s) for s in kept))

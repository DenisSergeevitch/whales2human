"""Sensitivity of the raw recorded return difference to uncertain X witnesses."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

EXP = Path("experiments").resolve()
for script, pin in [
    ('lead_placebo.py', 'a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c'),
    ('lead_placebo_may.py', 'cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8')
]:
    assert sha256((EXP/script).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == pin
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


def witness_gaps(origin, rows, ticks, shift=0):
    """Minimum absolute A-B lag per A witness, in thousandths of a tick."""
    b, e = origin.start, origin.end
    gaps = []
    for row in rows:
        if row.focal != 0 or not b-ticks < row.start <= b:
            continue
        clicks = [t for t in row.clicks if t <= e]
        if not any(t >= b for t in clicks):
            continue
        gaps.append(min(abs((t-v)*1000-shift*ticks)
                        for t in clicks for w in rows if w.focal == 1
                        for v in w.clicks if v <= e))
    return gaps


def state(gaps, tol):
    if not gaps:
        return 'absent'
    if min(gaps) > tol:
        return 'clear'
    return 'mixed' if max(gaps) > tol else 'disputed'


def limits(groups):
    """Bounds on X minus no-X return rates with variable disputed memberships."""
    (n0, y0, u0), (n1, y1, u1), (n, y, u) = groups  # total, hits, unknown
    assert n0 and n1
    miss = n-y-u
    # In a maximum moving a disputed hit to X cannot lower either term.
    # Moving a miss to no-X cannot lower the difference either.
    upper = max(Fraction(y1+u1+y+i, n1+y+i) - Fraction(y0, n0+miss+u-i)
                for i in range(u+1))
    lower = min(Fraction(y1, n1+miss+i) - Fraction(y0+u0+y+u-i, n0+y+u-i)
                for i in range(u+1))
    return lower, upper


def check_bounds():
    # One known outcome and one missing label per fixed group.
    # Up to three disputed memberships with every possible observed status.
    for a, b in product((0, 1), repeat=2):
        for size in range(4):
            for d in product((-1, 0, 1), repeat=size):
                vals = []
                for tags in product((0, 1), repeat=size):
                    for outcomes in product((0, 1), repeat=2+d.count(-1)):
                        left = iter(outcomes)
                        ys = [[a, next(left)], [b, next(left)]]
                        for x, y in zip(tags, d):
                            ys[x].append(y if y >= 0 else next(left))
                        p, q = (Fraction(sum(z), len(z)) for z in ys)
                        vals.append(q-p)
                groups = [(2, a, 1), (2, b, 1), (size, d.count(1), d.count(-1))]
                assert (min(vals), max(vals)) == limits(groups)


def opportunities(root, early):
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    else:
        rows, dates = M.load(root), M.DATES
    L.flag_duplicates(rows, dates)
    sec = L.SEC
    intervals, _ = L.build_intervals(rows, dates)
    assert len(intervals) == (1002 if early else 258)
    lookup = {(u, e): (length, event) for u, e, length, event, *_ in intervals}
    units = defaultdict(list)
    for r in rows:
        units[r.unit].append(r)
    for unit, batch in sorted(units.items()):
        batch.sort(key=lambda r: (r.start, r.line))
        bs = [r for r in batch if r.focal == 1]
        ends = Counter(w.end for w in bs if w.complete)
        for i, origin in enumerate(bs):
            e = origin.end
            if not origin.complete or ends[e] != 1:
                continue
            if i+1 < len(bs) and bs[i+1].start <= e:
                continue
            prefix = [r for r in batch if r.start <= e]
            if any(r.flag and r.reach >= e-60*sec for r in prefix):
                continue
            if any(r.block is not None and r.block <= e <= r.reach+7*sec for r in prefix):
                continue
            length, event = lookup.get((unit, e), (0, False))
            gaps = [witness_gaps(origin, prefix, sec, d) for d in (-10, 0, 10)]
            yield gaps, length, event


def report(rows, horizon, threshold):
    sec = L.SEC
    counts = defaultdict(Counter)
    for gaps, length, event in rows:
        outcome = int(length <= horizon*sec) if event else (0 if length >= horizon*sec else -1)
        counts[state(gaps[1], threshold*sec)][outcome] += 1

    def tally(*keys):
        c = sum((counts[k] for k in keys), Counter())
        return c.total(), c[1], c[-1]

    fixed = [tally('absent'), tally('clear', 'mixed'), tally('disputed')]
    known = [(n-u, y, 0) for n, y, u in fixed]
    (n0, y0, _), (n1, y1, _), (n2, y2, _) = known
    raw = Fraction(y1+y2, n1+n2)-Fraction(y0, n0)
    clear = Fraction(y1, n1)-Fraction(y0, n0)
    print(horizon, threshold, *(tally(k) for k in ['absent', 'clear', 'mixed', 'disputed']),
          *(f'{float(x):+.5f}' for x in (raw, clear, *limits(known), *limits(fixed))))


if __name__ == '__main__':
    check_bounds()
    print('Bounds checked by synthetic enumeration')
    for early in [True, False]:
        rows = list(opportunities(Path(sys.argv[1]), early))
        print('early' if early else 'May', len(rows), '(total, hits, unknown)')
        print('X origins, A witnesses', sum(bool(g[1]) for g, _, _ in rows),
              sum(len(g[1]) for g, _, _ in rows))
        for i, lag in enumerate((-10, 0, 10)):
            print('lag in ms', lag, 'within 1 ms, origins and witnesses',
                  sum(any(x <= L.SEC for x in g[i]) for g, _, _ in rows),
                  sum(x <= L.SEC for g, _, _ in rows for x in g[i]))
        print('s ms absent clear mixed disputed raw clear+mixed known_lo hi all_lo hi')
        for horizon in [1, 4]:
            for threshold in [0, 1, 2, 5]:
                report(rows, horizon, threshold)

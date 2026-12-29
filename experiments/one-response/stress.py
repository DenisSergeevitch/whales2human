"""Two post hoc checks. See README. The main decision uses score.py, not these stresses."""
from dataclasses import replace
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DAY, credits, local, sign
from roster import split


def certificate(stable, variable):
    # y = u any - v first. A loose validation changes its cell's pair sum by N*y_i - sum(y).
    # Variable groups contain only zeros, and their number of loose labels is fixed.
    inert = sum(not c.strict for g in variable for c in g)
    groups = list(product(*(list(credits(g, False)) for g in stable)))
    print('Exclusive assignments', len(groups))

    def bound(u, v, k):
        for assigned in groups:
            base, changes = 0, [0]*inert
            for g, hits in zip(stable, assigned):
                for flag in (0, 1):
                    rows = [(c.strict, (u-v*c.first) if i in hits else 0)
                            for i, c in enumerate(g) if c.prior == flag]
                    t = sum(y for _, y in rows)
                    for strict, y in rows:
                        if strict:
                            base += len(rows)*y - t
                        else:
                            changes.append(len(rows)*y - t)
            assert len(changes) == 42
            yield base + sum(sorted(changes, reverse=True)[:k])

    print('Max any minus B-first for k=0..5', [max(bound(1, 1, k)) for k in range(6)])
    for u, v in product(range(1, 11), repeat=2):
        top = max(bound(u, v, 4))
        if top < u+v:
            print('k=4 separating weights, maximum', u, v, top)
            return
    print('No k=4 separating weights among 1..10')


RADII = (20, 50, 100)


def clock(c, delta, ca, cb, nxt, prior):
    # Convert decimal timestamps to milliseconds. B starts shift opposite to the listed offset.
    ms = lambda s: D(str(s))*1000
    e = ms(c.start) + sum(map(ms, c.gaps))
    b = [(m.key, ms(m.start)-ms(delta)) for m in cb]
    a = next((ms(m.start) for m in ca if ms(m.start) > e), None)
    cut = ms(nxt.start)-ms(delta)-a if nxt and a is not None else None
    safe = []
    for r in RADII:
        inside = [key for key, t in b if e-r < t <= e+10000+r]
        safe.append((not inside) if not nxt else
                    (inside[0] == nxt.key and e+r < ms(nxt.start)-ms(delta) <= e+10000-r))
    # Prior is the union of shift intervals (start, start+10000].
    starts = tuple(t-ms(c.start) for _, t in b if -10100 <= t-ms(c.start) <= 100)
    assert any(t < 0 <= t+10000 for t in starts) == prior
    return cut, tuple(safe), starts


def updated(c, shift, move_prior):
    x = shift if c.tag.endswith('a') else -shift
    cut, _, starts = c.clock
    return replace(c, first=(c.first if cut is None else x > cut),
                   prior=any(t < x <= t+10000 for t in starts) if move_prior else c.prior)


def points(rows, r, move_prior):
    cuts = {D(-r), D(r)}
    for c in rows:
        cut, _, starts = c.clock
        q = [cut] if cut is not None else []
        if move_prior:
            q.extend(t+d for t in starts for d in (0, 10000))
        cuts.update(t if c.tag.endswith('a') else -t for t in q if abs(t) <= r)
    cuts = sorted(cuts)
    return cuts + [(x+y)/2 for x, y in zip(cuts, cuts[1:])]


def order(stable, variable):
    rows = [c for g in stable+variable for c in g]
    for j, r in enumerate(RADII):
        unsafe = sum(not c.clock[1][j] for c in rows)
        changed = [c for c in rows if any(updated(c, x, True).prior != c.prior
                                         for x in points([c], r, True))]
        assert all(c in rows and not any(c in g for g in variable) for c in changed)
        print('Radius ms', r, 'candidate windows changing first B', unsafe, 'or prior', len(changed))
        if unsafe:
            continue
        for move in (False, True):
            scores = {(0, 0)}
            for day in DAY:
                groups = [g for g in stable if g[0].tag.startswith(day)]
                possible = set()
                for shift in points([c for g in groups for c in g], r, move):
                    current, support = {(0, 0)}, False
                    for g in groups:
                        trial = [updated(c, shift, move) for c in g]
                        opts = {(a, f, m) for k, w, a, f, m in local(trial) if k == w == 0}
                        support |= all(m > 0 for _, _, m in opts)
                        current = {(a+x, f+y) for a, f in current for x, y, _ in opts}
                    assert support
                    possible.update(current)
                scores = {(a+x, f+y) for a, f in scores for x, y in possible}
            print('Move prior', move, 'signs', sorted({sign(a)+sign(f) for a, f in scores}),
                  'ranges', min(a for a, f in scores), max(a for a, f in scores),
                  min(f for a, f in scores), max(f for a, f in scores))


if __name__ == '__main__':
    fixed, varied, _ = split(sys.argv[1], clock)
    certificate(fixed, varied)
    order(fixed, varied)

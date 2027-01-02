"""Cross-date forecast of the wait to a 100 m crossing. See PLAN.md."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
LOADER = HERE.parent / 'quiet-before-ascent' / 'tags.py'
assert sha256(LOADER.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
    'fd35277c31675b6a78b1a02a65c69463220c97b07ac691ed891a272bc902791f')
sys.path.insert(0, str(LOADER.parent))
import tags
from tags import US

# T-5012 interruptions.py after T-2438. Local seconds.
MISSING = {'sw14_119b': [(9653, 13086), (13650, 17300)],
           'sw15_078c': [(27720, 30156)]}


@dataclass
class Row:
    day: str
    group: int
    direction: str
    start: int
    tick: int
    end: int
    wait: int
    clock: int
    x: np.ndarray
    gap: float
    old: float
    strict: bool
    copied: bool
    rising: bool


def history(tag, t):
    """Previous qualifying complete spell, with an explicit imputation flag."""
    begin = tag.beg[t]
    z = tag.z
    ends = np.flatnonzero((z[:begin] < 100) & (np.arange(begin) > 0))
    for end in ends[::-1]:
        k = tag.beg[end-1]
        if k > 0 and end-k >= 300 and z[k-1] < 100:
            return min(3600, end-k), 0
    return 2400, 1


def usable(tag, t):
    if t < 300 or t >= len(tag.z) or not tag.deep[t]:
        return False
    k = tag.beg[t]
    return k > 0 and tag.z[k-1] < 100


def omitted(tag, t):
    return any(t > lo and t-300 < hi for lo, hi in MISSING.get(tag.name, []))


def age(tag, t):
    return (t*US - tag.t[tag.t.searchsorted(t*US, 'right')-1])/US


def panel(days, change=0):
    rows, counts = [], Counter()
    for day, block, group, animals in days:
        if day == 'sw15_091':
            continue
        for a, b in permutations(animals[:2]):
            ah = a.t[a.reg]
            for t in range(60, len(b.z), 60):
                u = t + (b.offset-a.offset)//US - 15 + change
                if not (usable(a, u) and usable(b, t) and b.risk[t]):
                    counts['history'] += 1
                    continue
                if omitted(a, u) or omitted(b, t):
                    counts['missing'] += 1
                    continue
                i = ah.searchsorted((u-30)*US, 'right')
                if i == 0 or ah[i-1] <= (u-120)*US:
                    counts['no_run'] += 1
                    continue
                if not b.follow(np.array([t]), 900)[0]:
                    counts['follow'] += 1
                    continue
                counts['kept'] += 1
                anchor = ah[i-1]
                ax = a.t[a.t.searchsorted(anchor-60*US):a.t.searchsorted(anchor, 'right')]
                by = b.t + b.offset - a.offset
                by = by[by.searchsorted(anchor-60*US):by.searchsorted(anchor, 'right')]
                copied = tags.copied(ax, by)
                # The sensitivity shifts the cutoff, not the nominal clock join.
                recent = np.diff(a.t.searchsorted(np.array([u-120, u-30])*US, 'right'))[0]
                x = [*a.features(np.array([u]))[0], *b.features(np.array([t]), own=True)[0]]
                for tag, tick in [(a, u), (b, t)]:
                    prev, flag = history(tag, tick)
                    clock = prev - (tick-tag.beg[tick]+1)
                    x.extend((prev, flag, clock))
                rising = b.z[t-10]-b.z[t] >= 5
                strict = a.risk[u] and a.z[u-10]-a.z[u] < 5 and not rising
                rows.append(Row(day, group, a.name, b.beg[t], t, b.end[t],
                                min(900, b.end[t]-t), min(900, max(0, clock)),
                                np.array([*x, recent]), age(a, u), age(a, u-30),
                                strict, copied, rising))
    return rows, counts


def weights(rows):
    n = Counter((r.day, r.direction, r.start) for r in rows)
    spells = Counter((d, k) for d, k, _ in n)
    directions = Counter(d for d, k in spells)
    w = np.array([1/(directions[r.day]*spells[r.day, r.direction] *
                     n[r.day, r.direction, r.start]) for r in rows])
    return w/w.sum()


def arrays(rows, extra):
    x = np.stack([r.x for r in rows])
    if extra:
        x = np.column_stack((x, np.log1p([getattr(r, extra) for r in rows])))
    return x, np.array([r.wait for r in rows], float)


def predict(train, test, extra):
    x, y = arrays(train, extra)
    z, _ = arrays(test, extra)
    w = weights(train)
    center = w @ x
    std = np.sqrt(w @ ((x-center)**2))
    keep = np.ptp(x, axis=0) > 0
    x = ((x-center)[:, keep] / std[keep])
    z = ((z-center)[:, keep] / std[keep])
    beta = np.linalg.solve((x.T*w) @ x + .01*np.eye(x.shape[1]), (x.T*w) @ (y-w@y))
    return (z@beta+w@y).clip(0, 900), (beta[-1] if keep[-1] else 0.)


def folds(rows, linked=False):
    for day in sorted({r.day for r in rows}):
        test = [r for r in rows if r.day == day]
        train = [r for r in rows if r.day != day and
                 (not linked or r.group != test[0].group)]
        yield day, train, test


def stats(rows):
    spells = {(r.direction, r.start) for r in rows}
    seen = {(r.direction, r.start) for r in rows if r.end-r.tick <= 900}
    return [len(rows), len(spells), len(seen), sum(r.end-r.tick <= 900 for r in rows),
            sum(r.gap >= 10 for r in rows), sum(r.gap >= 30 for r in rows),
            sum(r.rising for r in rows), sum(r.copied for r in rows)]


def score(rows, linked=False, detail=False):
    out = []
    for day, train, test in folds(rows, linked):
        w = weights(test)
        y = np.array([r.wait for r in test])
        errs = [w@abs(y-np.array([r.clock for r in test]))]
        for extra in (None, 'old', 'gap'):
            pred, slope = predict(train, test, extra)
            errs.append(w@abs(y-pred))
        out.append([*errs, errs[1]-errs[3], slope])
        if detail:
            print(day, *stats(test), *(f'{x:.4f}' for x in out[-1]))
    return np.array(out)


def report(days):
    rows, counts = panel(days)
    print("B minute ends", sum(counts.values()), sorted(counts.items()))
    print("day rows spells seen returned gap10 gap30 rising copied clock base old fresh saved slope")
    v = score(rows, detail=True)
    print("all", *stats(rows))
    print("equal day errors, gain, negative slopes")
    def summary(label, sample, v):
        print(label, len(sample), *(f'{x:.5f}' for x in v.mean(0)[:5]), sum(v[:, 5] < 0))
    summary("primary", rows, v)
    gains = v[:, 4]
    tail = sum(abs(np.dot(s, gains)) >= abs(gains.sum())-1e-9
               for s in product([-1, 1], repeat=len(gains)))
    print("two-sided sign tail", tail, "/", 2**len(gains))
    omitted_gains = []
    for day, train, _ in folds(rows):
        result = score(train)
        summary("omit-"+day, train, result)
        omitted_gains.append(result[:, 4].mean())
    print("passes", bool(len(v) >= 5 and stats(rows)[1] >= 20 and gains.mean() >= 1
                         and all(v[:, 5] < 0) and v[:, 3].mean() < v[:, 2].mean()
                         and min(omitted_gains) > 0))
    summary("linked", rows, score(rows, linked=True))
    for change in (-5, 5):
        sample, _ = panel(days, change)
        summary(f"cut{change:+}", sample, score(sample))
    for name, sample in [('strict', [r for r in rows if r.strict]),
                         ('no-copy', [r for r in rows if not r.copied])]:
        summary(name, sample, score(sample))


def load(folder):
    with tempfile.TemporaryDirectory() as root:
        tags.prepare(HERE.parents[1], folder, root)
        return list(tags.days(root))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions for source verification")
    report(load(sys.argv[1]))

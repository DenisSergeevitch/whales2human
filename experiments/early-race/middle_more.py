"""Full-horizon follow-up to middle.py. See middle-follow.md."""
from itertools import combinations, product
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from middle import (Window, S, TICKS, Z, CUTS, ticks, up, cdf, all_cuts, sensitivity,
                    generate, readers, setup)


class Full(Window):
    def __init__(self, t, rate):
        super().__init__(t, rate)
        self.arcs = list(zip(map(ticks, t), map(ticks, t[1:]),
                             map(ticks, rate[0]), map(ticks, rate[1])))

    def full(self, fine=False):
        """Zero TV. Use monotonicity to enclose max(wG−cF) and its reverse."""
        f = g = 0
        x = y = (0, 0)
        dlo = alo = 0
        dhi = ahi = 1
        for a, b, i, j in self.arcs:
            dx, dy = (b-a)*i, (b-a)*j
            n = 1
            while fine and 128*max(dx, dy) > n*Z:
                n *= 2
            assert dx % n == dy % n == 0
            for _ in range(n):
                f += dx//n
                g += dy//n
                p, q = x, y
                a0, a1 = cdf(f)
                b0, b1 = cdf(g)
                x = self.c[0]*a0//S, up(self.c[1]*a1)
                y = self.w[0]*b0//S, up(self.w[1]*b1)
                dlo, alo = max(dlo, y[0]-x[1]), max(alo, x[0]-y[1])
                dhi, ahi = max(dhi, 1+y[1]-p[0]), max(ahi, 1+x[1]-q[0])
        k, K = self.k
        d, D = self.d
        c, C = self.c
        assert x == y == self.k
        # The low map wins at most Dhi. The high map wins at least k−Ahi.
        # Every map wins at least Dlo and loses at least Alo.
        low = max(0, (c-K+dlo)*S//D), up(min(C-alo, C-k+dhi)*S, d)
        high = max(c-K+dlo, c-ahi)*S//D, up((C-alo)*S, d)
        assert low[0] <= low[1] and high[0] <= high[1]
        return low, high


def canonical(t, r):
    """Represent the curves by rate changes alone, plus the 3 s endpoint."""
    keep = [0] + [i for i in range(1, len(t)-1)
                  if t[i] == 3 or (r[:, i] != r[:, i-1]).any()] + [len(t)-1]
    return t[keep], r[:, keep[:-1]]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask -= bit


def single(rows, joined):
    top = (1 << len(rows))-1
    yield 0, 'none'
    for key, order, cuts in all_cuts(rows):
        mask = cursor = 0
        for end, pivot in cuts:
            mask |= sum(1 << i for i in order[cursor:end])
            cursor = end
            for sign, v in (('<=', mask), ('>', top ^ mask)):
                if not (v & joined):
                    yield v, f'{key}{sign}{pivot}'


def regions(rows, joined):
    """All distinct certified .01 regions, in tie-breaking order."""
    features = list(zip(*(w.features for _, w in rows)))
    top = (1 << len(rows))-1
    tests = {}
    for j, column in enumerate(features):
        key = 'FG'[j % 2]+str(CUTS[j//2])
        for step in range(101):
            pivot = step*(S//100)
            if any(lo <= pivot < hi for lo, hi in column):
                continue
            mask = sum(1 << i for i, (_, hi) in enumerate(column) if hi <= pivot)
            if 0 < mask < top:
                tests.setdefault(mask, key+'<='+str(pivot))
                tests.setdefault(top ^ mask, key+'>'+str(pivot))
    results = {m: label for m, label in tests.items() if not m & joined}
    for (u, a), (v, b) in combinations(tests.items(), 2):
        mask = u & v
        if mask and not mask & joined:
            results.setdefault(mask, a+'&'+b)
    return results


def grow(gain, options):
    marked = 0
    for _ in range(4):
        best = 0
        for m in options:
            q = sum(gain[i] for i in bits(m & ~marked))
            if q > best:
                best, which = q, m
        if best == 0:
            break
        marked |= which
        print("region", options[which], marked.bit_count(), best)
        yield marked


def signs(rows, eps, full):
    joined = sum(1 << i for i, (j, _) in enumerate(rows) if j)
    plain = ((1 << len(rows))-1) ^ joined
    assert joined.bit_count() == 266 and plain.bit_count() == 553
    m = [list(w.choices(eps)) for _, w in rows]
    target = (41*S, 100*S, 326*S)

    def better(v, ref, side):
        return v > ref if side else v < ref

    # For the early and joined signs choose one of the four maps from middle.py.
    # For each plain sign compare both possible full-horizon maps on the mask.
    base = {}
    for b, j in product(range(2), repeat=2):
        e = sum(m[i][b][0][1-b] for i in bits(joined))
        a = sum(m[i][b][1+j][1-j] for i in bits(joined))
        print("joined", b, j, e, a)
        if not (better(e, target[0], b) and better(a, target[1], j)):
            return False, False
        base[b, j] = [m[i][b][1+j] for i in range(len(rows))]

    def bracket(b, j, mask):
        assert not mask & joined
        q = [sum(base[b, j][i][s] for i in bits(plain ^ mask)) for s in (0, 1)]
        low, high = [[q[s]+sum(full[i][mode][s] for i in bits(mask))
                      for s in (0, 1)] for mode in (0, 1)]
        return min(low[1], high[1]), max(low[0], high[0])

    limits = bracket(0, 0, plain)
    separate = limits[0] < target[2] < limits[1]
    print("plain by arm", *limits, separate)
    if not separate:
        return False, False

    # A single feature threshold common to all eight maps is sufficient.
    best = None
    for mask, label in single(rows, joined):
        v = [bracket(b, j, mask) for b, j in base]
        lo, hi = max(x for x, _ in v), min(y for _, y in v)
        slack = min(target[2]-lo, hi-target[2])
        test = slack, label, mask.bit_count(), lo, hi
        if best is None or slack > best[0]:
            best = test
    print("single", *best)
    if best[0] > 0:
        return True, True

    options = regions(rows, joined)
    print("candidate regions", len(options))
    ok = True
    seen = []
    for b, j in base:
        gain = [x[1][0]-r[0] for x, r in zip(full, base[b, j])]
        chosen = list(grow(gain, options))
        mask = chosen[-1] if chosen else 0
        if not (b or j):
            seen = chosen
        assert seen and mask == seen[-1]
        lo, hi = bracket(b, j, mask)
        print("plain by curves", b, j, lo, hi)
        ok &= lo < target[2] < hi
    # Post hoc, after the four-region results. In the order selected for
    # low early and low joined, show where a common prefix first suffices.
    for i, mask in enumerate(seen, 1):
        bounds = [bracket(b, j, mask) for b, j in base]
        print("prefix", i, mask.bit_count(),
              max(x for x, _ in bounds), min(y for _, y in bounds))
    return True, ok


def run(args, temp, name):
    from score import rates
    sets = [[], []]
    counts = [0, 0, 0]
    for case, clock, _, second in readers(args, temp, name):
        counts[0 if case.cue else 2] += case.y
        counts[1] += case.cue*case.y*int(case.next.t <= case.t+4)
        for group, (t, r) in zip(sets, (rates(case, clock), (second[0], second[1].T))):
            group.append((bool(case.cue), Full(*canonical(t, r))))
    assert counts == [100, 41, 326]
    for key, rows in zip("AB", sets):
        print(name, key, "units", S, flush=True)
        bound = sensitivity([w for j, w in rows if j])
        for fine in (False, True):
            print("refine", fine)
            full = [w.full(fine) for _, w in rows]
            for eps in (bound, S):
                separate, shared = signs(rows, eps, full)
                print("at", eps, "by_arm", separate, "curves_only", shared, flush=True)
                if shared:
                    break
            if shared:
                break


if __name__ == "__main__":
    args = setup()
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            if name in ("both", "s01-time"):
                run(args, temp, name)

"""Independent checks of the decision certificates produced by search.py."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from release import CUTS, UNIT, preimage, release
from diagnostics import decisive
from search import partition, score


def gap_bounds(times, required):
    """Shortest and longest path through every required event in order.

    Each state is keyed by the last retained time. An optional mark can be
    skipped. A required mark terminates all paths that do not visit it.
    """
    states = {None: (0, 0)}
    for t, must in zip(times.tolist(), required.tolist()):
        lo, hi = len(times), 0
        for previous, (a, b) in states.items():
            delta = int(previous is not None and 0.25 < t - previous < 1.6)
            lo, hi = min(lo, a + delta), max(hi, b + delta)
        if must:
            states.clear()
        states[t] = lo, hi
    return min(x for x, _ in states.values()), max(y for _, y in states.values())


def words(times, splits):
    hist = np.bincount((times // 5).astype(int), minlength=max(splits) + 12)
    active = hist >= 2
    return tuple(int.from_bytes(np.packbits(active[i-12:i+12], bitorder="little"),
                                "little") for i in splits)


C = np.arange(-180, 180)
NEAR = abs((C[:, None] - C + 180) % 360 - 180) < 13


class Direct:
    """Run the literal global max rule, independently of the local pruning."""
    def __init__(self, f):
        self.f = f
        delta = abs(f.angles[:, None] - C * UNIT)
        self.member = np.minimum(delta, 360 * UNIT - delta) < 6 * UNIT
        self.optional = np.flatnonzero(f.flags)
        self.fixed = self.member[f.flags == 0].sum(0)

    def detect(self, mask, free=0):
        f = self.f
        on = f.flags == 0
        on[self.optional] = [bool(mask >> j & 1) for j in range(len(self.optional))]
        uncertain = np.zeros(len(on), bool)
        uncertain[self.optional] = [bool(free >> j & 1) for j in range(len(self.optional))]
        low = self.fixed + self.member[self.optional[on[self.optional]]].sum(0)
        counts = low.copy()
        winners, accepted = [], []
        while counts.max() >= 30:
            k = int(counts.argmax())
            winners.append(k)
            counts[NEAR[k]] = 0
            inside = self.member[:, k]
            t = f.times[on & inside]
            d = np.diff(t)
            passes = ((d > 0.25) & (d < 1.6)).sum() >= 20
            if free:
                pos = (on | uncertain) & inside
                a, b = gap_bounds(f.times[pos], on[pos])
                assert (a >= 20 if passes else b < 20), (f.stamp, k, mask, free)
                if passes:
                    assert words(t, f.splits) == words(f.times[pos], f.splits)
            if passes:
                accepted.append((k - 180, words(t, f.splits)))
        if free:
            # Every other potential winner must lose to a fixed winner
            # within suppression range for every assignment. In descending
            # priority order this guarantees the very same independent set.
            floating = self.member[uncertain]
            high = low + floating.sum(0)
            covered = high < 30
            for k in winners:
                rival = low + floating[~floating[:, k]].sum(0)
                beaten = (rival < low[k]) | ((rival == low[k]) & (C >= C[k]))
                covered |= NEAR[k] & beaten
            assert covered.all(), (f.stamp, mask, free, C[~covered])
        return tuple(sorted(accepted))


def check_file(f, leaves, exhaustive=False):
    # Pairwise disjoint subcubes inside the full cube, of equal total size.
    direct = Direct(f)
    assert sum(1 << r.free.bit_count() for r in leaves) == 1 << f.full.bit_count()
    for a, b in combinations(leaves, 2):
        assert (a.on ^ b.on) & ~(a.free | b.free)
    for r in leaves:
        assert r.on & r.free == 0 and 0 <= r.on | r.free <= f.full
        assert direct.detect(r.on, r.free) == r.roster
        assert direct.detect(r.on | r.free) == r.roster
    for complete in (False, True):
        for bit, (a, b) in decisive(f, leaves, complete).items():
            assert a ^ b == bit and a < b
            x, y = direct.detect(a), direct.detect(b)
            if complete:
                assert x != y
            else:
                assert score(x, f.splits) != score(y, f.splits)
    if exhaustive:
        for mask in range(f.full + 1):
            leaf, = [r for r in leaves if mask & ~r.free == r.on]
            assert direct.detect(mask) == leaf.roster
        return f.full + 1
    return 0


def main(folder):
    for cut, digits in CUTS:
        a, b = preimage(cut, digits)
        u, v = int(a.view("u4")), int(b.view("u4"))
        points = np.arange(u-1, v+2, dtype="u4").view("f4")
        x = np.round(points, digits)
        assert x[0] < cut < x[-1] and np.all(x[1:-1] == cut)
        print("cut", float(cut), "rounds back", v-u+1, "above", int((points[1:-1] > cut).sum()))
    files = boxes = tiny = masks = assignments = 0
    for f in release(folder):
        leaves = list(partition(f))
        small = f.full.bit_count() <= 8
        masks += check_file(f, leaves, small)
        if f.stamp in ("20220506T132110Z", "20240711T204124Z"):
            direct = Direct(f)
            test = (0, 64, 128, 192, f.full) if f.stamp.startswith("2022") else range(4)
            for mask in test:
                row = direct.detect(mask)
                print("example", f.stamp, mask, score(row, f.splits))
            if f.stamp.startswith("2022"):
                assert all([c for c, _ in q.roster] == [39] for q in leaves)
                assert set(decisive(f, leaves, True)) == {64, 128}
        files += 1
        boxes += len(leaves)
        tiny += small
        assignments += f.full + 1
    print("files, boxes, sum of file assignments", files, boxes, assignments)
    print("brute force files, masks", tiny, masks)
    print("Coverage, global suppression, gap paths, active bins and masks agree.")
    print("Every necessary bit has a replayed pair differing only there.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    main(Path(sys.argv[1]))

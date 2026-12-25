"""Power bounds over all fixed schedules with 100 ticks of separation.

Use one recorder view at a time. An issue is (section, tick, distribution).
Pass None for inactive histories so they reserve their place under the
earliest-first rule. Active distributions come from recurrence_power.issue
at the same grid resolution as assess. No observed replies are used.
"""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction
from math import ceil, floor, fsum, isfinite
from struct import iter_unpack
import sys

from pathlib import Path
from types import SimpleNamespace
import runpy

power = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("recurrence_power.py"))))


GAP = 100
ALPHA = Fraction(1, 20)
REPORT = 10**10
Z = power.Z


def earliest(rows):
    """Reserve each eligible tick, even when its cue is inactive."""
    chosen = []
    for t, law in rows:
        if not chosen or t >= chosen[-1][0] + GAP:
            chosen.append((t, law))
    return chosen


def information(rows):
    """Find a feasible witness maximizing the supplied numerical KL weights."""
    times = [t for t, _ in rows]
    score = [Fraction(0)]
    back = []
    for i, (t, law) in enumerate(rows):
        j = bisect_right(times, t - GAP, 0, i)
        take = score[j] + Fraction(law[3])
        back.append(j if take > score[i] else None)
        score.append(max(take, score[i]))
    chosen = []
    end = len(rows)
    while end:
        i = end - 1
        if back[i] is None:
            end = i
        else:
            chosen.append(rows[i])
            end = back[i]
    chosen.reverse()
    assert earliest(chosen) == chosen
    return chosen


def fixed(rows):
    """Attainable lower and conservative upper power for a single schedule."""
    active = [law for _, law in rows if law is not None]
    if active:
        product = power.combine([law[0] for law in active])
        lo, hi, _ = power.bounds(product)
    else:
        lo = hi = ALPHA
    return dict(n=len(rows), active=len(active), kl=fsum(law[3] for law in active),
                lower_1e10=floor(lo * REPORT), upper_1e10=ceil(hi * REPORT))


def shift_cost(cost, histogram):
    """Round down the expected cost after a draw at every grid location."""
    low, mass = histogram
    high = low + len(mass) - 1
    assert low <= 0 <= high and 0 < sum(mass) <= Z
    assert Z == 1 << 63 and 0 <= cost[0] <= cost[-1] <= Z
    # A convolution digit is at most Z**2. Base 2**128 prevents carries.
    # Beyond the right edge use the final lower bound by monotonicity.
    # Missing entries at the left edge contribute zero.
    def pack(seq):
        return int.from_bytes(b"".join(v.to_bytes(16, "little") for v in seq), "little")
    padded = cost + [cost[-1]] * high
    result = pack(padded) * pack(reversed(mass))
    data = result.to_bytes(16 * (len(padded) + len(mass) - 1), "little")
    cells = data[16 * high:16 * (high + len(cost))]
    return [(a >> 63) + (b << 1) for a, b in iter_unpack("<QQ", cells)]


def section_cost(rows, continuation):
    """Lower bound the cost before a section by granting adaptive selection."""
    times = [t for t, _ in rows]
    suffix = {len(rows): continuation}
    for i in reversed(range(len(rows))):
        t, histogram = rows[i]
        after = bisect_left(times, t + GAP)
        take = shift_cost(suffix[after], histogram)
        suffix[i] = list(map(min, suffix[i + 1], take))
    return suffix[0]


def envelope(blocks, step):
    """Compute one common dual bound for every fixed schedule at size .05."""
    rate = Fraction(step + 1, step)
    radius = 8 * step
    # Terminal cost min(1,z) at z = rate**j. All costs use units of 1/Z.
    left = [Z]
    for _ in range(radius):
        left.append(left[-1] * step // (step + 1))
    cost = left[::-1] + [Z] * radius
    for rows in reversed(blocks):
        cost = section_cost(rows, cost)
    # Any grid point is valid. Only the choice of point uses floating point.
    r = float(rate)
    j = min(range(-radius, radius + 1),
            key=lambda k: r**(-k) * (.05 - cost[radius + k] / Z))
    risk = Fraction(cost[radius + j], Z)
    upper = 1 + power.TV + (ALPHA + power.TV - risk) / rate**j
    return dict(j=j, upper_1e10=ceil(min(1, upper) * REPORT))


def assess(records, step=512):
    """Return aggregate bounds for the independent fixed-history experiment.

    An active distribution is (histograms, null_error, alt_error, kl, steps).
    Histograms are lower P, lower Q, split P and split Q, each represented
    by (first log-ratio index, integer masses). Error units are 1/power.AUDIT.
    Use section identifiers unique across dates and integer 100 ms ticks.
    """
    assert type(step) is int and step >= 1
    groups = defaultdict(list)
    for section, tick, distribution in records:
        assert type(tick) is int
        groups[section].append((tick, distribution))
    first, witness, blocks = [], [], []
    n = active = max_active = err_p = err_q = 0
    for rows in groups.values():
        rows.sort(key=lambda row: row[0])
        assert all(x[0] < y[0] for x, y in zip(rows, rows[1:]))
        n += len(rows)
        first.extend(earliest(rows))
        keep = [(t, law) for t, law in rows if law is not None]
        if not keep:
            continue
        active += len(keep)
        max_active += len(earliest(keep))
        for _, (hist, ep, eq, kl, _) in keep:
            assert ep >= 0 and eq >= 0 and isfinite(kl)
            assert len(hist) == 4 and all(min(v) >= 0 and sum(v) <= Z for _, v in hist)
            err_p += ep
            err_q += eq
        witness.extend(information(keep))
        blocks.append([(t, law[0][2]) for t, law in keep])
    # Total variation for the complete product also bounds every subset.
    assert Fraction(max(err_p, err_q), power.AUDIT) <= 2 * power.TV**2
    greedy, best = fixed(first), fixed(witness)
    # The independent fixed product is invariant to section order and local
    # reversal. Each order grants different choices to the adaptive policy.
    backward = [[(-t, h) for t, h in reversed(rows)] for rows in blocks]
    orders = dict(forward=blocks, reverse=backward[::-1],
                  long=sorted(backward, key=len, reverse=True),
                  short=sorted(backward, key=len))
    limits = {name: envelope(order, step) for name, order in orders.items()} if blocks else {}
    low = max(greedy["lower_1e10"], best["lower_1e10"])
    high = min((v["upper_1e10"] for v in limits.values()), default=low)
    assert low <= high
    return dict(n=n, active=active, sections=len(groups), active_sections=len(blocks),
                max_active=max_active, step=step, earliest=greedy, witness=best,
                lower_1e10=low, upper_1e10=high, orders=limits)


def test():
    from itertools import product
    from math import log
    from random import Random
    rng = Random(3207)
    for _ in range(100):
        cost = sorted(rng.randrange(Z + 1) for _ in range(25))
        prob = [rng.randrange(Z // 21) for _ in range(21)]
        low = -rng.randrange(21)
        direct = [sum(p * cost[min(j + k, 24)] for k, p in enumerate(prob, low)
                      if j + k >= 0) // Z for j in range(25)]
        assert direct == shift_cost(cost, (low, prob))
    assert assess([("a", 0, None)])["upper_1e10"] == REPORT // 20
    for _ in range(15):
        # Two outcomes per active draw. Likelihood ratios are exact powers of 2.
        rows, laws = [], []
        for tick in (0, 81, 100, 150, 210, 270, 420):
            i, j = rng.choice([(-1, 1), (-1, 2), (-2, 1), (-2, 2)])
            p = (2**j - 1) / (Fraction(2)**j - Fraction(2)**i)
            q = p * Fraction(2)**i
            laws.append([(i, p), (j, 1 - p)])
            def histogram(x):
                return i, [floor(x * Z)] + [0] * (j - i - 1) + [floor((1 - x) * Z)]
            hist = (histogram(p), histogram(q)) * 2
            kl = float(q * i + (1 - q) * j) * log(2)
            rows.append(("a", tick, (hist, 0, 0, kl, 0)))
        # Compare with every feasible schedule and its exact upper-tail test.
        exact = max_kl = 0
        for flags in product((False, True), repeat=len(rows)):
            ids = [i for i, on in enumerate(flags) if on]
            if any(rows[j][1] - rows[i][1] < GAP for i, j in zip(ids, ids[1:])):
                continue
            max_kl = max(max_kl, fsum(rows[i][2][3] for i in ids))
            dist = {0: Fraction(1)}
            for idx in ids:
                new = defaultdict(Fraction)
                for a, x in dist.items():
                    for b, y in laws[idx]:
                        new[a + b] += x * y
                dist = new
            remain, hit = ALPHA, 0
            for k in sorted(dist, reverse=True):
                take = min(remain, dist[k])
                hit += take * Fraction(2)**k
                remain -= take
            exact = max(exact, hit)
        report = assess(rows[::-1], step=1)
        assert report["witness"]["kl"] == max_kl
        assert report["lower_1e10"] <= exact * REPORT <= report["upper_1e10"]
        report = assess([("a", -10, None), ("b", 0, None)] + rows, step=1)
        assert report["earliest"]["n"] == report["earliest"]["active"] + 2
        assert report["witness"]["kl"] == max_kl
    print("100 convolutions and 15 exhaustive schedule checks passed")


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] != ["--test"]:
        raise SystemExit("Require assertions and --test")
    test()

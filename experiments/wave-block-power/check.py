"""T-3601 design audit. Published screen decisions, synthetic responses only."""

import csv
from collections import defaultdict
from datetime import UTC, datetime
from hashlib import sha256
from itertools import product
from math import comb, sqrt
from pathlib import Path

import numpy as np

N = 10000
GRID = (8, 17, 32, 64, 128, 256, 512)
QUESTIONS = ((0.5, 0.2), (0.5, 0.2), (0.15, 0.1), (0.35, 0.15))
ROOT = Path(__file__).resolve().parents[1]


def read(path, digest):
    data = (ROOT / path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Different release of {path}")
    return list(csv.DictReader(data.decode().splitlines()))


def blocks():
    rows = read(
        "ble-regrouping/decisions.csv",
        "b66c666d5729c4b6f2b5a76f3235f9ffaa980175749de8ca4ad6b1d015878d46",
    )
    other = read(
        "ble-waves/minutes.csv",
        "9546f68095c0495cad92f721739698684199f4ccd8d9b234bf908ac5b6313dc8",
    )
    weather = read(
        "ble-waves/sea.csv",
        "65158631cb139b094b63b05af9cf6655f2e95305ac53efa6a1811f2fea390f03",
    )
    heights = {int(w["hour_since_1900"]): float(w["height_m"]) for w in weather}
    second = {r["utc"]: r for r in other}
    files = defaultdict(list)
    assert len(second) == len(other) == len(rows) == 228
    for r in rows:
        t = second.pop(r["utc"])
        assert (r["A"], r["m"], r["raw"]) == (t["A"], t["minute"], t["raw"])
        files[r["A"], r["B"]].append(r)
    print(
        "minutes files raw +20 -20 +7 -13",
        len(rows),
        len(files),
        *(
            sum(int(r[k]) for r in rows)
            for k in ("raw", "plus20", "minus20", "plus7", "minus13")
        ),
    )
    triples = []
    for group in files.values():
        group.sort(key=lambda r: r["m"])
        if [r["m"] for r in group] != ["0", "1", "2"]:
            continue
        start = datetime.fromisoformat(group[0]["utc"])
        hour = round((start - datetime(1900, 1, 1, tzinfo=UTC)).total_seconds() / 3600)
        wave = sum(heights[hour + i] for i in (-1, 0, 1)) / 3
        triples.append((group[0]["utc"][:10], wave, sum(int(r["raw"]) for r in group)))
    return triples, sorted({r["utc"][:10] for r in rows})


def binomial(p):
    return np.array([comb(8, k) * p**k * (1 - p) ** (8 - k) for k in range(9)])


def laws(triples, omit):
    pool = [(h, k) for date, h, k in triples if date != omit]
    median = np.median([h for h, k in pool])
    p = sum(k for h, k in pool) / (3 * len(pool))
    iid = binomial(p)
    sea = np.zeros(9)
    series = np.zeros(9)
    print("omit", omit, "median_m", round(float(median), 5))
    for upper in (False, True):
        counts = [k for h, k in pool if (h >= median) == upper]
        weight = len(counts) / len(pool)
        freq = np.bincount(counts, minlength=4)
        law = freq / len(counts)
        rate = sum(counts) / (3 * len(counts))
        print(
            "upper" if upper else "lower",
            *freq,
            f"p {rate:.5f} expected_empty {len(counts) * (1 - rate) ** 3:.3f}",
        )
        sea += weight * binomial(rate)
        # Uniformly discard one of the last three slots.
        drop = np.arange(4) / 3
        last = (law * (1 - drop))[:3] + (law * drop)[1:]
        joint = np.convolve(np.convolve(law, law), last)
        # Separate enumeration of three block counts and an omitted position.
        direct = np.zeros(9)
        for a, b, c, i in product(range(4), range(4), range(4), range(3)):
            direct[a + b + c - (i < c)] += law[a] * law[b] * law[c] / 3
        np.testing.assert_allclose(joint, direct, atol=1e-14)
        series += weight * joint
    for law in (iid, sea, series):
        assert abs(law.sum() - 1) < 1e-12 and abs(law @ np.arange(9) - 8 * p) < 1e-12
    print("Pr(<3) iid sea series", *(f"{v[:3].sum():.6f}" for v in (iid, sea, series)))
    return iid, sea, series


def calibration():
    triples, dates = blocks()
    print("date triples with 0 1 2 3 retained")
    for date in dates:
        print(
            date, *np.bincount([k for day, h, k in triples if day == date], minlength=4)
        )
    iid, sea, series = laws(triples, None)
    deletions = {d: laws(triples, d) for d in dates}
    worst = max(dates, key=lambda d: deletions[d][2][:3].sum())
    print("worst eligibility deletion", worst)
    return {
        "iid": iid,
        "sea": sea,
        "series": series,
        "drop_iid": deletions[worst][0],
        "drop_series": deletions[worst][2],
    }


def date_distribution(law, e, condition):
    p, d = QUESTIONS[e]

    def pair(delta):
        lo, hi = p - delta, p + delta
        return np.outer([1 - lo, lo], [1 - hi, hi])

    off = pair(0)
    on = 0.25 * off + 0.75 * (0.9 * pair(d) + 0.1 * pair(-d))
    transient = (on + off) / 2
    table = np.zeros((9, 9, 9))
    types = ((off,), (off, on), (transient,))[condition]
    for kernel in types:
        joint = np.ones((1, 1))
        for n in range(9):
            table[n, : n + 1, : n + 1] += law[n] * joint / len(types)
            following = np.zeros((n + 2, n + 2))
            for a, b in product(range(2), repeat=2):
                following[a : a + n + 1, b : b + n + 1] += kernel[a, b] * joint
            joint = following
    np.testing.assert_allclose(table.sum(axis=(1, 2)), law)
    values = np.argwhere(table > 0)
    weights = table[tuple(values.T)]
    n, a, b = values.T
    assert (
        abs(
            weights @ (b - a) - (0 if not condition else 0.6 * d * (law @ np.arange(9)))
        )
        < 1e-12
    )
    diff = np.bincount(8 + (b - a) * (n >= 3), weights=weights, minlength=17)
    train = np.array([1.0])
    for _ in range(20):
        train = np.convolve(train, diff)
    return values.astype(np.int16), np.cumsum(weights), train[161:].sum()


def gain(e, n, low, high):
    def fit(y):
        return (y[:, :20] * (n[:, :20] >= 3)).sum(axis=1, keepdims=True)

    m, a, b = map(fit, (n, low, high))
    base = (a + b + 1) / (2 * m + 2)

    def score(y, p):
        if e in (0, 3):
            return y * np.log(p / base) + (n - y) * np.log((1 - p) / (1 - base))
        return (2500 if e == 1 else 1) * (
            y * ((1 - base) ** 2 - (1 - p) ** 2) + (n - y) * (base**2 - p**2)
        )

    changes = score(low, (a + 1) / (m + 2)) + score(high, (b + 1) / (m + 2))
    return (b > a)[:, 0], np.where(n >= 3, changes / (2 * np.maximum(n, 1)), 0.0)[
        :, 20:
    ]


def critical():
    # 1/80 exactly. Tabulate the smallest number of wins required.
    cut = np.arange(514)[1:]
    for n in range(1, 513):
        tail = 0
        for w in range(n, -1, -1):
            tail += comb(n, w)
            if 80 * tail > 2**n:
                break
            cut[n] = w
    assert cut[6] == cut[7] == 7
    return cut


def simulate(law, e, condition, cut):
    values, cdf, ceiling = date_distribution(law, e, condition)
    rng = np.random.default_rng(360100 + 10 * e + condition)
    hits = np.zeros((N, len(GRID), 3), bool)
    missing = np.zeros((len(GRID), 3), int)
    ties = np.zeros(len(GRID), int)
    batch = 200
    for start in range(0, N, batch):
        n, lo, hi = values[
            np.searchsorted(cdf, rng.random((batch, 532)), side="right")
        ].transpose(2, 0, 1)
        fit, g = gain(e, n, lo, hi)
        n = n[:, 20:]
        delta = (hi[:, 20:] - lo[:, 20:]) * (n >= 3)
        wins = delta > 0
        vote = delta != 0
        row = np.arange(batch)
        for i, k in enumerate(GRID):
            rich = n[:, :k].argmax(axis=1)
            w = wins[:, :k].sum(axis=1)
            v = vote[:, :k].sum(axis=1)
            total = g[:, :k].sum(axis=1)
            ties[i] += ((n[:, :k] >= 3) & ~vote[:, :k]).sum()
            # Worst sign and worst gain may be at different deletions.
            # Both conditions must hold for all deletions.
            for j, (s, r, y) in enumerate(
                (
                    (w, v, total),
                    (w - wins[row, rich], v - vote[row, rich], total - g[row, rich]),
                    (w - (w > 0), v - (w > 0), total - g[:, :k].max(axis=1)),
                )
            ):
                scored = fit & ((v >= 2) if j == 2 else (r > 0))
                missing[i, j] += (~scored).sum()
                # A sole vote can disappear even if it is a loss.
                ok = scored & (y > 1e-12) & (s >= cut[r])
                hits[start : start + batch, i, j] = ok
                if start == 0 and k <= 32 and j == 2:
                    literal = np.ones(batch, bool)
                    for t in range(k):
                        literal &= (n[:, t] < 3) | (
                            (total - g[:, t] > 1e-12)
                            & (w - wins[:, t] >= cut[v - vote[:, t]])
                        )
                    assert np.array_equal(ok, literal & fit & (v > 0))
    return hits, missing, ties, ceiling


def wilson(x):
    z = 1.959963984540054
    m = (x + z * z / 2) / (N + z * z)
    r = z * sqrt(x * (1 - x / N) + z * z / 4) / (N + z * z)
    return m - r, m + r


def fmt(x):
    lo, hi = wilson(x)
    return f"{x}[{lo:.5f},{hi:.5f}]"


def main():
    cut = critical()
    for model, law in calibration().items():
        print(model, "n=0..8", *(f"{x:.8f}" for x in law))
        alarm = np.zeros((N, len(GRID), 3), bool)
        for e in range(4):
            hits, missing, ties, _ = simulate(law, e, 0, cut)
            alarm |= hits
            for k, t, m in zip(GRID, ties, missing):
                print("null support", e, k, t, *m)
        false = alarm.sum(axis=0)
        for k, r in zip(GRID, false):
            print("joint null", k, *map(fmt, r))
        for e in range(4):
            power = []
            for c in (1, 2):
                hits, missing, ties, ceiling = simulate(law, e, c, cut)
                print("fit ceiling", e, c, f"{ceiling:.7f}")
                power.append(hits.sum(axis=0))
                for k, r, t, m in zip(GRID, power[-1], ties, missing):
                    print("power", e, c, k, *map(fmt, r), "ties", t, "unscored", *m)
            for cols in (2, 3):
                passed = [
                    k
                    for i, k in enumerate(GRID)
                    if wilson(max(false[i, :cols]))[1] <= 0.05
                    and wilson(np.min(np.array(power)[:, i, :cols]))[0] >= 0.80
                ]
                print(
                    "first",
                    model,
                    e,
                    ("parent" if cols == 2 else "all deletions"),
                    passed[0] if passed else "none",
                )


if __name__ == "__main__":
    main()

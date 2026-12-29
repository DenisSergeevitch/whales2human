"""T-4274 follow-up. Keep the rank score fixed across exchanges."""

import argparse
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bursts as b  # noqa: E402
import finite  # noqa: E402

N = 4096


def exact(p, slots, scheme):
    """Only the roles of the current edge determine its possible offsets."""
    summary = np.zeros((2, 3), dtype=int)
    value = Fraction()
    for k, i, j in p.edges:
        if scheme < 2:
            phases = [(scheme, scheme)]
        elif k:
            phases = list(product([0, 1], repeat=2))
        else:
            phases = [(0, 0), (1, 1)]
        probability = Fraction()
        for u, v in phases:
            e = k, slots[u][i], slots[v][j]
            keys = finite.variables(e)
            hits = sum(finite.agrees(e, x) for x in finite.choices(keys))
            probability += Fraction(hits, len(phases) * 2**len(keys))
        value += (-1)**k * probability / p.size[k]
        summary[k, 0] += 1
        if scheme < 2:
            coins = [slots[scheme][m][0] for m in (i, j)]
            summary[k, 1] += coins[0] == coins[1] and coins[0] >= 0
        summary[k, 2] += 0 < probability < 1
    if scheme < 2:
        assert value == b.polynomial(b.match(p, scheme, True)[0], p.size)[1]
    return float(value), summary


def draw(p, slots, scheme, rng):
    phase = (rng.integers(2, size=(N, len(p.groups))) if scheme == 2
             else np.full((N, len(p.groups)), scheme))
    coins = rng.integers(2, size=(N, len(p.calls)))
    group_id = {g: k for k, g in enumerate(p.groups)}
    x = np.empty((N, len(p.calls)), dtype=int)
    for i, call in enumerate(p.calls):
        x[:, i] = call.count
        for offset in range(2):
            key, original, alt = slots[offset][i]
            assert original == call.count
            if key >= 0:
                use = (phase[:, group_id[call.group]] == offset) & (coins[:, key] == 1)
                x[use, i] = alt
    for indices in p.groups.values():
        assert (np.sort(x[:, indices], axis=1) == np.sort(x[:1, indices], axis=1)).all()
    return x


def score(x, edges):
    """Return rank contrast and exact repeat contrast by draw."""
    rank = np.zeros(len(x))
    same = np.zeros(len(x))
    for k, sign in enumerate([1, -1]):
        i, j = np.array([(i, j) for v, i, j in edges if v == k]).T
        a, c = x[:, i], x[:, j]
        same += sign * (a == c).mean(axis=1)
        u = rankdata(a, axis=1) - (len(i) + 1) / 2
        v = rankdata(c, axis=1) - (len(j) + 1) / 2
        denom = np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)
        with np.errstate(invalid="ignore"):
            r = (u*v).sum(axis=1) / denom
        assert np.isclose(r[0], b.recount(a[0], c[0]), equal_nan=True)
        rank += sign * r
    return np.column_stack((rank, same))


def run(days, scheme):
    rng = np.random.default_rng(42740 + scheme)
    summary = np.zeros((2, 3), dtype=int)
    daily, errors, repeat = [], [], []
    print("scheme", scheme + 1, "day finite observed shuffled residual se")
    for d, p in enumerate(days, 1):
        slots = [b.assignments(p, u, True)[0] for u in (0, 1)]
        truth, counts = exact(p, slots, scheme)
        summary += counts
        original = np.array([[c.count for c in p.calls]])
        observed = score(original, p.edges)[0, 0]
        x = draw(p, slots, scheme, rng)
        out = np.vstack([score(batch, p.edges) for batch in np.array_split(x, 16)])
        finite_rank = out[np.isfinite(out[:, 0]), 0]
        diff = observed - finite_rank.mean()
        se = finite_rank.std(ddof=1) / np.sqrt(len(finite_rank))
        daily.append((len(finite_rank), observed, finite_rank.mean(), diff))
        errors.append(se)
        repeat.append((truth, out[:, 1].mean(), out[:, 1].var(ddof=1) / N))
        print(d, len(finite_rank), *(f"{v:.7f}" for v in (observed, finite_rank.mean(), diff, se)))
    support = min(row[0] for row in daily)
    residual = [row[3] for row in daily]
    omits = [mean(residual[:i] + residual[i + 1:]) for i in range(len(days))]
    ser = np.linalg.norm(errors) / len(days)
    sim = np.mean(repeat, axis=0)
    print("edge totals, shared movable coin, can change by kind", summary.tolist())
    print("exact match E, sampled E and se",
          *(f"{v:.8f}" for v in [*sim[:2], np.sqrt(sim[2] / len(days))]))
    print("observed, shuffled, excess, se, omission range",
          *(f"{v:.8f}" for v in [*np.mean(daily, axis=0)[1:], ser, min(omits), max(omits)]))
    if support < 1000 or abs(mean(residual) - 0.357 / 2) <= 2 * ser:
        print("unresolved")
    else:
        print("below half", mean(residual) < 0.357 / 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    days = b.reproduce(b.sample(parser.parse_args().s19a))
    for scheme in range(3):
        run(days, scheme)


if __name__ == "__main__":
    main()

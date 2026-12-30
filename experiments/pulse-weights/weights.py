"""Hold the mean inverse noise length fixed while equalizing late mark weights."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-scale"))
import scale
from scale import N, base, check, neighbors, readout, sides, stages, terms

# Local E, L, H and ordinary accuracy points in #4931 runs 160-191, D2 then raw.
PREVIOUS = {
    10: [[.1467871, .0095109], [.1228727, .0020158], [.2696598, .0115267],
         [1.0869344, .0826518]],
    12.5: [[-.0249055, .0022733], [-.0343254, .0005414], [-.0592309, .0028147],
           [-.1721700, -.0951131]],
}
EFFECTS = ("E", "L", "H")
SCHEMES = ("local", "equal", "group", "gap", "within", "between")


def local_weights(rate, rep, minimum):
    noise = next(readout.records(rep, rate))
    at = rate * base.schedule(rep, 0)[1]
    ix, u = neighbors.spans(at, len(noise))
    lengths = scale.noise_length(noise[ix], u)
    check(lengths.min(axis=(1, 2, 3)), minimum)
    return 1/lengths


def average_weight(a, once=False):
    """Use the mean reciprocal length. The two starts share 47 marks."""
    if not np.isfinite(a).all() or np.any(a <= 0):
        raise ValueError("invalid mark weight")
    if once:
        return a.mean(axis=(-2, -1))
    mean = terms.windows(a).mean(axis=(-3, -2, -1))
    counts = np.full(a.shape[-1], 2)
    counts[[0, -1]] = 1
    check(mean, np.average(a, axis=-1, weights=counts).mean(axis=-1))
    return mean


def contributions(states, support):
    """Verify every term, then pool the two early fits and 16 draws."""
    v = sides.checked_effects(*states, support)
    error = np.max(np.abs(v["J"]))
    if not np.isfinite(error) or error >= 1e-12:
        raise ValueError("interaction with common weights")
    return np.stack([v[k].mean(axis=(1, 3)) for k in EFFECTS]), error


def decompose(local, a, overlap, once=False):
    """Return O, B and their difference per effect, stream and method."""
    mean = average_weight(a, once)
    by_group = neighbors.per_mark(a, overlap, once)
    x = local / a
    mu = neighbors.per_mark(x, overlap, once)
    levels = {}
    levels["local"] = neighbors.per_mark(local, overlap, once)
    levels["equal"] = mu * mean[..., None]
    # The group-specific means multiply separately before taking O minus B.
    o, b = [mu[..., j] * by_group[..., j] for j in (0, 1)]
    levels["group"] = np.stack((o, b, o-b), axis=-1)
    levels["gap"] = levels["local"] - levels["equal"]
    levels["within"] = levels["local"] - levels["group"]
    levels["between"] = levels["group"] - levels["equal"]
    if overlap.any() and (~overlap).any():
        for j in (0, 1):
            da = a - by_group[..., j, None, None]
            dx = x - mu[..., j, None, None]
            cov = neighbors.per_mark(da*dx, overlap, once)[..., j]
            check(levels["within"][..., j], cov)
            check(levels["between"][..., j], (by_group[..., j]-mean)*mu[..., j])
        check(levels["gap"], levels["within"] + levels["between"])
    return levels, np.column_stack((mean, by_group[:, :2]))


def equal_states(states, a):
    """Methods LL, NL, LN, NN share the same weights within each late method."""
    ratio = average_weight(a)[:, None, None] / a
    return states * ratio[:, None, :, :]


def measure(states, weights, overlap, support):
    a = np.repeat(weights, 2, axis=0)
    local, err_local = contributions(states, support)
    equal, err_equal = contributions(equal_states(states, a), support)
    values, means = decompose(local, a, overlap)
    once, _ = decompose(local, a, overlap, once=True)
    if overlap.any() and (~overlap).any():
        check(values["equal"], neighbors.per_mark(equal, overlap))
    # Average method contrasts only after the method-specific decomposition.
    row = {name: values[name][..., 2].mean(axis=-1) for name in SCHEMES}
    row["weights"] = means[::2]
    row["error"] = np.array([err_local, err_equal])
    for name in ("local", "equal"):
        row[name+" methods"] = values[name][:, 0, :, 2]
        row[name+" groups"] = values[name][:, 0, :, :2].mean(axis=1)
    for name in SCHEMES:
        row[name+" once"] = once[name][:, 0, :, 2].mean(axis=-1)
    return row


def summarize(data, rate, rep):
    _, size, counts, ties, gain = sides.summarize(data[:11])
    overlap = data[4]
    support, local, minimum = data[10:]
    weights = local_weights(rate, rep, minimum)
    rows = [measure(local[:, op], a, overlap, support) for op, a in enumerate(weights)]
    for row, d in zip(rows, minimum, strict=True):
        row["minimum"] = d
    return rows, size, counts, ties, gain


def report(rows, start, neutral):
    series = {k: np.stack([r[k] for r in rows]) for k in rows[0]}
    d = series["minimum"].min()
    print("minimum noise length, maximum weight", terms.fmt([d, 1/d]))
    print("maximum absolute J local equal", *(f"{v:.3g}" for v in series["error"].max(0)))
    for i, method in enumerate(("linear", "nearest")):
        for j, group in enumerate(("all", "O", "B")):
            terms.show("mean weight " + method + " " + group, series["weights"][:, i, j])
    decisions = []
    for name in SCHEMES:
        signs = []
        for j, effect in enumerate(EFFECTS):
            label = name + " " + effect
            listed, other = series[name][:, j].T
            terms.show(label, listed)
            terms.show(label+" unrelated", other)
            terms.show(label+" net", listed-other)
            sign = scale.guarded(listed, other, neutral)
            signs.append(sign)
            print(label, "after control", sign)
            terms.show(label+" once", series[name+" once"][:, j])
            if name in ("local", "equal"):
                for key, labels in ((" groups", ("O", "B")), (" methods", stages.METHODS)):
                    for tag, x in zip(labels, series[name+key][:, j].T, strict=True):
                        terms.show(label+" "+tag, x)
            if name in ("local", "equal", "gap"):
                neighbors.runs(label, listed, start)
        if name in ("local", "equal"):
            decisions.append(signs)
    print("both contributions persist", scale.verdict(*decisions))


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == 5*N:
        actual = np.mean([[op["local"][:, 0] for op in r] for r in rows], axis=0).T
        np.testing.assert_allclose(actual, PREVIOUS[rate][:3], atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, PREVIOUS[rate][3], atol=1e-6, rtol=0)
        print("#4931 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    totals = np.sum(size, axis=0)
    print("Marks O B shared, occurrences O B, windows without O B", *totals[:7])
    print("Listed spans neither earlier later both", *totals[7:])
    print("Mean and 95% interval. E earlier, L later, H total. Gap is local minus equal.")
    print("Within is local minus group. Between is group minus equal.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", start, "ties", np.sum(ties, axis=0)[j])
        ok = terms.controls(np.stack(counts)[:, :, j])
        terms.show("ordinary accuracy points", np.stack(gain)[:, j]*100)
        report([r[j] for r in rows], start, ok)


def evaluate(key):
    return summarize(scale.record(*key), *key)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        for hz in readout.parent.RATES:
            for first in (5*N, 6*N):
                jobs = ((hz, r) for r in range(first, first + N))
                output(hz, first, pool.map(evaluate, jobs))

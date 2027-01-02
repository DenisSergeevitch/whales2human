"""Assign an expected inverse noise length using only position between samples."""

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from math import gamma, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.special import roots_legendre

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-weights"))
import weights
from weights import EFFECTS, N, base, check, neighbors, readout, scale, sides, stages, terms

# Local, equal, their difference and ordinary accuracy points in #4937, D2 then raw.
PREVIOUS = {
    10: [[.2650359, .0444969], [.2495356, .0439638], [.0155003, .0005331],
         [.9272257, .1777649]],
    12.5: [[-.1046018, .0127645], [-.1193535, .0131539], [.0147517, -.0003894],
           [-.0592550, -.0452677]],
}
COMPARISONS = {"local-equal": ("local", "equal"), "phase-equal": ("phase", "equal"),
               "phase-shifted": ("phase", "shifted"), "shifted-equal": ("shifted", "equal"),
               "local-phase": ("local", "phase")}


@lru_cache(maxsize=2)
def quadrature(order):
    z, w = roots_legendre(order)
    theta = (z+1) * (np.pi/4)
    factor = np.sqrt(2/np.pi) * (np.pi/4) * w * np.cos(theta)**13
    return np.cos(theta)**2, np.sin(theta)**2, factor


def integrate(eigenvalues, order):
    """The same five eigenvalues occur on each of three independent axes."""
    c2, s2, factor = quadrature(order)
    product = 1.
    for value in np.moveaxis(eigenvalues, -1, 0):
        product = product * (c2 + value[..., None]*s2)
    return (factor / (product * np.sqrt(product))).sum(axis=-1)


def expected(u):
    """Return E[1 / length] for D2 and raw linear reads of independent noise."""
    u = np.asarray(u)[..., None, None]
    if not np.isfinite(u).all() or np.any((u < 0) | (u > 1)):
        raise ValueError("invalid fractional position")
    # Apply the read to the identity to keep correlations between positions.
    centers = np.stack(readout.operators(np.eye(8)))
    r = np.stack([(1-u)*d[:-1] + u*d[1:] for d in centers])
    eigen = np.linalg.eigvalsh(r @ r.swapaxes(-1, -2))
    if not np.isfinite(eigen).all() or np.any(eigen <= 0):
        raise ValueError("invalid noise covariance")
    result = integrate(eigen, 128)
    np.testing.assert_allclose(result, integrate(eigen, 64), rtol=0, atol=1e-11)
    return result


def noise_check():
    positions = np.array([0., .125, .25, .375, .5, .75, 1.])
    profile = expected(positions)
    check(profile, expected(1-positions))
    check(profile[1, 0], gamma(7)/(sqrt(2)*gamma(7.5)))
    raw = np.random.default_rng([4937, 20261229]).standard_normal((262144, 8, 3))
    print("Noise check. Fraction, D2 and raw expectations, signed errors in standard errors.")
    for u, target in zip(positions, profile.T, strict=True):
        errors = []
        for d, ref in zip((np.diff(raw, 2, axis=1), raw[:, 1:-1]), target, strict=True):
            read = (1-u)*d[:, :-1] + u*d[:, 1:]
            a = 1/np.linalg.norm(read, axis=(1, 2))
            errors.append((a.mean()-ref) * np.sqrt(len(a))/a.std(ddof=1))
        if not np.isfinite(errors).all() or np.max(np.abs(errors)) > 6:
            raise ValueError("independent noise check failed")
        print(terms.fmt([u, *target, *errors]))


def profiles(a, phase, shifted, once=False):
    """One weight per listed mark. Nearest reads have constant expected length."""
    mean = weights.average_weight(a, once)
    equal = np.broadcast_to(mean[:, None, None], a.shape)
    out = {"local": a, "equal": equal}
    for name, curve in (("phase", phase), ("shifted", shifted)):
        linear = mean[0] * curve / weights.average_weight(curve, once)
        out[name] = np.stack([linear, equal[1]])
        check(weights.average_weight(out[name], once), mean)
    return out


def reweight(states, a, new):
    # LL and NL share a late method, as do LN and NN.
    return states * np.repeat(new/a, 2, axis=0)[:, None, :, :]


def measure(states, a, phase, shifted, overlap, support):
    rules = profiles(a, phase, shifted)
    unique = profiles(a, phase, shifted, once=True)
    row = {}
    residuals = []
    for name, target in rules.items():
        scaled = states if name == "local" else reweight(states, a, target)
        x, error = weights.contributions(scaled, support)
        residuals.append(error)
        # Effects by stream and method, after pooling draws and early fits.
        row[name] = neighbors.per_mark(x, overlap)[..., 2]
        ratio = np.repeat(unique[name]/target, 2, axis=0)
        row[name+" once"] = neighbors.per_mark(x*ratio, overlap, once=True)[..., 2]
        if name == "phase":
            split, _ = weights.decompose(x, np.repeat(target, 2, axis=0), overlap)
            for k in ("within", "between"):
                row[k] = split[k][..., 2]
    for name, (left, right) in COMPARISONS.items():
        for suffix in ("", " once"):
            row[name+suffix] = row[left+suffix] - row[right+suffix]
    if overlap.any() and (~overlap).any():
        check(row["within"] + row["between"], row["phase-equal"])
        for name in ("phase-equal", "shifted-equal"):
            for suffix in ("", " once"):
                np.testing.assert_array_equal(row[name+suffix][..., 2:], 0)
    row["max J"] = max(residuals)
    row["mean weights"] = weights.average_weight(a)
    return row


def summarize(data, rate, rep):
    _, size, counts, ties, gain = sides.summarize(data[:11])
    support, local, minimum = data[10:]
    a = weights.local_weights(rate, rep, minimum)
    u = (rate * base.schedule(rep, 0)[1]) % 1
    phase, shifted = expected(u), expected((u+.5) % 1)
    rows = []
    for j in range(2):
        row = measure(local[:, j], a[j], phase[j], shifted[j], data[4], support)
        row["minimum"] = minimum[j]
        rows.append(row)
    return rows, size, counts, ties, gain


def verdict(signs):
    tests = [signs["phase-equal"], signs["phase-shifted"]]
    if "inconclusive" in [signs["local-equal"], *tests]:
        return "inconclusive"
    if signs["local-equal"] != "positive":
        return "unresolved"
    if "negative" in tests:
        return "contradicted"
    return "supported" if all(x == "positive" for x in tests) else "unresolved"


def report(rows, start, neutral):
    series = {k: np.stack([r[k] for r in rows]) for k in rows[0]}
    d = series["minimum"].min()
    print("minimum noise length, maximum weight", terms.fmt([d, 1/d]))
    print("maximum absolute J", f"{series['max J'].max():.3g}")
    for method, x in zip(("linear", "nearest"), series["mean weights"].T, strict=True):
        terms.show("mean weight " + method, x)
    signs = {}
    for name in ("local", "equal", "phase", "shifted", *COMPARISONS, "within", "between"):
        for j, effect in enumerate(EFFECTS):
            if name in ("within", "between") and effect != "H":
                continue
            label = name + " " + effect
            listed, other = series[name][:, j].mean(axis=-1).T
            terms.show(label, listed)
            terms.show(label+" unrelated", other)
            terms.show(label+" net", listed-other)
            sign = scale.guarded(listed, other, neutral)
            print(label, "after control", sign)
            if name+" once" in series:
                terms.show(label+" once", series[name+" once"][:, j, 0].mean(axis=-1))
            if effect == "H":
                signs[name] = sign
                for method, x in zip(stages.METHODS, series[name][:, j, 0].T, strict=True):
                    terms.show(label+" "+method, x)
                if name in COMPARISONS:
                    neighbors.runs(label, listed, start)
    print("position prediction", verdict(signs))


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == 6*N:
        for name, target in zip(("local", "equal", "local-equal"), PREVIOUS[rate][:3], strict=True):
            actual = np.mean([[op[name][2, 0].mean() for op in r] for r in rows], axis=0)
            np.testing.assert_allclose(actual, target, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, PREVIOUS[rate][3], atol=1e-6, rtol=0)
        print("#4937 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    totals = np.sum(size, axis=0)
    print("Marks O B shared, occurrences O B, windows without O B", *totals[:7])
    print("Listed spans neither earlier later both", *totals[7:])
    print("Mean and 95% interval. E earlier, L later, H total. Net subtracts unrelated.")
    print("Within and between split phase minus equal. Shifted moves only the weight profile.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", start, "ties", np.sum(ties, axis=0)[j])
        ok = terms.controls(np.stack(counts)[:, :, j])
        terms.show("ordinary accuracy points", np.stack(gain)[:, j]*100)
        report([r[j] for r in rows], start, ok)


def evaluate(key):
    return summarize(scale.record(*key), *key)


if __name__ == "__main__":
    noise_check()
    with ProcessPoolExecutor(max_workers=6) as pool:
        for hz in readout.parent.RATES:
            for first in (6*N, 7*N):
                jobs = ((hz, r) for r in range(first, first + N))
                output(hz, first, pool.map(evaluate, jobs))

"""Compare ordinary late normalization with the length of the same noise read."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-sides"))
import sides
from sides import N, base, check, neighbors, parent, readout, stages, terms

# #4929 runs 128-159. E, L, H and the late accuracy change in points, D2 then raw.
PREVIOUS = {
    10: [[.1037984, -.0038049], [.1396593, .0210952], [.2434577, .0172903],
         [.9969076, -.0396729]],
    12.5: [[-.0152961, .0026093], [-.0404562, .0025570], [-.0557523, .0051663],
           [-.1538595, -.0005086]],
}


def reads(raw, fraction):
    """Eight samples to five positions, retaining all input axes without scaling."""
    u = fraction[..., None, None]
    pairs = []
    for d in (np.diff(raw, n=2, axis=-2), raw[..., 1:-1, :]):
        left, right = d[..., :-1, :], d[..., 1:, :]
        pairs.append([left*(1-u) + right*u, np.where(u >= .5, right, left)])
    return np.array(pairs)


def noise_length(raw, fraction):
    d = np.linalg.norm(reads(raw, fraction), axis=(-2, -1))
    if not np.isfinite(d).all() or np.any(d <= 0):
        raise ValueError("invalid noise length")
    return d


def fixed_reads(delta, ix, fraction, pos, d):
    """Only axis one differs across placements. Divide by the three-axis norm."""
    before, after = ix < pos[..., None], ix > pos[..., None]+1
    masks = np.stack([~(before | after), ~after, ~before, np.ones_like(after)])
    changes = delta[ix] * masks
    # Also read the two flanks directly, without the focal pulse.
    flanks = delta[ix] * np.stack([before, after])
    values = reads(np.concatenate([changes, flanks])[..., None], fraction)[..., 0]
    values /= d[:, :, None, ..., None]
    s, p, n, c, e, l = np.moveaxis(values, 2, 0)
    check(p-s, e)
    check(c-n, e)
    check(n-s, l)
    check(c-p, l)
    return values[:, :, :4]


def fit(noise, signal, rate, times, train):
    """The two ordinary unshifted fits. No late windows or noise scales enter."""
    raw = noise.copy()
    raw[:, 0] += signal
    weights = []
    for d in readout.operators(raw):
        linear = base.template(np.stack([base.vector(d, row, rate) for row in times]))
        nearest = base.template(readout.vectors(d, train, 0))
        weights.append([linear[:, None], nearest[:, None]])
    return weights


def verify_direct(noise, at, pos, signals, vectors, weights, ordinary):
    """First late block, draw zero. Filter whole records and scale each arm."""
    def sample(raw, k):
        i = int(at[0, k])
        u = at[0, k] - i
        result = []
        for d in readout.operators(raw):
            a, b = d[i-3:i+2], d[i-2:i+3]
            result.append([(1-u)*a + u*b, b if u >= .5 else a])
        return np.array(result).reshape(2, 2, 15)

    for k in (0, 24, 48):
        den = np.linalg.norm(sample(noise, k), axis=-1, keepdims=True)
        for state, use in enumerate((pos[0, k:k+1], pos[0, :k+1], pos[0, k:], pos[0])):
            indices = use[:, None] + np.arange(2)
            pair = []
            for signal in signals:
                raw = noise.copy()
                raw[indices, 0] += signal[indices]
                pair.append(sample(raw, k))
            f, g = pair
            change = f/den - g/den
            check(change[..., ::3], vectors[:, :, state, 0, k])
            check(change.reshape(2, 2, 5, 3)[..., 1:], 0)
            for early, fits in enumerate(weights):
                v = readout.unit(f) - readout.unit(g)
                for op in range(2):
                    check(stages.cross(fits[op], v[op])[:, 0],
                          ordinary[state][op, early, :, 0, 0, k])


def fixed_record(rate, rep, ordinary):
    times = base.schedule(rep, 0)
    at = rate * times[1]
    train = readout.indices(*times, rate)[0][0]
    noise = next(readout.records(rep, rate))
    ix, fraction = neighbors.spans(at, len(noise))
    d = noise_length(noise[ix], fraction)
    # State, operator, stream, early placement, method, draw, block, mark.
    fixed = np.empty((4, *ordinary[0].shape))
    for stream in (0, 1):
        schedule = base.schedule(rep, stream)
        pos = np.floor(rate * schedule[1]).astype(int)
        arms = (x for j, (x, _) in enumerate(parent.placements(schedule, rate, rep, stream))
                if j == 0 or j in parent.MASKS["grouped"])
        f = next(arms)
        first = fit(noise, f, rate, times[0], train)
        for draw, g in zip(range(parent.DRAWS), arms, strict=True):
            fits = first, fit(noise, g, rate, times[0], train)
            v = fixed_reads(f-g, ix, fraction, pos, d)
            if rep == 4*N and draw == 0:
                verify_direct(noise, at, pos, (f, g), v, fits, [x[:, stream] for x in ordinary])
            for early, weights in enumerate(fits):
                for op in range(2):
                    w = [a[::3] for a in weights[op]]
                    z = stages.cross(w, v[op])[:, 0]
                    fixed[:, op, stream, early, :, draw] = z.swapaxes(0, 1)
    if not np.isfinite(fixed).all():
        raise ValueError("nonfinite fixed term")
    return fixed, d.min(axis=(1, 2, 3))


def record(rate, rep):
    ordinary = sides.record(rate, rep)
    states = (*ordinary[7:10], ordinary[0])
    fixed, minimum = fixed_record(rate, rep, states)
    return *ordinary, fixed, minimum


def summarize(data):
    ordinary, size, counts, ties, gain = sides.summarize(data[:11])
    overlap = data[4]
    support, fixed, minimum = data[10:]
    rows = []
    for op, old in enumerate(ordinary):
        s, p, n, c = fixed[:, op]
        error = np.max(np.abs((c-n)-(p-s)))
        if not np.isfinite(error) or error > 1e-12:
            raise ValueError("fixed scale interaction")
        # Use the same full-window denominator and occurrence weights as #4929.
        o, b = terms.split(terms.windows(c[0]), terms.windows(overlap))
        reference = {"listed": terms.contrasts(o, b)}
        new = sides.measure((s, p, n, c), overlap, support, reference)
        rows.append((old, new, minimum[op], error))
    return rows, size, counts, ties, gain


def guarded(x, other, ok):
    raw = sides.direction(x)
    net = sides.direction(x-other)
    if not ok or "inconclusive" in (raw, net):
        return "inconclusive"
    return raw if raw == net else "unresolved"


def verdict(ordinary, fixed):
    if "inconclusive" in ordinary + fixed:
        return "inconclusive"
    if all(sign == "positive" for sign in ordinary):
        return sides.decision(fixed)
    return "unresolved"


def report(rows, start, neutral):
    old, new, minimum, error = zip(*rows)
    print("minimum noise length, maximum reciprocal", terms.fmt([min(minimum), 1/min(minimum)]))
    print("maximum absolute fixed J", f"{max(error):.3g}")
    series = [{k: np.stack([r[k] for r in arm]) for k in arm[0]} for arm in (old, new)]
    decisions = []
    for label, arm in zip(("ordinary", "fixed"), series, strict=True):
        print(label)
        for k in ("S", "P", "N", "C", "E first", "E second", "L first", "L second"):
            terms.show(k, arm[k])
        if label == "ordinary":
            terms.show("J", arm["J"])
        for k in ("E", "L"):
            for name, x in zip(("O", "B"), arm[k + " groups"].T, strict=True):
                terms.show(k + " " + name, x)
        for k in ("E", "L", "H", "E-L"):
            terms.show(k + " once", arm[k + " once"])
            for key, names in ((" early", ("F", "G")), (" method", stages.METHODS)):
                for name, x in zip(names, arm[k + key].T, strict=True):
                    terms.show(k + " " + name, x)
    change = {k: series[1][k] - series[0][k] for k in series[0]}
    for label, arm in zip(("ordinary", "fixed", "change"), (*series, change), strict=True):
        signs = []
        for k in ("E", "L", "H", "E-L"):
            name = label + " " + k
            x, other = arm[k], arm[k + " unrelated"]
            terms.show(name, x)
            terms.show(name + " unrelated", other)
            terms.show(name + " net", x-other)
            sign = guarded(x, other, neutral)
            print(name, "after control", sign)
            if k != "E-L":
                signs.append(sign)
                neighbors.runs(name, x, start)
        decisions.append(signs)
    print("both contributions persist", verdict(*decisions[:2]))


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == 4*N:
        for name, target in zip(("E", "L", "H"), PREVIOUS[rate][:3], strict=True):
            actual = np.mean([[op[0][name] for op in r] for r in rows], axis=0)
            np.testing.assert_allclose(actual, target, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, PREVIOUS[rate][3], atol=1e-6, rtol=0)
        print("#4929 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    totals = np.sum(size, axis=0)
    print("Marks O B shared, occurrences O B, windows without O B", *totals[:7])
    print("Listed spans neither earlier later both", *totals[7:])
    print("Mean and 95% interval. E earlier, L later, H total. Change is fixed minus ordinary.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", start, "ties", np.sum(ties, axis=0)[j])
        ok = terms.controls(np.stack(counts)[:, :, j])
        terms.show("ordinary accuracy points", np.stack(gain)[:, j]*100)
        report([r[j] for r in rows], start, ok)


def evaluate(key):
    return summarize(record(*key))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        for hz in readout.parent.RATES:
            for first in (4*N, 5*N):
                jobs = ((hz, r) for r in range(first, first + N))
                output(hz, first, pool.map(evaluate, jobs))

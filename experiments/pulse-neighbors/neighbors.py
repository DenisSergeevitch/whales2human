"""Remove neighboring pulses from each late read without changing the early fits."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "overlap-terms"))
import terms
from terms import N, base, parent, readout, stages, windows

# Runs 64-95 in #4909, D2 then raw. Per-mark contrast, total contrast, accuracy points.
PREVIOUS = {
    10: [[.1782256, .2806377], [.0259360, .0818800], [.9979248, .0732422]],
    12.5: [[-1.0577092, -.5544464], [-.0151733, -.0079265], [-.0984192, -.0216166]],
}


def spans(at, length):
    i = np.floor(at).astype(int)
    ix = i[..., None] + np.arange(-3, 5)
    if ix.min() < 0 or ix.max() >= length:
        raise ValueError("read outside the raw record")
    return ix, at - i


def local_units(raw, fraction):
    """Eight raw positions give six centers and two five-position reads."""
    reads = []
    u = fraction[..., None, None]
    for d in (np.diff(raw, n=2, axis=-2), raw[..., 1:-1, :]):
        left, right = d[..., :-1, :], d[..., 1:, :]
        linear = left*(1-u) + right*u
        direct = np.where(u >= .5, right, left)
        reads.append([readout.unit(x.reshape(*x.shape[:-2], 15)) for x in (linear, direct)])
    return np.array(reads)


def isolated(noise, ix, fraction, planted):
    """Only add the two components at this ordinal mark's actual sample indices."""
    pos = np.floor(planted).astype(int)
    u = planted - pos
    first, second = .5*(1-u), .5*u
    pair = []
    for a, b in ((first, second), (second, first)):
        raw = noise[ix]
        raw[..., 0] += ((ix == pos[..., None])*a[..., None]
                        + (ix == pos[..., None]+1)*b[..., None])
        pair.append(local_units(raw, fraction))
    # operator, read, orientation, late block, mark, feature
    return np.stack(pair, axis=2)


def verify_single(noise, at, planted, pair):
    for k in (0, 24, 48):
        i = int(planted[0, k])
        u = planted[0, k] - i
        for j, weights in enumerate(((1-u, u), (u, 1-u))):
            raw = noise.copy()
            raw[i:i+2, 0] += .5*np.array(weights)
            direct = [terms.units(d, at[:1, k:k+1]) for d in readout.operators(raw)]
            np.testing.assert_allclose(pair[:, :, j, 0, k], np.array(direct)[:, :, 0, 0],
                                       rtol=1e-12, atol=1e-12)


def difference(scores, f, g):
    original, swapped = scores[:, :, 0], scores[:, :, 1]
    direct = np.where(f, original, swapped) - np.where(g, original, swapped)
    a = original - swapped
    np.testing.assert_array_equal(direct, a * (f.astype(int) - g.astype(int)))
    return direct, a


def record(rate, rep):
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))
    at = rate * times[1]
    ix, fraction = spans(at, len(noise))
    overlap, moved, shared = terms.labels(at, rate, rep)

    def prepare(raw):
        ops = readout.operators(raw)
        vectors = np.array([terms.units(d, at) for d in ops])
        np.testing.assert_allclose(local_units(raw[ix], fraction), vectors, rtol=1e-12, atol=1e-12)
        return [parent.parts(d, *inputs) for d in ops], vectors, raw

    def signals(stream):
        schedule = base.schedule(rep, stream)
        planted = rate * schedule[1]
        pos = np.floor(planted).astype(int)
        u = planted - pos
        pair = isolated(noise, ix, fraction, planted)
        if rep == 2*N:
            verify_single(noise, at, planted, pair)
        # Exclude spans touching either component of any nonfocal pulse.
        support = np.zeros(len(noise), dtype=bool)
        support[pos] = support[pos+1] = True
        other = support[ix] & (ix != pos[..., None]) & (ix != pos[..., None]+1)
        alone = ~other.any(axis=-1)
        masks = parent.placements(schedule, rate, rep, stream)
        for i, (signal, _) in enumerate(masks):
            if i not in parent.MASKS["free"] and i not in parent.MASKS["grouped"]:
                continue
            if stream == 0:
                keep = overlap if i == 0 else moved[parent.MASKS["grouped"].index(i)]
            else:
                # The two orders are identical for an exact half-sample pulse.
                keep = signal[pos] == .5*(1-u)
            np.testing.assert_array_equal(signal[pos], .5*np.where(keep, 1-u, u))
            np.testing.assert_array_equal(signal[pos+1], .5*np.where(keep, u, 1-u))
            raw = noise.copy()
            raw[:, 0] += signal
            full = prepare(raw)
            single = np.where(keep[..., None], pair[:, :, 0], pair[:, :, 1])
            np.testing.assert_allclose(full[1][:, :, alone], single[:, :, alone],
                                       rtol=1e-12, atol=1e-12)
            scores = np.stack([stages.cross([w[:, :1] for w in weights], v)[:, 0]
                               for (weights, _), v in zip(full[0], pair, strict=True)])
            yield full, scores, keep

    empty = prepare(noise)
    arms = [terms.project(empty, empty, inputs)]
    streams = zip(signals(0), signals(1), strict=True)
    fixed = next(streams)
    arms.extend(terms.project(x, x, inputs) for x, _, _ in fixed)
    draws = []
    for draw, pair in enumerate(streams):
        for early, late in ((fixed, pair), (pair, fixed), (pair, pair)):
            check = rep == 2*N and draw == 0 and early is not late
            arms.extend(terms.project(a[0], b[0], inputs, check)
                        for a, b in zip(early, late, strict=True))
        draws.append([[difference(e[c][1], fixed[c][2], pair[c][2]) for c in (0, 1)]
                      for e in (fixed, pair)])
    if len(draws) != parent.DRAWS:
        raise ValueError("missing draw")
    # Same layout as #4909: operator, stream, early, method, draw, block, mark.
    solo, oriented = np.array(draws).transpose(3, 4, 2, 1, 5, 0, 6, 7)
    values, centers, counts, ties = map(np.stack, zip(*arms))
    return (terms.changes(values), centers, counts, ties, overlap, moved, shared,
            solo, oriented[:, 0].copy())


def per_mark(delta, overlap, once=False):
    """Retain leading axes. Pool occurrences within each record before division."""
    weights = np.ones(overlap.shape[-1])
    if not once:
        weights[1:-1] = 2
    means = []
    for group in (overlap, ~overlap):
        w = group * weights
        value = (delta*w).sum(axis=(-2, -1))
        means.append(value / w.sum() if w.sum() else np.full_like(value, np.nan))
    return np.stack([*means, means[0] - means[1]], axis=-1)


def paired(complete, single):
    return np.stack([complete, single, complete - single], axis=-1)


def measure(full, solo, oriented, overlap, moved, reference):
    # stream, early, method, draw, block, mark
    c, s = [per_mark(x.mean(axis=3), overlap) for x in (full, solo)]
    means = paired(c, s).mean(axis=(1, 2))
    np.testing.assert_allclose(means[0, :, 0], reference["per mark"], rtol=1e-12, atol=1e-12)
    listed = paired(c[0], s[0])[..., 2, :]
    stats = {"by group": means[0], "unrelated": means[1, 2],
             "early": listed.mean(axis=1), "method": listed.mean(axis=0)}
    stats["once"] = paired(*[per_mark(x[0].mean(axis=(0, 1, 2)), overlap, once=True)[2]
                             for x in (full, solo)])
    stats["same direction"] = per_mark(oriented.mean(axis=(0, 1, 2)), overlap)
    stats["full contributions"] = reference["listed"]
    stats["isolated contributions"] = terms.contrasts(*terms.split(windows(solo[0]), windows(overlap)))

    changed = overlap != moved
    h = full[0] - solo[0]
    parts = np.stack([np.where(m, h, 0) for m in (~changed, changed)])
    np.testing.assert_array_equal(parts.sum(axis=0), h)
    stats["by orientation"] = per_mark(parts.mean(axis=(1, 2, 3)), overlap)
    np.testing.assert_allclose(stats["by orientation"].sum(axis=0), means[0, :, 2],
                               rtol=1e-12, atol=1e-12)
    return stats


def summarize(data):
    full, _, _, _, overlap, moved, _, solo, oriented = data
    reference, size, counts, ties, gain = terms.summarize(data[:7])
    rows = [measure(x, y, a, overlap, moved, ref)
            for x, y, a, ref in zip(full, solo, oriented, reference, strict=True)]
    size.extend([int(m.sum()) for m in (overlap & moved, overlap & ~moved,
                                       ~overlap & moved, ~overlap & ~moved)])
    return rows, size, counts, ties, gain


def verdict(contrasts, net, neutral):
    if not neutral or not np.isfinite(contrasts).all() or not np.isfinite(net).all():
        return "inconclusive", "inconclusive"
    c, s, h = [parent.direction(base.interval(x), True) for x in contrasts.T]
    if c == s == "positive":
        result = "survives"
    elif c == "positive" and s == "negative":
        result = "reverses"
    elif c == "negative":
        result = "negative full contrast"
    else:
        result = "unresolved"
    specific = [parent.direction(base.interval(x), True) for x in net.T]
    if [c, s] != specific[:2] and result in ("survives", "reverses"):
        result = "inconclusive against unrelated pulses"
    effect = h if h == specific[2] else "unresolved"
    return result, effect


def runs(label, x, start):
    if not np.isfinite(x).all():
        print(label, "unavailable")
        return
    omit = (x.sum() - x) / (len(x) - 1)
    print(label, "by run", terms.fmt(x))
    print(label, "+ 0 -", *terms.signs(x), "omit", terms.fmt([omit.min(), omit.max()]),
          "first +/-", (np.flatnonzero(x > 0)[:1] + start).tolist(),
          (np.flatnonzero(x < 0)[:1] + start).tolist())


def report(rows, start, neutral):
    series = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
    contrasts = series["by group"][:, 2]
    net = contrasts - series["unrelated"]
    for k, name in enumerate(("C", "S", "H")):
        for i, group in enumerate(("O", "B", "O-B")):
            terms.show(name + " " + group, series["by group"][:, i, k])
        terms.show(name + " unrelated", series["unrelated"][:, k])
        terms.show(name + " net", net[:, k])
        terms.show(name + " once", series["once"][:, k])
        for key, labels in (("early", ("F", "G")), ("method", stages.METHODS)):
            for label, x in zip(labels, series[key][:, :, k].T, strict=True):
                terms.show(name + " " + label, x)
        runs(name, contrasts[:, k], start)
    for key in ("full contributions", "isolated contributions"):
        for name, x in zip(("O", "B", "sum", "O-B"), series[key].T, strict=True):
            terms.show(key + " " + name, x)
    for i, label in enumerate(("O", "B", "O-B")):
        terms.show("same direction " + label, series["same direction"][:, i])
        for j, kind in enumerate(("unchanged", "changed")):
            terms.show("H " + kind + " " + label, series["by orientation"][:, j, i])
    result, effect = verdict(contrasts, net, neutral)
    for label, x in zip(("full", "isolated"), contrasts.T[:2], strict=True):
        sign = parent.direction(base.interval(x), neutral) if np.isfinite(x).all() else "unavailable"
        print(label, "sign", sign)
    print("positive contrast across both reads", result, "neighbor effect", effect)


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == 2*N:
        per, total, points = PREVIOUS[rate]
        c = [[x["by group"][2, 0] for x in row] for row in rows]
        diff = [[x["full contributions"][3] for x in row] for row in rows]
        np.testing.assert_allclose(np.mean(c, axis=0), per, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(diff, axis=0), total, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, points, atol=1e-6, rtol=0)
        print("#4909 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    totals = np.sum(size, axis=0)
    print("Marks O B shared, occurrences O B, windows without O B", *totals[:7])
    print("Fractions O B", terms.fmt(totals[3:5] / totals[3:5].sum()))
    print("Over draws O unchanged changed B changed unchanged", *totals[7:])
    print("Mean and 95% interval. C full, S isolated, H full minus isolated.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", start, "ties", np.sum(ties, axis=0)[j])
        ok = terms.controls(np.stack(counts)[:, :, j])
        terms.show("full accuracy points", np.stack(gain)[:, j]*100)
        report([r[j] for r in rows], start, ok)


def evaluate(key):
    return summarize(record(*key))


def run():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for rate in readout.parent.RATES:
            for start in (2*N, 3*N):
                keys = ((rate, r) for r in range(start, start + N))
                output(rate, start, pool.map(evaluate, keys))


if __name__ == "__main__":
    run()

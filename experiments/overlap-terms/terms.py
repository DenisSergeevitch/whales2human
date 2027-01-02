"""Locate paired changes in the listed score at overlapping and other marks."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "group-stages"))
import crossing as parent
from crossing import base, readout, stages
from groups import choose, protected

N = base.REPEATS
# #4850 runs 32-63, D2 then raw. Change in projection and in accuracy points.
PREVIOUS = {10: ([.0505914, .0071758], [1.07956, .31153]),
            12.5: ([-.0046802, -.0023130], [-.09766, -.03560])}


def windows(x):
    return np.stack((x[..., :-1], x[..., 1:]), axis=-2)


def units(d, at):
    """Expose the normalized vectors before the average over marks."""
    i = np.floor(at).astype(int)
    ix = i[..., None] + np.arange(-3, 2)
    if ix.min() < 0 or ix.max() + 1 >= len(d):
        raise ValueError("linear read outside the record")
    u = (at - i)[..., None, None]
    linear = readout.unit((d[ix]*(1-u) + d[ix+1]*u).reshape(*at.shape, 15))
    nearest = readout.vectors(d, readout.nearest(at)[..., None], 0)
    return linear, nearest


def labels(at, rate, rep):
    # Derive membership on the whole listed block, including both boundaries.
    gaps = np.diff(np.floor(at), axis=1)
    overlap = protected(gaps)
    moved = np.stack([[choose(row, (rep, int(2*rate), 0, draw, base.EARLY+j))[1]
                       for j, row in enumerate(overlap)] for draw in range(parent.DRAWS)])
    np.testing.assert_array_equal((overlap & ~moved).sum(-1), (~overlap & moved).sum(-1))
    shared = ((gaps[:, :-1] == 3) & (gaps[:, 1:] == 3)).sum()
    if overlap.sum() != 2*(gaps == 3).sum() - shared:
        raise ValueError("double-counted shared mark")
    return overlap, moved, shared


def project(early, late, inputs, check=False):
    a, _, first = early
    b, vectors, second = late
    scores = parent.project(a, b)
    if check:
        parent.verify_join(first, second, inputs, scores)
    # Keep only the unshifted columns for the individual dot products.
    terms = np.stack([stages.cross([w[:, :1] for w in weights], v)[:, 0]
                      for (weights, _), v in zip(a, vectors, strict=True)])
    center = scores[:, :, 0, 0]
    np.testing.assert_allclose(windows(terms).mean(-1), center[..., 0], rtol=1e-12, atol=1e-12)
    if not np.isfinite(scores).all() or not np.isfinite(terms).all():
        raise ValueError("invalid projection")
    votes = base.credit(scores)
    return terms, center, votes.sum(axis=(-2, -1)), (votes == .5).sum(axis=(-2, -1))


def changes(arms):
    """Late F minus late G at each fixed early template, matching draws."""
    paired = np.stack([[arms[parent.listed(e + "F") + c] - arms[parent.listed(e + "G") + c]
                        for e in ("F", "G")] for c in (0, 1)])
    # operator, signal, early, method, draw, block, then marks or starts
    return paired.transpose(3, 0, 1, 4, 2, 5, 6)


def record(rate, rep):
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))
    at = rate * times[1]
    overlap, moved, shared = labels(at, rate, rep)

    def prepare(raw):
        ops = readout.operators(raw)
        return [parent.parts(d, *inputs) for d in ops], [units(d, at) for d in ops], raw

    def signals(stream):
        masks = parent.placements(base.schedule(rep, stream), rate, rep, stream)
        for i, (signal, _) in enumerate(masks):
            if i in parent.MASKS["free"] or i in parent.MASKS["grouped"]:
                if stream == 0:
                    mask = overlap if i == 0 else moved[parent.MASKS["grouped"].index(i)]
                    pos = np.floor(at).astype(int)
                    u = at - pos
                    np.testing.assert_array_equal(signal[pos], .5*np.where(mask, 1-u, u))
                raw = noise.copy()
                raw[:, 0] += signal
                yield prepare(raw)

    empty = prepare(noise)
    arms = [project(empty, empty, inputs)]
    streams = zip(signals(0), signals(1), strict=True)
    fixed = next(streams)
    arms.extend(project(x, x, inputs) for x in fixed)
    for draw, pair in enumerate(streams):
        for first, second in ((fixed, pair), (pair, fixed), (pair, pair)):
            check = rep == N and draw == 0 and first is not second
            arms.extend(project(a, b, inputs, check) for a, b in zip(first, second, strict=True))
    if len(arms) != 3 + 6*parent.DRAWS:
        raise ValueError("missing placement")
    terms, centers, counts, ties = map(np.stack, zip(*arms))
    # Noise has one shared arm, so this is an identity, not an independent null.
    for group in split(windows(terms[0] - terms[0]), windows(overlap)):
        np.testing.assert_array_equal(group, 0)
    delta = changes(terms)
    return delta, centers, counts, ties, overlap, moved, shared


def split(values, mask):
    """Both groups use the same denominator, even when a group is absent."""
    o = np.where(mask, values, 0).mean(axis=-1)
    b = np.where(mask, 0, values).mean(axis=-1)
    return o, b


def rate_per_mark(contribution, fraction):
    return contribution / fraction if fraction else np.nan


def directions(values, overlap, moved):
    # All 49 marks once. Shape is early, method, draw, block, mark.
    masks = (overlap & moved, overlap & ~moved, ~overlap & moved, ~overlap & ~moved)
    counts = np.array([m.sum() for m in masks])
    means = values.mean(axis=(0, 1))
    parts = np.array([means[m].sum() / means.size for m in masks])
    np.testing.assert_allclose(parts.sum(), means.mean(), rtol=1e-12, atol=1e-12)
    restored = rate_per_mark(parts[1], counts[1]/means.size)
    swapped = rate_per_mark(parts[2], counts[2]/means.size)
    return counts, parts, [restored, -swapped, restored + swapped]


def signs(x):
    return np.array([(x > 0).sum(), (x == 0).sum(), (x < 0).sum()])


def first(mask):
    return list(map(int, np.unravel_index(mask.argmax(), mask.shape))) if mask.any() else []


def contrasts(o, b):
    return np.array([o.mean(), b.mean(), (o + b).mean(), (o - b).mean()])


def measure(delta, listed, overlap, moved):
    mask = windows(overlap)
    terms = windows(delta)
    o, b = split(terms, mask)
    np.testing.assert_allclose(o + b, listed, rtol=1e-12, atol=1e-12)
    # First stream has pulses at the listed times. Second uses unrelated pulses.
    stats = {"listed": contrasts(o[0], b[0]), "unrelated": contrasts(o[1], b[1])}
    diff = o[0] - b[0]
    stats["early"] = diff.mean(axis=(1, 2, 3, 4))
    stats["methods"] = diff.mean(axis=(0, 2, 3, 4))
    stats["fraction"] = [mask.mean(), (~mask).mean()]
    per = [rate_per_mark(x[0].mean(), f) for x, f in zip((o, b), stats["fraction"])]
    stats["per mark"] = [*per, per[0] - per[1]]
    stats["once"] = contrasts(*split(delta[0], overlap))
    interior = terms[0].copy()
    interior[..., [0, -1]] = 0
    stats["interior"] = contrasts(*split(interior, mask))
    counts, parts, oriented = directions(delta[0], overlap, moved)
    stats.update(counts=counts, parts=parts, oriented=oriented)
    # Search in method, early, draw, block, start order.
    by_method = diff.swapaxes(0, 1)
    stats["signs"] = signs(diff)
    stats["examples"] = (first(by_method > 0), first(by_method < 0))
    return stats


def summarize(data):
    delta, centers, counts, ties, overlap, moved, shared = data
    listed = changes(centers[..., 0])
    scores = [measure(x, y, overlap, moved) for x, y in zip(delta, listed, strict=True)]
    mask = windows(overlap)
    size = [overlap.sum(), (~overlap).sum(), shared, mask.sum(), (~mask).sum(),
            (~mask.any(-1)).sum(), mask.all(-1).sum()]
    n = mask.shape[0] * mask.shape[1]
    # Draw averages of exact vote counts. Only divide after the paired contrast.
    groups = {r: counts[parent.listed(r)].mean(axis=0) for r in parent.RULES}
    gain = parent.contrasts(**groups)["V"][..., 0, 0].mean(axis=-1) / n
    return scores, size, counts, ties.sum(axis=(0, 2, 3, 4)), gain


def controls(counts):
    ok = True
    for rule in parent.RULES:
        neutral = []
        for ix in ([0], parent.listed(rule) + 1):
            matrices = counts[:, ix].mean(axis=(0, 1)) / (2*base.LATE)
            neutral.append(all(base.neutral(x) for x in matrices))
        print(rule, "noise unrelated", *neutral)
        ok = ok and all(neutral)
    return ok


def fmt(x):
    return " ".join(f"{n:.7f}" for n in x)


def show(label, x):
    if not np.isfinite(x).all():
        print(label, "unavailable")
        return
    print(label, fmt(base.interval(x)))


def decide(listed, net, ok):
    if not ok:
        return "inconclusive"
    o, b, total, diff = [base.interval(x) for x in listed.T]
    if diff[1] > 0:
        if base.interval(net)[1] <= 0:
            return "inconclusive"
        return "O larger, positive gain" if min(o[1], total[1]) > 0 else "O larger only"
    if diff[2] < 0:
        if base.interval(net)[2] >= 0:
            return "inconclusive"
        return "B larger, positive gain" if min(b[1], total[1]) > 0 else "B larger only"
    return "unresolved"


def report(rows, start, ok):
    series = {key: np.stack([r[key] for r in rows]) for key in rows[0] if key != "examples"}
    for key in ("listed", "unrelated", "once", "interior"):
        for name, x in zip(("O", "B", "total", "O-B"), series[key].T, strict=True):
            show(key + " " + name, x)
    diff = series["listed"][:, 3]
    net = diff - series["unrelated"][:, 3]
    print("O-B direction", parent.direction(base.interval(diff), True))
    show("listed minus unrelated O-B", net)
    print("verdict", decide(series["listed"], net, ok))
    for key, names in (("fraction", ("O", "B")), ("per mark", ("O", "B", "O-B")),
                       ("early", ("F", "G")), ("methods", stages.METHODS),
                       ("parts", ("O kept", "O swapped", "B kept", "B swapped")),
                       ("oriented", ("O restored", "B restored", "O-B"))):
        for name, x in zip(names, series[key].T, strict=True):
            show(key + " " + name, x)
    print("full marks over draws in parts order", *series["counts"].sum(axis=0))
    print("O-B by run", fmt(diff))
    omit = (diff.sum() - diff) / (len(diff) - 1)
    print("runs + 0 -", *signs(diff), "omit", fmt([omit.min(), omit.max()]))
    print("windows + 0 -", *series["signs"].sum(axis=0))
    for k, sign in enumerate(("positive", "negative")):
        print("first", sign, "run", (np.flatnonzero(diff * (1-2*k) > 0)[:1] + start).tolist(),
              "window", next(([start+i, *r["examples"][k]] for i, r in enumerate(rows)
                              if r["examples"][k]), []))


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == N:
        change = np.array([[x["listed"][2] for x in row] for row in rows])
        target, points = PREVIOUS[rate]
        np.testing.assert_allclose(change.mean(0), target, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, points, atol=1e-5, rtol=0)
        print("#4850 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    print("Noise O B = 0 0 by construction (same arm)")
    print("Marks O B shared, occurrences O B, windows without O B", *np.sum(size, axis=0))
    print("Mean and 95% interval. Window indices run method early draw block start.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", start, "ties", np.sum(ties, axis=0)[j])
        ok = controls(np.stack(counts)[:, :, j])
        show("accuracy points", np.stack(gain)[:, j]*100)
        report([r[j] for r in rows], start, ok)


def evaluate(key):
    return summarize(record(*key))


def run():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for rate in readout.parent.RATES:
            for start in (N, 2*N):
                keys = ((rate, r) for r in range(start, start + N))
                output(rate, start, pool.map(evaluate, keys))


if __name__ == "__main__":
    run()

"""Restore neighboring pulses on each side of a late read, in both orders."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-neighbors"))
import neighbors
from neighbors import N, base, parent, readout, stages, terms, windows

# Runs 96-127 of #4914, columns D2 then raw. C, S, H and accuracy points.
PREVIOUS = {
    10: [[.0845207, .1344937], [-.1776634, .0890000], [.2621841, .0454937],
         [1.1957804, .1742045]],
    12.5: [[-.7807488, -.3056340], [-.7146031, -.3159989], [-.0661457, .0103649],
           [-.0846863, .0180562]],
}


def check(a, b):
    if not np.allclose(a, b, atol=1e-12, rtol=1e-12):
        raise ValueError("read or contrast identity failed")


def coverage(ix, pos, length):
    """Bits 1 and 2 flag earlier and later pulse support, even for zero components."""
    support = np.zeros(length, dtype=bool)
    support[pos] = support[pos+1] = True
    earlier = (support[ix] & (ix < pos[..., None])).any(-1)
    later = (support[ix] & (ix > pos[..., None]+1)).any(-1)
    if earlier[:, 0].any() or later[:, -1].any():
        raise ValueError("read reaches outside its block")
    return earlier.astype(int) + 2*later


def side_units(noise, signal, ix, fraction, pos, sides):
    """Crop clean components before adding the same noise and normalizing."""
    # The pulse at pos occupies two samples. Starts are at least three apart.
    before = ix < pos[..., None]
    after = ix > pos[..., None]+1
    clean = signal[ix]
    raw = np.broadcast_to(noise[ix], (4, *ix.shape, 3)).copy()
    raw[..., 0] += np.stack([clean * mask for mask in
                             (~(before | after), ~after, ~before, np.ones_like(after))])
    u = fraction[..., None, None]
    units = []
    for d in (np.diff(raw, n=2, axis=-2), raw[..., 1:-1, :]):
        left, right = d[..., :-1, :], d[..., 1:, :]
        reads = []
        for x in (left*(1-u) + right*u, np.where(u >= .5, right, left)):
            s, p, n, c = x
            check(c + s, p + n)
            reads.append(readout.unit(x.reshape(*x.shape[:-2], 15)))
        units.append(reads)
    result = np.array(units)
    s, p, n, c = np.moveaxis(result, 2, 0)
    for absent, first, second in (((sides & 1) == 0, p, n), ((sides & 2) == 0, n, p)):
        check(s[:, :, absent], first[:, :, absent])
        check(c[:, :, absent], second[:, :, absent])
    return result


def verify_block(noise, signal, at, pos, vectors):
    """Direct whole-record check selected by ordinal indices, without using spans."""
    for k in (0, 24, 48):
        for state, selected in enumerate((pos[0, k:k+1], pos[0, :k+1], pos[0, k:], pos[0])):
            raw = noise.copy()
            indices = selected[:, None] + np.arange(2)
            raw[indices, 0] += signal[indices]
            direct = [terms.units(d, at[:1, k:k+1]) for d in readout.operators(raw)]
            check(vectors[:, :, state, 0, k], np.array(direct)[:, :, 0, 0])


def project(early, late, inputs, join=False):
    a, _ = early
    b, partial = late
    full = terms.project(a, b, inputs, join)
    extra = np.stack([stages.cross([w[:, :1] for w in weights], v)[:, 0]
                      for (weights, _), v in zip(a[0], partial, strict=True)])
    return (*full, extra)


def record(rate, rep):
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))
    at = rate * times[1]
    ix, fraction = neighbors.spans(at, len(noise))
    overlap, moved, shared = terms.labels(at, rate, rep)
    support = []

    def prepare(raw):
        ops = readout.operators(raw)
        vectors = np.array([terms.units(d, at) for d in ops])
        return [parent.parts(d, *inputs) for d in ops], vectors, raw

    def signals(stream):
        schedule = base.schedule(rep, stream)
        planted = rate * schedule[1]
        pos = np.floor(planted).astype(int)
        u = planted - pos
        sides = coverage(ix, pos, len(noise))
        support.append(sides)
        isolated = neighbors.isolated(noise, ix, fraction, planted)
        for i, (signal, _) in enumerate(parent.placements(schedule, rate, rep, stream)):
            if i not in parent.MASKS["free"] and i not in parent.MASKS["grouped"]:
                continue
            if stream == 0:
                keep = overlap if i == 0 else moved[parent.MASKS["grouped"].index(i)]
            else:
                keep = signal[pos] == .5*(1-u)
            np.testing.assert_array_equal(signal[pos], .5*np.where(keep, 1-u, u))
            np.testing.assert_array_equal(signal[pos+1], .5*np.where(keep, u, 1-u))
            raw = noise.copy()
            raw[:, 0] += signal
            full = prepare(raw)
            vectors = side_units(noise, signal, ix, fraction, pos, sides)
            check(vectors[:, :, 3], full[1])
            check(vectors[:, :, 0], np.where(keep[..., None], isolated[:, :, 0], isolated[:, :, 1]))
            if rep == 3*N and i in (0, parent.MASKS["grouped"][0]):
                verify_block(noise, signal, at, pos, vectors)
            yield full, vectors[:, :, :3]

    empty = prepare(noise)
    null = terms.project(empty, empty, inputs)
    arms = [(*null, np.repeat(null[0][:, :, None], 3, axis=2))]
    streams = zip(signals(0), signals(1), strict=True)
    fixed = next(streams)
    arms.extend(project(x, x, inputs) for x in fixed)
    for draw, pair in enumerate(streams):
        for early, late in ((fixed, pair), (pair, fixed), (pair, pair)):
            join = rep == 3*N and draw == 0 and early is not late
            arms.extend(project(a, b, inputs, join) for a, b in zip(early, late, strict=True))
    if len(arms) != 3 + 6*parent.DRAWS:
        raise ValueError("missing placement")
    values, centers, counts, ties, partial = map(np.stack, zip(*arms))
    # Each change has operator, stream, early, method, draw, block, mark axes.
    states = [terms.changes(partial[:, :, :, k]) for k in range(3)]
    return (terms.changes(values), centers, counts, ties, overlap, moved, shared,
            *states, np.stack(support))


def effects(s, p, n, c):
    """Average each contribution over the two orders of restoration."""
    e1, e2 = p - s, c - n
    l1, l2 = n - s, c - p
    e, l = (e1 + e2)/2, (l1 + l2)/2
    return {"S": s, "P": p, "N": n, "C": c, "E first": e1, "E second": e2,
            "L first": l1, "L second": l2, "E": e, "L": l, "E-L": e-l,
            "H": c-s, "J": (c-n)-(p-s)}


def checked_effects(s, p, n, c, support):
    # Check before averaging over marks, methods, draws or templates.
    v = effects(s, p, n, c)
    check(v["E"] + v["L"], c - s)
    check(v["E-L"], p - n)
    check(v["J"], v["E second"] - v["E first"])
    check(v["J"], v["L second"] - v["L first"])
    for j, mask in enumerate(support):
        check(v["J"][j, ..., mask != 3], 0)
    return v


def measure(states, overlap, support, reference):
    # Form J before pooling. Different one-sided reads can have an exact zero
    # interaction even when subtracting four rounded averages would not.
    values = checked_effects(*states, support)
    means = {k: x.mean(axis=3) for k, x in values.items()}
    changes = {k: neighbors.per_mark(x, overlap) for k, x in means.items()}
    row = {name: x[0, ..., 2].mean() for name, x in changes.items()}
    for name in ("E", "L", "H", "E-L", "J"):
        x = changes[name]
        row[name + " unrelated"] = x[1, ..., 2].mean()
        unique = means[name][0].mean(axis=(0, 1))
        row[name + " once"] = neighbors.per_mark(unique, overlap, once=True)[2]
        row[name + " early"] = x[0, ..., 2].mean(axis=1)
        row[name + " method"] = x[0, ..., 2].mean(axis=0)
    for name in ("S", "P", "N", "C", "E", "L"):
        row[name + " groups"] = changes[name][0, ..., :2].mean(axis=(0, 1))
    row["C window"] = reference["listed"]
    o, b = terms.split(windows(states[0][0]), windows(overlap))
    row["S window"] = terms.contrasts(o, b)
    return row


def summarize(data):
    full, _, _, _, overlap, _, _, solo, past, future, support = data
    reference, size, counts, ties, gain = terms.summarize(data[:7])
    rows = [measure(x, overlap, support, ref)
            for x, ref in zip(zip(solo, past, future, full, strict=True), reference, strict=True)]
    size.extend(np.bincount(support[0].ravel(), minlength=4))
    return rows, size, counts, ties, gain


def direction(values):
    if not np.isfinite(values).all():
        return "inconclusive"
    return parent.direction(base.interval(values), True)


def decision(signs):
    if "inconclusive" in signs:
        return "inconclusive"
    if "negative" in signs[:2]:
        return "contradicted"
    if all(x == "positive" for x in signs):
        return "supported"
    return "unresolved"


def report(rows, start, neutral):
    series = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
    for name in ("S", "P", "N", "C", "E first", "E second", "L first", "L second",
                 "E", "L", "E-L", "H", "J"):
        terms.show(name, series[name])
        if name + " groups" in series:
            for label, x in zip(("O", "B"), series[name + " groups"].T, strict=True):
                terms.show(name + " " + label, x)
    for name in ("S window", "C window"):
        for label, x in zip(("O", "B", "sum", "O-B"), series[name].T, strict=True):
            terms.show(name + " " + label, x)
    specific = []
    for name in ("E", "L", "H", "E-L", "J"):
        x, other = series[name], series[name + " unrelated"]
        terms.show(name + " unrelated", other)
        terms.show(name + " net", x - other)
        raw, net = direction(x), direction(x - other)
        sign = raw if raw == net else "unresolved"
        if not neutral or "inconclusive" in (raw, net):
            sign = "inconclusive"
        print(name, "listed", raw, "net", net, "specific", sign)
        specific.append(sign)
        terms.show(name + " once", series[name + " once"])
        for key, labels in ((" early", ("F", "G")), (" method", stages.METHODS)):
            for label, z in zip(labels, series[name + key].T, strict=True):
                terms.show(name + " " + label, z)
        if name != "H":
            neighbors.runs(name, x, start)
    direct = [direction(series[k]) for k in ("E", "L", "H")]
    print("both sides positive, listed", decision(direct) if neutral else "inconclusive",
          "after control", decision(specific[:3]))


def output(rate, start, results):
    rows, size, counts, ties, gain = zip(*results)
    if start == 3*N:
        for name, target in zip(("C", "S", "H"), PREVIOUS[rate][:3], strict=True):
            actual = np.mean([[r[name] for r in record] for record in rows], axis=0)
            np.testing.assert_allclose(actual, target, atol=1e-7, rtol=0)
        np.testing.assert_allclose(np.mean(gain, axis=0)*100, PREVIOUS[rate][3], atol=1e-6, rtol=0)
        print("#4914 replay passed")
    print("Hz", rate, "runs", start, "through", start + N - 1)
    totals = np.sum(size, axis=0)
    print("Marks O B shared, occurrences O B, windows without O B", *totals[:7])
    print("Fractions O B", terms.fmt(totals[3:5] / totals[3:5].sum()))
    print("Listed spans neither earlier later both", *totals[7:])
    print("Mean and 95% interval. E earlier, L later, H total, J interaction.")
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
            for start in (3*N, 4*N):
                keys = ((rate, r) for r in range(start, start + N))
                output(rate, start, pool.map(evaluate, keys))


if __name__ == "__main__":
    run()

"""Attribute changes in recognition to the listed and reversed candidate scores."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "group-stages"))
import crossing as parent
from crossing import base, readout, stages

N = base.REPEATS
PREVIOUS_V = {10: [1.03836, .05773], 12.5: [-.04781, -.04069]}


def endpoint_vectors(d, rate, late):
    """First and last unit vectors contribute two of 48 equally weighted terms."""
    ends = np.stack((late[:, [0, -2]], late[:, [1, -1]]), axis=1)
    linear = np.stack([base.vector(d, x, rate)[0] for x in ends.reshape(-1, 2)])
    nearest = readout.vectors(d, readout.nearest(rate * ends), 0)
    return linear.reshape(nearest.shape) / 24, nearest / 24


def project(early, late):
    scores = parent.project(early[0], late[0])
    common = np.stack([stages.cross(weights, endpoints)[:, 0]
                       for (weights, _), endpoints in zip(early[0], late[1], strict=True)])
    return scores, common


def record(rate, rep):
    """Follow #4818 arm order and also retain the shared endpoint projection."""
    times = base.schedule(rep, 0)
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))

    def prepare(raw):
        operators = readout.operators(raw)
        return ([parent.parts(d, *inputs) for d in operators],
                [endpoint_vectors(d, rate, times[1]) for d in operators])

    def signals(stream):
        masks = parent.placements(base.schedule(rep, stream), rate, rep, stream)
        for i, (signal, _) in enumerate(masks):
            if i in parent.MASKS["free"] or i in parent.MASKS["grouped"]:
                raw = noise.copy()
                raw[:, 0] += signal
                yield raw

    empty = prepare(noise)
    outputs = [project(empty, empty)]
    streams = zip(signals(0), signals(1), strict=True)
    original = next(streams)
    fixed = [prepare(raw) for raw in original]
    outputs.extend(project(f, f) for f in fixed)
    for draw, pair in enumerate(streams):
        moved = [prepare(raw) for raw in pair]
        for first, second in ((fixed, moved), (moved, fixed), (moved, moved)):
            for c in (0, 1):
                outputs.append(project(first[c], second[c]))
                if rep == draw == 0 and first is not second:
                    a, b = (original, pair) if first is fixed else (pair, original)
                    parent.verify_join(a[c], b[c], inputs, outputs[-1][0])

    # method, arm, operator, fit, test, block, start, candidate
    values, common = (np.moveaxis(np.stack(x), 2, 0) for x in zip(*outputs))
    if len(outputs) != 3 + 6*parent.DRAWS or not np.isfinite(values).all() or not np.isfinite(common).all():
        raise ValueError("missing or invalid candidate scores")
    return values, common


def compact(values, common):
    center = values[:, :, :, 0, 0]
    return np.concatenate((center, common[..., None]), axis=-1), base.credit(values)


def replay(rate, votes):
    parent.replay(rate, votes)
    centers = votes[..., 0, 0, :, :].sum(axis=(-2, -1))
    means = {rule: centers[:, :, parent.listed(rule)].mean(axis=(1, 2))
             for rule in parent.RULES}
    v = parent.contrasts(**means)["V"] / (votes.shape[-2] * votes.shape[-1])
    np.testing.assert_allclose(v.mean(axis=0)*100, PREVIOUS_V[rate], rtol=0, atol=1e-5)


def decompose(f, g, subtract=False):
    """Last axis holds listed, reversed and the common endpoint projection."""
    def pair(x):
        return x[..., :2] - x[..., 2:] if subtract else x[..., :2]

    lf, rf = np.moveaxis(pair(f), -1, 0)
    lg, rg = np.moveaxis(pair(g), -1, 0)
    dl, dr = lf - lg, rf - rg
    margin = (lf - rf) - (lg - rg)
    np.testing.assert_allclose(dl - dr, margin, rtol=1e-12, atol=1e-12)
    scores = dict(LF=lf, LG=lg, RF=rf, RG=rg, dL=dl, dR=dr,
                  margin=margin, midpoint=(dl + dr)/2)

    def credit(left, right):
        return .5 + .5*np.sign(left - right)

    # First letter selects the source of the listed score, second the reversed.
    ff, gg = credit(lf, rf), credit(lg, rg)
    fg, gf = credit(lf, rg), credit(lg, rf)
    if subtract:
        for x, gap, votes in ((f, lf-rf, ff), (g, lg-rg, gg)):
            np.testing.assert_allclose(gap, x[..., 0] - x[..., 1], rtol=1e-12, atol=1e-12)
            np.testing.assert_array_equal(votes, base.credit(x[..., :2]))
    u0, u1 = fg - gg, ff - gf
    w0, w1 = gf - gg, ff - fg
    u, w = (u0 + u1)/2, (w0 + w1)/2
    np.testing.assert_array_equal(u - w, fg - gf)
    np.testing.assert_array_equal(u + w, ff - gg)
    credits = dict(CFF=ff, CFG=fg, CGF=gf, CGG=gg, U0=u0, U1=u1, W0=w0, W1=w1,
                   U=u, W=w, difference=u-w, gain=u+w, J=ff-fg-gf+gg)
    return scores, credits


def summarize(scores, credits):
    # Keep records and methods separate. FF can have only one draw.
    return {name: x.mean(axis=(2, 3, 4)) for name, x in (scores | credits).items()}


def natural(votes):
    """Check every method and placement on all nine shifts, compute V from counts."""
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    centers = {}
    ok = True
    print("natural ties", (votes == .5).sum())
    for rule in parent.RULES:
        ix = parent.listed(rule)
        centers[rule] = counts[..., 0, 0][:, :, ix].mean(axis=2)
        for name, indices in (("noise", [0]), ("unrelated", ix + 1)):
            matrices = counts[:, :, indices].mean(axis=(0, 2)) / n
            neutral = all(base.neutral(matrix) for matrix in matrices)
            ok = ok and neutral
            print(rule, name, "min max max|D|", stages.points([
                matrices.min(), matrices.max(), abs(base.lead(matrices)).max()]), neutral)
    return parent.contrasts(**centers)["V"] / n, ok


def mixed_ok(credits):
    means = np.array([credits[k].mean(axis=0) for k in ("CFG", "CGF")])
    return bool(np.all((means >= .45) & (means <= .55)))


def describe(early, row, names):
    print("early", early)
    for name, values in row.items():
        ci = base.interval(values.mean(axis=1))
        fmt = " ".join(f"{x:.7f}" for x in ci) if name in names else stages.points(ci)
        print(name, fmt)


def first_index(mask, start):
    if not mask.any():
        return []
    result = list(map(int, np.unravel_index(mask.argmax(), mask.shape)))
    result[0] += start
    return result


def by_run(f, g):
    # Sum exact half votes across both fits and all methods before division.
    return ((f + g) / 2).mean(axis=(1, 2, 3, 4))


def runs(row, start, x):
    for k, method in enumerate(stages.METHODS):
        for name in ("U", "W", "difference", "gain"):
            print(method, name, stages.points(base.interval(row[name][:, k])))
    np.testing.assert_allclose(x, row["difference"].mean(axis=1), rtol=0, atol=1e-15)
    omit = (x.sum() - x) / (len(x) - 1)
    print("difference by run", stages.points(x))
    print("positive zero negative", (x > 0).sum(), (x == 0).sum(), (x < 0).sum(),
          "omit", stages.points([omit.min(), omit.max()]),
          "first positive/negative", first_index(x > 0, start), first_index(x < 0, start))


def verdict(row, ok):
    def direction(name):
        return parent.direction(base.interval(row[name].mean(axis=1)), ok)

    sign = direction("difference")
    side = {"positive": "U", "negative": "W"}.get(sign)
    if side and direction(side) == direction("gain") == "positive":
        return sign, side
    return sign, "none"


def compare(values, start, subtract, expected, ok):
    print("scale", "minus endpoints" if subtract else "native")
    _, noise = decompose(values[:, :, :1], values[:, :, :1], subtract)
    np.testing.assert_array_equal(noise["difference"], 0)
    rows, differences = [], []
    for early in ("F", "G"):
        f = parent.listed(early + "F")
        g = parent.listed(early + "G")
        raw, votes = decompose(values[:, :, f], values[:, :, g], subtract)
        _, other = decompose(values[:, :, f + 1], values[:, :, g + 1], subtract)
        row, control = summarize(raw, votes), summarize({}, other)
        row["unrelated"] = control["difference"]
        row["net"] = row["difference"] - row["unrelated"]
        rows.append(row)
        describe(early, row, raw)
        for name, data in (("listed", votes), ("unrelated", other)):
            print(name, "mixed ties", *((data[k] == .5).sum() for k in ("CFG", "CGF")))
        neutral = mixed_ok(control)
        ok = ok and neutral
        print("unrelated mixed CFG CGF by method", stages.points(
            np.concatenate([control[k].mean(axis=0) for k in ("CFG", "CGF")])), neutral)
        if not subtract:
            differences.append(votes["difference"])
            diff = votes["gain"]
            print("gains losses", (diff > 0).sum(), (diff < 0).sum(),
                  "first", first_index(diff > 0, start), first_index(diff < 0, start))

    mean = {name: (rows[0][name] + rows[1][name])/2 for name in rows[0]}
    np.testing.assert_allclose(mean["gain"], expected, rtol=0, atol=1e-15)
    describe("average", mean, raw)
    print("controls", ok, "difference and larger share of gain", *verdict(mean, ok))
    if not subtract:
        runs(mean, start, by_run(*differences))


def output(rate, first, centers, votes):
    if first == 0:
        replay(rate, votes)
        print("#4818 replay passed")
    print("Hz", rate, "runs", first, "through", first + N - 1)
    print("Controls and C in %, changes in points, scores in projection units. Mean and 95% interval.")
    print("Indices run, method (LL NL LN NN), draw, late block, start. All zero-based.")
    for j, op in enumerate(("D2", "I")):
        print("Hz", rate, op, "first", first)
        expected, ok = natural(votes[:, :, :, j])
        for subtract in (False, True):
            compare(centers[:, :, :, j], first, subtract, expected, ok)


def evaluate(key):
    return compact(*record(*key))


def run():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for rate in readout.parent.RATES:
            for first in (0, N):
                keys = ((rate, r) for r in range(first, first + N))
                centers, votes = map(np.stack, zip(*pool.map(evaluate, keys)))
                output(rate, first, centers, votes)


if __name__ == "__main__":
    run()

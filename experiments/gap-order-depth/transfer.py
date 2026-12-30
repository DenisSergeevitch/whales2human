"""T-4599. Evaluate on A's native grid, with B's clock perturbed."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as base

S, BIN = base.S, base.BIN
TEST = ("sw18_140", "sw21_215")


def last(stream, end):
    times, z, _ = stream
    k = times.searchsorted(end) - 1
    if k < 0 or end - times[k] > 3 * S // 2:
        return np.nan
    return z[k]


def outcome(caller_depth, listener_depth, listener, end):
    return abs(caller_depth - listener_depth) - abs(caller_depth - last(listener, end))


def proxy_audit(data, train, tags):
    day, side, starts, x, h, signs, y = train
    available = np.zeros(len(day), bool)
    proxy = np.full(len(day), np.nan)
    f = h.copy()
    for i, (name, letters) in enumerate(base.DAYS.items()):
        offset = base.PAIRS[name][letters] * (S // 100)
        streams = [
            (data[name + c][0] + off, *data[name + c][1:]) for c, off in zip(letters, (0, offset))
        ]
        for r in np.flatnonzero(day == i):
            b = streams[side[r]]
            end = (starts[r] + 30) * S
            available[r] = all(
                np.isfinite(history(stream, starts[r] * S)[1]).all() for stream in streams
            )
            proxy[r] = outcome(last(streams[1 - side[r]], end), last(b, end), b, end + BIN)
    for group in np.unique(base.GROUP):
        fit = base.GROUP[day] != group
        f[~fit] += base.ridge(x, y - h, fit)
    keep = np.isfinite(proxy)
    print(
        "proxy kept, lost, MAE, sign disagreements",
        keep.sum(),
        (~keep).sum(),
        abs(proxy[keep] - y[keep]).mean(),
        (np.sign(proxy[keep]) != np.sign(y[keep])).sum(),
    )
    for q in (keep, ~keep):
        print("mean absolute pressure movement", int(q.sum()), abs(y[q]).mean() if q.any() else "-")
    cost = (f + 0.5 * signs - y) ** 2 - (f - y) ** 2
    for label, q in (
        ("before issue", ~available),
        ("issued", available),
        ("no follow-up", available & ~keep),
        ("covered", available & keep),
    ):
        if q.any():
            print(label, q.sum(), "cost, cross", cost[q].mean(), (signs[q] * (y[q] - f[q])).mean())
    # The listed depths of 091a inherit a known timing mismatch after the gap.
    times, listed, _ = data["sw15_091a"]
    stops = (starts[(day == 4) & (side == 0)] + 30) * S
    k = times.searchsorted(stops) - 1
    assert (times[k] > 644323 * S // 100).all()
    for correction in (0, 1123 * S // 100):
        idx = np.rint((times[k] - correction) / base.STEP).astype(int)
        diff = abs(listed[k] - tags["sw15_091a"][2][idx])
        print(
            "091a marks, subtract seconds, median absolute difference",
            len(k),
            correction / S,
            np.median(diff),
        )
    for truth in (y, proxy):
        errors = (np.column_stack((f, f + 0.5 * signs)) - truth[:, None]) ** 2
        daily = []
        for i in range(len(base.DAYS)):
            masks = [keep & (day == i) & (side == j) for j in (0, 1)]
            assert all(q.any() for q in masks)
            daily.append(np.mean([errors[q].mean(0) for q in masks], axis=0))
        print(
            "pressure" if truth is y else "proxy",
            np.mean(
                [np.array(daily)[base.GROUP == g].mean(0) for g in np.unique(base.GROUP)], axis=0
            ),
        )

        # Only 31 March now supplies group 4. Keep pressure predictions fixed.
        good = keep & (day != 4)
        print(
            "without 091",
            good.sum(),
            "MAE",
            abs(proxy[good] - y[good]).mean(),
            "sign changes",
            (np.sign(proxy[good]) != np.sign(y[good])).sum(),
            "MSE",
            np.mean(daily[:4], axis=0),
        )


def fit_context(train):
    _, _, _, x, h, _, y = train
    scale = x.std(0)
    scale[scale == 0] = 1
    center = x.mean(0)
    z = (x - center) / scale
    beta = np.linalg.solve(z.T @ z + 10 * np.eye(x.shape[1]), z.T @ (y - h))
    intercept = (y - h).mean()
    return lambda v: v[1] + intercept + ((v - center) / scale) @ beta


def history(stream, t):
    hist = base.history(stream, t)
    if hist is None:
        return None
    times, z, _ = stream
    first = times.searchsorted(t)
    initial = z[first] if times[first] - t <= 3 * S // 2 else np.nan
    depths = np.array([initial] + [last(stream, t + k * BIN) for k in (1, 2, 3)])
    return hist[1], depths


def issue(pair, t, strict):
    past = [history(stream, t) for stream in pair]
    if None in past:
        return "history"
    (ta, a), (tb, b) = past
    peak, n = base.shared(ta, tb)
    minimum, factor = (3, 10) if strict else (4, 5)
    if peak >= minimum and factor * peak >= n:
        return "shared"
    if not np.isfinite([a, b]).all():
        return "boundary"
    # features reads only the even indices of the original five-second grid.
    caller, listener = [base.features(u, np.repeat(z, 2), t) for u, z in past]
    sign = int(np.sign(caller[1, -1]))
    caller[1, -1] = abs(caller[1, -1])
    d = abs(a[-1] - b)
    h = d[-1] - abs(a[-1] - 2 * b[-1] + b[-2])
    x = np.r_[d[-1], h, -np.diff(d), listener.ravel(), caller.ravel()]
    return sign, x


def collect(data, name, model, shift=0, strict=False, *, issued=None):
    offset = base.PAIRS[name]["ab"] * (S // 100) + shift * S
    rows = {}
    trace = []
    for a, b, off in (("a", "b", offset), ("b", "a", -offset)):
        first, second = data[name + a], data[name + b]
        pair = first, (second[0] + off, *second[1:])
        counts = Counter()
        for t in range(0, int(first[0][-1]) + 1, 4 * BIN):
            result = issue(pair, t, strict)
            if isinstance(result, str):
                counts[result] += 1
                continue
            sign, x = result
            stop = t + 3 * BIN
            cut = [
                tuple(
                    np.append(v[: s[0].searchsorted(stop)], extra)
                    for v, extra in zip(s, (stop, -1000.0, -1))
                )
                for s in pair
            ]
            s2, x2 = issue(cut, t, strict)
            assert sign == s2 and np.array_equal(x, x2)
            f = model(x)
            y = outcome(last(first, stop), last(pair[1], stop), pair[1], stop + BIN)
            counts[("score" if np.isfinite(y) else "lost") + str(sign)] += 1
            if not shift and not strict:
                b0, b10 = history(pair[1], t)[1][:2]
                a10 = last(first, t + BIN)
                trace.append((a == "a", sign, abs(a10 - b0) - abs(a10 - b10), *x[2:5], y))
            if issued is not None:
                issued[a, t // (4 * BIN)] = (sign, x[0], x[1], f, y)
            if np.isfinite(y):
                rows[a, t // S] = x[1], f, sign, y, x[4]
        print(name, a, shift, strict, counts.total(), dict(counts))
    if trace:
        values = np.array(trace)
        side, sign = values[:, :2].T
        for direction, q in (("both", side >= 0), ("a", side == 1), ("b", side == 0)):
            for stage, mask in (("issued", q), ("scored", q & np.isfinite(values[:, -1]))):
                means = [
                    values[mask & (sign == s), 2 : 6 + (stage == "scored")].mean(0) for s in (1, -1)
                ]
                print(direction, stage, "contrast A10 then fixed A30", means[0] - means[1])
    return rows


def compare(label, rows, keys, details):
    keys = sorted(keys)
    h, f, s, y, prior = np.array([rows[key] for key in keys]).T
    masks = [np.array([a == letter for a, _ in keys]) for letter in "ab"]
    if len(keys) < 40 or not all(q.any() for q in masks) or not {-1, 1} <= set(s):
        print(label, "insufficient support")
        return
    rotated = s.copy()
    for q in masks:
        rotated[q] = np.roll(s[q], 1)
    loss = (np.column_stack((h, f, f + 0.5 * s, f - 0.5 * s, f + 0.5 * rotated)) - y[:, None]) ** 2
    stats = np.column_stack((loss, s * (y - f), s * s))
    base.report(
        f"{label} {masks[0].sum()}/{masks[1].sum()}", np.mean([stats[q].mean(0) for q in masks], 0)
    )
    if label == "nominal":
        for sign in (1, -1):
            q = s == sign
            print("sign, n, prior, future", sign, q.sum(), prior[q].mean(), y[q].mean())
        harm = loss[:, 2] - loss[:, 1]
        print("help hurt same", (harm < 0).sum(), (harm > 0).sum(), (harm == 0).sum())
        for i in np.flatnonzero(harm > 0) if details else [harm.argmax()]:
            print("harm", keys[i], s[i], y[i], f[i], f[i] + 0.5 * s[i])


if __name__ == "__main__":
    table, folder, *options = sys.argv[1:]
    data = base.read(Path(table))
    tags = base.records(folder)
    train = tuple(map(np.array, zip(*base.cases(data, tags))))
    assert np.bincount(train[0]).tolist() == [140, 174, 56, 206, 138]
    proxy_audit(data, train, tags)
    model = fit_context(train)
    for name in TEST:
        runs = [collect(data, name, model, shift) for shift in (0, -2, 2)]
        strict = collect(data, name, model, strict=True)
        common = runs[0].keys() & runs[1].keys() & runs[2].keys()
        assert all(len({r[k][2] for r in runs}) == 1 for k in common)
        compare("nominal", runs[0], runs[0].keys(), "--misses" in options)
        compare("strict", strict, strict.keys(), False)
        for label, run in zip(("common", "minus", "plus"), runs):
            compare(label, run, common, False)

"""An instrument-specific decoder trained outside all local calls."""

from collections import defaultdict

import numpy as np

from records import EPS

TIE = 1e-10
JOINT = (0, -17, 17, -0.25, 0.25)
NAMES = "actual -17 +17 -.25 +.25 reverse a-.1 a+.1 b-.1 b+.1"
CHANNELS = ("A", "lengthA", "lengthM")


def votes(x):
    return 0.5 + 0.5 * ((x > TIE).astype(float) - (x < -TIE).astype(float))


def describe(x):
    return " ".join(f"{z:.4f}" for z in x)


def features(diff, times):
    # diff[i] is the second difference at sample i+1.
    at = (10 * times)[..., None] + np.arange(-3, 2)
    j = np.floor(at).astype(int)
    if j.min() < 0 or j.max() + 1 >= len(diff):
        raise ValueError("outside support")
    x = diff[j] + (at - j)[..., None] * (diff[j + 1] - diff[j])
    if not np.isfinite(x).all():
        raise ValueError("nonfinite reading")
    x = x.reshape(*times.shape, -1)
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return (x / np.where(norm == 0, 1, norm)).mean(axis=-2)


def fit(diff, train):
    x = features(diff, train) - (features(diff, train - 17) + features(diff, train + 17)) / 2
    z = x - x.mean(axis=0)
    cov = z.T @ z / len(z)
    r = cov + 0.1 * np.trace(cov) * np.eye(len(cov)) / len(cov)
    w = np.linalg.solve(r, x.mean(axis=0))
    scale = np.sqrt(w @ r @ w)
    if not scale > 0:
        raise ValueError("no calibration signal")
    return w / scale


def reverse(t):
    return t[..., :1] + t[..., -1:] - t[..., ::-1]


def calibrate(k, blocks, signals):
    hold = np.arange(1, len(blocks) + 1) % 5 == 0
    test, train = blocks[hold], blocks[~hold]
    if len(train) < 20 or len(test) < 5:
        print(k, len(train), len(test), "abstain")
        return None
    readouts, controls = [], []
    for x in signals:
        diff = np.diff(x, n=2, axis=0)
        w = fit(diff, train)
        readouts.append((diff, w))
        controls += [
            votes((features(diff, test + dt) - features(diff, reverse(test) + dt)) @ w).sum()
            for dt in JOINT[:3]
        ]
    print(k, len(train), len(test), *(f"{v:g}" for v in controls))
    return readouts


def measure(models, t, side):
    own = [-0.1, 0.1, 0, 0] if side == 0 else [0, 0, -0.1, 0.1]
    times = np.stack([t + q for q in JOINT] + [reverse(t)] + [t + q for q in own])
    return np.stack([features(d, times) @ w for d, w in models])


def neighbors(calls):
    """Match opposite credits once each, in order of increasing separation."""
    options = []
    order = sorted(range(len(calls)), key=lambda i: calls[i].times[0][0])
    for n, i in enumerate(order):
        a, b = calls[i].times
        for j in order[n + 1 :]:
            c, d = calls[j].times
            if c[0] - a[0] > 60 + EPS:
                break
            if (
                calls[i].side != calls[j].side
                and d[0] - b[0] <= 60 + EPS
                and a[-1] + EPS < c[0]
                and b[-1] + EPS < d[0]
            ):
                options.append((c[0] - a[0], a[0], calls[i].lines[0], calls[j].lines[0], i, j))
    used = set()
    for *_, i, j in sorted(options):
        if i not in used and j not in used:
            used.update((i, j))
            yield (j, i) if calls[i].side else (i, j)


def compare(tags, calls, models):
    side = np.array([c.side for c in calls])
    delta = np.stack(
        [
            measure(models[tags[0]], c.times[0], 0) - measure(models[tags[1]], c.times[1], 1)
            for c in calls
        ]
    )
    hit = votes(delta * (1 - 2 * side)[:, None, None])
    stable = np.all(hit[:, :, 6:] == hit[:, :, :1], axis=2)
    sizes = [sum(side == j) for j in range(2)]
    print(*tags, len(calls), "clicks", sum(len(c.times[0]) for c in calls), "credits", *sizes)
    for k, name in enumerate(CHANNELS):
        a = hit[:, k, 0]
        print(
            " ",
            name,
            "wins",
            *(f"{v:g}" for v in hit[:, k, :].sum(axis=0)),
            "by side",
            *(f"{a[side == j].sum():g}" for j in range(2)),
            f"stable {a[stable[:, k]].sum():g}/{stable[:, k].sum()}",
        )
    primary = hit[:, 0, 0]
    for result in (0, 1):
        ids = np.flatnonzero(primary == result)
        if len(ids):
            i = ids[0]
            print(
                "  hit",
                result,
                "S19A",
                *calls[i].lines,
                "credit",
                tags[side[i]],
                f"A-minus-B={delta[i, 0, 0]:+.5f}",
            )
    pairs = list(neighbors(calls))
    if pairs:
        x = np.stack([delta[i, 0, :5] - delta[j, 0, :5] for i, j in pairs])
        print(
            "  switches",
            len(x),
            "wins",
            *(x > TIE).sum(axis=0),
            "ties",
            *(abs(x) <= TIE).sum(axis=0),
        )
    else:
        print("  switches 0")
    balanced = None
    if min(sizes) >= 3:
        balanced = (hit[side == 0].mean(axis=0) + hit[side == 1].mean(axis=0)) / 2
    return hit, stable, balanced


def summary(eligible):
    print("balanced scores", NAMES)
    dates = {date: np.mean(vals, axis=0) for date, vals in eligible.items()}
    for key, s in dates.items():
        print(key, "A", describe(s[0]))
    if not dates:
        print("No eligible date")
        return
    stack = np.stack(list(dates.values()))
    overall = stack.mean(axis=0)
    for k, name in enumerate(CHANNELS):
        print("all", name, describe(overall[k]))
    if len(stack) > 1:
        drops = (stack.sum(axis=0) - stack) / (len(stack) - 1)
        print(
            "A leave date min/max",
            describe(drops.min(axis=0)[0]),
            "/",
            describe(drops.max(axis=0)[0]),
        )
    without = [s for date, s in dates.items() if date != "119"]
    if without:
        print("A without 119", describe(np.mean(without, axis=0)[0]))
    groups = defaultdict(list)
    for date, s in dates.items():
        groups["adjacent" if date in ("090", "091") else date].append(s)
    print(
        "A adjacent collapsed",
        describe(np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0)[0]),
    )


def evaluate(data, inputs):
    print("\nMOVEMENT. Regular controls. Tag train held then wins actual/-17/+17 for A, |A|, |M|")
    models = {k: calibrate(k, b, s) for k, b, s in inputs}
    print("Paired wins in this order", NAMES)
    all_hits, all_stable, eligible = [], [], defaultdict(list)
    for tags, events in sorted(data.items()):
        selected = [c for c in events if c.side is not None]
        if not selected or any(models[k] is None for k in tags):
            print(*tags, "no score", len(selected))
            continue
        hit, stable, balanced = compare(tags, selected, models)
        all_hits.append(hit)
        all_stable.append(stable)
        if balanced is not None:
            eligible[tags[0][:3]].append(balanced)
    if all_hits:
        hit, stable = np.concatenate(all_hits), np.concatenate(all_stable)
        for k, name in enumerate(CHANNELS):
            print(
                "pooled",
                name,
                len(hit),
                "wins",
                *(f"{z:g}" for z in hit[:, k, :].sum(axis=0)),
                f"stable {hit[stable[:, k], k, 0].sum():g}/{stable[:, k].sum()}",
            )
    summary(eligible)

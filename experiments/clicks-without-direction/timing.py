"""T-3557. Perturb each part of the reading, keeping the original vector fit."""

import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as sc

STEPS = [k for k in range(-16, 17, 2) if k]
# One byte per correct (1) or incorrect (0) full-vector choice, tags sorted.
INTACT = "5c8ea2cf5cbe54ae58da4bf3f1bcf69efb5482b8406b63d7dfecff71d23deac1"


def variants(a, r, u, step):
    """Offset is in whole samples. Leave the unsupported edge missing."""
    yield a
    yield u
    for j in (int(s * step) for s in STEPS):
        dest, src = (
            (slice(None, -j), slice(j, None)) if j > 0 else (slice(-j, None), slice(None, j))
        )
        for x, y in ((r, u), (u, r), (a, None)):
            v = np.full_like(a, np.nan)
            v[dest] = x[src] if y is None else x[src] * y[dest]
            yield v


def local(a, times, fs):
    """Separate calculation. Build only eight samples surrounding each mark."""
    q = times * fs
    base = np.floor(q).astype(int)
    frac = (q - base)[..., None, None]
    ix = base[..., None] + np.arange(-3, 5)
    sc.require(ix.min() >= 16 * fs and ix.max() + 16 * fs < len(a), "range")

    def measure(v):
        y = v[..., :-1, :] * (1 - frac) + v[..., 1:, :] * frac
        change = y[..., 2:, :] + y[..., :-2, :] - 2 * y[..., 1:-1, :]
        x = change.reshape(len(times), 48, 15)
        norm = np.sqrt((x * x).sum(axis=-1, keepdims=True))
        return (x / np.where(norm == 0, 1, norm)).mean(axis=1)

    original = a[ix]
    size = np.linalg.norm(original, axis=3, keepdims=True)
    yield measure(original)
    yield measure(original / size)
    for k in STEPS:
        displaced = a[ix + int(k * fs)]
        ratio = np.linalg.norm(displaced, axis=3, keepdims=True) / size
        yield measure(original * ratio)
        yield measure(displaced / ratio)
        yield measure(displaced)


def compare(data, tags, delta=0):
    files, wear, times, rows = data
    (owner, side), native, _ = sc.select(tags, times, rows, wear, delta)
    pair = len(tags) == 2
    measured, checked = [], []
    for i, tag in enumerate(tags):
        fs, channels = sc.load(tag, files[tag], wear[tag], False)
        a, t = channels["A"], native[i]
        train = sc.features(np.diff(a, n=2, axis=0), t, fs, sc.SHIFTS[:3])
        if pair:
            fits = np.stack([sc.fit(train[(side != s) & (owner == i)]) for s in (0, 1)])
            w = fits[side]
        else:
            w = sc.fit(train[side == 0])[None, :]
            t = np.concatenate((t[side == 1], sc.rival(t[side == 1])))

        def project(z, weights=w):
            if not pair:
                first, second = np.split(z, 2)
                z = first - second
            return (z * weights).sum(axis=1)

        v = variants(a, channels["length"], channels["direction"], fs)
        primary = [project(sc.features(np.diff(x, n=2, axis=0), t, fs, (0,))[:, 0]) for x in v]
        measured.append(np.stack(primary, axis=1))
        checked.append(np.stack([project(x) for x in local(a, t, fs)], axis=1))

    def margin(values):
        if not pair:
            return values[0]
        return (values[0] - values[1]) * (1 - 2 * owner[:, None])

    result = margin(measured)
    repeat = margin(checked)
    sc.require(np.array_equal(np.sign(result), np.sign(repeat)), tags)
    print("verified", result.size, "max error", format(np.max(np.abs(result - repeat)), ".2g"))
    hits = sc.credit(result)
    if pair:
        return {tag: hits[owner == i] for i, tag in enumerate(tags)}
    return {tags[0]: hits}


def summary(task, choices):
    print("\n" + task)
    votes = np.vstack(list(choices.values()))
    print("blocks", len(votes), "ties", int(np.sum(votes == 0.5)))
    print(
        "intact/flat wins",
        *(votes[:, :2] == 1).sum(axis=0),
        "intact only",
        np.sum(votes[:, 0] > votes[:, 1]),
        "flat only",
        np.sum(votes[:, 1] > votes[:, 0]),
    )
    days = sc.day_means(choices)
    scores = np.stack(list(days.values()))
    by_shift = scores[:, 2:].reshape(len(days), len(STEPS), 3)
    print("shift s | displaced length, direction, both")
    for step, row in zip(STEPS, by_shift.mean(axis=0)):
        print(step, *np.round(row, 6))
    v = np.column_stack((scores[:, :2], by_shift.mean(axis=1)))
    print("date | intact, flat, displaced length, direction, both")
    for day, row in zip(days, v):
        print(day, *np.round(row, 6))
    print("mean", *v.mean(axis=0).round(8))
    gains = np.stack((v[:, 0] - v[:, 1], v[:, 0] - v[:, 2], v[:, 2] - v[:, 3]))
    lo = (gains.sum(axis=1, keepdims=True) - gains) / (len(v) - 1)
    for label, obs, drop in zip(("vs flat", "vs moved length", "larger direction loss"), gains, lo):
        print(
            label,
            "mean, omission limits, dates positive",
            f"{obs.mean():.6f} {drop.min():.6f} {drop.max():.6f}",
            sum(obs > 0),
        )
    control = v[:, 4].mean() <= 0.55
    passes = (gains.mean(axis=1) >= 0.01) & (lo.min(axis=1) > 0)
    print(
        "control",
        control,
        "timed length",
        all(passes[:2]) and (gains[1] > 0).mean() >= 0.75,
        "direction cost",
        passes[2] and (gains[2] > 0).mean() >= 0.75,
    )


def example():
    rng = np.random.default_rng(3557)
    t = (
        24
        + np.arange(96)[:, None] * 80
        + np.cumsum(np.column_stack((np.zeros(96), rng.uniform(0.35, 0.75, (96, 47)))), axis=1)
    )
    r = np.ones(76800)
    r[np.rint(t * 10).astype(int)] = 0.99
    axis = np.column_stack((r, np.zeros((len(r), 2))))
    side = np.column_stack((np.zeros_like(r), np.sqrt(1 - r * r), np.zeros_like(r)))
    first, second = axis + side, axis - side
    averaged = (first + second) / 2
    sc.require(
        all(np.allclose(np.linalg.norm(x, axis=1), 1, rtol=0, atol=1e-12) for x in (first, second)),
        "Before averaging",
    )
    sc.require(np.max(np.abs(axis - averaged)) <= 1e-12, "Same measurements")

    def decisions(arr):
        d = np.diff(np.linalg.norm(arr, axis=1, keepdims=True), n=2, axis=0)
        real = sc.features(d, t, 10, sc.SHIFTS[:3])
        w = sc.fit(real[:48])
        alt = sc.features(d, sc.rival(t[48:]), 10, sc.SHIFTS[:3])
        return sc.credit((real[48:] - alt) @ w)

    hits = decisions(axis)
    sc.require(np.array_equal(hits, decisions(averaged)), "Same choices")
    print("synthetic both histories, credit of 48 (0,-17,+17)", *hits.sum(axis=0))
    print("illustration", hits[:, 0].mean() - hits[:, 1:].mean() >= 0.10)


def main(table, folder):
    example()
    data = sc.inputs(table, folder)
    order = {}
    for tag in sc.ORDER:
        order.update(compare(data, [tag]))
    paired = {}
    for a, b, delta in sc.PAIRS:
        if a != "078a":
            paired.update(compare(data, [a, b], delta))
    all_trials = order | paired
    intact = np.concatenate([all_trials[k][:, 0] for k in sorted(all_trials)])
    sc.require(
        np.all(intact != 0.5)
        and hashlib.sha256(intact.astype("u1").tobytes()).hexdigest() == INTACT,
        "Original decisions changed",
    )
    summary("order", order)
    summary("list", paired)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

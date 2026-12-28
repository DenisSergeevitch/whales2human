"""Absolute risk on the original T-1286 windows. See plan.md for definitions."""
import argparse
import csv
import itertools
import runpy
from dataclasses import replace
from pathlib import Path

import numpy as np

clock = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-side/clock.py"))
side = clock["SCORE"]
sigmoid = side["logistic"]
step = np.log(1.5)
models = "HCFG"


def versions(tags, events):
    """Rebuild all known flags on each recorder once, before making windows."""
    dropped = tags.copy()
    for ms in (0, -1000, 1000):
        fixed = tags.copy()
        for key, starts in events.items():
            tag = tags[key]
            fixed[key] = clock["rebin"](tag, [t + ms for _, t in starts])
            if ms:
                continue
            restored = (tag.mark == 0) & (fixed[key].mark == 1)
            assert restored.sum() == {"244a": 140, "255b": 117}.get(key, 0)
            assert not np.any((tag.mark == 1) & (fixed[key].mark == 0))
            if restored.any():
                base = tag.base.copy()
                edges = np.diff(np.r_[False, ~(tag.z < 15), False].astype(int))
                dives = 0
                for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
                    if restored[a:b].sum() >= 5:
                        base[a:b] = False
                        dives += 1
                print(key, "restored", restored.sum(), "affected dives", dives)
                assert dives == 6  # five fully lost and one partly lost per tag
                dropped[key] = replace(tag, base=base)
        yield f"events {ms:+d} ms", fixed, 0
        if not ms:
            for shift in (-15, 15):
                yield f"right {shift:+d} s", fixed, shift
    yield "original", tags, 0
    yield "dropped", dropped, 0


def loss(z, y):
    return np.logaddexp(0., z * (1 - 2*y))


def shift_control(indices, features, x, y, f):
    # A cycle through every offset gives each position the group's whole
    # distribution. Keep each row's q, C and target fixed, move only X_A.
    run = np.cumsum(np.r_[0, np.diff(indices) != 1])
    rate = np.empty_like(f)
    for b in (0, 1):
        groups = np.column_stack([run, x[:, b], features[:, b, 14]])
        _, ids = np.unique(groups, axis=0, return_inverse=True)
        rate[:, b] = (np.bincount(ids, weights=x[:, 1-b]) / np.bincount(ids))[ids]
    z0 = f - step*x[:, ::-1]
    z1 = z0 + step
    shifted = (1-rate)*loss(z0, y) + rate*loss(z1, y)
    p = (1-rate)*sigmoid(z0) + rate*sigmoid(z1)
    mixed = -np.log(np.where(y, p, 1-p))
    assert np.all(shifted >= mixed - 1e-12)
    return shifted, mixed, (rate > 0) & (rate < 1)


def fmt(values):
    return " ".join(f"{v:+.7f}" for v in values)


def evaluate(group, names, tags, train, shift, primary, writer):
    records = side["windows"](tags, names, shift)
    i, rows, features, x, y, pre, gap = map(np.asarray, zip(*records))
    x, y = x.astype(int), y.astype(int)
    h, c, f, _ = side["forecast"](train, names, records)[0]
    g = f + step*(1-x.sum(axis=1, keepdims=True))
    np.testing.assert_allclose(g[:, 0]-g[:, 1], f[:, 0]-f[:, 1], atol=1e-12, rtol=0)
    z = np.stack([h, c, f, g])
    losses = loss(z, y)
    savings = losses[[0, 1, 3]] - losses[2]
    swapped = loss(g, y[:, ::-1]) - loss(f, y[:, ::-1])
    np.testing.assert_allclose(swapped.sum(axis=1), savings[2].sum(axis=1), atol=1e-12, rtol=0)
    shifted, mixed, movable = shift_control(i, features, x, y, f)
    gains = np.r_[savings.mean(axis=(1, 2)), (shifted-losses[2]).mean(),
                  (shifted-mixed).mean(), (mixed-losses[2]).mean()]
    n = x.sum(axis=1)
    support = all(0 < col.sum() < len(col) for col in y.T) and (n == 0).any() and (n == 2).any()
    print(group, len(records), "windows, H-F C-F G-F shift-F shift-mix mix-F", fmt(gains))
    if primary:
        singles = y.sum(axis=1) == 1
        conditional = loss(z[:, singles, 0]-z[:, singles, 1], y[singles, 0])
        print(" singles", singles.sum(), "side H C F G", fmt(conditional.mean(axis=1)))
        for count in (0, 1, 2):
            use = n == count
            print(" cue sum", count, "windows", use.sum(), "G-F contribution",
                  fmt([savings[2, use].sum()/y.size]))
        for b, name in enumerate(names):
            print(" recipient", name, "starts", y[:, b].sum(), "loss H C F G",
                  fmt(losses[:, :, b].mean(axis=1)), "misses",
                  *((z[:, :, b] >= 0) != y[:, b]).sum(axis=1), "movable", movable[:, b].sum())
            # k-4 ends strictly before the partner's k-2 cue on these staggered clocks.
            assert np.all(features[:, b, -1] != 0)
            for flag in (0, 1):
                use = x[:, 1-b] == flag
                print("  partner", flag, "B at -4 -1 0", *(
                    f"{int(np.nansum(a[use, b]))}/{np.isfinite(a[use, b]).sum()}" for a in (pre, gap, y)))
        if writer:
            for k, pair in enumerate(rows):
                writer.writerow([group, *pair, *x[k], *y[k], *sigmoid(z[:, k]).ravel(), *shifted[k]])
    return gains, support, losses.mean(axis=(1, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", type=Path, help="Write individual forecasts outside the repository")
    args = parser.parse_args()
    tags = side["parent"]["source"]["read"](args.folder, False)
    starts = clock["read_starts"](args.folder / "experiment_clean.RData")
    train = side["design"]([(p, side["windows"](tags, p)) for p in side["EARLY"].values()])
    print("Training recipient minutes", len(train))
    out = args.details.open("w", encoding="utf-8", newline="") if args.details else None
    try:
        writer = csv.writer(out) if out else None
        if writer:
            writer.writerow(["group", "left", "right", "xL", "xR", "yL", "yR",
                             *(f"{m}_{b}" for m in [*models, "shift"] for b in "LR")])
        for v, (label, data, shift) in enumerate(versions(tags, starts)):
            print("\n", label)
            results = [evaluate(k, p, data, train, shift, v == 0, writer)
                       for k, p in side["LATE"].items()]
            gains, supported, losses = map(np.asarray, zip(*results))
            mean = gains.mean(axis=0)
            print("Equal pairs H C F G", fmt(losses.mean(axis=0)), "gains", fmt(mean))
            if v:
                continue
            omit = (gains.sum(axis=0)-gains)/3
            for pair, values in zip(side["LATE"], omit):
                print("omit", pair, fmt(values))
            draws = np.mean(list(itertools.product(gains, repeat=4)), axis=1)
            for q in (.025, .975):
                print("resample", q, fmt(np.quantile(draws, q, axis=0)))
            wins = (gains[:, :3] > 0).all(axis=1).sum()
            if not supported.all():
                verdict = "INCONCLUSIVE on support"
            elif min(mean[:3]) < .002 or wins < 3:
                verdict = "RETIRE"
            elif (omit[:, :3] > 0).all() and (gains[0, :4] > 0).all() and mean[3] > 0:
                verdict = "CANDIDATE on reused pairs"
            else:
                verdict = "INCONCLUSIVE on controls"
            print("Joint wins", wins, "of 4.", verdict)
    finally:
        if out:
            out.close()


if __name__ == "__main__":
    main()

"""T-2575. Predict changes in projected drift from the two released forecast tables.

python3 -I experiments/sideways-reversal/score.py CORRECTED_DIRECTORY [--misses] [--challenge]
See plan.md for the protocol. Only NumPy is required.
"""
import argparse
import csv
import hashlib
from datetime import date, datetime
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEASONS = (1, 2, 3)
ECHO_SHA = "b0cff817e1028bb2ba504386e93e1adad5fc7a368b7c3ad1af2d8f151830877a"
HASHES = {
    "season": ("9a90e3dc78a134748a40a9ef3e5cd25016cc86c50685350acfd10a9b9d0f5b80",
               "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa"),
    "later": ("a238a7747636e27d14cb66abcebf91c1c350020c5eae53505e62d53e1f5c1835",
              "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b"),
}


def load(directory, original=False):
    rows, locations, dates = [], [], {}
    for name, hashes in HASHES.items():
        path = directory / f"{name}-forecasts.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[int(original)]:
            raise ValueError(f"Unexpected SHA-256 for {name} (original={original})")
        with path.open(newline="") as f:
            reader = csv.reader(f)
            next(reader)
            for i, (file, station, *values) in enumerate(reader, 1):
                day = int(station[-8:])
                dates[day] = 1 if name == "season" else (2 if day < 20200101 else 3)
                rows.append([float(v or "nan") for v in values])
                locations.append((name, i, file, day))

    # Group before checking response availability. Never split sites on one date.
    first, previous = {}, None
    for day in sorted(dates):
        d = date.fromisoformat(str(day))
        if previous is None or dates[day] != dates[start] or (d - previous).days > 3:
            start = day
        first[day], previous = start, d
    raw = np.array(rows)
    day = np.array([loc[-1] for loc in locations])
    season = np.array([dates[d] for d in day])
    block = np.array([first[d] for d in day])
    good = np.isfinite(raw).all(axis=1) & (raw[:, 2] != 0) & (raw[:, 4] != 0)
    print("Original" if original else "Corrected", "rows, excluded, recordings, dates, blocks:",
          len(rows), (~good).sum(), len({r[2] for r in locations}), len(dates), len(set(first.values())))
    return raw[good], season[good], block[good], [loc for loc, keep in zip(locations, good) if keep]


def features(raw):
    _, last, mean, older, _, pool, nx, ny, ax, ay = raw.T
    s = np.sign(mean)
    own = np.column_stack((abs(mean), s * last, s * last < 0))
    group = np.column_stack((s * older, s * pool, -s * (nx * ax + ny * ay), -s * (ny * ax - nx * ay)))
    return np.clip(np.column_stack((own, group)), -2.5, 2.5)


def fit(x, y, blocks, train, continuous=False):
    """Fit on train only. Return predictions at all x and the last standardized slope."""
    _, index, counts = np.unique(blocks[train], return_inverse=True, return_counts=True)
    w = 1.0 / counts[index]
    centered = x - np.average(x[train], weights=w, axis=0)
    sd = np.sqrt(np.average(centered[train] ** 2, weights=w, axis=0))
    design = np.column_stack((np.ones(len(x)), centered / np.where(sd <= 1e-12, 1, sd)))
    a, target = design[train], y[train]
    penalty = np.eye(a.shape[1])
    penalty[0, 0] = 0
    beta = np.zeros(len(penalty))
    for _ in range(60):
        z = a @ beta
        mu = z if continuous else np.exp(-np.logaddexp(0, -z))
        curvature = w if continuous else w * mu * (1 - mu)
        gradient = a.T @ (w * (mu - target)) + penalty @ beta
        if abs(gradient).max() < 1e-11:
            eta = design @ beta
            return (eta if continuous else np.exp(-np.logaddexp(0, -eta))), beta[-1]
        beta -= np.linalg.solve(a.T @ (curvature[:, None] * a) + penalty, gradient)
    raise ArithmeticError("fit did not converge")


def predict(x, y, season, block):
    p, slopes = np.empty(len(x)), []
    for held in SEASONS:
        test = season == held
        prob, slope = fit(x, y, block, ~test)
        p[test] = prob[test]
        slopes.append(slope)
    return p, np.array(slopes)


def calibrated(x, speed, y, season, block):
    """Cross-fit a continuous forecast inside each training fold before calibration."""
    result = np.empty((len(x), 2))
    for held in SEASONS:
        train = season != held
        v, _ = fit(x[:, :6], speed, block, train, continuous=True)
        for b in np.unique(block[train]):
            pred, _ = fit(x[:, :6], speed, block, train & (block != b), continuous=True)
            v[block == b] = pred[block == b]
        design = np.column_stack((v, x[:, 0], x[:, 5]))
        for i in (0, 1):
            probs, _ = fit(design[:, :2+i], y, block, train)
            result[~train, i] = probs[~train]
    return result.T


def means(values, block):
    return np.array([values[block == b].mean(axis=0) for b in np.unique(block)])


def compare(label, y, p, q, season, block):
    errors = (np.column_stack((p, q)) - y[:, None]) ** 2
    base, extra = means(errors, block).mean(axis=0)
    delta = errors[:, 0] - errors[:, 1]
    by_season = [means(delta[season == k], block[season == k]) for k in SEASONS]
    print(f"{label:18} {len(y):4d} {len(set(block)):2d} {y.sum():3d}  {base:.7f} {extra:.7f} "
          f"{base-extra:+.7f}", *(f"{d.mean():+.7f}" if len(d) else "NA" for d in by_season))
    return delta, by_season


def primary(x, y, season, block):
    pool = x[:, [0, 1, 2, 4]]
    p, _ = predict(pool, y, season, block)
    q, slopes = predict(np.column_stack((pool, x[:, 5])), y, season, block)
    return p, q, slopes


def omissions(x, y, season, block):
    gains = {}
    for b in np.unique(block):
        keep = block != b
        p, q, _ = primary(x[keep], y[keep], season[keep], block[keep])
        gains[b] = means((p - y[keep])**2 - (q - y[keep])**2, block[keep]).mean()
    return gains


def interval(parts):
    rng = np.random.default_rng(2569)
    draws = [d[rng.integers(len(d), size=(10000, len(d)))] for d in parts]
    return np.quantile(np.column_stack(draws).mean(axis=1), [0.025, 0.975])


def counts(y, p):
    positive = p >= 0.5
    return np.bincount(2 * y + positive, minlength=4).tolist()  # TN FP FN TP


def challenge(directory, locations, x, y, season, block, p, q):
    """Post-score diagnostics only. See challenge.md for their timing."""
    print("Unadjusted reversals/rows by season then overall")
    for label, m in (("opposed", x[:, 5] > 0), ("aligned", x[:, 5] < 0), ("zero", x[:, 5] == 0)):
        print(label, *(f"{y[g].sum()}/{g.sum()}" for g in [m & (season == k) for k in SEASONS] + [m]))
    print("Post-score controls")
    for label, extra in (("duplicate pooled", 4), ("older with pooled", 3)):
        control, _ = predict(x[:, [0, 1, 2, 4, extra]], y, season, block)
        compare(label, y, p, control, season, block)

    gains = {}
    for pair in combinations(np.unique(block).tolist(), 2):
        keep = ~np.isin(block, pair)
        a, b, _ = primary(x[keep], y[keep], season[keep], block[keep])
        gains[pair] = means((y[keep] - a)**2 - (y[keep] - b)**2, block[keep]).mean()
    print("nonpositive pair deletions", sum(v <= 0 for v in gains.values()), "of", len(gains))
    for pick in (min, max):
        pair = pick(gains, key=gains.get)
        print("omitted", pair, "gain", gains[pair])

    # Outcome-selected stress identified in review. This is not a test of significance.
    keep = ~np.isin(block, [20180410, 20200126, 20200317])
    gains_by_block = means((p - y)**2 - (q - y)**2, block)
    print("share from three largest gains", np.sort(gains_by_block)[-3:].sum() / gains_by_block.sum())
    compare("omit three", y[keep], p[keep], q[keep], season[keep], block[keep])
    a, b, _ = primary(x[keep], y[keep], season[keep], block[keep])
    compare("refit", y[keep], a, b, season[keep], block[keep])

    path = directory / "echo-tracks.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != ECHO_SHA:
        raise ValueError("Unexpected echo table SHA-256")
    files, poor = {}, set()
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            name = row["recording"]
            start = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")
            files[name] = (row["deployment"][:3], start)
            if int(row["fitting"]) < 15:
                poor.add(name)
    names = [file.removesuffix(".flac") for _, _, file, _ in locations]
    if not set(names) <= files.keys():
        raise ValueError("Unmatched recording")
    current = np.array([name not in poor for name in names])
    clean = {name for name in set(names) if all(
        site != files[name][0] or not 0 < (files[name][1] - start).total_seconds() <= 5400
        for site, start in (files[bad] for bad in poor))}
    both = current & np.isin(names, list(clean))
    for label, keep in (("file", current), ("file and history", both)):
        subsets = [keep & (season == k) for k in SEASONS]
        print(label, "recordings", len(set(np.array(names)[keep])), "rows/events/blocks by season",
              [(int(m.sum()), int(y[m].sum()), len(set(block[m]))) for m in subsets])
        compare(label, y[keep], p[keep], q[keep], season[keep], block[keep])
        if all(len(set(block[m])) >= 2 and len(set(y[m])) == 2 for m in subsets):
            a, b, _ = primary(x[keep], y[keep], season[keep], block[keep])
            compare("refit", y[keep], a, b, season[keep], block[keep])


def run(data, original=False, misses=False, post=False):
    raw, season, block, locations = load(data, original)
    x = features(raw)
    flipped = raw.copy()
    flipped[:, 4] *= -1
    np.testing.assert_array_equal(features(flipped), x)
    speed = np.sign(raw[:, 2]) * np.clip(raw[:, 4], -2.5, 2.5)
    y = (speed < 0).astype(int)
    p, q, slopes = primary(x, y, season, block)
    print("comparison          rows B   Y      base     added      gain    season1    season2    season3")
    delta, parts = compare("pooled", y, p, q, season, block)
    print("standardized slopes", slopes, "fixed-fit interval", interval(parts))
    if original:
        return

    support = True
    for k in SEASONS:
        ix = season == k
        n = len(set(block[ix]))
        print("season", k, "rows/events/blocks", ix.sum(), y[ix].sum(), n,
              "TN FP FN TP", counts(y[ix], p[ix]), "->", counts(y[ix], q[ix]))
        support &= n >= 8 and min(y[ix].sum(), ix.sum() - y[ix].sum()) >= 20
    print("overall TN FP FN TP", counts(y, p), "->", counts(y, q))
    for label, base in (("own", x[:, :3]), ("older", x[:, :4])):
        u, _ = predict(base, y, season, block)
        v, _ = predict(np.column_stack((base, x[:, 5])), y, season, block)
        compare(label, y, u, v, season, block)
    control, _ = predict(x[:, [0, 1, 2, 4, 6]], y, season, block)
    rotated, _ = compare("rotated", y, p, control, season, block)
    calibration = calibrated(x, speed, y, season, block)
    compare("speed calibration", y, *calibration, season, block)
    if post:
        # If a held-out response entered either stage, changing it could alter that forecast.
        for k in SEASONS:
            test = season == k
            changed = np.where(test, -speed, speed)
            labels = (changed < 0).astype(int)
            a, b, _ = primary(x, labels, season, block)
            other = calibrated(x, changed, labels, season, block)
            for u, v in zip((p, q, *calibration), (a, b, *other)):
                np.testing.assert_array_equal(u[test], v[test])
    stable = x[:, 1] > 0
    strong = stable & (x[:, 0] >= .25) & (x[:, 1] >= .25)
    for name, keep in (("stable", stable), ("strong past", strong),
                       ("strong past+next", strong & (abs(speed) >= .25))):
        compare(name, y[keep], p[keep], q[keep], season[keep], block[keep])
    print("row weighted errors", np.mean((p-y)**2), np.mean((q-y)**2),
          "gain", delta.mean(), "by season", [float(delta[season == k].mean()) for k in SEASONS])

    dropped = omissions(x, y, season, block)
    print("block     rows   Y      base     added      gain   refit gain without block")
    for b, without in dropped.items():
        m = block == b
        print(f"{b} {m.sum():5d} {y[m].sum():3d} {np.mean((y[m]-p[m])**2):.7f} "
              f"{np.mean((y[m]-q[m])**2):.7f} {delta[m].mean():+.7f} {without:+.7f}")
    print("blocks improved", sum(d > 0 for d in means(delta, block)), "of", len(dropped))
    print("extremes: table row file day second prior opposition next Y base added gain")
    for i in (delta.argmax(), delta.argmin()):
        print(*locations[i], int(raw[i, 0]), raw[i, 2], x[i, 5], raw[i, 4], y[i], p[i], q[i], delta[i])
    if misses:
        print("all errors at 0.5: table row file day second Y base added")
        for i in np.flatnonzero(((p >= .5) != y) | ((q >= .5) != y)):
            print(*locations[i], int(raw[i, 0]), y[i], p[i], q[i])
    gain = means(delta, block).mean()
    passes = (gain >= .002 and min(d.mean() for d in parts) > 0 and min(slopes) > 0
              and min(dropped.values()) > 0 and gain > means(rotated, block).mean())
    print("inconclusive" if not support else "candidate" if passes else "retire")
    if post:
        challenge(data, locations, x, y, season, block, p, q)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corrected", type=Path)
    parser.add_argument("--misses", action="store_true")
    parser.add_argument("--challenge", action="store_true")
    args = parser.parse_args()
    run(args.corrected, misses=args.misses, post=args.challenge)
    run(HERE.parent / "adeon", original=True)

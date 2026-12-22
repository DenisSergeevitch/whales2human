"""T-1259. Forecast seconds of buzzing on B after a clear minute."""
import argparse
import hashlib
import itertools
import warnings
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
FIELDS = ["depth_first", "pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]
GROUPS = {"199": "abc", "182": "ab", "186": "ab"}
MINUTE = 600  # tenths of a second


@dataclass
class Tag:
    t: np.ndarray
    row: np.ndarray
    base: np.ndarray
    valid: np.ndarray
    run: np.ndarray
    x: np.ndarray


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S148M manuscript data")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(path)["mtab"]
    tags = {}
    for group, letters in GROUPS.items():
        for letter in letters:
            key = group + letter
            name = ("sw05_" if group == "199" else "sw17_") + key
            h = m[m.Tag_ID == name].sort_values("Start_UTC")
            raw = h.Start_UTC.to_numpy(float) * 10
            t = np.rint(raw).astype(np.int64)
            assert np.max(abs(raw - t)) < .001 and (np.diff(t) == MINUTE).all()
            x = h[FIELDS].to_numpy(float, na_value=np.nan)
            times = x[np.isfinite(x[:, 4:]).all(axis=1), 4:]
            assert times.min() >= 0 and times.sum(1).max() <= 60.000001
            base = (h.Session == "Baseline").fillna(False).to_numpy(bool)
            valid = base & np.isfinite(x).all(axis=1)
            band = np.where(base & np.isfinite(x[:, 0]), x[:, 0] >= 20, -1)
            run = np.cumsum(np.r_[True, np.diff(band) != 0])
            tags[key] = Tag(t, h.index.to_numpy(int), base, valid, run, x)
            stamps = pd.to_datetime(t[[0, -1]] * 100, unit="ms", utc=True)
            print("view", key, len(t), "baseline", base.sum(), *stamps)
    return tags


def features(prior, depth, source):
    """B's five completed rows, first depth and A's five completed rows."""
    step = depth - prior[-1, 0]
    last = source[-1]
    change = last[0] - source[-2, 0]
    return np.r_[depth, step, depth - prior[0, 0], abs(step),
                 prior[-1, 1:], prior[:, 1:].mean(0),  # first 14 are H
                 last[0], change, last[0] - source[0, 0], abs(change),
                 abs(last[0] - depth), source[:-1, 1:].mean(0), last[1:4]]


def build(tags, group, shift):
    counts, follow, rows = Counter(), Counter(), []
    for aa, bb in itertools.permutations(GROUPS[group], 2):
        a, b = tags[group + aa], tags[group + bb]
        at = a.t + 10 * shift * ((aa == "a") - (bb == "a"))
        ix = np.searchsorted(at, b.t - 900, side="right") - 1
        for i, (t, j) in enumerate(zip(b.t, ix)):
            depth = b.x[i, 0]
            if i < 5 or not b.valid[i-5:i].all() or not np.isfinite(depth):
                counts["B history/depth"] += 1
            elif depth < 20:
                counts["shallow"] += 1
            elif b.x[i-1, 3] != 0 or b.x[i-1, 4] != 0:
                counts["B active"] += 1
            elif j < 4 or t - at[j] >= 1500 or not a.valid[j-4:j+1].all():
                counts["A coverage"] += 1
            else:
                x = features(b.x[i-5:i], depth, a.x[j-4:j+1])
                seconds = a.x[j, 4]
                status = ("mask" if not b.base[i] else
                          "missing" if not np.isfinite(b.x[i, 4]) else "scored")
                follow[int(seconds > 0), status] += 1
                counts[status] += 1
                if status != "scored":
                    continue
                pre = np.searchsorted(b.t, at[j] - MINUTE, side="right") - 1
                assert i-5 <= pre < i and 900 <= t - at[j] < 1500
                rows.append(dict(group=group, shift=shift, a=group+aa, b=group+bb,
                                 ar=a.row[j], br=b.row[i], lag=(t-at[j]-MINUTE)/10,
                                 block=t//6000, run=a.run[j], starts=a.x[j, 3],
                                 pre=b.x[pre, 4], seconds=seconds, y=b.x[i, 4], x=x))
    d = pd.DataFrame(rows)
    print("gate", group, shift, counts.total(), dict(counts), "follow", dict(follow),
          "unique B", d.br.nunique())
    return d


def fit(train, n, target):
    w = 1 / train.groupby("br").br.transform("size").to_numpy()
    x, y = np.stack(train.x)[:, :n], train[target].to_numpy()
    mu = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - mu)**2, axis=0, weights=w))
    use = np.ptp(x, axis=0) != 0

    def scale(v):
        return (v[:, :n][:, use] - mu[use]) / sd[use]

    z = scale(x)
    intercept = np.average(y, weights=w)
    beta = np.linalg.solve((z.T * w) @ z + 20*np.eye(z.shape[1]),
                           z.T @ (w * (y - intercept)))
    return lambda v: np.clip(intercept + scale(v) @ beta, 0, 60)


def predict(d, models):
    x = np.stack(d.pop("x"))
    for key, model in models.items():
        d[key] = model(x)
    d["r"] = d.seconds - d.expected
    d["cue"] = (d.c + .1*d.r).clip(0, 60)
    d["opposite"] = (d.c - .1*d.r).clip(0, 60)
    d["saving"] = (d.y-d.c)**2 - (d.y-d.cue)**2
    return d


def future_test(tags, d):
    # Rebuild every feature vector with all later activity fields overwritten.
    for row in d.itertuples():
        a, b = tags[row.a], tags[row.b]
        i, j = np.searchsorted(b.row, row.br), np.searchsorted(a.row, row.ar)
        assert (a.row[j], b.row[i]) == (row.ar, row.br)
        ax, bx = a.x.copy(), b.x.copy()
        ax[j+1:, 1:] = -123
        bx[i:, 1:] = -456
        x = features(bx[i-5:i], bx[i, 0], ax[j-4:j+1])
        np.testing.assert_array_equal(row.x, x)
        assert ax[j, 4] == row.seconds


def best_weight(d, w):
    """Within each open interval the unclipped rows stay fixed."""
    c, r, y = d.c.to_numpy(), d.r.to_numpy(), d.y.to_numpy()
    nz = r != 0
    cuts = np.r_[-c[nz]/r[nz], (60-c[nz])/r[nz], 0, 1]
    cuts = np.unique(cuts[(cuts >= 0) & (cuts <= 1)])
    choices = list(cuts)
    for lo, hi in zip(cuts, cuts[1:]):
        mid = c + ((lo+hi)/2)*r
        weights = w * (mid > 0) * (mid < 60)
        denom = weights @ (r*r)
        if denom:
            choices.append(np.clip((weights*r) @ (y-c) / denom, lo, hi))
    return min((w @ ((np.clip(c+k*r, 0, 60)-y)**2), k) for k in choices)


def weights(d):
    return 1 / (d.a.nunique() * d.groupby("a").a.transform("size").to_numpy())


def rotate(d, w):
    rng = np.random.default_rng(216)
    losses, movable = np.zeros(999), 0
    for _, cell in d.groupby(["a", "run", "starts"]):
        r = cell.r.to_numpy()
        if np.ptp(r) > 0:
            movable += len(cell)
        k = rng.integers(len(cell), size=(999, 1))
        rotated = r[(np.arange(len(cell))-k) % len(cell)]
        p = np.clip(cell.c.to_numpy() + .1*rotated, 0, 60)
        losses += ((p-cell.y.to_numpy())**2) @ w[cell.index]
    actual = w @ ((d.cue-d.y).to_numpy()**2)
    return movable, losses.mean(), int((losses <= actual + 1e-10).sum())


def summarize(d):
    w = weights(d)
    cols = ["h", "c", "cue", "opposite"]
    err = d[cols].sub(d.y, axis=0)**2
    mse = w @ err.to_numpy()
    print("MSE H C cue opposite", d.group[0], d["shift"][0], len(d), (d.y > 0).sum(),
          *mse, "saved", w @ d.saving)
    if d["shift"][0]:
        return mse[2] < mse[1]
    for name, cell in d.groupby("a"):
        print("A", name, len(cell), (cell.y > 0).sum(), cell.lag.unique(),
              *err.loc[cell.index].mean().values, "wins/ties/losses",
              (cell.saving > 0).sum(), (cell.saving == 0).sum(), (cell.saving < 0).sum())
    for sign, cell in d.groupby(np.sign(d.r)):
        print("sign", sign, len(cell), "pre/post", cell.pre.mean(), cell.y.mean())
    print("examples", d.loc[[d.saving.idxmin(), d.saving.idxmax()]].to_string(index=False))
    drop = []
    for k in d.block.unique():
        remaining = d[d.block != k]
        if remaining.a.nunique() == 2:
            drop.append(remaining.groupby("a").saving.mean().mean())
    movable, null, beats = rotate(d, w)
    best, k = best_weight(d, w)
    print("blocks", len(drop), min(drop), max(drop), "rotate movable/mean/as good",
          movable, null, beats, "best MSE/weight", best, k)
    support = d.groupby("a").size().min() >= 30 and (d.y > 0).sum() >= 10
    primary = mse[2] <= .99 * min(mse[:2])
    controls = mse[2] < mse[3] and min(drop) > 0 and movable >= 20 and beats < .05*999
    return mse, support, primary, controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    tags = read(args.source)
    train = build(tags, "199", 0)
    models = {"h": fit(train, 14, "y"), "c": fit(train, 27, "y"),
              "expected": fit(train, 27, "seconds")}
    tables, results, clocks = [], [], []
    for group in ("182", "186"):
        for shift in (0, -15, 15):
            d = build(tags, group, shift)
            future_test(tags, d)
            tables.append(predict(d, models))
            if shift == 0:
                nominal = d.set_index("br").ar
                results.append(summarize(d))
            else:
                changed = nominal.to_frame().join(d.set_index("br").ar.rename("alt"), how="outer")
                common = changed.dropna()
                print("changed A / lost B / new B", (common.ar != common.alt).sum(),
                      changed.alt.isna().sum(), changed.ar.isna().sum())
                clocks.append(summarize(d))
    scores, support, primary, controls = zip(*results)
    print("equal dates", np.mean(scores, axis=0), "future tests", sum(map(len, tables)))
    print("INCONCLUSIVE coverage" if not all(support) else "RETIRE" if not all(primary)
          else "CANDIDATE" if all(controls) and all(clocks) else "INCONCLUSIVE controls")
    pd.concat(tables).to_csv(args.rows, index=False)


if __name__ == "__main__":
    main()

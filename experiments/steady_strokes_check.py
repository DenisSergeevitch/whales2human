"""Rebuild the planned nominal stroke-range transfer from A's minute starts."""

import argparse
import hashlib
from bisect import bisect_left
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


def read_table(path, digest, fields):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    release = rdata.read_rda(path)
    table = release["mtab"][fields].copy()
    table.columns = ["tag", "time", "z", "n", "buzz"]
    table["ok"] = release.get("fitBool_baseline", True)
    return table


def tag_arrays(table, tag, stop):
    part = table.loc[table.tag == tag].sort_values("time")
    times = part.time.to_numpy()
    if not len(times) or not (np.diff(times) == 60).all():
        raise ValueError(f"Broken minute grid on {tag}")
    # Invalid coverage disqualifies a whole bin. Missing individual measurements
    # disqualify only windows which use those measurements.
    values = part[["z", "n", "buzz"]].to_numpy(dtype=float, copy=True)
    values[~part.ok.to_numpy(dtype=bool) | (times + 60 > stop)] = np.nan
    return times, part.index.to_numpy(), values


def history(window, hide_last):
    depth, strokes, starts = window.T
    flags = starts[:-1] if hide_last else starts
    return [*depth, *np.diff(depth), *strokes, np.ptp(strokes), *(flags > 0)]


def rebuild(table, prefix, suffixes, cutoff=None):
    stop = datetime.fromisoformat(cutoff).timestamp() if cutoff else np.inf
    tags = {s: tag_arrays(table, prefix + s, stop) for s in suffixes}
    for a, b in zip(suffixes, suffixes[1:] + suffixes[:1]):
        ta, ra, va = tags[a]
        tb, rb, vb = tags[b]
        for j in range(4, len(ta)):
            prior_a = va[j-4:j+1]
            if not np.isfinite(prior_a).all() or np.any(prior_a[2:4, 2] != 0):
                continue
            # One B boundary at most in [A start + 90, A start + 150).
            i = bisect_left(tb, ta[j] + 90)
            if i < 5 or i + 3 > len(tb) or tb[i] >= ta[j] + 150:
                continue
            prior_b, z, counts = vb[i-5:i], vb[i, 0], vb[i:i+3, 1]
            if not (z >= 100 and np.isfinite(prior_b).all() and np.isfinite(counts).all()):
                continue
            own = history(prior_b, False) + [z, z - prior_b[-1, 0]]
            extra = history(prior_a, True) + [abs(z - va[j, 0]), tb[i] - ta[j] - 60]
            yield dict(group=suffixes[0][:3], a=a, ar=ra[j], b=b, br=rb[i],
                       x=int(va[j, 2] > 0), y=max(counts) - min(counts), own=own, extra=extra)


def design(rows):
    return np.stack([r.own + r.extra + [r.x] for r in rows.itertuples()])


def refit(train, test):
    x, t = design(train), design(test)
    for model, width in [("H", len(train.own[0])), ("C", x.shape[1]-1), ("F", x.shape[1])]:
        data = x[:, :width]
        center, scale = data.mean(axis=0), data.std(axis=0)
        scale[scale == 0] = 1
        # Centering removes the free intercept. Penalize only standardized slopes.
        augmented = np.vstack([(data - center) / scale, np.sqrt(20) * np.eye(width)])
        target = np.r_[train.y - train.y.mean(), np.zeros(width)]
        beta = np.linalg.lstsq(augmented, target, rcond=None)[0] / scale
        test[model] = train.y.mean() + (t[:, :width] - center) @ beta
        if model == "F":
            print("F start coefficient", beta[-1])


def compare(test, path):
    keys = ["group", "a", "ar", "b", "br"]
    supplied = pd.read_csv(path, dtype={"group": str})
    left = test.set_index(keys, verify_integrity=True).sort_index()
    right = supplied.set_index(keys, verify_integrity=True).sort_index()
    pd.testing.assert_index_equal(left.index, right.index, exact=False)
    np.testing.assert_array_equal(left[["x", "y"]], right[["x", "y"]])
    models = ["H", "C", "F"]
    error = (left[models] - right[models]).abs().to_numpy().max()
    print("matched", len(left), "rows, max forecast discrepancy", error)
    np.testing.assert_allclose(error, 0, atol=1e-8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    fit = read_table(args.data / "Supplementary_data.Rdata",
                     "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
                     ["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"])
    check = read_table(args.data / "Manuscript_mtab_etab.Rd",
                       "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
                       ["Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"])
    pairs = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]
    train = pd.DataFrame([case for tags in pairs for case in rebuild(fit, "sw19_", tags)])
    print("fit cases and marked minutes", len(train), train.x.sum())
    np.testing.assert_array_equal([len(train), train.x.sum()], [1482, 120])
    test = pd.DataFrame([
        *rebuild(check, "sw05_", ("199a", "199b", "199c")),
        *rebuild(check, "sw17_", ("182a", "182b"), "2017-07-01T22:18Z"),
        *rebuild(check, "sw17_", ("186a", "186b"), "2017-07-06T04:12Z"),
    ])
    refit(train, test)
    if args.cases:
        compare(test, args.cases)
    errors = test[["H", "C", "F"]].sub(test.y, axis=0)
    losses = (errors ** 2).groupby(test.group).mean()
    print(test.groupby("group").x.agg(["size", "sum"]).join(losses).to_string(float_format="%.10f"))
    print("equal-block MSE", losses.mean().to_dict())
    print("equal-block C minus F", (losses.C - losses.F).mean())


if __name__ == "__main__":
    main()

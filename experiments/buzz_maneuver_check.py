"""Check the buzz maneuver case CSV against an independent source recount."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


FIT = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"),
       "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
TEST = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"),
        "17-186": ("186a", "186b")}
STOP = {"17-182": "2017-07-01 22:18", "17-186": "2017-07-06 04:12"}
KEY = ["group", "A", "B", "ar", "br"]


def read_release(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    return rdata.read_rda(path)


def read_minutes(folder, fit):
    if fit:
        release = read_release(folder / "Supplementary_data.Rdata",
                               "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
        fields = ["datetime", "depth_first", "fluken", "BUZZ_pres"]
        id_field = "ind"
    else:
        path = folder / "Manuscript_mtab_etab.Rd"
        release = read_release(path, "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
        fields = ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
        id_field = "Tag_ID"
    table = release["mtab"]
    use = np.asarray(release["fitBool_baseline"], dtype=bool) if fit else np.ones(len(table), dtype=bool)
    return table, use, id_field, fields


def features(depth, strokes):
    changes = np.diff(depth)
    last = changes[-1]
    return [depth[-1], last, abs(last), np.sign(last), changes[-2], depth[-1] - depth[0],
            strokes[-1], strokes.mean()]


def totals(depth, strokes):
    return strokes.sum(), abs(np.diff(depth)).sum()


def maneuver(before, after):
    return int(after[0] > before[0] and after[1] < before[1])


def reconstruct(folder, fit):
    table, uses, id_field, fields = read_minutes(folder, fit)
    records = []
    excluded = Counter()
    for group, names in (FIT if fit else TEST).items():
        tags = {}
        for name in names:
            selected = (table[id_field] == f"sw{group[:2]}_{name}").to_numpy(dtype=bool)
            minutes = table.loc[selected, fields]
            time, z, s, buzz = minutes.to_numpy(dtype=float, na_value=np.nan).T
            if len(time) < 6 or not (np.diff(time) == 60).all():
                raise ValueError(f"Unexpected minute grid on {name}")
            use = uses[selected]
            if group in STOP:
                use = use & (time <= pd.Timestamp(STOP[group], tz="UTC").timestamp())
            starts = np.where(np.isfinite(buzz), buzz > 0, np.nan)
            tags[name] = time, z, s, starts, use, minutes.index.to_numpy(dtype=np.int64)

        for a, b in zip(names, names[1:] + names[:1]):
            at, az, ast, ab, au, ar = tags[a]
            bt, bz, bst, bb, bu, br = tags[b]
            # Walk forward from each A boundary, independently of the B-first scorer.
            i = 0
            for j in range(5, len(at)):
                while i < len(bt) and bt[i] < at[j] + 60:
                    i += 1
                if i == len(bt):
                    break
                if i < 5 or bt[i] >= at[j] + 120:
                    continue
                bh, ah = slice(i-5, i), slice(j-5, j)
                bd, ad = bz[i-5:i+1], az[j-5:j+1]
                if not (bu[i-5:i+1].all() and au[j-5:j+1].all()
                        and np.isfinite(np.r_[bd, ad, bst[bh], ast[ah], bb[bh], ab[ah]]).all()):
                    continue
                trend = bz[i] - bz[i-1]
                if bz[i] < 100 or abs(trend) < 10 or ab[j-2] != 1:
                    continue
                x = int(ab[j-1])
                if i+2 >= len(bz) or not (bu[i:i+3] & np.isfinite(bz[i:i+3])).all():
                    excluded[group, x, "depth/period"] += 1
                    continue
                if not np.isfinite(bst[i:i+2]).all():
                    excluded[group, x, "strokes"] += 1
                    continue

                before = totals(bz[i-2:i+1], bst[i-2:i])
                prior = maneuver(totals(bz[i-4:i-1], bst[i-4:i-2]), before)
                after = totals(bz[i:i+3], bst[i:i+2])
                y = maneuver(before, after)
                k = bt.searchsorted(at[j-2], side="right") - 1
                pre = np.nan
                if (k >= 4 and bu[k-4:k+1].all()
                        and np.isfinite(np.r_[bz[k-4:k+1], bst[k-4:k]]).all()):
                    pre = maneuver(totals(bz[k-4:k-1], bst[k-4:k-2]),
                                   totals(bz[k-2:k+1], bst[k-2:k]))
                history = features(bd, bst[bh]) + [bb[i-1], bb[bh].mean()]
                gap = az[j] - bz[i]
                context = features(ad, ast[ah]) + [ab[j-5:j-1].mean(), abs(gap), float(gap*trend > 0)]
                records.append(dict(group=group, A=a, B=b, ar=ar[j-1], br=br[i], x=x,
                                    lag=round(bt[i]-at[j], 3), ds=after[0]-before[0], dz=after[1]-before[1],
                                    y=y, prior=prior, pre=pre, history=history + [*before, prior],
                                    context=history + context + [*before, prior]))
    return pd.DataFrame(records), excluded


def forecasts(train, test):
    rates = train.groupby(["group", "x"]).y.mean().unstack()
    w = (rates[1] - rates[0]).mean()
    for feature, score in [("history", "H"), ("context", "C")]:
        learning = np.stack(train[feature])
        center = learning.mean(axis=0)
        divisor = learning.std(axis=0)
        divisor[divisor == 0] = 1
        learning = (learning - center) / divisor
        evaluation = (np.stack(test[feature]) - center) / divisor
        nearest = [np.argsort(((learning - row)**2).sum(axis=1), kind="stable")[:40]
                   for row in evaluation]
        test[score] = train.y.to_numpy()[nearest].mean(axis=1)
        if score == "C":
            test["q"] = train.x.to_numpy()[nearest].mean(axis=1)
    test["F"] = (test.C + w*(test.x - test.q)).clip(0, 1)
    test["old"] = (test.C + .05*(2*test.x - 1)).clip(0, 1)
    test["gain"] = (test.C - test.y)**2 - (test.F - test.y)**2
    return w


def verify(actual, expected):
    actual = actual.set_index(KEY, verify_integrity=True).sort_index()
    expected = expected.set_index(KEY, verify_integrity=True).sort_index()
    pd.testing.assert_index_equal(actual.index, expected.index)
    for column in ("lag", "ds", "dz", "x", "y", "prior", "pre", "H", "C", "q", "F", "old", "gain"):
        np.testing.assert_allclose(actual[column], expected[column], rtol=0, atol=1e-8,
                                   err_msg=f"Mismatch in {column}")


def check_slopes(test):
    """Exact right derivatives of clipped Brier loss at all segment starts."""
    sizes = test.groupby("group").size()
    terms = []
    for row in test.itertuples():
        c = Fraction(round(40 * row.C), 40)
        r = row.x - Fraction(round(40 * row.q), 40)
        if r:
            stop = (int(r > 0) - c) / r
            mass = Fraction(1, len(sizes) * int(sizes[row.group]))
            terms.append((stop, r, c - row.y, mass))
    starts = {Fraction(0)} | {stop for stop, *_ in terms if 0 < stop < 1}
    slopes = [sum(2*m*r*(error + w*r) for end, r, error, m in terms if end > w)
              for w in starts]
    print("segments", len(starts), "minimum right slope", min(slopes))
    if min(slopes) <= 0:
        raise ValueError("The strictly increasing loss claim is unsupported")


def report(train, test, exclusions, w):
    print("2019 and test counts (events/cases), pre-anchor events/covered cases")
    for part in (train, test):
        for (group, x), rows in part.groupby(["group", "x"]):
            print(group, x, f"{rows.y.sum()}/{len(rows)}", f"pre {rows.pre.sum():g}/{rows.pre.count()}",
                  "excluded depth/period", exclusions[group, x, "depth/period"],
                  "excluded strokes", exclusions[group, x, "strokes"])
    losses = test[["H", "C", "F", "old"]].sub(test.y, axis=0).pow(2).groupby(test.group).mean()
    losses.loc["equal-group mean"] = losses.mean()
    losses["H-F"] = losses.H - losses.F
    losses["C-F"] = losses.C - losses.F
    print(f"w = {w:.12g}")
    print(losses.to_string(float_format=lambda value: f"{value:.9f}"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    train, fit_excluded = reconstruct(args.input_dir, fit=True)
    test, test_excluded = reconstruct(args.input_dir, fit=False)
    w = forecasts(train, test)
    verify(pd.read_csv(args.cases), test)
    print(f"Verified {len(test)} case keys, labels, probabilities and Brier savings")
    report(train, test, fit_excluded + test_excluded, w)
    check_slopes(test)


if __name__ == "__main__":
    main()

"""Independent reconstruction of the nominal stroke and depth forecasts."""

import argparse
from bisect import bisect_left, bisect_right
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


def read(path, digest, fields):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong release of {path.name}")
    source = rdata.read_rda(path)
    m = source["mtab"]
    data = m[fields].copy()
    data.columns = ["tag", "time", "depth", "strokes", "starts"]
    data["ok"] = source["fitBool_baseline"] if "fitBool_baseline" in source else m.Session.eq("Baseline")
    return data


def grid(data, tag, stop=np.inf, all_phases=False):
    part = data.loc[data.tag == tag].sort_values("time")
    ticks = part.time.to_numpy(float) * 10
    time = np.rint(ticks).astype(np.int64)
    if not len(time) or np.max(abs(time-ticks)) > .001 or not np.all(np.diff(time) == 600):
        raise ValueError(f"Broken grid on {tag}")
    values = part[["depth", "strokes", "starts"]].to_numpy(float, na_value=np.nan, copy=True)
    if not all_phases:
        values[~part.ok.to_numpy(bool, na_value=False) | (time > 10*stop)] = np.nan
    return time, part.index.to_numpy(), values


def opposite(z, s):
    first, second = abs(z[0]-z[1]), abs(z[1]-z[2])
    return int((s[0] > s[1] and first < second) or (s[0] < s[1] and first > second))


def history(rows, donor):
    z, s, starts = rows.T
    flags = starts[:5] > 0
    d = z[5] - z[4]
    result = [z[5], d, abs(d), np.sign(d), z[4]-z[3], z[5]-z[0], s[4], s[:5].mean()]
    if donor:
        return result + [flags[:4].mean()]
    return result + [flags[4], flags.mean(), opposite(z[3:], s[3:5])]


def rebuild(data, prefix, names, cutoff=None):
    stop = datetime.fromisoformat(cutoff).timestamp() if cutoff else np.inf
    tags = {n: grid(data, prefix+n, stop) for n in names}
    for a, b in zip(names, names[1:]+names[:1]):
        ta, ra, va = tags[a]
        tb, rb, vb = tags[b]
        # Invert the prediction clock. Each A boundary can serve at most one B.
        for j in range(5, len(ta)):
            i = bisect_left(tb, ta[j]+300)
            if i < 5 or i+2 >= len(tb) or tb[i] >= ta[j]+900 or vb[i, 0] < 100:
                continue
            if not (np.isfinite(va[j-5:j]).all() and np.isfinite(va[j, 0])
                    and np.isfinite(vb[i-5:i]).all() and np.isfinite(vb[i:i+2, :2]).all()
                    and np.isfinite(vb[i+2, 0])):
                continue
            k = bisect_right(tb, ta[j-1])-1
            own = history(vb[i-5:i+1], False)
            extra = history(va[j-5:j+1], True) + [abs(vb[i, 0]-va[j, 0]), (tb[i]-ta[j])/10]
            yield dict(group=names[-1][:3], A=a, ar=ra[j-1], B=b, br=rb[i],
                       X=int(va[j-1, 2] > 0), Y=opposite(vb[i:i+3, 0], vb[i:i+2, 1]),
                       pre=opposite(vb[k-2:k+1, 0], vb[k-2:k, 1]), prior=own[-1], features=own+extra)


def refit(train, test, target, width):
    """Reweighted least squares with ten units of ridge curvature on slopes."""
    x = np.stack(train.features)[:, :width]
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = np.column_stack([np.ones(len(x)), (x-center)/scale])
    penalty = np.sqrt(10)*np.eye(width+1)[1:]
    beta = np.zeros(width+1)
    for _ in range(50):
        eta = z @ beta
        p = 1/(1+np.exp(-eta))
        w = np.sqrt(p*(1-p))
        lhs = np.vstack([w[:, None]*z, penalty])
        rhs = np.r_[w*eta + (train[target].to_numpy()-p)/w, np.zeros(width)]
        updated = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
        if max(abs(updated-beta)) < 1e-11:
            t = (np.stack(test.features)[:, :width]-center)/scale
            return 1/(1+np.exp(-updated[0]-t @ updated[1:]))
        beta = updated
    raise ArithmeticError("Fit failed to converge")


def instruments(data):
    ta, _, a = grid(data, "sw19_248a", all_phases=True)
    tb, _, b = grid(data, "sw19_248b", all_phases=True)
    times, ia, ib = np.intersect1d(ta, tb, return_indices=True)
    if len(times) < 3 or not np.all(np.diff(times) == 600):
        raise ValueError("Missing common grid")
    labels = []
    for i, j in zip(ia[:-2], ib[:-2]):
        za, zb = a[i:i+3, 0], b[j:j+3, 0]
        sa, sb = a[i:i+2, 1], b[j:j+2, 1]
        if min(za[0], zb[0]) >= 100 and np.isfinite(np.r_[za, zb, sa, sb]).all():
            labels.append([opposite(za, sa), opposite(zb, sb), opposite(za, sb), opposite(zb, sa)])
    aa, bb, ab, ba = np.array(labels).T
    print("248 windows, disagreements, changes swapping strokes at fixed a/b depths",
          len(aa), sum(aa != bb), sum(aa != ab), sum(bb != ba))


def compare(test, path):
    keys = ["group", "A", "ar", "B", "br"]
    given = pd.read_csv(path, dtype={"group": str})
    left, right = [d.set_index(keys, verify_integrity=True).sort_index() for d in (test, given)]
    pd.testing.assert_index_equal(left.index, right.index, exact=False)
    flags = ["X", "Y", "pre", "prior"]
    np.testing.assert_array_equal(left[flags], right[flags])
    probs = ["H", "C", "F", "q"]
    np.testing.assert_allclose(left[probs], right[probs], rtol=0, atol=1e-8)
    print("matched", len(left), "max probability difference", (left[probs]-right[probs]).abs().max().max())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    early = read(args.folder/"Manuscript_mtab_etab.Rd",
                 "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
                 ["Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"])
    late = read(args.folder/"Supplementary_data.Rdata",
                "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
                ["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"])
    train = pd.DataFrame([*rebuild(early, "sw05_", ["199a", "199b", "199c"]),
                          *rebuild(early, "sw17_", ["182a", "182b"], "2017-07-01T22:18Z"),
                          *rebuild(early, "sw17_", ["186a", "186b"], "2017-07-06T04:12Z")])
    pairs = [["241a", "241b"], ["244a", "245a"], ["255b", "255c"], ["259a", "259b"]]
    test = pd.DataFrame([row for pair in pairs for row in rebuild(late, "sw19_", pair)])
    for frame in (train, test):
        print(frame.groupby("group").agg(n=("Y", "size"), marked=("X", "sum"), events=("Y", "sum")))
    for name, target, width in [("H", "Y", 11), ("C", "Y", 22), ("q", "X", 22)]:
        test[name] = refit(train, test, target, width)
    odds = test.C/(1-test.C) * 1.25**(test.X-test.q)
    test["F"] = odds/(1+odds)
    p = test[["H", "C", "F"]].to_numpy()
    losses = -np.log(np.where(test.Y.to_numpy()[:, None], p, 1-p))
    means = pd.DataFrame(losses, columns=["H", "C", "F"]).groupby(test.group).mean()
    print(means.to_string(float_format="%.10f"))
    print("equal pair", means.mean().to_dict(), "gain", (means.C-means.F).mean())
    instruments(late)
    if args.compare:
        compare(test, args.compare)


if __name__ == "__main__":
    main()

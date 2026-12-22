"""Independent T-1259 recount by rolling columns, interval join and least squares."""
import argparse
import hashlib
import warnings
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
ACT = ["pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]


def views(m, name):
    tag = name[-4:]
    f = m[m.Tag_ID == name].sort_values("Start_UTC")
    t = (f.Start_UTC * 1000).round().astype("int64")
    assert len(t) and t.diff().dropna().eq(60000).all()
    z = f.depth_first
    ok = f.Session.eq("Baseline") & np.isfinite(f[ACT + ["depth_first"]]).all(axis=1)
    complete = ok.rolling(5).sum().eq(5)
    # B at the boundary, A at the end of a minute. Keep gaps ineligible.
    b = pd.DataFrame(dict(b=tag, br=f.index, cutoff=t-30000, y=f.BUZZ_prop, n=f.nBUZZ,
                          hz=z, h1=z.diff(), h5=z.diff(5), habs=z.diff().abs()))
    b["use_b"] = (complete.shift(fill_value=False) & z.ge(20) & np.isfinite(z)
                  & f.BUZZ_prop.shift().eq(0) & f.nBUZZ.shift().eq(0)
                  & f.Session.eq("Baseline") & np.isfinite(f.BUZZ_prop))
    a = pd.DataFrame(dict(a=tag, ar=f.index, end=t+60000, seconds=f.BUZZ_prop,
                          az=z, a1=z.diff(), a4=z.diff(4), aabs=z.diff().abs(),
                          use_a=complete))
    for key in ACT:
        prev = f[key].shift()
        b["h_" + key] = prev
        b["h5_" + key] = prev.rolling(5).mean()
        a["a4_" + key] = prev.rolling(4).mean()
    for key in ACT[:3]:
        a["a_" + key] = f[key]
    return a, b


def sample(m, group, shifts):
    prefix = "sw05_199" if group == 199 else "sw17_" + str(group)
    tags = {k: views(m, prefix+k) for k in ("abc" if group == 199 else "ab")}
    cases = []
    for shift in shifts:
        for src, dst in permutations(tags, 2):
            a = tags[src][0].copy()
            b = tags[dst][1].copy()
            if src == "a":
                a["end"] += 1000 * shift
            if dst == "a":
                b["cutoff"] += 1000 * shift
            joined = pd.merge_asof(b, a, left_on="cutoff", right_on="end", tolerance=59999)
            cases.append(joined.loc[joined.use_b & joined.use_a.eq(True)]
                         .assign(group=group, shift=shift))
    d = pd.concat(cases, ignore_index=True)
    d["asep"] = (d.hz - d.az).abs()
    d["lag"] = (d.cutoff + 30000 - d.end)/1000
    d[["ar", "br"]] = d[["ar", "br"]].astype("int64")
    return d


def ridge(train, test, fields, outcome):
    x = train[fields].to_numpy()
    w = 1 / train.br.map(train.br.value_counts()).to_numpy()
    center = w @ x / w.sum()
    scale = np.sqrt(w @ (x-center)**2 / w.sum())
    scale[np.ptp(x, axis=0) == 0] = np.inf
    design = np.column_stack([np.ones(len(x)), (x-center)/scale])
    reg = np.sqrt(20)*np.eye(design.shape[1])[1:]
    lhs = np.vstack([np.sqrt(w[:, None])*design, reg])
    rhs = np.r_[np.sqrt(w)*train[outcome], np.zeros(len(fields))]
    beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
    return np.clip(beta[0] + (test[fields].to_numpy()-center)/scale @ beta[1:], 0, 60)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S148M release")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(args.source)["mtab"]
    train = sample(m, 199, [0])
    test = pd.concat([sample(m, g, [-15, 0, 15]) for g in (182, 186)], ignore_index=True)
    own = [k for k in train if k.startswith("h")]
    full = own + [k for k in train if k.startswith("a") and k not in ("a", "ar")]
    assert (len(own), len(full)) == (14, 27)
    test["h"] = ridge(train, test, own, "y")
    test["c"] = ridge(train, test, full, "y")
    test["expected"] = ridge(train, test, full, "seconds")
    test["cue"] = (test.c + (test.seconds-test.expected)/10).clip(0, 60)
    test["saving"] = (test.c-test.y)**2 - (test.cue-test.y)**2
    keys = ["group", "shift", "a", "b", "ar", "br"]
    actual = test.set_index(keys, verify_integrity=True).sort_index()
    supplied = pd.read_csv(args.rows).set_index(keys, verify_integrity=True).sort_index()
    pd.testing.assert_index_equal(actual.index, supplied.index)
    fields = ["y", "seconds", "lag", "h", "c", "expected", "cue", "saving"]
    delta = (actual[fields] - supplied[fields]).abs()
    np.testing.assert_allclose(delta.to_numpy(), 0, rtol=0, atol=1e-9)
    print("training rows / unique B", len(train), train.br.nunique(),
          "verified", len(actual), "max absolute difference", delta.max().max())
    for key, d in test.groupby(["group", "shift"]):
        mse = d[["h", "c", "cue"]].sub(d.y, axis=0).pow(2).groupby(d.b).mean().mean()
        print(key, "positive / all", d.y.gt(0).sum(), len(d), "H C cue", *mse)
        if key[1] == 0:
            print("A and B starts", d.a_nBUZZ.sum(), d.n.sum(), "unknown B count", d.n.isna().sum(),
                  "positive time without start", (d.seconds.gt(0) & d.a_nBUZZ.eq(0)).sum(),
                  (d.y.gt(0) & d.n.eq(0)).sum())


if __name__ == "__main__":
    main()

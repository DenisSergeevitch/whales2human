"""Independent T-179 check from A forward, with a different reader and optimizer."""

import argparse
import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
from scipy.optimize import minimize
from scipy.special import expit

# pyreadr drops R row names. Each deployment's row names increment by one.
START = {
    "199a": 1531, "199b": 3101, "199c": 3931,
    "182a": 20494, "182b": 21722, "186a": 23571, "186b": 24608,
    "241a": 27485, "241b": 28892, "244a": 31401, "245a": 33477,
    "255b": 41681, "255c": 42741, "259a": 43495, "259b": 43859,
}
DEV = ["199a 199b 199c", "182a 182b", "186a 186b"]
TEST = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]


def read(folder, test):
    source = folder / ("Supplementary_data.Rdata" if test else "Manuscript_mtab_etab.Rd")
    digest = ("aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8" if test else
              "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected input bytes")
    raw = pyreadr.read_r(str(source))
    m = raw["mtab"]
    if test:
        m["valid"] = raw["fitBool_baseline"].iloc[:, 0]
        m["starts"] = m.BUZZ_pres
    else:
        m = m.rename(columns={"Tag_ID": "ind", "Start_UTC": "datetime", "fl_rate": "fluken"})
        m["valid"] = ~((m.ind.str.startswith("sw17_182") & (m.datetime > "2017-07-01 22:18"))
                       | (m.ind.str.startswith("sw17_186") & (m.datetime > "2017-07-06 04:12")))
        m["starts"] = np.sign(m.nBUZZ)
    m["tick"] = m.datetime.dt.round("100ms").dt.as_unit("ns").astype("int64") // 100_000_000
    tags = {}
    for tag, g in m.groupby("ind", observed=True):
        if tag[5:] not in START:
            continue
        assert (np.diff(g.tick) == 600).all()
        tags[tag[5:]] = list(g[["tick", "valid", "depth_first", "fluken", "starts"]].itertuples())
    return tags


def history(rows, i, sender):
    w = rows[i-5:i+1]
    if len(w) != 6 or not all(s.valid for s in w):
        return None
    d = w[5].depth_first - w[4].depth_first
    x = [w[5].depth_first, d, abs(d), np.sign(d), w[4].depth_first - w[3].depth_first,
         w[5].depth_first - w[0].depth_first, w[4].fluken, sum(v.fluken for v in w[:5])/5]
    if sender:
        x.append(sum(v.starts for v in w[:4])/4)
    else:
        x.extend([w[4].starts, sum(v.starts for v in w[:5])/5])
    return x if np.isfinite(x).all() else None


def rebuild(tags, days):
    found = {}
    for names in days:
        animals = names.split()
        for k, a in enumerate(animals):
            b = animals[(k+1) % len(animals)]
            A, B = tags[a], tags[b]
            for j, anchor in enumerate(A[:-2]):
                if anchor.starts != 1 or not np.isfinite(A[j+1].starts):
                    continue
                xa = history(A, j+2, True)
                if xa is None:
                    continue
                end = anchor.tick + 1200
                # First B boundary at least 60 s after end of repeat window.
                i = -((B[0].tick - end - 600) // 600)
                if not (5 <= i < len(B)-1 and B[i+1].valid and np.isfinite(B[i+1].depth_first)):
                    continue
                xb = history(B, i, False)
                if xb is None or xb[0] < 100 or abs(xb[1]) < 10:
                    continue
                gap = xa[0] - xb[0]
                y = int(np.sign(xb[1]) * (B[i+1].depth_first - xb[0]) <= -10)
                assert START[b]+i not in found
                found[START[b]+i] = ([START[a]+j, START[a]+j+1, (B[i].tick-end)/10,
                                      int(A[j+1].starts), y],
                                     xb + xa + [abs(gap), int(xb[1]*gap > 0)])
    meta, features = zip(*found.values())
    cols = ["anchor", "repeat_row", "lag", "repeat", "y"]
    return pd.DataFrame(meta, index=list(found), columns=cols), np.array(features)


def refit(x, y, z):
    mean, std = x.mean(0), x.std(0)
    std[std == 0] = 1

    def scale(v):
        return np.column_stack(((v - mean)/std, np.ones(len(v))))

    u = scale(x)

    def objective(w):
        s = u @ w
        return (np.logaddexp(0., (1-2*y)*s).sum() + 5*(w[:-1] @ w[:-1]),
                (expit(s)-y) @ u + np.r_[10*w[:-1], 0.])

    fit = minimize(objective, np.zeros(u.shape[1]), method="BFGS", jac=True, tol=1e-10)
    assert np.max(np.abs(fit.jac)) < 1e-5
    return scale(z) @ fit.x


def delete_runs(v):
    """Delete one consecutive stretch while keeping all eight wearers."""
    total = v.groupby("B").gain.mean().mean()
    gains, skipped = [], 0
    for _, g in v.sort_index().groupby("B"):
        for _, block in g.groupby(g.index.to_series().diff().ne(1).cumsum()):
            if len(g) == len(block):
                skipped += 1
                continue
            rest = (g.gain.sum()-block.gain.sum()) / (len(g)-len(block))
            gains.append(total + (rest-g.gain.mean())/8)
            if 41869 in block.index:
                print("omit", block.index.min(), block.index.max(), "gain", gains[-1])
    print("run deletions", len(gains), "range", min(gains), max(gains), "skipped", skipped)


def breakdown(tags, df):
    """Post hoc diagnostics of the same 2019 errors, with no refitting."""
    end = {}
    for tag, rows in tags.items():
        valid = np.array([r.valid for r in rows])
        # First ineligible R row after the first block of true flags.
        i = int(np.flatnonzero(valid)[0])
        while i < len(rows) and valid[i]:
            i += 1
        end[tag] = START[tag] + i
    early = ((df.index+1 < df.B.map(end)) & (df.repeat_row+1 < df.A.map(end)))
    print("all cases")
    delete_runs(df)
    for label, keep in [("first blocks", early), ("within 100 m", df.gap.abs() <= 100)]:
        v = df[keep]
        print(label, len(v), "reversals", v.y.sum(), "wearers", v.B.nunique())
        means = v.groupby(["group", "B"]).gain.mean().groupby(level=0).mean()
        print(means.to_dict(), "mean", means.mean())
        if label == "within 100 m":
            print(v.groupby("group").agg(n=("y", "size"), repeats=("repeat", "sum"),
                                         reversals=("y", "sum")))
            delete_runs(v)

    # Derivative of log-loss saving at 0 = mean((y-C)*(repeat-q)).
    for label, part in [*df.groupby("group"), ("all", df)]:
        terms = []
        for _, g in part.groupby("B"):
            u, v = g.y - g.C, g.repeat - g.q
            terms.append([u.mean()*v.mean(), ((u-u.mean())*(v-v.mean())).mean()])
        print(label, "mean product, within-B covariance", np.mean(terms, axis=0))


def verify(folder, details, transfer):
    train, x = rebuild(read(folder, False), DEV)
    if transfer:
        tags = read(folder, True)
        df, z = rebuild(tags, TEST)
    else:
        df, z = train, x
    text = details.read_text(encoding="utf-8-sig")
    original = pd.read_csv(io.StringIO(text[text.index("group,B,row,"):]), index_col="row")
    assert original.index.is_unique and sorted(original.index) == sorted(df.index)
    original = original.loc[df.index]
    np.testing.assert_allclose(df, original[df.columns], atol=1e-7, rtol=0)
    df["H"] = expit(refit(x[:, :10], train.y.to_numpy(), z[:, :10]))
    c = refit(x, train.y.to_numpy(), z)
    df["C"] = expit(c)
    df["q"] = expit(refit(x, train.repeat.to_numpy(), z))
    ratio = 1.5 ** (df.repeat - df.q)
    odds = np.exp(c)
    df["F"] = odds*ratio / (1+odds*ratio)
    df["opposite"] = odds / (ratio+odds)
    columns = ["H", "C", "q", "F", "opposite"]
    err = (original[columns] - df[columns]).abs().max().max()
    assert err < 1e-6
    print(len(df), "rows agree,", df.y.sum(), "reversals, max probability difference", err)
    for name in ["H", "C", "F", "opposite"]:
        loss = -np.log(np.where(df.y == 1, df[name], 1-df[name]))
        np.testing.assert_allclose(loss, original["loss_"+name], atol=1e-6, rtol=0)
        print(name, pd.Series(loss).groupby([original.group.to_numpy(), original.B.to_numpy()])
              .mean().groupby(level=0).mean().mean())
    if transfer:
        breakdown(tags, original)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("details", type=Path)
    p.add_argument("--transfer", action="store_true")
    args = p.parse_args()
    verify(args.folder, args.details, args.transfer)

"""T-304. Does a feeding mark warn of a new change in vertical pace?"""
import argparse
from collections import Counter
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W " + SHA)
    data = rdata.read_rda(path)
    m = data["mtab"]
    m["row"] = np.arange(1, len(m) + 1)
    m["base"] = data["fitBool_baseline"]
    m["ok"] = m.base | data["fitBool_exposures"]
    tags = {}
    for pair in PAIRS:
        for name in pair.split():
            f = m[m.ind == "sw19_" + name].sort_values("datetime")
            t = np.rint(f.datetime.to_numpy() * 1000).astype(np.int64)
            assert len(t) and (np.diff(t) == 60000).all()
            d, z = f[["depth_first", "BUZZ_pres"]].to_numpy(float, na_value=np.nan).T
            tags[name] = t, d, z, f.ok.to_numpy(bool), f.base.to_numpy(bool), f.row.to_numpy()
    return tags


def motion(depth):
    v = np.diff(depth)
    return [depth[-1], v[-1], abs(v[-1]), sum(v[-2:]), sum(v), abs(v[-1] - v[-2])]


def collect(tags):
    rows = []
    for pair in PAIRS:
        for b, a in (pair.split(), pair.split()[::-1]):
            tb, db, zb, okb, baseb, rb = tags[b]
            ta, da, za, oka, basea, ra = tags[a]
            counts = Counter()
            for i, t in enumerate(tb):
                j = np.searchsorted(ta, t, side="right") - 1
                if i < 5 or j < 5 or t - ta[j] >= 60000:
                    counts["history/overlap"] += 1
                    continue
                hb, ha = slice(i - 5, i + 1), slice(j - 5, j + 1)
                yb = zb[i - 5:i]
                if not (okb[hb].all() and oka[ha].all() and np.isfinite(db[hb]).all()
                        and np.isfinite(da[ha]).all() and np.isin(yb, [0, 1]).all()
                        and za[j - 2] in (0, 1)):
                    counts["coverage"] += 1
                    continue
                if min(db[i], da[j]) < 100:
                    counts["shallow"] += 1
                    continue
                mb = motion(db[hb])
                if mb[-1] >= 30:
                    counts["changing"] += 1
                    continue
                if i + 1 == len(tb) or not okb[i + 1] or not np.isfinite(db[i + 1]):
                    counts["followup"] += 1
                    continue
                x = [*mb, *motion(da[ha]), abs(db[i] - da[j]), yb[-1],
                     sum(yb[:-1]), not baseb[i - 1]]
                y = abs(db[i + 1] - db[i] - mb[1]) >= 30
                rows.append(dict(pair=pair[:3], B=b, A=a, B_row=rb[i], cue_row=ra[j - 2],
                                 lag_s=(t - ta[j - 1]) / 1000, block=i // 15,
                                 flag=int(za[j - 2]), event=int(y), x=x,
                                 baseline=baseb[hb].all() and basea[ha].all(),
                                 steady=(abs(np.diff(db[hb], n=2)) < 30).all(),
                                 no_recent=not yb[-3:].any()))
                counts["used"] += 1
            print(b, len(tb), dict(counts))
    return pd.DataFrame(rows)


def forecast(train, test):
    x = np.stack(train.x)
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x = (x - mu) / sd
    y = train.event.to_numpy()

    def loss(w):
        s = x @ w[1:] + w[0]
        r = expit(s) - y
        value = (np.logaddexp(0, s) - y * s).sum() + .5 * (w[1:] @ w[1:])
        return value, np.r_[r.sum(), x.T @ r + w[1:]]

    result = minimize(loss, np.zeros(x.shape[1] + 1), jac=True, method="BFGS",
                      options={"gtol": 1e-6})
    if np.max(abs(result.jac)) > 1e-5 or not np.isfinite(result.fun):
        raise RuntimeError(result.message)
    w = result.x
    return expit(((np.stack(test.x) - mu) / sd) @ w[1:] + w[0])


def report(label, f):
    # Rows get equal weight within recipient, recipients within pair, pairs overall.
    by_b = f.groupby("B")
    sizes = by_b.size()
    print(label, "events/flags", f.loc[f.flag == 1, "event"].sum(), "/", f.flag.sum(),
          "events/other", f.loc[f.flag == 0, "event"].sum(), "/", len(f) - f.flag.sum())
    if not len(f):
        return
    w = 1 / (f.B.map(sizes) * f.pair.map(f.groupby("pair").B.nunique()) * f.pair.nunique())
    err = f.p - f.event
    step = (1 - f.p) * f.flag
    old, new = w @ err.pow(2), w @ (f.q - f.event).pow(2)
    denom = w @ step.pow(2)
    best = np.clip(-(w @ (err * step)) / denom, 0, 1) if denom else 0
    print(f"  Brier {old:.8f} -> {new:.8f}, saving {old-new:+.8f}, "
          f"hindsight fraction {best:.6f}, saving {old-w @ (err+best*step).pow(2):.8f}")
    if label in set(f.pair):
        # Post-result diagnostic. Each row sees each flag in its block equally often.
        freq = f.groupby(["B", "block"]).flag.transform("mean")
        gain = err**2 - (err + .05 * (1 - f.p))**2
        print(f"  always {old - w @ gain:.8f}, exact shift {old - w @ (freq * gain):.8f}")
    return w


def timing(f, w):
    # Gain is additive in the binary flag. Enumerate offsets within each block.
    rng = np.random.default_rng(20261220)
    gain = w * ((f.p - f.event)**2 - (f.p + .05 * (1 - f.p) - f.event)**2)
    actual = gain @ f.flag
    draws = np.zeros(999)
    mixed = 0
    for _, g in f.groupby(["B", "block"]):
        z = g.flag.to_numpy()
        if z.max() != z.min():
            mixed += len(z)
        offsets = [gain.loc[g.index].to_numpy() @ np.roll(z, k) for k in range(len(z))]
        draws += rng.choice(offsets, size=len(draws))
    better = (draws >= actual - 1e-12).sum()
    print(f"mixed rows {mixed}, shifted mean saving {draws.mean():+.8f}, "
          f"at least actual {better}/999, add-one {(better+1)/1000:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    f = collect(read(args.archive))
    assert f.B.nunique() == 8
    for pair, test in f.groupby("pair"):
        f.loc[test.index, "p"] = forecast(f[f.pair != pair], test)
    f["q"] = f.p + .05 * (1 - f.p) * f.flag
    print("lag seconds", f.lag_s.min(), f.lag_s.max())
    for pair, test in f.groupby("pair"):
        report(pair, test)
        report("omit " + pair, f[f.pair != pair])
    report("baseline", f[f.baseline])
    report("no recent B mark", f[f.no_recent])
    report("steady history", f[f.steady])
    timing(f, report("all", f))
    if args.details:
        print(f.drop(columns="x").to_csv(index=False), end="")


if __name__ == "__main__":
    main()

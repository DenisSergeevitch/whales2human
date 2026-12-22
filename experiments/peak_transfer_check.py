"""Independent forward join and BFGS recount for T-1320. No scorer imports."""
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit


def rebuild(path, fit):
    if fit:
        digest = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        groups = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]
    else:
        digest = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
        groups = ["199a 199b 199c", "182a 182b", "186a 186b"]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    if fit:
        m["ok"] = raw["fitBool_baseline"]
        m = m.rename(columns={"ind": "Tag_ID", "datetime": "Start_UTC",
                              "BUZZ_pres": "nBUZZ", "fluken": "fl_rate"})
    else:
        m["ok"] = m.Session.eq("Baseline")
        for prefix, day in [("sw17_182", "01 22:18"), ("sw17_186", "06 04:12")]:
            cutoff = pd.Timestamp("2017-07-" + day + "Z").timestamp()
            m.loc[m.Tag_ID.str.startswith(prefix) & (m.Start_UTC > cutoff-60), "ok"] = False
    records, features = [], []
    for group in groups:
        names = group.split()
        arrays = {}
        for name in names:
            tag = ("sw19_" if fit else "sw05_" if name[0:3] == "199" else "sw17_") + name
            g = m[m.Tag_ID == tag].sort_values("Start_UTC")
            ticks = np.rint(g.Start_UTC.to_numpy(float) * 10).astype(np.int64)
            assert len(ticks) and (np.diff(ticks) == 600).all()
            z, s, n = g[["depth_first", "fl_rate", "nBUZZ"]].to_numpy(float, na_value=np.nan).T
            ok = g.ok.fillna(False).to_numpy(bool)
            s = np.where(ok, s, np.nan)
            flags = np.where(ok & np.isfinite(n) & (n >= 0), n.clip(max=1), np.nan)
            arrays[name] = ticks, z, s, flags, g.index
        for a, b in zip(names, names[1:] + names[:1]):
            ta, za, sa, fa, ra = arrays[a]
            tb, zb, sb, fb, rb = arrays[b]
            # From each A boundary walk to the first eligible B boundary.
            j = 0
            for i in range(5, len(ta)):
                while j < len(tb) and tb[j] < ta[i] + 300:
                    j += 1
                if j < 5 or j+1 >= len(tb) or tb[j] >= ta[i] + 900:
                    continue
                if zb[j] < 20 or fa[i-2] + fa[i-1] != 1:
                    continue
                lag = (tb[j] - ta[i]) / 10
                h = np.r_[zb[j], np.diff(zb[j-5:j+1]), sb[j-5:j], fb[j-5:j]]
                x = np.r_[h, za[i], np.diff(za[i-5:i+1]), sa[i-5:i],
                          fa[i-5:i-2], abs(za[i] - zb[j]), lag]
                if not np.isfinite(np.r_[x, sb[j:j+2]]).all():
                    continue
                hit = int(sb[j] - sb[j-1] >= 2 and sb[j] - sb[j+1] >= 2)
                features.append(x)
                records.append((names[0][:3], a, b, ra[i-1], rb[j], int(fa[i-1]), hit))
    return pd.DataFrame(records, columns=["group", "A", "B", "cue", "start", "recent", "peak"]), np.array(features)


def refit(x, u, y):
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    design = (x - x.mean(axis=0)) / scale

    def objective(v):
        z = design @ v[:-1] + v[-1]
        residual = expit(z) - y
        loss = (np.logaddexp(0, z) - y*z).sum() + 5 * (v[:-1] @ v[:-1])
        return loss, np.r_[design.T @ residual + 10*v[:-1], residual.sum()]

    result = minimize(objective, np.zeros(x.shape[1]+1), jac=True, method="BFGS")
    if np.max(abs(result.jac)) > 1e-5:
        raise ArithmeticError(result.message)
    return ((u - x.mean(axis=0)) / scale) @ result.x[:-1] + result.x[-1]


if __name__ == "__main__":
    train_file, test_file, detail = map(Path, sys.argv[1:])
    train, x = rebuild(train_file, True)
    test, u = rebuild(test_file, False)
    print("fit", train.groupby("recent").peak.agg(["size", "sum"]))
    print("test", test.groupby(["group", "recent"]).peak.agg(["size", "sum"]))
    saved = pd.read_csv(detail, dtype={"group": str})
    keys = list(test.columns)
    assert len(train) == 638 and len(test) == len(saved) == 322
    saved = test.merge(saved, on=keys, how="left", indicator=True, validate="one_to_one")
    assert (saved["_merge"] == "both").all()
    h = expit(refit(x[:, :16], u[:, :16], train.peak.to_numpy()))
    z = refit(x, u, train.peak.to_numpy())
    q = expit(refit(x, u, train.recent.to_numpy()))
    r = test.recent.to_numpy() - q
    c, f = expit(z), expit(z + np.log(1.5)*r)
    delta = np.max(np.abs(saved[["H", "C", "q", "F"]].to_numpy() - np.c_[h, c, q, f]))
    assert delta < 1e-6
    print(len(test), "matched rows; max probability difference", delta)
    y = test.peak.to_numpy()
    w = 1 / (3 * test.groupby("group").peak.transform("size").to_numpy())
    losses = w @ (np.c_[h, c, f] - y[:, None])**2
    print("H, C, F", losses)
    # Coarser independent bound: |d Brier / d weight| <= 2 * 1/4 * 1.
    # Grid spacing .002 costs at most .0005 at the nearest grid point.
    base = losses[1]
    grid = min(w @ (expit(z + k*.002*r) - y)**2 for k in range(4001))
    tail = w @ np.minimum((expit(z + 8*r) - y)**2, ((r > 0) - y)**2)
    upper = base - min(grid - .0005, tail)
    print("independent upper bound on saving", upper)
    assert upper < .001

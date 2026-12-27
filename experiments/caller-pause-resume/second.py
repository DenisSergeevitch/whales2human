"""Second program, written from plan.md (not from score.py): recount qualifying grid times, cue rows, gate and G.
Uses its own grid loop and an L-BFGS-B logistic fit from scipy.
POST HOC after review (2026-12-26): ftol tightened (the first version stopped early, G -5.2976 in second.txt);
also prints pause episodes and restarts at other times. Output of this version: second_review.txt.

python3 -I experiments/caller-pause-resume/second.py REPO S06_DIR S19A.csv clall.txt OUT.txt
"""
import glob, os, re, sys
import numpy as np
import pandas as pd
from scipy.optimize import minimize

REPO, S06, TAB, CL, OUT = sys.argv[1:6]
sys.path.insert(0, os.path.join(REPO, "tools"))
import s06

DEV_DATES = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"]
LATER_DATES = ["2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13"]


def doy_key(iso):
    d = pd.Timestamp(iso)
    return f"sw{d.year % 100:02d}_{d.day_of_year:03d}"


DEV = {doy_key(d) for d in DEV_DATES}
LATER = {doy_key(d) for d in LATER_DATES}

tab = pd.read_csv(TAB, usecols=["Tag", "Date", "TsTo", "Duration", "Focal"]).dropna(subset=["Focal"])
tab["key"] = "sw" + tab["Date"].str[-2:] + "_" + tab["Tag"].str[2:]

cl = pd.read_csv(CL, sep=r"\s+", header=0, names=["i", "t", "tag", "z"], na_values="NA").dropna(subset=["z"])
cl["tag"] = cl["tag"].str.strip('"').replace({"sw16_134ad": "DOM134"})

lines, rows = [], []
for f in sorted(glob.glob(os.path.join(S06, "*.mat"))):
    key = os.path.basename(f)[:9]
    sub = tab[tab["key"] == key]
    if sub.empty:
        continue
    m = s06.loadmat(f, variable_names=["p", "fs"], repair=["faults", "end"])
    fs = float(np.squeeze(m["fs"])); p = np.squeeze(m["p"]).astype(float)
    nsec = int((p.size - 1) / fs)
    z = p[np.rint(np.arange(nsec) * fs).astype(int)]
    ck = "DOM134" if key == "sw16_134a" else key
    k = cl.loc[cl["tag"] == ck, "t"].to_numpy(float)
    if key == "sw15_091a":
        z = np.concatenate([z[:6433], np.repeat(z[6432], 11), z[6433:]])
        k = np.where(k > 6433, k + 11, k)
    if key == "sw15_078c":
        z = z[:16346]
    kz = cl.loc[cl["tag"] == ck, "z"].to_numpy(float)
    inrec = k < z.size - 1
    if np.median(np.abs(z[k[inrec].astype(int)] - kz[inrec])) > 20:
        lines.append(f"{key} left out by depth check"); continue
    # regular clicks: outside every coda window
    st, du = sub["TsTo"].to_numpy(float), sub["Duration"].to_numpy(float)
    bad = np.zeros(k.size, bool)
    for a, b in zip(st - .05, st + du + .05):
        bad |= (k >= a) & (k <= b)
    k = np.sort(k[~bad])
    own = np.sort(sub.loc[sub["Focal"] == 1, "TsTo"].to_numpy(float))
    heard = np.sort(sub.loc[sub["Focal"] == 0, "TsTo"].to_numpy(float))
    first, last = st.min(), st.max()
    n = z.size
    # dive start per second
    idx = np.arange(n)
    ds = pd.Series(np.where(z <= 10, idx, np.nan)).ffill().to_numpy()
    for t in np.arange(5, n, 5):
        if not (first <= t <= last) or t < 120 or t + 30 > n - 1:
            continue
        if z[t] <= 10 or z[t] < 100 or np.isnan(ds[t]):
            continue
        d0 = int(ds[t])
        before = k[(k > d0) & (k <= t)]
        if before.size == 0:
            continue
        L = t - before[-1]
        if not 10 <= L <= 600:
            continue
        y = int(((k > t) & (k <= t + 30)).any())
        o = int(((own > t - 10) & (own <= t)).any())
        h = int(((heard > t - 10) & (heard <= t)).any())
        c = int(((k > t - 120) & (k <= t)).sum())
        rows.append(dict(key=key, day=key[:8], t=t, ep=f"{key}/{before[-1]}", y=y, o=o,
                         f1=z[t] / 100, f2=(z[t] - z[t - 10]) / 10, f3=np.log(t - d0), f4=np.log(L),
                         f5=np.log1p(c), f6=np.log(z[d0:t + 1].max()), f7=h))
df = pd.DataFrame(rows)
F = ["f1", "f2", "f3", "f4", "f5", "f6", "f7"]
dev, lat = df[df.day.isin(DEV)], df[df.day.isin(LATER)]
mu, sd = dev[F].mean(), dev[F].std(ddof=0).replace(0, 1)


def design(d, cue):
    X = ((d[F] - mu) / sd).to_numpy()
    if cue:
        X = np.column_stack([X, d["o"].to_numpy(float)])
    return np.column_stack([np.ones(len(d)), X])


def nll(w, X, y):
    s = X @ w
    return np.sum(np.logaddexp(0, s) - y * s) + 0.5 * np.sum(w[1:] ** 2)


def solve(X, y):
    g = lambda w, X, y: X.T @ (1 / (1 + np.exp(-X @ w)) - y) + np.r_[0, w[1:]]
    return minimize(nll, np.zeros(X.shape[1]), args=(X, y), jac=g, method="L-BFGS-B", options=dict(gtol=1e-10, ftol=1e-15, maxiter=10000)).x


def ll(w, X, y):
    s = X @ w
    return -(np.logaddexp(0, s) - y * s)


yd, yl = dev.y.to_numpy(float), lat.y.to_numpy(float)
wr, wf = solve(design(dev, 0), yd), solve(design(dev, 1), yd)
g = ll(wf, design(lat, 1), yl) - ll(wr, design(lat, 0), yl)
lines.append(f"dev rows {len(dev)}, dev cue rows {int(dev.o.sum())}, dev cue Y=1 {int(dev.y[dev.o == 1].sum())}")
lines.append(f"later rows {len(lat)}, later cue rows {int(lat.o.sum())}, cue Y=1 {int(lat.y[lat.o == 1].sum())}, cue Y=0 {int((lat.o == 1).sum() - lat.y[lat.o == 1].sum())}, dates with cue {sorted(lat.day[lat.o == 1].unique())}")
for name, d in (("dev", dev), ("later", lat)):
    lines.append(f"{name} pause episodes {d.ep.nunique()}, other rows {int((d.o == 0).sum())} with restart {int(d.y[d.o == 0].sum())}")
lines.append(f"own-coda slope {wf[-1]:+.4f}")
lines.append(f"G later {g.sum():+.4f}")
for d in sorted(lat.day.unique()):
    m = (lat.day == d).to_numpy()
    lines.append(f"  {d} rows {m.sum()} cue {int(lat.o[m].sum())} G {g[m].sum():+.4f}")
gate = lat.o.sum() >= 20 and lat.day[lat.o == 1].nunique() >= 3 and lat.y[lat.o == 1].sum() >= 5 and ((lat.o == 1).sum() - lat.y[lat.o == 1].sum()) >= 5
lines.append(f"gate {'passed' if gate else 'failed'}")
open(OUT, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

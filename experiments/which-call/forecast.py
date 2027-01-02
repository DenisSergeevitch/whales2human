"""All dates have been used. This is a transport check between call lists."""
from pathlib import Path
import csv
import gzip
import hashlib
from datetime import date, timedelta
import sys
import numpy as np

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == "e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4"
with gzip.open(path, "rt") as handle:
    rows = list(csv.DictReader(handle))
assert len({(r["kind"], r["number"]) for r in rows}) == 226
old = np.array([r["kind"] == "old" for r in rows])
fresh = ~old
assert old.sum() == 160 and sum(r["kind"]=="fresh" for r in rows) == 66
site = np.array([v["place"] for v in rows])
t = np.array([float(v["clock"]) for v in rows])
day = (t//86400).astype(int)
gap = np.abs(day[:, None] - day[fresh]).min(axis=1)
y = np.array([float(v["after"]) for v in rows])
names = "ascent way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3".split()
raw = np.array([[float(v[s]) for s in names] for v in rows])
assert np.isfinite(raw).all() and np.isfinite(y).all()


def mass(d):
    u, i, n = np.unique(d, return_inverse=True, return_counts=True)
    return 1/(len(u)*n[i])


def fit(size=1, equal=True):
    train = old & (gap > size)
    print("purge", size, "equal dates", equal, "rows and dates for fit, test",
          train.sum(), len(set(day[train])), fresh.sum(), len(set(day[fresh])))
    print("closest hours", round(np.abs(t[train, None]-t[fresh]).min()/3600, 3),
          "unseen", sorted(set(site[fresh])-set(site[train])))
    wt = mass(day[train]) if equal else np.full(train.sum(), 1/train.sum())
    avg = y[train] @ wt
    sites = np.unique(site[train])
    out = [np.full(len(y), avg)]
    for fields in [[0], list(range(9)), [0,1,2], [0,3,4,5,6,7,8]]:
        a = np.column_stack((site[:, None] == sites, raw[:, fields]))
        z = a - wt @ a[train]
        sd = np.sqrt(wt @ (z[train]**2))
        x = z[:, sd>1e-12] / sd[sd>1e-12]
        m = x[train].T * wt
        coef = np.linalg.solve(m@x[train]+.1*np.eye(x.shape[1]), m@(y[train]-avg))
        out.append(avg + x@coef)
    return np.array(out).T


def loss(pred, keep, equal=True):
    d = day[keep]
    v = (pred[keep]-y[keep,None])**2
    a = mass(d)@v if equal else v.mean(axis=0)
    print(len(d),len(set(d)), " ".join(f"{z:.7f}" for z in [*a,a[0]-a[2],a[1]-a[2]]))


def run():
    predictions = fit()
    print("rows days MSE constant reference full directions activity, then gain vs constant and reference")
    loss(predictions, fresh)
    assert (old & (gap>1)).sum() >= 60 and len(set(day[fresh]))>=25
    errors = (predictions-y[:,None])**2
    dates = np.unique(day[fresh])
    daily = np.array([errors[fresh & (day==d)].mean(axis=0) for d in dates])
    dif = daily[:, :2] - daily[:, 2:3]
    g = np.random.default_rng(4387)
    sims = dif[g.integers(len(dates),size=(30000,len(dates)))].mean(axis=1)
    omit = (dif.sum(axis=0)-dif)/(len(dates)-1)
    for j in range(2):
        print("gain", ["vs constant","vs reference"][j], "percentile limits",
              np.round(np.percentile(sims[:, j], [2.5,97.5]), 7),
              "helped", int((dif[:, j]>0).sum()), "omit date",
              np.round([min(omit[:,j]),max(omit[:,j])],7))
    w = mass(day[fresh])
    err = predictions[fresh,1]-y[fresh]
    step = predictions[fresh,2]-predictions[fresh,1]
    slope = 2*w@(err*step)
    quad = w@(step**2)
    best = float(np.clip(-slope/(2*quad),0,1)) if quad else 0
    print("derivative, quadratic, optimistic weight, gain",
          *(round(x,8) for x in [slope,quad,best,-slope*best-quad*best**2]))
    loss(fit(equal=False),fresh,False)
    loss(fit(7),fresh)
    for p in sorted(set(site[fresh])):
        print("omit",p)
        loss(predictions,fresh & (site!=p))
    for a in [0,1]:
        print("ascent",a)
        loss(predictions,fresh & (raw[:,0]==a))
    print("UTC date  MSE constant reference full directions activity")
    for d, values in zip(dates,daily):
        print(date(1970,1,1)+timedelta(days=int(d)), *(f"{v:.7f}" for v in values))


if __name__ == "__main__":
    run()

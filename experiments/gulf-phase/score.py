"""Retrospective prediction of net echo direction, Gulf Rockhoppers."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import datetime, timezone
from math import log1p
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest


def rows(batch, name):
    with (root / batch / (name + ".csv")).open() as f:
        yield from csv.DictReader(f)


def features(pieces, clicks, m):
    x = []
    last = -2190
    for b in range(6):
        end = m - 30 - b * 360
        i = (end - 360 + 4080) // 30
        assert 0 <= i <= len(clicks) - 12
        block = [(t, v) for t, v in pieces if end - 360 < t <= end]
        up = [t-m for t, v in block if v <= -.3]
        if up:
            last = max(last, max(up))
        n = len(block)
        x.extend([len(up)/(n+3), sum(v >= .3 for _, v in block)/(n+3),
                  log1p(n), log1p(sum(clicks[i:i+12]))])
    elapsed, decline = -last/60, x[7]-x[3]
    return x + [elapsed, decline, elapsed*decline]


def panel(batch, blocked):
    touched, records = set(), []
    pieces, moments = defaultdict(list), defaultdict(dict)
    for r in rows(batch, "pieces"):
        pieces[r["encounter"]].append((int(r["at"]), float(r["way"])))
    for r in rows(batch, "moments"):
        if r["past_whole"] == "1":
            moments[r["encounter"]][int(r["moment"])] = r
    total = excluded = sparse = 0
    for r in rows(batch, "encounters"):
        total += 1
        clock = float(r["clock"])
        dates = {datetime.fromtimestamp(clock+s, timezone.utc).date() for s in (-4080, 0, 4320)}
        touched.update(dates)
        if dates & blocked:
            excluded += 1
            continue
        key = r["encounter"]
        controls = [m for m in range(-1800, -1079, 180) if m in moments[key]]
        if 0 not in moments[key] or len(controls) < 3:
            sparse += 1
            continue
        day = datetime.fromtimestamp(clock, timezone.utc).date()
        clicks = list(map(int, r["clicks"].split()))
        for m in [0] + controls:
            x = features(pieces[key], clicks, m)
            records.append((day, r["deployment"], key, m, x, moments[key][m]["net"],
                            .5 if m == 0 else .5/len(controls), m == controls[0]))
    print(batch, "total blocked sparse kept", total, excluded, sparse, total-excluded-sparse)
    return records, touched


def arrays(data):
    day, site, key, m, x, y, w, shifted = map(np.array, zip(*data))
    return day, site, m == 0, x, y, w, shifted


train, blocked = panel("known", set())
test, _ = panel("new", blocked)
_, _, call, x, y, w, _ = arrays(train)
days, sites, real, z, target, weights, shift = arrays(test)
a, b = x[call, -3:-1], z[real, -3:-1]
inside = ((b >= a.min(axis=0)) & (b <= a.max(axis=0))).all(axis=1)
dates = sorted(set(days))
print("dates, inside, test calls, test controls", len(dates), inside.sum(), real.sum(), (~real).sum())
if min(call.sum(), real.sum()) < 30 or len(dates) < 20 or inside.mean() < .8:
    raise SystemExit("Stop for coverage")

w /= w.sum()
y = y.astype(float)
target = target.astype(float)


def predict(X, Z):
    center = w @ X
    sd = np.sqrt(w @ ((X-center)**2))
    sd[np.ptp(X, axis=0) == 0] = 1
    A = (X-center)/sd
    intercept = w @ y
    coef = np.linalg.solve(A.T @ (w[:, None]*A) + .1*np.eye(A.shape[1]),
                           A.T @ (w*(y-intercept)))
    return intercept + (Z-center)/sd @ coef


pred = np.array([predict(x, z), predict(np.c_[x, call], np.c_[z, real]),
                 predict(np.c_[x, call], np.c_[z, shift])])
loss = (pred.T-target[:, None])**2


def average(mask):
    return np.mean([np.average(loss[idx], axis=0, weights=weights[idx])
                    for d in sorted(set(days[mask])) if (idx := mask & (days == d)).any()], axis=0)


def show(label, vals):
    print(label, *(f"{v:.8f}" for v in [*vals, vals[0]-vals[1]]))


print("MSE history call shifted history_minus_call")
daily = np.array([average(days == d) for d in dates])
for d, vals in zip(dates, daily):
    show(d, vals)
for site in sorted(set(sites)):
    show(site, average(sites == site))
show("call rows", average(real))
show("control rows", average(~real))
base, cue, moved = daily.mean(axis=0)
show("all", [base, cue, moved])
delta = daily[:, 0]-daily[:, 1]
boot = np.random.default_rng(4386).choice(delta, size=(10000, len(delta))).mean(axis=1)
lo, hi = np.quantile(boot, [.025, .975])
omit = (delta.sum()-delta)/(len(delta)-1)
print("gain percent, date interval, omission range",
      *(f"{v:.8f}" for v in (100*(1-cue/base), lo, hi, omit.min(), omit.max())))
print("passes", cue <= .98*base and lo > 0 and cue < moved)

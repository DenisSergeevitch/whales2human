"""Reconstruct #50 paired gains on S01. No motion files, new data or refit on later dates."""
import argparse
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import offset as o

DAYS = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
        "2015-03-19", "2015-03-26", "2015-03-31")
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def tab(path, data):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def units(root):
    path = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    meta = defaultdict(set)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in o.TAGS and r["Focal"] == "1.0":
                meta[r["Tag"]].add((r["Unit"], r["IDN"]))
    assert all(len(meta[t]) == 1 for t in o.TAGS)
    return {t: next(iter(v)) for t, v in meta.items()}


def components(samples):
    n = np.array([len(x) for x in samples])
    k, N = len(n), int(n.sum())
    means = np.array([x.mean() for x in samples])
    w = sum(((x - x.mean())**2).sum() for x in samples)/(N-k)
    b = n @ ((means - np.average(means, weights=n))**2) / (k-1)
    n0 = (N - (n @ n)/N)/(k-1)
    v = (b-w)/n0

    def residual(tau):
        weight = 1/(tau**2 + w/n)
        m = np.average(means, weights=weight)
        return weight @ ((means-m)**2) - chi2.ppf(.025, k-1)

    top = brentq(residual, 0, 10000) if residual(0) > 0 else 0.
    return dict(k=k, N=N, mean_ms=means.mean(), raw_mean_sd=means.std(ddof=1),
                within_var=w, within_sd=w**.5, between_MS=b, n0=n0, raw_tau2=v,
                tau=max(0., v)**.5, upper_Q=top,
                rate_cv2=max(0., (n.var(ddof=1)-n.mean())/n.mean()**2))


def main(root, out):
    out.mkdir(exist_ok=True, parents=True)
    meta = units(root)
    calls = o.read(root)
    # Only context() reads pressure. Empty input yields motion=None, never enters primary.
    o.pressure = lambda root, tag: ()
    log = io.StringIO()
    with redirect_stdout(log):
        events = o.collect(root, calls)
        assert all(0 < e.y <= 2000 and e.motion is None for e in events)
        scored = np.ones(len(events), dtype=bool)
        project = o.projector(calls)
        predict = o.folds(events, project)
        p = predict()
        o.summarize("primary", events, p, scored, True)
        matched = o.swap_test(events, scored, predict, p)
        o.own_check(calls, events, project)
        omits = {}
        for t in o.TAGS:
            sub = [e for e in events if e.b.tag != t]
            q = o.folds(sub, project, omit=t)()
            omits[t] = o.summarize("omit "+t, sub, q, np.ones(len(sub), bool))
    (out/"replay.txt").write_text(log.getvalue())
    print(log.getvalue())
    loss = o.errors(events, p)
    d = loss[:, 0] - loss[:, 1]
    bound = np.abs(p[:, 0]-p[:, 1])
    assert np.all(np.abs(d) <= bound+1e-9)
    tags = np.array([e.b.tag for e in events])
    samples = [d[tags == t] for t in o.TAGS]
    c = components(samples)
    assert (len(events), (d > 0).sum(), len(matched)) == (179, 112, 57)
    assert round(c["mean_ms"], 5) == 1.15928
    assert "as high 161 /999" in log.getvalue()
    days, leaves, recs, grouped = [], [], [], defaultdict(list)
    for tag, day, sample in zip(o.TAGS, DAYS, samples):
        m = tags == tag
        unit, animal = meta[tag]
        grouped[unit].append(sample.mean())
        rec = defaultdict(list)
        for e, value in zip(events, d):
            if e.b.tag == tag:
                rec[e.b.rec].append(value)
        recs.extend([np.array(a) for a in rec.values()])
        days.append(dict(day=day, tag=tag, unit=unit, focal_id=animal,
                         n=len(sample), files=len(rec), wins=int((sample > 0).sum()),
                         base=loss[m, 0].mean(), aug=loss[m, 1].mean(),
                         gain=sample.mean(), abs_ceiling=bound[m].mean(),
                         sd=sample.std(ddof=1) if len(sample)>1 else "",
                         gain_omit_refit=omits[tag]))
        leaves.append(dict(omit=tag, **components([d[tags == t] for t in o.TAGS if t != tag])))
    tab(out/"dates.csv", days)
    tab(out/"omissions.csv", leaves)
    c.update(equal_units_ms=np.mean([np.mean(x) for x in grouped.values()]),
             n_units=len(grouped), n_focal=len({x[1] for x in meta.values()}),
             day_ceiling=np.mean([x["abs_ceiling"] for x in days]),
             unit_ceiling=np.mean([np.mean([r["abs_ceiling"] for r in days if r["unit"] == u])
                                   for u in grouped]), pooled_ceiling=bound.mean(),
             rec_descriptive=components(recs))
    (out/"calibration.json").write_text(json.dumps(c, indent=2)+"\n")
    print(json.dumps(c, indent=2))
    # Row locators and derived forecasts only. No raw event times or source tables.
    tab(out/"paired.csv", [dict(tag=e.b.tag, B=e.b.row, A=e.a.row, base=p[i, 0],
                                aug=p[i, 1], gain=d[i], ceiling=bound[i])
                           for i, e in enumerate(events)])


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("root", type=Path)
    arg.add_argument("out", type=Path)
    a = arg.parse_args()
    main(a.root, a.out)

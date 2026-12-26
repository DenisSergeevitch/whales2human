"""Run the frozen two-site comparison. Usage: python -I run.py DATA OUTPUT"""
import csv
import datetime as dt
import math
import os
import sys
from collections import Counter
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracks

SITES = ["BLE", "NEC"]
LIMIT = math.log(2/.35)


def write(path, rows):
    names = dict.fromkeys(k for r in rows for k in r)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=names, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def features(rows):
    def col(k):
        return np.array([r[k] for r in rows], float)
    b, a, old = col("b1"), col("a1"), col("a0")
    d = b-col("b0")
    base = np.column_stack([
        b, b*b, d, abs(d), col("jb0"), col("jb1"), np.log(col("kb0")),
        np.log(col("kb1")), col("lb1"), col("height"), col("step"), col("n"),
        col("la1"), np.log(col("ka1")), col("angle")])
    cues = [abs(a-old), col("ja1"), abs(a-b)]
    future = [abs(col("a3")-col("a2")), col("ja3"), abs(col("a3")-b)]
    return base, cues, future, abs(b-col("b2")), abs(col("b3")-col("b2")), old, a, b


def weights(days):
    _, inv, count = np.unique(days, return_inverse=True, return_counts=True)
    return 1 / count[inv]  # sum equals number of dates


def ridge(x, y, w, test):
    w = w / w.sum()
    mu = w @ y
    z = x - w @ x
    sd = np.sqrt(w @ (z*z))
    sd[sd < 1e-12] = 1
    z /= sd
    beta = np.linalg.solve((z.T*w) @ z + .01*np.eye(x.shape[1]), z.T @ (w*(y-mu)))
    pred = mu + ((test-w @ x)/sd) @ beta
    return np.clip(pred, 0, LIMIT), beta[-1]


def fits(sites, days, mask, xs, y, multiple=None, all_rows=False):
    """Rows are test sites. Slopes are learned at the opposite site."""
    pred = np.full((len(y), len(xs)), np.nan)
    loss = np.empty((2, len(xs)))
    slopes = np.empty_like(loss)
    w = np.zeros(len(y))
    w[mask] = weights(days[mask])
    if multiple is not None:
        w *= multiple
    for i, name in enumerate(SITES):
        train = mask & (sites != name)
        test = mask & (sites == name)
        apply = (sites == name) if all_rows else test
        for j, x in enumerate(xs):
            pred[apply, j], slopes[i, j] = ridge(x[train], y[train], w[train], x[apply])
        loss[i] = np.average((pred[test]-y[test, None])**2, axis=0, weights=w[test])
    return loss, slopes, pred


def gain(loss):
    return 100*(1-loss[1:]/loss[0])


def week_refits(sites, days, weeks, ok, xs, target):
    lookup = []
    for s in SITES:
        wk = np.unique(weeks[ok & (sites == s)])
        ix = np.flatnonzero(ok & (sites == s))
        lookup.append((len(wk), ix, np.searchsorted(wk, weeks[ix])))
    rng = np.random.default_rng(2986)
    samples = []
    mult = np.zeros(len(days))
    for _ in range(3999):
        for n, ix, group in lookup:
            mult[ix] = np.bincount(rng.integers(n, size=n), minlength=n)[group]
        loss, _, _ = fits(sites, days, ok, xs, target, mult)
        samples.append(gain(loss.mean(axis=0)))
    return np.quantile(samples, [.00833333, .99166667], axis=0)


def score(rows, output):
    sites = np.array([r["site"] for r in rows])
    days = np.array([r["day"] for r in rows])
    weeks = np.array([dt.date.fromisoformat(d).strftime("%G-W%V") for d in days])
    base, cues, future, y, delayed, old, a, b = features(rows)
    ok = np.isfinite(y)
    main = [base] + [np.column_stack([base, c]) for c in cues]
    larger = np.column_stack([base, old, a])
    rich = [larger] + [np.column_stack([larger, c]) for c in cues]
    after = [np.column_stack([base, c]) for c in future]
    stale = np.column_stack([base, abs(old-b)])
    lines = []

    def report(*args):
        lines.append(" ".join(map(str, args)))

    def compare(label, subset, xs=main, target=y):
        names = ["base", "H1", "H2", "H3"]
        if label == "future":
            names += ["late1", "late2", "late3"]
        if label == "stale":
            names += ["old3"]
        report("\n"+label, *names)
        for s in SITES:
            at = subset & (sites == s)
            report(s, "rows", at.sum(), "dates", len(set(days[at])), "weeks", len(set(weeks[at])))
            if not at.any():
                report("unsupported")
                return None
        loss, slopes, pred = fits(sites, days, subset, xs, target, all_rows=label == "primary")
        for i, name in enumerate(SITES):
            report("test", name, "MSE", *[f"{x:.10f}" for x in loss[i]])
            report("train", SITES[1-i], "cue slopes", *[f"{x:.8f}" for x in slopes[i, 1:]])
            report("test", name, "gain %", *[f"{x:+.5f}" for x in gain(loss[i])])
        report("both MSE", *[f"{x:.10f}" for x in loss.mean(axis=0)])
        report("both gain %", *[f"{x:+.5f}" for x in gain(loss.mean(axis=0))])
        return pred

    report("All rows", len(y), "measured", ok.sum(), "missing", (~ok).sum())
    pred = compare("primary", ok)
    if pred is None:
        return "\n".join(lines)+"\n"
    for i, r in enumerate(rows):
        r.update(zip(["base", "H1", "H2", "H3"], pred[i]))
    report("Gain intervals, 3999 week refits, H1 H2 H3")
    for bound in week_refits(sites, days, weeks, ok, main, y):
        report(*[f"{x:+.5f}" for x in bound])
    heavy = []
    for s in SITES:
        counts = Counter(weeks[ok & (sites == s)])
        heavy.append(min(counts, key=lambda w: (-counts[w], w)))
    report("Busiest weeks", *heavy)
    compare("omit", ok & ~np.isin(weeks, heavy))
    compare("richer", ok, rich)
    compare("sperm", ok & np.array([bool(r["sperm"]) for r in rows]))
    compare("agree", ok & np.array([bool(r["agree"]) for r in rows]))
    compare("delayed", np.isfinite(delayed), target=delayed)
    compare("future", ok & np.isfinite(future[0]), main+after)
    compare("stale", ok, main+[stale])

    report("\nMisses and availability")
    losses = (pred-y[:, None])**2
    for s in SITES:
        ix = sites == s
        report(s, "issued", ix.sum(), "missing", (ix & ~ok).sum())
        for h, cue in enumerate(cues, 1):
            mid = np.median(cue[ix])
            low, high = ix & (cue < mid), ix & (cue >= mid)
            delta = losses[ix & ok, 0] - losses[ix & ok, h]
            report("H"+str(h), "median", f"{mid:.6f}", "missing below",
                   f"{(low & ~ok).sum()}/{low.sum()}", "at/above",
                   f"{(high & ~ok).sum()}/{high.sum()}", "better/equal/worse",
                   (delta > 0).sum(), (delta == 0).sum(), (delta < 0).sum())
    # Difference in squared errors is linear in y. A missing label can
    # therefore be completed adversarially at either endpoint.
    top = np.maximum(b-math.log(.35), math.log(2)-b)
    limits = []
    for substitute in [0, top]:
        err = (pred-np.where(ok, y, substitute)[:, None])**2
        limits.append(err[:, :1]-err[:, 1:])
    for func in [np.minimum, np.maximum]:
        delta = func(*limits)
        by_site = [np.average(delta[sites == s], axis=0, weights=weights(days[sites == s]))
                   for s in SITES]
        report("Completion", func.__name__, *[f"{x:+.10f}" for x in np.mean(by_site, axis=0)])

    daily = []
    for d in np.unique(days):
        take = days == d
        at = take & ok
        r = dict(site=sites[take][0], day=d, files=len({rows[i]["recording"]
                 for i in np.flatnonzero(take)}), issued=take.sum(), scored=at.sum())
        if at.any():
            r.update(zip(["base", "H1", "H2", "H3"], [f"{x:.10f}" for x in losses[at].mean(axis=0)]))
        daily.append(r)
    write(output / "dates.csv", daily)
    return "\n".join(lines)+"\n"


def main(data, output):
    output.mkdir(parents=True, exist_ok=True)
    rows, counts = tracks.extract(data)
    fields = dict.fromkeys(k for entry in counts for k in entry)
    counts = [{k: entry.get(k, 0) for k in fields} for entry in counts]
    write(output / "counts.csv", counts)
    report = score(rows, output)
    write(output / "issues.csv", rows)
    (output / "scores.txt").write_text(report, encoding="utf-8", newline="\n")
    print(report, end="")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

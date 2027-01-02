"""Forecast a break using only fixed prefix statistics. No model selection on test."""

import datetime
import math
import json
import numpy as np
from scipy.special import expit
from inputs import DEPLOY, table, save
from sectors import timeof, active, CFG, duckdb, scan, build, C5

features = ["n0", "pace", "mad", "level", "motion", "alt", "n", "db", "age", "last"]
basecols = [a + "_" + b for a in ("A", "B") for b in features] + [
    "B_recent",
    "phase",
    "B_rapid",
    "angle",
    "scene",
    "sectors",
    "cut",
    "hat",
    "sav",
    "sin",
    "cos",
]
labels = ("own", "base", "cue", "placebo")


def week(code):
    dt = datetime.datetime.strptime(code, "%Y%m%d")
    return (dt - datetime.timedelta(dt.weekday())).strftime("%Y%m%d")


def design(rows):
    info = []
    for r in rows:
        sec = (timeof(r["stamp"]) + int(r["cut"])) % 86400
        x = dict(
            r,
            hat=int(r["deployment"].startswith("HAT")),
            sav=int(r["deployment"].startswith("SAV")),
            sin=math.sin(sec * 2 * math.pi / 86400),
            cos=math.cos(sec * 2 * math.pi / 86400),
        )
        info.append(
            [
                math.log1p(float(x[k]))
                if k in ("B_n", "A_n", "A_n0", "B_n0", "B_recent", "scene", "sectors")
                else float(x[k])
                for k in basecols
            ]
        )
    return np.array(info)


def prob(x, y):
    if len(np.unique(y)) < 2:
        raise ValueError("missing class")
    reg = np.diag([0] + [10] * (x.shape[1] - 1))
    b = np.zeros(x.shape[1])
    for k in range(80):
        p = expit(x @ b)
        grad = x.T @ (p - y) + reg @ b
        if np.max(abs(grad)) < 1e-8:
            break
        w = p * (1 - p)
        b -= np.linalg.solve((x.T * w) @ x + reg, grad)
    else:
        raise RuntimeError("Newton")
    return b


def estimate(y, p, q, days, mask, seed=4097):
    if not mask.any():
        return dict(n=0)
    d = days[mask]
    n = int(mask.sum())
    a = y[mask]
    b = p[mask]
    c = q[mask]
    f = (a - b) ** 2
    g = (a - c) ** 2
    dates, ix = np.unique(d, return_inverse=True)
    means = lambda x: np.bincount(ix, weights=x) / np.bincount(ix)
    gain = means(f - g)
    w, k = np.unique([week(t) for t in dates], return_inverse=True)
    wg = np.bincount(k, weights=gain)
    wc = np.bincount(k)
    rng = np.random.default_rng(seed)
    draws = rng.integers(len(w), size=(10000, len(w)))
    boots = wg[draws].sum(axis=1) / wc[draws].sum(axis=1)
    loo = ((wg.sum() - wg) / (wc.sum() - wc)) if len(w) > 1 else None
    return dict(
        n=n,
        lost=int(a.sum()),
        dates=len(dates),
        weeks=len(w),
        positive_days=int((gain > 0).sum()),
        actual=float(means(a).mean()),
        mean_P=float(means(b).mean()),
        mean_Q=float(means(c).mean()),
        brier_P=float(means(f).mean()),
        brier_Q=float(means(g).mean()),
        gain=float(gain.mean()),
        pooled=float((f - g).mean()),
        limits=np.quantile(boots, [0.025, 0.975]).tolist(),
        left_out_range=[float(loo.min()), float(loo.max())] if loo is not None else None,
        undefined=int((~np.isfinite(boots)).sum()),
    )


def analyze(data, output=None):
    days = np.array([r["date"] for r in data])
    train = days < "20191024"
    test = days >= "20191118"
    if not (train ^ test).all():
        raise ValueError("dates not disjoint")
    y = np.array([int(r["y"]) for r in data])
    rapid = np.array([int(r["A_rapid"]) for r in data])
    late = np.array([int(r["older"]) for r in data])
    sites = np.array([r["deployment"][:3] for r in data])
    raw = design(data)
    mu = raw[train].mean(axis=0)
    dev = raw[train].std(axis=0)
    keep = dev > 1e-10
    X = np.clip((raw - mu) / np.where(keep, dev, np.inf), -4, 4)
    base = np.column_stack([np.ones(len(X)), X])
    cols = [0] + [
        j + 1 for j, k in enumerate(basecols) if not k.startswith("A_") and k != "angle"
    ]
    matrices = [
        base[:, cols],
        base,
        np.column_stack([base, rapid]),
        np.column_stack([base, late]),
    ]
    results = {}
    p = {}
    betas = {}
    for name, z in zip(labels, matrices, strict=True):
        coefs = prob(z[train], y[train])
        betas[name] = coefs.tolist()
        p[name] = expit(z @ coefs)
    results["coefficients"] = {n: betas[n][-1] for n in ["cue", "placebo"]}
    results["train"] = dict(
        n=int(train.sum()),
        dates=len(set(days[train])),
        lost=int(y[train].sum()),
        rapid=int(rapid[train].sum()),
        exposed_loss=int(y[train & (rapid == 1)].sum()),
    )
    results["decisions"] = {}
    for name, mask in [
        ("all", test),
        ("rapid", test & (rapid == 1)),
        ("ordinary", test & (rapid == 0)),
    ] + [(z, test & (sites == z) & (rapid == 1)) for z in sorted(set(sites))]:
        results["decisions"][name] = {
            f"{a}_{b}": estimate(y, p[a], p[b], days, mask)
            for a, b in [("base", "cue"), ("own", "base"), ("placebo", "cue")]
        }
    if output is not None:
        (output / "primary.json").write_text(json.dumps(results, indent=2))
        rec = [
            dict(
                y=int(y[i]),
                **dict(zip(basecols, raw[i])),
                fast=int(rapid[i]),
                old=int(late[i]),
                **{u: p[u][i] for u in labels},
            )
            for i in range(len(data))
        ]
        # Keep the outcome split separate from the history phase column.
        for i, r in enumerate(rec):
            r["train"] = int(train[i])
        save(output / "primary.design.csv", rec)
        save(output / "dates.csv", [dict(date=d) for d in days])
        report = []
        for d in sorted(set(days[test])):
            sel = (days == d) & (rapid == 1)
            i = days == d
            err = lambda k: (p[k] - y) ** 2
            gain = err("base") - err("cue")
            report.append(
                dict(
                    date=d,
                    n=int(i.sum()),
                    exposed=int(sel.sum()),
                    loss=int(y[sel].sum()),
                    overall=gain[i].mean(),
                    cue=gain[sel].mean() if sel.any() else "",
                    difference=(err("placebo") - err("cue"))[sel].mean() if sel.any() else "",
                )
            )
        save(output / "primary.day.csv", report)
    return results, p


def verify_prefix(stream, item, group):
    cut = int(item["cut"])
    pr = stream[(stream[:, 0] >= cut - 50) & (stream[:, 0] < cut)]
    candidates = build(pr[pr[:, 0] < cut - 5], pr[pr[:, 0] >= cut - 5], cut)
    for (new, v), r in zip(candidates, group, strict=True):
        assert all(abs(float(r[k]) - z) < 1e-9 for k, z in new.items())
        future = stream[(stream[:, 0] > cut + 0.25) & (stream[:, 0] <= cut + 3.25)]
        assert int(np.count_nonzero(future[:, 2:5] @ v >= C5)) == int(r["follow"])
    # Insert an exact-cutoff copy and replace the future, then take the same prefix.
    fake = pr[-1].copy()
    fake[0] = cut
    changed = np.vstack([pr, fake, stream[stream[:, 0] >= cut]])
    changed[changed[:, 0] >= cut, 1:] = 0
    altered, _ = scan(item["deployment"], item["stamp"], cut + 4, changed)
    at = [row for row in altered if row["cut"] == cut]
    assert len(at) == len(group)
    assert all(
        alt[k] == r[k]
        for r, alt in zip(group, at, strict=True)
        for k in r
        if k not in {"follow", "other_follow", "y"}
    )


def run(data, out, idx):
    days = {
        (r["recorder"], r["day"]): r["kind"]
        for r in table(data / "raw/experiments/whale-minutes/days.csv")
    }
    panel = []
    cuts = checks = triggers = 0
    with duckdb.connect(":memory:", config=CFG) as db:
        for rec in DEPLOY:
            rows = []
            for stamp, z in active(data, db, rec, idx[rec]):
                found, _ = scan(rec, stamp, idx[rec][stamp], z)
                rows.extend(found)
            selected = {}
            for rapid in (1, 0):
                q = sorted(set((r["stamp"], r["cut"]) for r in rows if r["A_rapid"] == rapid))
                for j in np.unique(np.linspace(0, len(q) - 1, min(30, len(q)), dtype=int)):
                    selected[q[j]] = []
            for r in rows:
                k = (r["stamp"], r["cut"])
                if k in selected:
                    selected[k].append(r)
            for stamp, z in active(data, db, rec, sorted({s for s, t in selected})):
                for (s, t), group in list(selected.items()):
                    if s == stamp:
                        verify_prefix(z, group[0], group)
                        checks += len(group)
                        cuts += 1
                        triggers += sum(r["A_rapid"] for r in group)
                        del selected[s, t]
            assert not selected
            print(rec, len(rows), "forecast opportunities", flush=True)
            panel.extend(rows)
    print("Prefix tests", cuts, checks, triggers, flush=True)
    reports = []
    for label, keep in [
        ("all", lambda d: True),
        ("exclude_other", lambda d: d != "other"),
        ("sperm", lambda d: d == "sperm"),
    ]:
        subset = [r for r in panel if keep(days.get((r["deployment"], r["date"]), ""))]
        # Sensitivity only. Whole-day marks are never covariates.
        fit, _ = analyze(subset, out if label == "all" else None)
        exposed = fit["decisions"]["rapid"]["base_cue"]
        reports.append(
            dict(
                mask=label,
                training=fit["train"]["n"],
                test=fit["decisions"]["all"]["base_cue"]["n"],
                triggers=exposed["n"],
                dates=exposed["dates"],
                weeks=exposed["weeks"],
                gaps=exposed["lost"],
                gain=round(exposed["gain"], 10),
                pooled=round(exposed["pooled"], 10),
                low=round(exposed["limits"][0], 10),
                high=round(exposed["limits"][1], 10),
            )
        )
    save(out / "forecast.csv", reports)
    print("Gain by day", reports[0]["gain"])

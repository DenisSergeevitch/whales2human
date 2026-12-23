"""Produce auditable per-day denominators, influence and negative controls."""

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from inventory import put, read_rows
from model import compare, dataset, design, grouped


def mean(a):
    return float(np.mean(a)) if len(a) else None


def losses(v):
    a = [r for r in v if r["y"] != "?"]
    scores = [mean([(float(r[k]) - float(r["y"])) ** 2 for r in a]) for k in ("p0", "p1")]
    return {"brier0": scores[0], "brier1": scores[1], "gain": scores[0] - scores[1] if a else None}


def coverage(v):
    counts = Counter((r["cue"], r["y"]) for r in v)
    return {
        label + "_" + tail: counts[k, l]
        for label, k in [("cue", "1"), ("ordinary", "0")]
        for tail, l in [("hit", "1"), ("no", "0"), ("unknown", "?")]
    }


def results(root):
    rows = dataset(root)
    clips = [r for s in ["train", "test"] for r in read_rows(root / (s + "-clips.csv"))]
    x, c, y, train, g = design(rows)
    test = ~train
    known = test & np.isfinite(y)
    beta, delta, p, q = compare(x, c, y, train, g)
    out = []
    for day in sorted({f["date"] for f in clips}):
        fs = [f for f in clips if f["date"] == day]
        ok = [f for f in fs if f["calibrated"] == "1"]
        v = [r for r in rows if r["date"] == day]
        out.append(
            dict(
                date=day,
                group=fs[0]["group"],
                split=fs[0]["split"],
                sites="/".join(sorted({f["site"] for f in fs})),
                files=len(fs),
                calibrated=len(ok),
                starts=sum(int(f["starts"]) for f in ok),
                pairs=sum(int(f["active_pairs"]) for f in ok),
                **coverage(v),
                **losses(v),
            )
        )
    put(root / "days.csv", out)
    controls = []
    for col in ["cue", "lag", "future"]:
        h = np.array([int(r[col]) for r in rows])
        b, v, _, _ = compare(x, h, y, train, g)
        controls.append(
            {
                "signal": col,
                "exposed": int(sum(h[known])),
                "hits": int(h[known] @ y[known]),
                "beta": b,
                "gain": mean(v),
                "groups": len(v),
            }
        )
    put(root / "controls.csv", controls)
    # Rotate recorded cue labels among opportunities in the same file.
    rng = np.random.default_rng(777)
    files = np.array([r["file"] for r in rows])
    idx = [np.flatnonzero(files == f) for f in sorted(set(files))]
    rotated = []
    for _ in range(400):
        h = c.copy()
        for ix in idx:
            if len(ix) > 1:
                h[ix] = np.roll(c[ix], rng.integers(1, len(ix)))
        b, v, _, _ = compare(x, h, y, train, g)
        if len(v):
            rotated.append(v.mean())
    print(
        "rotation 2.5/50/97.5 percentiles",
        np.percentile(rotated, [2.5, 50, 97.5]) if rotated else None,
    )
    print("rotation >= observed", sum(d >= delta.mean() for d in rotated), len(rotated))
    loo = []
    check = json.loads((root / "check.json").read_text())
    for h in sorted(set(g)):
        training = h in g[train]
        z = g != h
        b, d, _, _ = compare(x[z], c[z], y[z], train[z], g[z])
        key = "omit_train" if training else "omit_test"
        alt = check[key][h]["gain"]
        if len(d):
            assert abs(alt - d.mean()) < 1e-7
        else:
            assert alt is None
        loo.append(
            {
                "split": "train" if training else "test",
                "omit": h,
                "groups": len(d),
                "beta": b,
                "gain": mean(d),
                "independent": alt,
            }
        )
    put(root / "influence.csv", loo)
    if len(delta):
        assert abs(check["gain"] - delta.mean()) < 1e-7
        assert abs(check["beta_A"] - beta) < 1e-7
        for r in out:
            if r["split"] == "test" and r["gain"] is not None:
                assert abs(r["gain"] - check["by_date"][r["date"]]["gain"]) < 1e-7
    ids = {r["event"]: r for r in rows}
    pairs = [(r, ids[r["match"]]) for r in rows if r["split"] == "test" and r["match"]]
    print(
        "prior matched, known joint labels", len(pairs), Counter((a["y"], b["y"]) for a, b in pairs)
    )
    print("test", coverage([r for r in rows if r["split"] == "test"]))
    print("test groups with known exposure", sorted(set(g[known & (c == 1)])))
    if test.any():
        # Assign the worse (better) of y=0 and y=1 per unknown decision.
        # Pure bounds conditional on the fitted models, not imputations.
        a = p**2 - q**2
        b = (p - 1) ** 2 - (q - 1) ** 2
        bounds = [
            grouped(np.where(np.isfinite(y), (p - y) ** 2 - (q - y) ** 2, u)[test], g[test]).mean()
            for u in [np.minimum(a, b), np.maximum(a, b)]
        ]
        print("gain bounds", bounds)
        for j in [1, 0]:
            v = y[test & (c == j)]
            print("risk bounds", j, (np.nansum(v), np.nansum(v) + np.isnan(v).sum()), len(v))
    print("test score", check["brier0"], check["brier1"], check["gain"])
    print(
        "without sounder sites",
        mean(grouped(((p - y) ** 2 - (q - y) ** 2)[k], g[k]))
        if (k := known & np.array([r["site"] not in ("VAC", "HAT", "JAX") for r in rows])).any()
        else None,
    )


if __name__ == "__main__":
    results(Path(sys.argv[1]))

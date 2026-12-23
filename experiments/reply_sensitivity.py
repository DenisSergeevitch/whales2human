#!/usr/bin/env python3
"""How strong a planted coda reply does a date-held-out forecast detect?

Plan: reply-sensitivity-plan.md. Exploratory diagnostic of a test design.
Usage: python3 -I experiments/reply_sensitivity.py sperm-whale-dialogues.csv [--corpora N]
Needs NumPy.
"""
import csv
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = "106a 114b 119b 061b 078a 085a 090b".split()
LATER = "091b 097a 100b 115b 133b 134a".split()
EDGES = np.array([0, 1, 2, 3, 5, 8, 13, 21, 34, 1e9])
SHARES = (0.0, 0.1, 0.2, 0.3, 0.5)
T95 = {2: 2.9200, 3: 2.3534, 4: 2.1318, 5: 2.0150, 6: 1.9432, 7: 1.8946, 8: 1.8595,
       9: 1.8331, 10: 1.8125, 11: 1.7959, 12: 1.7823}
SEED = 140


def load(path):
    data = open(path, "rb").read()
    if hashlib.sha256(data).hexdigest() != SHA:
        sys.exit("S01 dialogue table: SHA-256 differs from the plan")
    recs = defaultdict(lambda: defaultdict(list))
    rows = defaultdict(int)
    for r in csv.DictReader(data.decode("utf-8").splitlines()):
        tag = r["REC"][2:6]
        rows[tag] += 1
        recs[tag, r["REC"]][r["Whale"]].append((float(r["TsTo"]), float(r["Duration"])))
    for tag in LATER:  # the plan names the tag with the most rows on each later date
        if any(t[:3] == tag[:3] and rows[t] > rows[tag] for t in rows):
            sys.exit(f"{tag} is not the largest tag on its date")
    pairs = []
    for (tag, rec), who in sorted(recs.items()):
        if tag not in DEV + LATER:
            continue
        top = sorted(who.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:2]
        if len(top) < 2 or len(top[1][1]) < 5:
            continue
        a, b = (np.array(sorted(v)) for _, v in top)
        pairs.append(dict(date=tag[:3], dev=tag in DEV, tA=a[:, 0], dA=a[:, 1], tB=b[:, 0], dB=b[:, 1]))
    return pairs


def bins(x):
    """One-hot over EDGES plus a missing column."""
    miss = np.isnan(x)
    k = np.clip(np.searchsorted(EDGES, np.where(miss, 0, x), side="right") - 1, 0, len(EDGES) - 2)
    m = np.zeros((len(x), len(EDGES)))
    m[np.arange(len(x)), k] = 1
    m[miss, :] = 0
    m[miss, -1] = 1
    return m


def rows(tL, tP, dP):
    """Grid rows for listener starts tL and partner starts tP, durations dP."""
    g = np.arange(tL[0], max(tL[-1], tP[-1]), 1.0)
    if len(g) < 3:
        return None
    i = np.searchsorted(tL, g, side="right") - 1
    since = g - tL[i]
    last = np.where(i >= 1, tL[i] - tL[np.maximum(i - 1, 0)], np.nan)
    n30 = i - (np.searchsorted(tL, g - 30, side="right") - 1)
    y = (np.searchsorted(tL, g + 2.0, side="right") - 1 > i).astype(float)
    own = np.c_[bins(since), bins(last), np.minimum(n30, 10) / 10.0]
    j = np.searchsorted(tP, g, side="right") - 1
    ok = j >= 0
    jj = np.maximum(j, 0)
    ts = np.where(ok, g - tP[jj], np.nan)
    sounding = ok & (g < tP[jj] + dP[jj])
    fine = np.stack([(ts >= a) & (ts < a + 0.5) for a in (0, 0.5, 1.0, 1.5)], 1)
    return own, np.c_[own, bins(ts), sounding, fine], y


def collapse(x, y):
    """Unique feature rows with their counts and successes."""
    u, inv = np.unique(x, axis=0, return_inverse=True)
    inv = inv.ravel()
    return u, np.bincount(inv, minlength=len(u)).astype(float), np.bincount(inv, weights=y, minlength=len(u))


def build(pairs):
    """Per date: collapsed own-history table and collapsed full table."""
    parts = defaultdict(lambda: [[], [], []])
    for p in pairs:
        for tL, tP, dP in ((p["tB"], p["tA"], p["dA"]), (p["tA"], p["tB"], p["dB"])):
            r = rows(tL, tP, dP)
            if r is not None:
                for k in range(3):
                    parts[p["date"]][k].append(r[k])
    out = {}
    for date, (own, full, y) in parts.items():
        y = np.concatenate(y)
        if len(y) >= 20:
            out[date] = (collapse(np.vstack(own), y), collapse(np.vstack(full), y))
    return out


def fit(x, n, k):
    x = np.c_[np.ones(len(x)), x]
    w = np.zeros(x.shape[1])
    pen = np.ones(x.shape[1])
    pen[0] = 0
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ w))
        grad = x.T @ (n * p - k) + pen * w
        hess = (x * (n * p * (1 - p))[:, None]).T @ x + np.diag(pen + 1e-9)
        step = np.linalg.solve(hess, grad)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


def loss(w, x, n, k):
    p = np.clip(1 / (1 + np.exp(-(np.c_[np.ones(len(x)), x] @ w))), 1e-9, 1 - 1e-9)
    return -(k * np.log(p) + (n - k) * np.log(1 - p)).sum()


def gains(tables, dates):
    """Leave one date out. Returns the summaries and the per-date gain and row counts."""
    dates = [d for d in dates if d in tables]
    g, m, used = [], [], []
    for held in dates:
        l = []
        for which in (0, 1):
            x, n, k = (np.concatenate([tables[d][which][j] for d in dates if d != held]) for j in range(3))
            if k.sum() == 0 or k.sum() == n.sum():
                break
            l.append(loss(fit(x, n, k), *tables[held][which]))
        if len(l) == 2:
            rows_held = tables[held][0][1].sum()
            g.append((l[0] - l[1]) / rows_held)
            m.append(rows_held)
            used.append(held)
    g, m = np.array(g), np.array(m)
    t = g.mean() / (g.std(ddof=1) / np.sqrt(len(g))) if len(g) > 2 and g.std() > 0 else 0.0
    return dict(dates=len(g), mean=g.mean(), pooled=(g * m).sum() / m.sum(), t=t, by_date=list(zip(used, m, g)),
                r1=bool(g.mean() > 0 and t >= T95.get(len(g) - 1, 9e9)))


def rotate(p, rng):
    t0 = min(p["tA"][0], p["tB"][0])
    # the span ends with the last coda, not at its start: otherwise B's first and last starts can wrap onto one time
    span = max(max(p["tA"][-1] + p["dA"][-1], p["tB"][-1] + p["dB"][-1]) - t0, 1.0)
    shift = rng.uniform(30, span - 30) if span > 90 else rng.uniform(0.25, 0.75) * span
    tb = (p["tB"] - t0 + shift) % span + t0
    assert len(np.unique(tb)) == len(np.unique(p["tB"])), "rotation merged two starts"
    o = np.argsort(tb)
    return dict(p, tB=tb[o], dB=p["dB"][o])


def plant(p, share, rng):
    tB = p["tB"].copy()
    free = np.ones(len(tB), bool)
    moved = 0
    # random order: in time order a B with too few codas ends up packed after A's first codas
    for a in rng.permutation(p["tA"][rng.random(len(p["tA"])) < share]):
        if not free.any():
            break
        cand = np.flatnonzero(free)
        j = cand[np.argmin(np.abs(tB[cand] - a))]
        tB[j] = a + rng.uniform(0.3, 2.0)
        free[j] = False
        moved += 1
    o = np.argsort(tB)
    return dict(p, tB=tB[o], dB=p["dB"][o]), moved


def corpus(pairs, share, rng):
    out, moved = [], 0
    for p in pairs:
        q, k = plant(rotate(p, rng), share, rng)
        out.append(q)
        moved += k
    tables = build(out)
    return moved / sum(len(p["tA"]) for p in pairs), {s: gains(tables, d) for s, d in SETS.items()}


SETS = {}


def main():
    args = sys.argv[1:]
    n = 200
    if "--corpora" in args:
        i = args.index("--corpora")
        n = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    pairs = load(args[0])
    SETS["13 dates"] = sorted({p["date"] for p in pairs})
    SETS["7 development dates"] = sorted({p["date"] for p in pairs if p["dev"]})
    real_tables = build(pairs)
    big = max(real_tables, key=lambda d: real_tables[d][0][1].sum())
    for s in list(SETS):  # post hoc after review: the same without the date that holds most rows
        SETS[f"{s} without {big}"] = [d for d in SETS[s] if d != big]
    print(f"pairs {len(pairs)} on {len(SETS['13 dates'])} dates, "
          f"{sum(p['dev'] for p in pairs)} on {len(SETS['7 development dates'])} development dates, "
          f"A codas {sum(len(p['tA']) for p in pairs)}, B codas {sum(len(p['tB']) for p in pairs)}")
    real = {s: gains(real_tables, d) for s, d in SETS.items()}
    rng = np.random.default_rng(SEED)
    null = [corpus(pairs, 0.0, rng)[1] for _ in range(n)]
    runs = {share: [corpus(pairs, share, rng) for _ in range(n)] for share in SHARES}
    for s in SETS:
        base_mean = np.array([c[s]["mean"] for c in null])
        base_pool = np.array([c[s]["pooled"] for c in null])
        cut_mean, cut_pool = np.quantile(base_mean, 0.95), np.quantile(base_pool, 0.95)
        print(f"\n== {s}: {real[s]['dates']} scored, {n} corpora per row, "
              f"Monte Carlo standard error of a rate at most {0.5 / np.sqrt(n):.3f} ==")
        print(f"thresholds from unplanted rotations: date mean {cut_mean:+.5f}, pooled {cut_pool:+.5f} nats")
        print("planted share, realised share, mean date gain, mean pooled gain, R1 t-test, R2 date mean, R3 pooled")
        first = {}
        for share in SHARES:
            res = [c[1][s] for c in runs[share]]
            rate = (np.mean([r["r1"] for r in res]), np.mean([r["mean"] > cut_mean for r in res]),
                    np.mean([r["pooled"] > cut_pool for r in res]))
            print(f"{share:.1f}, {np.mean([c[0] for c in runs[share]]):.3f}, "
                  f"{np.mean([r['mean'] for r in res]):+.5f}, {np.mean([r['pooled'] for r in res]):+.5f}, "
                  f"{rate[0]:.3f}, {rate[1]:.3f}, {rate[2]:.3f}")
            for name, v in zip(("R1", "R2", "R3"), rate):
                if share == 0:
                    first[name] = "invalid" if v > 0.10 else None
                elif first[name] is None and v >= 0.80:
                    first[name] = share
        print("smallest planted share found in at least 80% of corpora:",
              ", ".join(f"{k} {'none' if v is None else v}" for k, v in first.items()))
        valid = {k: v for k, v in first.items() if v != "invalid"}
        hit = [k for k, v in valid.items() if v is not None and v <= 0.2]
        if s == "7 development dates":
            verdict = ("bounded" if valid and len(hit) == len(valid) else
                       "blind" if not hit else "depends on the rule: " + " ".join(hit) + " reach 0.2")
            print("VERDICT for the usual 7-date design:", verdict)
        r = real[s]
        print(f"real S01: mean date gain {r['mean']:+.5f} (rank tail {(1 + (base_mean >= r['mean']).sum()) / (1 + n):.3f}), "
              f"pooled {r['pooled']:+.5f} (rank tail {(1 + (base_pool >= r['pooled']).sum()) / (1 + n):.3f}), "
              f"t {r['t']:+.2f}, R1 {'yes' if r['r1'] else 'no'}")
        total = sum(m for _, m, _ in r["by_date"])
        print("real S01 by held-out date (date, grid rows, share of rows, gain): "
              + "; ".join(f"{d}, {int(m)}, {m / total:.3f}, {g:+.5f}" for d, m, g in r["by_date"]))


if __name__ == "__main__":
    main()

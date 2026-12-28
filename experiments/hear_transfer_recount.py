"""Separately written recount of the Hear . transferred re-check primary.

Rebuilds blocks and folds from the plan text with the csv module (no pandas),
reclassifies every coda, reruns the block bootstrap and prints the verdict.
    python3 -I experiments/hear_transfer_recount.py PATH/pacific_coda_data.csv
"""
import csv
import math
import sys
from datetime import date

import numpy as np

MISSING = {"", "NA", "#N/A", "NaN", "nan", "N/A", "NULL"}


def read(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["coda_type"] in MISSING:
                continue
            n = int(float(r["nclicks"]))
            ici = [float(r[f"ICI{i}"]) for i in range(1, n)]
            rows.append({
                "lab": str(int(float(r["coda_type"]))), "n": n, "ici": ici,
                "dur": float(r["duration"]), "loc": r["loc"], "d": r["date"],
                "g": r["grpvar"], "clan": r["clan_name"] if r["clan_name"] not in MISSING
                else "none"})
    return rows


def make_folds(rows):
    # block id per (loc, date) following plan steps 1-4
    by_loc = {}
    for r in rows:
        by_loc.setdefault(r["loc"], set()).add(r["d"])
    bid, bstart = {}, {}
    for loc, ds in by_loc.items():
        last = None
        for d in sorted(x for x in ds if len(x) == 10):
            t = date(int(d[:4]), int(d[5:7]), int(d[8:10]))
            if last is None or (t - last).days > 3:
                name = (loc, d)
                bstart[name] = t
            bid[(loc, d)] = name
            last = t
        for d in ds:
            if len(d) != 10:
                bid[(loc, d)] = (loc, "Y" + d)
                bstart[(loc, "Y" + d)] = date(int(d[:4]), 1, 1)
    # merge blocks sharing a grpvar (repeat until stable)
    lab = {b: b for b in bstart}
    changed = True
    while changed:
        changed = False
        g2 = {}
        for r in rows:
            b = lab[bid[(r["loc"], r["d"])]]
            g2.setdefault(r["g"], set()).add(b)
        for bs in g2.values():
            if len(bs) > 1:
                tgt = min(bs)
                for b in list(lab):
                    if lab[b] in bs and lab[b] != tgt:
                        lab[b] = tgt
                        changed = True
    first = {}
    for b, t in bstart.items():
        k = lab[b]
        first[k] = min(first.get(k, t), t)
    order = sorted(first, key=lambda k: (first[k], k[0]))
    fold = {k: i % 5 for i, k in enumerate(order)}
    for r in rows:
        r["blk"] = lab[bid[(r["loc"], r["d"])]]
        r["fold"] = fold[r["blk"]]
    return len(order)


def vec(r, use_r=True, use_t=True):
    v = []
    if use_r:
        v += [x / r["dur"] for x in r["ici"]]
    if use_t:
        v.append(math.log(r["dur"]))
    return v


def classify(train, test, use_r=True, use_t=True):
    counts = {}
    for r in train:
        counts[r["lab"]] = counts.get(r["lab"], 0) + 1
    lib = {t for t, c in counts.items() if c >= 20}
    ncount = {}
    for r in train:
        if r["lab"] in lib:
            ncount.setdefault(r["lab"], {}).setdefault(r["n"], 0)
            ncount[r["lab"]][r["n"]] += 1
    tn = {t: min(nc, key=lambda n: (-nc[n], n)) for t, nc in ncount.items()}
    groups = {}
    for r in train:
        if r["lab"] in lib and r["n"] == tn[r["lab"]]:
            groups.setdefault(r["n"], {}).setdefault(r["lab"], []).append(
                vec(r, use_r, use_t))
    model = {}
    for n, tg in groups.items():
        names = sorted(tg)
        X = {t: np.array(tg[t]) for t in names}
        mu = np.array([X[t].mean(0) for t in names])
        resid = np.vstack([X[t] - mu[i] for i, t in enumerate(names)])
        dfree = len(resid) - len(names)
        sd = np.sqrt((resid ** 2).sum(0) / max(dfree, 1))
        sd = np.where(sd < 1e-9, 1e-9, sd)
        # tie-break by label string, largest first, as in max(cnt, t)
        best = max(names, key=lambda t: (counts[t], t))
        model[n] = (names, mu, sd, best)
    out = []
    for r in test:
        if r["n"] not in model:
            out.append(("<abstain>", "<abstain>"))
            continue
        names, mu, sd, best = model[r["n"]]
        z = (np.array(vec(r, use_r, use_t)) - mu) / sd
        out.append((names[int(np.argmin((z ** 2).sum(1)))], best))
    return out


def main(path):
    rows = read(path)
    nb = make_folds(rows)
    print(f"codas {len(rows)}, blocks {nb}")
    full = np.zeros(len(rows))
    base = np.zeros(len(rows))
    rhy = np.zeros(len(rows))
    for f in range(5):
        tr = [r for r in rows if r["fold"] != f]
        idx = [i for i, r in enumerate(rows) if r["fold"] == f]
        te = [rows[i] for i in idx]
        a = classify(tr, te)
        b = classify(tr, te, use_t=False)
        for j, i in enumerate(idx):
            full[i] = a[j][0] == rows[i]["lab"]
            base[i] = a[j][1] == rows[i]["lab"]
            rhy[i] = b[j][0] == rows[i]["lab"]
        print(f"fold {f}: {len(idx)} codas, acc {full[idx].mean():.4f}")
    blks = sorted({r["blk"] for r in rows})
    bi = {b: i for i, b in enumerate(blks)}
    k = np.array([bi[r["blk"]] for r in rows])
    T = np.array([np.bincount(k, w, len(blks)) for w in (full, full - base,
                                                          full - rhy)])
    N = np.bincount(k, minlength=len(blks)).astype(float)
    rng = np.random.default_rng(1)
    res = np.empty((9999, 3))
    for b in range(9999):
        w = np.bincount(rng.integers(0, len(blks), len(blks)),
                        minlength=len(blks))
        res[b] = T @ w / (N @ w)
    lo = np.percentile(res, 2.5, 0)
    acc, gain, tg = full.mean(), (full - base).mean(), (full - rhy).mean()
    print(f"accuracy {acc:.4f} lo {lo[0]:.4f}; count-only {base.mean():.4f}; "
          f"gain {gain:+.4f} lo {lo[1]:+.4f}; tempo gain {tg:+.4f} lo "
          f"{lo[2]:+.4f}")
    p4 = True
    for c in sorted({r["clan"] for r in rows}):
        m = np.array([r["clan"] == c for r in rows])
        if m.sum() >= 500:
            p4 &= full[m].mean() >= 0.80
            print(f"  clan {c}: {full[m].mean():.4f} on {m.sum()}")
    P = [acc >= .9 and lo[0] >= .85, gain >= .1 and lo[1] > 0,
         tg >= .02 and lo[2] > 0, p4]
    v = ("CONFIRMED" if all(P) else
         "BROKEN" if (acc < .8 or lo[1] <= 0) else "QUALIFIED")
    print("P1-P4", P)
    print(f"RECOUNT VERDICT: {v}")


if __name__ == "__main__":
    main(sys.argv[1])

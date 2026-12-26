"""Scorer for plan.md (commit e0196fc): entry gap of the second voice vs exchange length.

Written after the plan commit and run before it was committed; it was first committed together
with the results, so git cannot show that it was unchanged after scoring. (Header wording
corrected post hoc after review; code unchanged.)

Usage: python3 -I score.py PATH/sperm-whale-dialogues.csv
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02",
       "sw078": "2015-03-19", "sw085": "2015-03-26", "sw090": "2015-03-31"}
TEST = {"sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10", "sw115": "2016-04-24",
        "sw133": "2016-05-12", "sw134": "2016-05-13"}
ONE_TAG = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a",
           "sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"}
LAM = 1.0
RIVAL = ["log_nA", "log_paceA", "single", "log_durA", "log_T", "A_wearer", "B_wearer", "log_prior", "first"]


def load(path):
    data = open(path, "rb").read()
    if hashlib.sha256(data).hexdigest() != SHA:
        sys.exit("input differs from S01 revision 7228c8e")
    recs, dropped = defaultdict(list), 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            try:
                w, s, d = int(r["Whale"]), float(r["TsTo"]), float(r["Duration"])
                if w <= 0 or not (math.isfinite(s) and math.isfinite(d)):
                    raise ValueError
            except (ValueError, KeyError):
                dropped += 1
                continue
            recs[r["REC"]].append((s, s + d, d, w, i))
    for k in recs:
        recs[k].sort()
    return recs, dropped


def exchanges(recs, G):
    out = []
    for rec, rows in recs.items():
        dep = rec[:6]
        date = DEV.get(dep[:5]) or TEST.get(dep[:5])
        split = "dev" if dep[:5] in DEV else "test" if dep[:5] in TEST else None
        if split is None:
            continue
        runs, cur = [], [0]
        for j in range(1, len(rows)):
            if rows[j][0] - rows[j - 1][0] <= G:
                cur.append(j)
            else:
                runs.append(cur)
                cur = [j]
        runs.append(cur)
        n = len(rows)
        for run in runs:
            A = rows[run[0]][3]
            ent = next((k for k, j in enumerate(run) if rows[j][3] != A), None)
            if ent is None:
                continue
            pre = [rows[j] for j in run[:ent]]
            erow = rows[run[ent]]
            t0 = rows[run[0]][0]
            nA = len(pre)
            pace = (pre[-1][0] - pre[0][0]) / (nA - 1) if nA >= 2 else None
            prior = sum(1 for r in rows if t0 - 120 <= r[0] < t0)
            further = len(run) - ent - 1
            out.append(dict(rec=rec, dep=dep, date=date, split=split, G=G,
                            E=min(10.0, max(-2.0, erow[0] - pre[-1][1])), E_raw=erow[0] - pre[-1][1],
                            nA=nA, pace=pace, durA=pre[-1][2], T=erow[0] - t0,
                            A_wearer=int(A == 1), B_wearer=int(erow[3] == 1), prior=prior,
                            first=int(run[0] == 0), further=further, last_is_rec_end=int(run[-1] == n - 1),
                            entry_row=erow[4]))
    return out


def design(xs, pace_mean):
    X = []
    for x in xs:
        X.append([math.log(x["nA"]), math.log(x["pace"]) if x["pace"] else pace_mean, int(x["pace"] is None),
                  math.log(x["durA"]), math.log1p(x["T"]), x["A_wearer"], x["B_wearer"],
                  math.log1p(x["prior"]), x["first"], x["E"]])
    return np.array(X, float)


def fit(X, y):
    Xa = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(Xa.shape[1])
    P = np.eye(len(b)) * LAM
    P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Xa @ b))
        g = Xa.T @ (p - y) + P @ b
        H = (Xa * (p * (1 - p))[:, None]).T @ Xa + P
        step = np.linalg.solve(H, g)
        b -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b


def ll(b, X, y):
    p = 1 / (1 + np.exp(-np.column_stack([np.ones(len(X)), X]) @ b))
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def run(recs, G, dev_filter=None, test_filter=None, quiet=False, label=""):
    ex = exchanges(recs, G)
    dev_all = [x for x in ex if x["split"] == "dev"]
    K = max(2, math.ceil(float(np.median([x["further"] for x in dev_all]))))
    for x in ex:
        x["Y"] = int(x["further"] >= K)
        x["censored"] = int(x["last_is_rec_end"] and x["further"] < K)
    filt = lambda x: not x["censored"]
    dev = [x for x in dev_all if filt(x) and (dev_filter is None or dev_filter(x))]
    test = [x for x in ex if x["split"] == "test" and filt(x) and (test_filter is None or test_filter(x))]
    paces = [math.log(x["pace"]) for x in dev if x["pace"]]
    pm = float(np.mean(paces))
    Xd, Xt = design(dev, pm), design(test, pm)
    mu, sd = Xd.mean(0), Xd.std(0)
    sd[sd == 0] = 1
    Zd, Zt = (Xd - mu) / sd, (Xt - mu) / sd
    yd = np.array([x["Y"] for x in dev], float)
    yt = np.array([x["Y"] for x in test], float)
    bR, bF = fit(Zd[:, :-1], yd), fit(Zd, yd)
    lR, lF = ll(bR, Zt[:, :-1], yt), ll(bF, Zt, yt)
    gain = lR - lF
    dates = sorted({x["date"] for x in test})
    res = dict(label=label, G=G, K=K, n_ex=len(ex), n_dev_all=len(dev_all),
               n_dev_cens=sum(x["censored"] for x in dev_all), n_dev=len(dev),
               n_test_all=sum(1 for x in ex if x["split"] == "test"),
               n_test_cens=sum(x["censored"] for x in ex if x["split"] == "test"), n_test=len(test),
               dev_Y=float(yd.mean()) if len(yd) else None, test_Y=float(yt.mean()) if len(yt) else None,
               cue_coef=float(bF[-1]), mean_gain=float(gain.mean()) if len(gain) else float("nan"),
               logloss_R=float(lR.mean()), logloss_F=float(lF.mean()), dates=dates)
    per = {}
    for d in dates:
        idx = [i for i, x in enumerate(test) if x["date"] == d]
        per[d] = (len(idx), float(gain[idx].sum()), float(gain[idx].mean()))
    res["per_date"] = per
    # date bootstrap of mean gain (pooled over exchanges in drawn dates)
    rng = np.random.default_rng(1)
    sums = np.array([per[d][1] for d in dates])
    cnts = np.array([per[d][0] for d in dates])
    bs = []
    for _ in range(10000):
        k = rng.integers(0, len(dates), len(dates))
        bs.append(sums[k].sum() / cnts[k].sum())
    res["boot95"] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
    # within-date shuffle of cue, frozen model
    rng2 = np.random.default_rng(2)
    groups = [np.array([i for i, x in enumerate(test) if x["date"] == d]) for d in dates]
    hits = 0
    for _ in range(10000):
        Zs = Zt.copy()
        for g in groups:
            Zs[g, -1] = Zt[rng2.permutation(g), -1]
        if (lR - ll(bF, Zs, yt)).mean() >= gain.mean():
            hits += 1
    res["shuffle_tail"] = hits / 10000
    res["coefs_F"] = dict(zip(["icpt"] + RIVAL + ["E"], [round(float(v), 4) for v in bF]))
    res["overlap"] = (sum(1 for x in test if x["E_raw"] < 0), sum(x["Y"] for x in test if x["E_raw"] < 0),
                      sum(1 for x in test if x["E_raw"] >= 0), sum(x["Y"] for x in test if x["E_raw"] >= 0))
    order = np.argsort(gain)
    res["worst"] = [(test[i]["rec"], test[i]["entry_row"], round(test[i]["E_raw"], 3), test[i]["further"],
                     round(float(gain[i]), 4)) for i in order[:5]]
    res["best"] = [(test[i]["rec"], test[i]["entry_row"], round(test[i]["E_raw"], 3), test[i]["further"],
                    round(float(gain[i]), 4)) for i in order[::-1][:5]]
    return res, dev, test, bR, bF, Zd, yd


def verdict(r):
    ok_n = r["n_test"] >= 30 and len(r["dates"]) >= 4
    if r["mean_gain"] <= 0 or r["cue_coef"] > 0:
        return "FAIL"
    if ok_n and r["boot95"][0] > 0 and r["shuffle_tail"] < 0.05:
        return "HELD"
    return "INCONCLUSIVE"


def show(r):
    print(f"== {r['label']} G={r['G']} K={r['K']}")
    print(f"exchanges with entry: {r['n_ex']}; dev {r['n_dev_all']} (censored {r['n_dev_cens']}, used {r['n_dev']}); "
          f"test {r['n_test_all']} (censored {r['n_test_cens']}, scored {r['n_test']}) on {len(r['dates'])} dates")
    print(f"share Y=1: dev {r['dev_Y']:.3f} test {r['test_Y']:.3f}")
    print(f"logloss R {r['logloss_R']:.5f}  F {r['logloss_F']:.5f}  mean gain {r['mean_gain']:+.5f} nats")
    print(f"cue coef (std) {r['cue_coef']:+.4f}; date bootstrap 95% {r['boot95'][0]:+.5f} .. {r['boot95'][1]:+.5f}; "
          f"within-date shuffle tail {r['shuffle_tail']:.4f}")
    for d, (n, s, m) in r["per_date"].items():
        print(f"  {d}: n={n} gain sum {s:+.4f} mean {m:+.4f}")
    o = r["overlap"]
    print(f"overlap entries Y=1 {o[1]}/{o[0]}; non-overlap Y=1 {o[3]}/{o[2]}")
    print("coefs F:", r["coefs_F"])
    print("worst (rec, entry csv line, E, further, gain):", r["worst"])
    print("best:", r["best"])
    print("VERDICT (primary rule):", verdict(r))


def lodo(recs, G):
    """Exploratory leave-one-dev-date-out."""
    ex = exchanges(recs, G)
    dev_all = [x for x in ex if x["split"] == "dev"]
    K = max(2, math.ceil(float(np.median([x["further"] for x in dev_all]))))
    rows = [x for x in dev_all if not (x["last_is_rec_end"] and x["further"] < K)]
    for x in rows:
        x["Y"] = int(x["further"] >= K)
    tot, n = 0.0, 0
    print(f"== LODO on dev dates G={G} K={K}")
    for d in sorted(set(DEV.values())):
        tr = [x for x in rows if x["date"] != d]
        te = [x for x in rows if x["date"] == d]
        if not te:
            print(f"  {d}: no exchanges")
            continue
        pm = float(np.mean([math.log(x["pace"]) for x in tr if x["pace"]]))
        Xd, Xt = design(tr, pm), design(te, pm)
        mu, sd = Xd.mean(0), Xd.std(0)
        sd[sd == 0] = 1
        Zd, Zt = (Xd - mu) / sd, (Xt - mu) / sd
        yd = np.array([x["Y"] for x in tr], float)
        yt = np.array([x["Y"] for x in te], float)
        g = ll(fit(Zd[:, :-1], yd), Zt[:, :-1], yt) - ll(fit(Zd, yd), Zt, yt)
        tot += g.sum()
        n += len(g)
        print(f"  {d}: n={len(g)} gain mean {g.mean():+.4f}")
    print(f"  pooled LODO gain {tot / n:+.5f} over {n}")


def main():
    recs, dropped = load(sys.argv[1])
    print(f"rows kept {sum(len(v) for v in recs.values())}, dropped {dropped}, RECs {len(recs)}")
    r, *_ = run(recs, 10.0, label="PRIMARY")
    show(r)
    print("\n--- sensitivities (do not change the verdict) ---")
    for G in (6.0, 15.0):
        show(run(recs, G, label=f"G={G}")[0])
    show(run(recs, 10.0, dev_filter=lambda x: x["dep"] in ONE_TAG, test_filter=lambda x: x["dep"] in ONE_TAG,
             label="one tag per date")[0])
    show(run(recs, 10.0, dev_filter=lambda x: not x["first"], test_filter=lambda x: not x["first"],
             label="exclude first-row exchanges")[0])
    lodo(recs, 10.0)


if __name__ == "__main__":
    main()

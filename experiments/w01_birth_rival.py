"""W01 trigger against the frozen T-1177 rival R2, scored on the S05 birth encounter.

Plan: experiments/w01-birth-rival-plan.md. Selection from closing.py and model
features from w01_count_hazard.py (both imported, inputs hash-checked).
Requires numpy (and xlrd only for --may). No downloads.

python3 -I experiments/w01_birth_rival.py --dominica S01.csv --pacific S02.csv --birth S05.csv [--may S04_folder]
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
H = run_path(str(HERE / "w01_count_hazard.py"))
W01 = H["W01"]
BINS = H["BINS"]
opportunities = H["opportunities"]
SEED = 20261223
WITHHELD = [1243, 2005, 2006, 2111, 4792, 4793]  # overlap-audit.md, shared-click rows


def load_birth(path):
    rec = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for line, row in enumerate(csv.DictReader(fh), 2):
            rec[line] = row["Recording"]
    codas, rows = [], {}
    for row, (day, gaps, pace) in W01["numbered_calls"]("birth", path):
        rows[row] = (gaps, pace)
    missing = [r for r in WITHHELD if r not in rows]
    if missing:
        raise SystemExit(f"withheld rows not eligible: {missing}")
    nonpos = []
    for row, (gaps, pace) in sorted(rows.items()):
        if row in WITHHELD:
            continue
        if min(gaps) <= 0:
            nonpos.append(row)
            continue
        codas.append(dict(source="birth", day=rec[row], group=rec[row], year="2023",
                          gaps=list(gaps), pace=pace, row=row))
    return codas, len(rows), nonpos


def design(f, model, form):
    x = [1.0 if (f["j"] >= b and (i == len(BINS) - 1 or f["j"] < BINS[i + 1]))
         else 0.0 for i, b in enumerate(BINS)]
    x += [f["pace"], f["e_before"], f["prev"], f["recent"]]
    if model in ("R2", "W", "C"):
        x.append(f["e_now"] if form == "frozen" else f["e_now"] - f["e_before"])
    if model == "W":
        x.append(f["trig"])
    if model == "C":
        x.append(f["cur"])
    return x


def matrix(codas, model, form):
    X, y, own = [], [], []
    for ci, c in enumerate(codas):
        for _, f, yy in opportunities(c):
            X.append(design(f, model, form)); y.append(yy); own.append(ci)
    return np.array(X, float), np.array(y, float), np.array(own)


def fit(X, y, ridge):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], ridge); pen[0] = 0.0
    for _ in range(200):
        p = 1 / (1 + np.exp(-Z @ w))
        step = np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen),
                               Z.T @ (p - y) + pen * w)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return mu, sd, w


def coda_losses(train, test, model, ridge=1.0, form="frozen"):
    X, y, _ = matrix(train, model, form)
    mu, sd, w = fit(X, y, ridge)
    Xt, yt, own = matrix(test, model, form)
    Z = np.hstack([np.ones((len(Xt), 1)), (Xt - mu) / sd])
    p = np.clip(1 / (1 + np.exp(-Z @ w)), 1e-12, 1 - 1e-12)
    ll = -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p))
    out = np.zeros(len(test)); np.add.at(out, own, ll)
    return out, p, yt, Xt


def by_group(codas, v):
    d = defaultdict(list)
    for c, x in zip(codas, v):
        d[c["group"]].append(x)
    keys = sorted(d)
    return keys, np.array([np.mean(d[k]) for k in keys])


def gain_of(train, test, ridge=1.0, form="frozen"):
    r = coda_losses(train, test, "R2", ridge, form)[0]
    w = coda_losses(train, test, "W", ridge, form)[0]
    keys, gr = by_group(test, r)
    _, gw = by_group(test, w)
    return keys, gr, gw, r, w


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--birth", type=Path, required=True)
    ap.add_argument("--may", type=Path)
    a = ap.parse_args()
    dom = H["load"]("dominica", a.dominica)
    pac = H["load"]("pacific", a.pacific)
    for c in dom + pac:
        c["group"] = c["day"]
    birth, n_elig, nonpos = load_birth(a.birth)
    train = dom + pac
    print(f"Training: S01 dev {len(dom)} codas, S02 {len(pac)} codas, "
          f"{sum(1 for c in train for _ in opportunities(c))} opportunities")
    print(f"S05: {n_elig} eligible, {len(WITHHELD)} shared rows withheld, "
          f"{len(nonpos)} with a nonpositive gap excluded {nonpos}, {len(birth)} scored "
          f"in {len({c['group'] for c in birth})} recordings, "
          f"{sum(1 for c in birth for _ in opportunities(c))} opportunities")
    trig = [c for c in birth if any(f['trig'] for _, f, _ in opportunities(c))]
    hits = sum(1 for c in trig if len(c["gaps"]) + 1 - next(j for j, f, _ in opportunities(c) if f["trig"]) <= 2)
    print(f"  W01 forecasts {len(trig)}, within two {hits}")

    keys, gr, gw, r, w = gain_of(train, birth)
    diff = gr - gw
    gain = float(diff.mean()); r2 = float(gr.mean())
    rng = np.random.default_rng(SEED)
    boot = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(9999)])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    omit = [float(np.delete(diff, i).mean()) for i in range(len(diff))]
    coda_gain = float((r - w).mean())
    print("\n== Primary: train S01 dev + S02 -> test S05 (recordings equal)")
    print(f"  R2 loss {r2:.5f}  W loss {gw.mean():.5f} bits per coda")
    print(f"  gain R2-W {gain:+.5f} ({100*gain/r2:+.2f}% of R2), 95% recording bootstrap {lo:+.5f} to {hi:+.5f}")
    print(f"  omit one recording {min(omit):+.5f} to {max(omit):+.5f}; "
          f"recordings won/tied/lost {(diff>1e-12).sum()}/{(abs(diff)<=1e-12).sum()}/{(diff<-1e-12).sum()}")
    print(f"  coda-weighted gain {coda_gain:+.5f}")
    sens = {}
    for ridge in (0.1, 10.0):
        _, a_, b_, _, _ = gain_of(train, birth, ridge=ridge)
        sens[f"ridge {ridge}"] = float((a_ - b_).mean())
    _, a_, b_, _, _ = gain_of(train, birth, form="ratio")
    sens["log-ratio form"] = float((a_ - b_).mean())
    for k, v in sens.items():
        print(f"  {k}: gain {v:+.5f}")
    conds = dict(positive=gain > 0, ci=lo > 0, one_pct=gain >= 0.01 * r2, omit=min(omit) > 0,
                 ridge=sens["ridge 0.1"] > 0 and sens["ridge 10.0"] > 0,
                 ratio=sens["log-ratio form"] > 0, coda=coda_gain > 0)
    print("  conditions:", ", ".join(f"{k}={'yes' if v else 'no'}" for k, v in conds.items()))

    print("\n-- Descriptive")
    for nm, tr in (("train S01 dev only", dom), ("train S02 only", pac)):
        _, a_, b_, _, _ = gain_of(tr, birth)
        print(f"  {nm}: R2 {a_.mean():.5f}, W {b_.mean():.5f}, gain {(a_-b_).mean():+.5f}")
    rc = coda_losses(train, birth, "C")[0]
    _, gc = by_group(birth, rc)
    print(f"  R2-C (log current gap) {r2-gc.mean():+.5f}")
    for m in ("R2", "W"):
        _, p, yt, Xt = coda_losses(train, birth, m)
        tmask = np.array([f["trig"] for c in birth for _, f, _ in opportunities(c)]) > 0
        print(f"  {m} at {tmask.sum()} trigger clicks: mean p {p[tmask].mean():.3f}, observed {yt[tmask].mean():.3f}; "
              f"other clicks mean p {p[~tmask].mean():.3f}, observed {yt[~tmask].mean():.3f}")
    print("  per recording: codas, R2, W, gain")
    for k, x1, x2 in zip(keys, gr, gw):
        n = sum(1 for c in birth if c["group"] == k)
        print(f"    {k} {n:3d} {x1:.4f} {x2:.4f} {x1-x2:+.4f}")
    if a.may:
        may = [dict(source="may", day=d, group=d, gaps=list(g), pace=p, row=row)
               for row, (d, g, p) in W01["numbered_calls"]("may", a.may)]
        may = [c for c in may if min(c["gaps"]) > 0]
        _, a_, b_, _, _ = gain_of(train, may)
        print(f"  S04 May 2018: {len(may)} codas on {len(a_)} dates, R2 {a_.mean():.5f}, W {b_.mean():.5f}, gain {(a_-b_).mean():+.5f}")

    if all(conds.values()):
        verdict = "PASS: the W01 trigger adds held-out information beyond the frozen rival on S05"
    elif gain <= 0:
        verdict = "FAIL: the frozen rival R2 matches or beats the W01 trigger on S05"
    else:
        verdict = "INCONCLUSIVE: positive gain without every planned condition"
    print("\nVERDICT:", verdict)


if __name__ == "__main__":
    main()

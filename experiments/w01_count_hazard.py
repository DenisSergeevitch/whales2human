"""Does the W01 100 ms trigger beat a learned counting and duration clock?

Plan: experiments/w01-count-hazard-plan.md. Reuses the W01 selection in
closing.py (hash-checked). Requires numpy. No downloads.

python3 -I experiments/w01_count_hazard.py --dominica S01.csv --pacific S02.csv --galapagos S03.csv
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
W01 = run_path(str(HERE / "closing.py"))
THRESH = 0.100
RIDGE = 1.0
SEED = 20261222
BINS = [10, 11, 12, 13, 16]  # one-hot starts; 13 covers 13-15, 16 covers >=16


def load(source, path):
    """List of codas: dict(day, year, loc, gaps, pace, row)."""
    locs = {}
    if source == "pacific":
        with path.open(encoding="utf-8-sig", newline="") as fh:
            for line, row in enumerate(csv.DictReader(fh), 2):
                locs[line] = row["loc"]
    out = []
    for row, (day, gaps, pace) in W01["numbered_calls"](source, path):
        out.append(dict(source=source, day=day, year=day[:4], loc=locs.get(row, ""),
                        gaps=list(gaps), pace=pace, row=row))
    return out


def opportunities(coda):
    """Yield (j, features dict, y) for clicks 9..first trigger (or last click)."""
    g = coda["gaps"]
    n = len(g) + 1
    for j in range(9, n + 1):
        cur = g[j - 2]
        prev = g[j - 3]
        recent = sum(g[j - 5:j - 2]) / 3
        e_before = sum(g[:j - 2])
        e_now = e_before + cur
        f = dict(j=j, pace=math.log(coda["pace"]), e_before=math.log(e_before),
                 prev=math.log(prev), recent=math.log(recent), e_now=math.log(e_now),
                 trig=1.0 if cur >= THRESH else 0.0, cur=math.log(cur))
        yield j, f, 1.0 if n - j <= 2 else 0.0
        if cur >= THRESH:
            break


def design(f, model):
    x = [1.0 if (f["j"] >= b and (i == len(BINS) - 1 or f["j"] < BINS[i + 1]))
         else 0.0 for i, b in enumerate(BINS)]
    x += [f["pace"], f["e_before"], f["prev"], f["recent"]]
    if model in ("R2", "W", "C"):
        x.append(f["e_now"])
    if model == "W":
        x.append(f["trig"])
    if model == "C":
        x.append(f["cur"])
    return x


def matrix(codas, model):
    X, y, owner = [], [], []
    for ci, c in enumerate(codas):
        for _, f, yy in opportunities(c):
            X.append(design(f, model))
            y.append(yy)
            owner.append(ci)
    return np.array(X, float), np.array(y, float), np.array(owner)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], RIDGE)
    pen[0] = 0.0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ w))
        grad = Z.T @ (p - y) + pen * w
        H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(H, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return mu, sd, w


def predict(params, X):
    mu, sd, w = params
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    return 1 / (1 + np.exp(-Z @ w))


def coda_losses(train, test, model):
    X, y, _ = matrix(train, model)
    params = fit(X, y)
    Xt, yt, own = matrix(test, model)
    p = np.clip(predict(params, Xt), 1e-12, 1 - 1e-12)
    ll = -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p))
    out = np.zeros(len(test))
    np.add.at(out, own, ll)
    return out, p, yt, own


def by_date(codas, values):
    d = defaultdict(list)
    for c, v in zip(codas, values):
        d[c["day"]].append(v)
    return {k: float(np.mean(v)) for k, v in sorted(d.items())}


def report(name, test, losses, extra=None):
    days = sorted({c["day"] for c in test})
    dl = {m: by_date(test, losses[m]) for m in losses}
    mean = {m: float(np.mean(list(dl[m].values()))) for m in dl}
    diff = np.array([dl["R2"][d] - dl["W"][d] for d in days])
    gain = float(diff.mean())
    rng = np.random.default_rng(SEED)
    boot = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(9999)])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    omit = [float(np.delete(diff, i).mean()) for i in range(len(diff))] if len(diff) > 1 else [gain]
    won = int((diff > 1e-12).sum()); lost = int((diff < -1e-12).sum())
    n_opp = sum(1 for c in test for _ in opportunities(c))
    print(f"\n== {name}: {len(test)} codas, {n_opp} opportunities, {len(days)} dates")
    for m in ("R1", "R2", "W", "C"):
        print(f"  {m:2s} loss {mean[m]:.5f} bits per coda (dates equal)")
    print(f"  gain R2-W {gain:+.5f} ({100*gain/mean['R2']:+.2f}% of R2), "
          f"95% date bootstrap {lo:+.5f} to {hi:+.5f}")
    print(f"  omit one date {min(omit):+.5f} to {max(omit):+.5f}; dates won/tied/lost {won}/{len(diff)-won-lost}/{lost}")
    print(f"  diagnostic R2-C {mean['R2']-mean['C']:+.5f}, W-C {mean['W']-mean['C']:+.5f}, R1-R2 {mean['R1']-mean['R2']:+.5f}")
    blocks = {}
    if extra:
        for label, keep in extra.items():
            kd = [i for i, d in enumerate(days) if keep(d)]
            blocks[label] = float(diff[kd].mean()) if kd else float("nan")
            print(f"  without {label}: {len(days)-len(kd)} dates removed, gain {blocks[label]:+.5f}")
    ok = (gain > 0 and lo > 0 and min(omit) > 0 and gain >= 0.01 * mean["R2"]
          and all(v > 0 for v in blocks.values()))
    return dict(gain=gain, lo=lo, ok=ok, fail=gain <= 0, mean=mean, diff=dict(zip(days, diff)))


def all_losses(train, test):
    out = {}
    for m in ("R1", "R2", "W", "C"):
        out[m] = coda_losses(train, test, m)[0]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--galapagos", type=Path)
    ap.add_argument("--dates", action="store_true", help="print per-date gains")
    a = ap.parse_args()
    dom = load("dominica", a.dominica)
    pac = load("pacific", a.pacific)
    print(f"Eligible codas: Dominica {len(dom)} on {len({c['day'] for c in dom})} dates, "
          f"Pacific {len(pac)} on {len({c['day'] for c in pac})} dates")
    for nm, cs in (("Dominica", dom), ("Pacific", pac)):
        trig = sum(1 for c in cs if any(f["trig"] for _, f, _ in opportunities(c)))
        print(f"  {nm}: {trig} with a W01 trigger, {len(cs)-trig} never triggered")

    gal13 = {c["day"] for c in pac if c["loc"] == "GAL" and c["year"] == "2013"}
    oga = {c["day"] for c in pac if c["loc"] == "JPN_Og" and c["year"] in ("2007", "2008")}
    blocks = {"Galapagos 2013": lambda d: d not in gal13,
              "Ogasawara 2007-2008": lambda d: d not in oga}

    ra = report("A. Train S01 Dominica -> test S02 Pacific", pac, all_losses(dom, pac), blocks)

    years = sorted({c["year"] for c in pac})
    loyo = {m: np.zeros(len(pac)) for m in ("R1", "R2", "W", "C")}
    for yr in years:
        tr = [c for c in pac if c["year"] != yr]
        idx = [i for i, c in enumerate(pac) if c["year"] == yr]
        te = [pac[i] for i in idx]
        ls = all_losses(tr, te)
        for m in loyo:
            loyo[m][idx] = ls[m]
    rb = report(f"B. S02 leave-one-year-out ({len(years)} years)", pac, loyo, blocks)

    if a.galapagos:
        gal = load("galapagos", a.galapagos)
        report("C. Train S01+S02 -> test S03 Galapagos 2023 (secondary)", gal, all_losses(dom + pac, gal))

    if a.dates:
        for nm, r in (("A", ra), ("B", rb)):
            print(f"\nPer-date gain R2-W, split {nm}")
            for d, v in r["diff"].items():
                print(f"  {d} {v:+.5f}")

    if ra["ok"] and rb["ok"]:
        verdict = "PASS: counting + duration does not explain the W01 trigger on held-out Pacific dates"
    elif ra["fail"] or rb["fail"]:
        verdict = "FAIL: the counting + duration clock matches or beats the W01 trigger"
    else:
        verdict = "INCONCLUSIVE: positive gain without every planned safeguard"
    print("\nVERDICT:", verdict)


if __name__ == "__main__":
    main()

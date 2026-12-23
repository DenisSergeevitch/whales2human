"""Does a heard coda from a much smaller caller forecast the wearer's 30 s vertical displacement?

Scorer for experiments/small-caller-rise-plan.md (committed before this file).
Reads the S19A retagged table and S06 v2 prh files. Prints counts, scores and
locators only; no source rows are written.

    python3 -I experiments/small_caller_rise.py --retag RETAG.csv --tags S06_DIR [--draws 999]
"""
import argparse
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from heard_coda_surfacing import DATE, RETAG_SHA, load_prh  # noqa: E402

SEED = 20261222
GAP, CUE_WIN, H = 30.0, 10.0, 30.0
DLO, DHI = 2.0, 300.0
IPI_LO, IPI_HI = 0.8, 4.5
FEATS = ["depth", "v5", "v30", "pitch", "own", "activity", "nheard"]


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] not in DATE:
                continue
            f = r["Focal"]
            f = int(float(f)) if f not in ("", "NaN", "nan") else -1
            ipis = [float(r[f"IPI{k}"]) for k in range(1, 41)
                    if r[f"IPI{k}"] not in ("", "NaN", "nan") and float(r[f"IPI{k}"]) > 0]
            ipi = float(np.median(ipis)) if ipis else math.nan
            on = float(r["TsTo"])
            out[r["Tag"]].append({"on": on, "end": on + float(r["Duration"]), "f": f, "ipi": ipi})
    for v in out.values():
        v.sort(key=lambda c: c["on"])
    return out


def cnt(arr, lo, hi):
    return int(np.searchsorted(arr, hi, "right") - np.searchsorted(arr, lo, "right"))


def feats_at(t, rec, own_on, all_on, heard_end):
    fs, dep, pit = rec["fs"], rec["depth"], rec["pitch"]
    i = int(math.floor(fs * t))
    i5, i30 = int(math.floor(fs * (t - 5))), int(math.floor(fs * (t - 30)))
    ip = int(math.floor(fs * (t - 2)))
    if i30 < 4 or i >= len(dep):
        return None
    seg = dep[i30:i + 1]
    pw = pit[ip:i + 1]
    if not (np.isfinite(seg).all() and np.isfinite(pw).all()):
        return None
    return {"depth": float(dep[i]), "v5": float((dep[i] - dep[i5]) / 5), "v30": float((dep[i] - dep[i30]) / 30),
            "pitch": float(np.mean(pw)), "own": int(cnt(own_on, t - CUE_WIN, t) > 0),
            "activity": cnt(all_on, t - 60, t), "nheard": cnt(heard_end, t - CUE_WIN, t)}


def build(tag, codas, rec, thr=0.6, drop_near_own=False):
    own = [c for c in codas if c["f"] == 1]
    sig = float(np.median([c["ipi"] for c in own if np.isfinite(c["ipi"])]))
    own_on = np.array([c["on"] for c in own])
    all_on = np.array([c["on"] for c in codas])
    heard = [c for c in codas if c["f"] == 0]
    if drop_near_own and len(own_on):
        heard = [c for c in heard if np.min(np.abs(own_on - c["on"])) > 2.0]
    heard.sort(key=lambda c: c["end"])
    heard_end = np.array([c["end"] for c in heard])
    small_end = np.array([c["end"] for c in heard
                          if np.isfinite(c["ipi"]) and IPI_LO <= c["ipi"] <= IPI_HI and c["ipi"] <= sig - thr])
    fs, dep = rec["fs"], rec["depth"]
    n = len(dep)
    pts, last = [], -1e9
    for c in heard:
        t = c["end"]
        if t < last + GAP:
            continue
        last = t
        i, j = int(math.floor(fs * t)), int(math.floor(fs * (t + H)))
        if j >= n or not np.isfinite(dep[i:j + 1]).all() or not (DLO <= dep[i] <= DHI):
            continue
        f = feats_at(t, rec, own_on, all_on, heard_end)
        if f is None:
            continue
        p = {"tag": tag, "date": DATE[tag], "t": t, "y": float(dep[j] - dep[i]),
             "S": int(cnt(small_end, t - CUE_WIN, t) > 0), **f}
        fp = feats_at(t - 30, rec, own_on, all_on, heard_end)
        if fp is not None:
            p["pre"] = {**fp, "y": float(dep[i] - dep[int(math.floor(fs * (t - 30)))])}
        pts.append(p)
    return pts, sig


def ols(X, y, ridge=1e-6):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    R = ridge * np.eye(Z.shape[1])
    R[0, 0] = 0
    w = np.linalg.solve(Z.T @ Z + R, Z.T @ y)
    return mu, sd, w


def pred(m, X):
    mu, sd, w = m
    return np.column_stack([np.ones(len(X)), (X - mu) / sd]) @ w


def arrays(pts, cue="S", pre=False):
    q = [p["pre"] | {"S": p[cue], "date": p["date"]} for p in pts] if pre else pts
    X = np.array([[p[f] for f in FEATS] for p in q], float)
    y = np.array([p["y"] for p in q], float)
    s = np.array([p[cue] if not pre else p["S"] for p in q], float)
    d = np.array([p["date"] for p in q])
    return X, y, s, d


def lodo(X, y, s, d, dates=None):
    Xc = np.column_stack([X, s])
    res = {}
    for date in (sorted(set(d)) if dates is None else dates):
        te, tr = d == date, d != date
        if not te.any() or not tr.any():
            continue
        pb, pc = pred(ols(X[tr], y[tr]), X[te]), pred(ols(Xc[tr], y[tr]), Xc[te])
        res[date] = {"n": int(te.sum()), "s1": int(s[te].sum()),
                     "mb": float(np.mean((pb - y[te]) ** 2)), "mc": float(np.mean((pc - y[te]) ** 2))}
    return res


def scored(res):
    return {k: v for k, v in res.items() if v["s1"] >= 3 and v["n"] - v["s1"] >= 3}


def summ(res):
    s = scored(res)
    if not s:
        return math.nan, 0, 0, math.nan
    g = [v["mb"] - v["mc"] for v in s.values()]
    return float(np.mean(g)), sum(x > 0 for x in g), len(g), float(np.mean([v["mb"] for v in s.values()]))


def score(pts, cue="S", pre=False, dates=None):
    X, y, s, d = arrays(pts, cue, pre)
    return lodo(X, y, s, d, dates)


def coef_all(pts):
    X, y, s, d = arrays(pts)
    m = ols(np.column_stack([X, s]), y)
    return float(m[2][-1] / m[1][-1])  # metres per unit S (unstandardized)


def rotate(pts, rng):
    by = defaultdict(list)
    for k, p in enumerate(pts):
        by[p["tag"]].append(k)
    s = np.array([p["S"] for p in pts])
    out = s.copy()
    for ks in by.values():
        ks = sorted(ks, key=lambda k: pts[k]["t"])
        if len(ks) > 1:
            off = int(rng.integers(1, len(ks)))
            out[ks] = np.roll(s[ks], off)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=999)
    a = ap.parse_args()
    codas = load(a.retag)
    recs, pts = {}, []
    print("## Inputs and eligibility")
    for tag in sorted(DATE):
        c = codas.get(tag, [])
        n1, n0 = sum(x["f"] == 1 for x in c), sum(x["f"] == 0 for x in c)
        if n1 < 10 or n0 < 1:
            print(f"{tag}: excluded (Focal 1 = {n1}, Focal 0 = {n0})")
            continue
        rec = load_prh(a.tags, tag)
        if rec is None:
            print(f"{tag}: excluded (no unique prh file)")
            continue
        recs[tag] = rec
        p, sig = build(tag, c, rec)
        pts += p
        print(f"{tag} {DATE[tag]} {rec['file']} sha256={rec['sha'][:12]} sig={sig:.3f} heard={n0} "
              f"anchors={len(p)} S1={sum(x['S'] for x in p)}")
    print(f"total anchors {len(pts)}, S=1 {sum(p['S'] for p in pts)}, dates {len({p['date'] for p in pts})}")

    print("\n## Descriptive: mean Y (m, + = deeper) by S per date")
    for date in sorted({p["date"] for p in pts}):
        q = [p for p in pts if p["date"] == date]
        y1 = [p["y"] for p in q if p["S"]]
        y0 = [p["y"] for p in q if not p["S"]]
        f = lambda v: f"{np.mean(v):+.2f} (n={len(v)})" if v else "  -  (n=0)"
        print(f"{date}: S=1 {f(y1)}  S=0 {f(y0)}")

    print("\n## Primary: leave-one-date-out MSE gain (m^2; + favours cue)")
    res = score(pts)
    sc = scored(res)
    for date, v in res.items():
        print(f"{date}: n={v['n']} S1={v['s1']} base={v['mb']:.3f} cue={v['mc']:.3f} gain={v['mb'] - v['mc']:+.4f} "
              f"[{'scored' if date in sc else 'not scored'}]")
    G, npos, nd, MB = summ(res)
    beta = coef_all(pts)
    print(f"equal-date gain {G:+.4f} m^2 ({100 * G / MB:+.2f}% of baseline MSE {MB:.3f}); positive {npos}/{nd}; "
          f"S coefficient on all anchors {beta:+.3f} m")

    print("\n## Rotation null (S labels shifted along each tag's anchors)")
    rng = np.random.default_rng(SEED)
    null = []
    for _ in range(a.draws):
        sr = rotate(pts, rng)
        for p, v in zip(pts, sr):
            p["Sr"] = int(v)
        r = score(pts, "Sr", dates=list(sc))
        null.append(float(np.mean([r[x]["mb"] - r[x]["mc"] for x in sc if x in r])))
    null = np.array(null)
    pval = (1 + int((null >= G).sum())) / (1 + len(null))
    print(f"draws={len(null)} null mean {null.mean():+.4f} 95th pct {np.percentile(null, 95):+.4f} p={pval:.3f}")

    print("\n## Pre-trend placebo: outcome depth(t)-depth(t-30), features at t-30")
    pp = [p for p in pts if "pre" in p]
    rp = score(pp, pre=True, dates=list(sc))
    rpp = {k: v for k, v in rp.items() if k in sc}
    Gp = float(np.mean([v["mb"] - v["mc"] for v in rpp.values()])) if rpp else math.nan
    for date, v in rpp.items():
        print(f"{date}: n={v['n']} S1={v['s1']} gain_pre={v['mb'] - v['mc']:+.4f}")
    print(f"anchors {len(pp)}; G_pre {Gp:+.4f} (G/2 = {G / 2:+.4f})")

    print("\n## Sensitivities (do not change the verdict)")
    for d in sc:
        r = score([p for p in pts if p["date"] != d])
        g, pn, n, _ = summ(r)
        print(f"without {d}: gain {g:+.4f} ({pn}/{n})")
    for thr in (0.4, 0.8):
        q = []
        for tag, rec in recs.items():
            q += build(tag, codas[tag], rec, thr=thr)[0]
        g, pn, n, mb = summ(score(q))
        print(f"threshold {thr} ms: anchors {len(q)} S1 {sum(p['S'] for p in q)} gain {g:+.4f} ({pn}/{n})")
    cntt = defaultdict(lambda: defaultdict(int))
    for p in pts:
        cntt[p["date"]][p["tag"]] += 1
    keep = {d: max(v, key=v.get) for d, v in cntt.items()}
    g, pn, n, _ = summ(score([p for p in pts if p["tag"] == keep[p["date"]]]))
    print(f"one tag per date {sorted(keep.values())}: gain {g:+.4f} ({pn}/{n})")
    q = []
    for tag, rec in recs.items():
        q += build(tag, codas[tag], rec, drop_near_own=True)[0]
    g, pn, n, _ = summ(score(q))
    print(f"drop heard codas within 2 s of a wearer coda: anchors {len(q)} S1 {sum(p['S'] for p in q)} gain {g:+.4f} ({pn}/{n})")
    q = [p for p in pts if p["depth"] >= 10]
    g, pn, n, _ = summ(score(q))
    print(f"depth(t) >= 10 m: anchors {len(q)} S1 {sum(p['S'] for p in q)} gain {g:+.4f} ({pn}/{n})")

    print("\n## Verdict (plan rule)")
    if nd < 3:
        v = "INCONCLUSIVE (fewer than three scored dates)"
    elif (G > 0 and G >= 0.01 * MB and npos >= math.ceil(2 * nd / 3) and beta < 0
          and pval <= 0.05 and Gp < G / 2):
        v = "SUPPORTED (exploratory)"
    elif G <= 0 or pval > 0.20:
        v = "NOT SUPPORTED"
    else:
        v = "INCONCLUSIVE"
    print(v)


if __name__ == "__main__":
    main()

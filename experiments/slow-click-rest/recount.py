"""Second program, written from the text of plan.md (rules 1 to 8), not from rest.py or score.py.

Reads the minute tables itself. Shares with the main program only the slow-click times read from the figures by the
T-2258 readers (export.py writes them).
python3 -I recount.py Manuscript_mtab_etab.Rd 2019.Rdata slow_times.json"""
import json
import sys
import warnings
from itertools import product

import numpy as np
import rdata

QUIET = {"PAS_mf", "HPAS", "HPAS_ds", "NS", "PB_KWM", "PB_BBN"}


def mtab(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rdata.read_rda(path)["mtab"]


def tag_rows(df, key, clock, buzzcol):
    out = {}
    for w, g in df.groupby(key):
        out[str(w)] = {"t": g[clock].to_numpy(float), "z": g["depth_first"].to_numpy(float),
                       "b": g[buzzcol].to_numpy(float)}
    return out


def segments(t, z):
    """Plan rule 1: maximal runs of rows deeper than 10 m, preceded and followed by a row at <= 10 m, all steps 60+-5 s."""
    res = []
    i, n = 1, len(z)
    while i < n:
        if z[i] > 10 and z[i - 1] <= 10 and abs(t[i] - t[i - 1] - 60) < 5 and not np.isnan(z[i]):
            j = i
            ok = True
            while j + 1 < n and not np.isnan(z[j + 1]) and abs(t[j + 1] - t[j] - 60) < 5 and z[j + 1] > 10:
                j += 1
            if j + 1 < n and not np.isnan(z[j + 1]) and abs(t[j + 1] - t[j] - 60) < 5 and z[j + 1] <= 10 and j - i + 1 >= 2:
                res.append((i, j + 1))   # first deep row, surfacing row
            i = j + 1
        else:
            i += 1
    return res


def cases(T, slow, heard):
    t, z, b = T["t"], T["z"], np.nan_to_num(T["b"])
    segs = segments(t, z)
    deep = [k for k, (a, s) in enumerate(segs) if z[a:s].max() >= 100]
    slowrows = set()
    for x in slow:
        k = np.searchsorted(t, x, side="right") - 1
        if k >= 0 and x - t[k] < 60:
            slowrows.add(int(k))
    rows = []
    for idx, k in enumerate(deep):
        a, s = segs[k]
        climbs = [i for i in range(a + 1, s) if z[i] >= 30 and z[i - 1] - z[i] >= 18 and heard[i:s].all()]
        if not climbs or idx + 1 == len(deep):
            continue
        a2, s2 = segs[deep[idx + 1]]
        if (np.abs(np.diff(t[s:a2 + 1]) - 60) >= 5).any() or np.isnan(z[s:a2 + 1]).any():
            continue
        marked = any(i in slowrows for i in climbs)
        lastb = [i for i in range(s) if b[i] > 0]
        since = min(60., (t[s] - t[lastb[-1]]) / 60) if lastb else 60.
        lo = s - 3 if s - 3 >= a else None
        climb = (z[lo] - z[s]) / 3 if lo is not None else (z[a:s].max() - z[s]) / (s - a)
        y = np.log1p(b[a2:s2].sum()) if heard[a2:s2].all() else np.nan
        rows.append((marked, y, [np.log((t[s] - t[a]) / 60), z[a:s].max() / 100, climb / 10, np.log1p(b[a:s].sum()), np.log1p(since)]))
    return rows


def main(rd, r19, js):
    S = json.load(open(js))
    A = tag_rows(mtab(rd), "Tag_ID", "sfromtot", "nBUZZ")
    B = tag_rows(mtab(r19), "ind", "datetime", "BUZZ_pres")
    dev = {}
    for w, v in S["dev"].items():
        T = A[w] if w in A else B[w]
        dev[w] = [c for c in cases(T, v["slow"], ~np.isnan(T["b"])) if not np.isnan(c[1])]
    names = sorted(w for w in dev if dev[w])
    X, y = [], []
    for i, w in enumerate(names):
        for m, o, f in dev[w]:
            X.append(f + [1. if j == i else 0. for j in range(len(names))])
            y.append(o)
    beta = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0][:5]
    print("recount rival coefficients:", np.round(beta, 4))
    d, kept = {}, {}
    for w, v in S["test"].items():
        T = A[w]
        heard = ~np.isnan(T["b"]) & (T["t"] + 60 <= v["curve_end"])
        if v["gap"]:
            heard &= ~((T["t"] + 60 > v["gap"][0]) & (T["t"] < v["gap"][1]))
        cs = [c for c in cases(T, v["slow"], heard) if not np.isnan(c[1])]
        r = np.array([o - np.dot(f, beta) for m, o, f in cs])
        mk = np.array([m for m, o, f in cs], bool)
        print(f"  {w}: scored dives {len(cs)}, marked {mk.sum()}", end="")
        if mk.any() and (~mk).any():
            d[w] = r[mk].mean() - r[~mk].mean()
            kept[w] = (r, mk)
            print(f", difference {d[w]:+.3f}")
        else:
            print(", abstain")
    v = np.array(list(d.values()))
    signs = np.array(list(product((-1, 1), repeat=len(v))))
    p = ((signs * v).sum(1) >= v.sum() - 1e-12).mean()
    loo = min(np.delete(v, k).mean() for k in range(len(v)))
    print(f"whales {len(v)}, mean {v.mean():+.3f}, positive {(v > 0).sum()}, sign-flip p {p:.4f}, min mean without one whale {loo:+.3f}")
    print("NOT HELD by the whale sign test" if p >= .05 else "whale sign test passes; see the roll chance in score.txt")
    if "--roll" in sys.argv:
        # Post hoc after review: the roll chance (plan rule 7 ii), written again here. Each whale's marked flags are
        # rotated by a random offset along its own scored dives; one-sided, 20,000 draws, seed 1.
        rng = np.random.default_rng(1)
        hits = 0
        for _ in range(20000):
            m = []
            for r, mk in kept.values():
                k = np.roll(mk, rng.integers(len(mk)))
                m.append(r[k].mean() - r[~k].mean())
            hits += np.mean(m) >= v.mean() - 1e-12
        print(f"roll p {(1 + hits) / 20001:.4f}; HELD needs all conditions:",
              "NOT HELD" if p >= .05 or (1 + hits) / 20001 >= .05 or v.mean() <= 0 or loo <= 0 or len(v) < 5 else "HELD")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != "--roll"][:3])

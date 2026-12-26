"""Independent recount of the planned verdict, written apart from score.py and windows.py (shares only tools/s06.py).

Usage: python3 -I experiments/arrive-leave/check.py RETAG_CSV S06_DIR

Recomputes from plan.md: own codas, double credits, foraging dives, long stays, VeDBA look-back, per-tag terciles,
the Unit A table, T*, the gate p (its own random stream, so p differs a little), and whether any test tag
holds T* in active or quiet.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import s06  # noqa: E402

d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d["Focal"] == 1.0].copy()
d["tg"] = d["Tag"].str[2:]
ici = d[[f"ICI{i}" for i in range(1, 13)]].fillna(0).to_numpy(float)
d = d.reset_index(drop=True)

# double credits: two tags of one day, same nClicks, all 12 ICIs within 3 ms, offset within 3 s of the modal one, >= 3 matches
drop = set()
for day in sorted(set(t[:-1] for t in d["tg"])):
    tg = sorted(set(t for t in d["tg"] if t[:-1] == day))
    for x in range(len(tg)):
        for y in range(x + 1, len(tg)):
            ia, ib = np.flatnonzero(d["tg"] == tg[x]), np.flatnonzero(d["tg"] == tg[y])
            pairs = [(i, j, d.at[j, "TsTo"] - d.at[i, "TsTo"]) for i in ia for j in ib
                     if d.at[i, "nClicks"] == d.at[j, "nClicks"] and np.max(np.abs(ici[i] - ici[j])) < .003]
            if not pairs:
                continue
            off = np.array([p[2] for p in pairs])
            support = [(np.abs(off - o) < 3).sum() for o in off]
            mode = off[int(np.argmax(support))]
            if max(support) >= 3:
                for i, j, o in pairs:
                    if abs(o - mode) < 3:
                        drop |= {i, j}
d = d.drop(index=sorted(drop))
print(f"own codas {len(d) + len(drop)}, double credits dropped {len(drop)}")

rows = []
for tag in sorted(set(d["tg"])):
    f = [x for x in os.listdir(sys.argv[2]) if x.endswith(".mat") and x[5:5 + len(tag)] == tag and x[5 + len(tag):].startswith("prh")]
    if len(f) != 1:
        continue
    m = s06.loadmat(os.path.join(sys.argv[2], f[0]), repair=("faults", "end"), variable_names=["p", "A", "fs"])
    fs = float(np.ravel(m["fs"])[0])
    z = uniform_filter1d(np.nan_to_num(np.ravel(m["p"]).astype(float)), int(round(5 * fs)), mode="constant")
    A = np.nan_to_num(np.asarray(m["A"], float))
    vd = np.sqrt(((A - uniform_filter1d(A, int(round(2 * fs)), axis=0, mode="nearest")) ** 2).sum(1))
    n = len(z)
    # dives: runs deeper than 10 m reaching 300 m, not touching an edge
    deep = np.r_[False, z > 10, False]
    on, off = np.flatnonzero(~deep[:-1] & deep[1:]), np.flatnonzero(deep[:-1] & ~deep[1:])
    fd = [(a, b) for a, b in zip(on, off) if a > 0 and b < n and z[a:b].max() >= 300]
    bounds = [0.0] + [x for a, b in fd for x in (a / fs, b / fs)] + [n / fs]
    sts = [(bounds[k], bounds[k + 1]) for k in range(0, len(bounds), 2) if bounds[k + 1] - bounds[k] >= 1800]
    sec_all, grid = [], []
    for a, b in sts:
        g = np.arange(int(np.ceil(a)), int(np.ceil(a)) + int(np.floor(b - np.ceil(a))))
        hi, lo = (g * fs).astype(int), ((g - 60) * fs).astype(int)
        ok = (g - 60 >= a) & (hi < n) & (lo >= 0)
        act = np.full(len(g), np.nan)
        for k in np.flatnonzero(ok):
            act[k] = vd[lo[k]:hi[k]].mean()
        act[ok & (z[np.minimum(hi, n - 1)] > 20)] = np.nan
        grid.append((a, b, g, act))
        sec_all.append(act[~np.isnan(act)])
    if not grid or sum(len(x) for x in sec_all) == 0:
        continue
    q1, q2 = np.quantile(np.concatenate(sec_all), [1 / 3, 2 / 3])
    for s, (a, b, g, act) in enumerate(grid):
        state = np.where(np.isnan(act), np.nan, np.where(act <= q1, -1.0, np.where(act >= q2, 1.0, 0.0)))
        for _, r in d[(d["tg"] == tag) & (d["TsTo"] >= a) & (d["TsTo"] < b)].iterrows():
            k = int(np.floor(r["TsTo"] - g[0]))
            if 0 <= k < len(g):
                rows.append((tag, r["Unit"], r["guy_coda_type"], (tag, s), k, len(g), state))
print(f"codas in long stays {len(rows)}")


def table(shift=None):
    out = []
    for tag, unit, typ, sid, k, L, state in rows:
        kk = k if shift is None else (k + shift.get(sid, 0)) % L
        out.append((tag, unit, typ, state[kk]))
    return pd.DataFrame(out, columns=["tag", "unit", "type", "s"])


def best(t):
    u = t[(t.unit == "A") & t.s.isin([-1, 1])]
    top = (None, 0.0)
    for T, g in u.groupby("type"):
        if len(g) < 10:
            continue
        aT, qT = (g.s == 1).sum(), (g.s == -1).sum()
        aN, qN = (u.s == 1).sum() - aT, (u.s == -1).sum() - qT
        v = np.log((aT + .5) * (qN + .5) / ((aN + .5) * (qT + .5)))
        if abs(v) > abs(top[1]):
            top = (T, v)
    return top


t0 = table()
print("Unit A active/quiet by type:", {T: (int((g.s == 1).sum()), int((g.s == -1).sum())) for T, g in t0[(t0.unit == "A") & t0.s.isin([-1, 1])].groupby("type")})
T, v = best(t0)
dev_sids = sorted({r[3] for r in rows if r[1] == "A"})
Ls = {r[3]: r[5] for r in rows}
rng = np.random.default_rng(12345)
null = [abs(best(table({s: int(rng.integers(300, Ls[s] - 300 + 1)) for s in dev_sids}))[1]) for _ in range(2000)]
p = (1 + np.sum(np.array(null) >= abs(v) - 1e-12)) / 2001
tt = t0[(t0.unit != "A") & t0.s.isin([-1, 1])]
print(f"T* {T}, log OR {v:+.3f}, gate p {p:.4f} -> {'passed' if p < .05 else 'FAILED'}; test codas of T* in active/quiet: {int((tt.type == T).sum())} of {len(tt)}")
print("VERDICT (recount):", "not found (gate failed)" if p >= .05 else "gate passed: see score.py for the test")

# POST HOC, added after the review of 2026-12-25: per-unit test table, the forced 1+1+3 tags, and bouts
print("\nPOST HOC after review")
for u, g in tt.groupby("unit"):
    print(f"  unit {u}: active {int((g.s == 1).sum())} quiet {int((g.s == -1).sum())}; 1+1+3 active {int(((g.s == 1) & (g.type == '1+1+3')).sum())} quiet {int(((g.s == -1) & (g.type == '1+1+3')).sum())}")
for tg, g in tt.groupby("tag"):
    a, q = g[g.s == 1], g[g.s == -1]
    print(f"  tag {tg}: active {len(a)} ({int((a.type == '1+1+3').sum())} 1+1+3), quiet {len(q)} ({int((q.type == '1+1+3').sum())} 1+1+3); MH stratum defined: "
          f"{len(a) > 0 and len(q) > 0 and 0 < int((g.type == '1+1+3').sum()) < len(g)}")
# bouts: own codas of active or quiet on one tag, a new bout after a gap of more than 300 s
tt2 = []
for tag, unit, typ, sid, k, L, state in rows:
    if abs(state[k]) == 1:
        tt2.append((tag, unit, typ, state[k], sid, k))
b = pd.DataFrame(tt2, columns=["tag", "unit", "type", "s", "sid", "k"]).sort_values(["tag", "sid", "k"])
b["new"] = (b.groupby(["tag", "sid"])["k"].diff().fillna(1e9) > 300)
b["bout"] = b["new"].cumsum()
print(f"  bouts (gap > 300 s) among active/quiet own codas: Unit A {b[b.unit == 'A'].bout.nunique()}, test units {b[b.unit != 'A'].bout.nunique()};"
      f" Unit A 10i codas in {b[(b.unit == 'A') & (b.type == '10i')].bout.nunique()} bouts")

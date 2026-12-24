"""Second count written from plan.md. Shares no code with closing_word.py and uses no forecast model.
recount.py retag.csv : silences by heard kind, compared inside strata of date and own type (1+1+3 or not)
"""
import sys
from decimal import Decimal as Dec

import numpy as np
import pandas as pd

t = pd.read_csv(sys.argv[1], encoding="utf-8-sig", dtype={"TsTo": str, "Duration": str})
t = t[t.Tag != "sw133b"].copy()
t["s"] = t.TsTo.map(Dec)
t["e"] = t.s + t.Duration.map(Dec)
t["kind"] = np.select([t.guy_coda_type.eq("1+1+3"), t.guy_coda_type.str.startswith("5R"), t.nClicks.le(5)], ["113", "5R", "short"], "long")
t["day"] = t.Tag.str[2:5]
ici = [f"ICI{i}" for i in range(1, 41)]
double = set()
for _, g in t[t.Focal == 1].groupby(["day", "nClicks"]):
    a = g[ici].to_numpy()[:, :max(1, min(40, g.nClicks.iloc[0] - 1))]
    for i in range(len(g)):
        for j in range(i):
            if g.Tag.iloc[i] != g.Tag.iloc[j] and (abs(a[i] - a[j]) <= .002).all():
                double |= {g.index[i], g.index[j]}

got = []
for tag, g in t.groupby("Tag"):
    g = g.sort_values("s", kind="stable")
    ev = [(r.Index, r.s, r.e, r.Focal == 1, r.kind, r.Bout) for r in g.itertuples()]
    for n, (ix, s, e, own, k, bout) in enumerate(ev):
        if not own:
            continue
        nxt = next((v for v in ev[n + 1:] if v[3] and v[1] > s), None)
        heard = next((v for v in ev if not v[3] and v[1] > s), None)
        if heard is None or heard[1] > e + 30:
            continue
        now = max(e, heard[2])
        if nxt and nxt[1] <= now:
            continue
        end = now + 60
        silent = not (nxt and nxt[1] <= end)
        if ix in double or (not silent and nxt[0] in double):
            continue
        last = next((m for m, v in enumerate(ev) if v[1] > end), None)
        if last is None or ev[last][1] > now + 600:
            continue
        first = max(m for m, v in enumerate(ev) if v[1] <= s)
        if any(ev[m + 1][5] - ev[m][5] > 1 for m in range(first, last)):
            continue
        got.append((tag, tag[2:5], heard[4], k == "113", silent))
d = pd.DataFrame(got, columns=["tag", "day", "heard", "own", "silent"])
print(f"{len(d)} decisions, {d.silent.sum()} silences")
print(d.groupby("heard").silent.agg(["sum", "count"]).to_string())
rng = np.random.default_rng(1)
code = d.groupby(["day", "own"]).ngroup().to_numpy()
y, h = d.silent.to_numpy(float), d.heard.to_numpy()
exp = d.groupby(["day", "own"]).silent.transform("mean").to_numpy()
kinds = ["113", "5R", "short", "long"]
stat = lambda q: np.array([(y - exp)[q == c].sum() for c in kinds])
real, null = stat(h), []
for _ in range(9999):
    q = h.copy()
    for c in np.unique(code):
        i = np.flatnonzero(code == c)
        q[i] = q[rng.permutation(i)]
    null.append(stat(q))
null = np.array(null)
z, Z = real / null.std(0), null / null.std(0)
print("silences beyond the stratum mean:", ", ".join(f"{c} {v:+.1f} (z {u:+.2f})" for c, v, u in zip(kinds, real, z)))
print(f"largest |z| {abs(z).max():.2f}, p {(1 + (abs(Z).max(1) >= abs(z).max() - 1e-9).sum()) / 10000:.4f}")

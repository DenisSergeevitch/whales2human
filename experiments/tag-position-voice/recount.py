"""Second program: recount links, places, cases and P1 from the words of plan.md,
without importing score.py. Usage: python3 -I recount.py S19A.csv
"""
import sys

import numpy as np
import pandas as pd

MONTH = {"מרץ": "03", "אפריל": "04", "מאי": "05"}

df = pd.read_csv(sys.argv[1], low_memory=False)
df["day"] = df["Date"].map(lambda s: "-".join(MONTH.get(p, p) for p in s.split("-")))
ici = df[[f"ICI{k}" for k in range(1, 41)]].fillna(0).to_numpy(float)
ipi = df[[f"IPI{k}" for k in range(1, 41)]].fillna(0).to_numpy(float)
n = df["nClicks"].astype(int).to_numpy()
t = df["TsTo"].astype(float).to_numpy()
med_ipi = np.array([np.median(r[r > 0]) if (r > 0).any() else np.nan for r in ipi])


def pair_links(ia, ib):
    pa, pb, dd = [], [], []
    for i in ia:
        if n[i] < 3:
            continue
        k = n[i] - 1
        js = ib[n[ib] == n[i]]
        if len(js) == 0:
            continue
        ok = np.all(np.abs(ici[js, :k] - ici[i, :k]) <= 0.002, axis=1)
        for j in js[ok]:
            pa.append(i); pb.append(j); dd.append(t[i] - t[j])
    if not dd:
        return []
    dd = np.array(dd); pa = np.array(pa); pb = np.array(pb)
    b = np.floor(dd / 0.5).astype(int)
    vals, cnt = np.unique(b, return_counts=True)
    O = vals[cnt == cnt.max()].min() * 0.5 + 0.25
    keep = np.abs(dd - O) <= 1.0
    pa, pb, dd = pa[keep], pb[keep], dd[keep]
    ua = pd.Series(pa).map(pd.Series(pa).value_counts())
    ub = pd.Series(pb).map(pd.Series(pb).value_counts())
    m = (ua.to_numpy() == 1) & (ub.to_numpy() == 1)
    return list(zip(pa[m], pb[m], dd[m]))


chosen = {}
for day, g in df.groupby("day"):
    tags = sorted(g["Tag"].unique())
    best = None
    for x in range(len(tags)):
        for y in range(x + 1, len(tags)):
            L = pair_links(g.index[g["Tag"] == tags[x]].to_numpy(), g.index[g["Tag"] == tags[y]].to_numpy())
            if len(L) >= 10 and (best is None or len(L) > len(best[1])):
                best = ((tags[x], tags[y]), L)
    if best:
        chosen[day] = best


def run(same, other, ow=30, xw=60, agree=0.15):
    allcases = []
    for day, (tg, L) in chosen.items():
        L = sorted(L, key=lambda z: t[z[0]])
        ta = np.array([t[a] for a, _, _ in L]); raw = np.array([d for _, _, d in L])
        delta = np.array([(raw[i] - np.median(raw[np.abs(ta - ta[i]) <= 600])) * 1000 for i in range(len(L))])
        pA = np.array([med_ipi[a] for a, _, _ in L]); pB = np.array([med_ipi[b] for _, b, _ in L])
        okp = ~np.isnan(pA) & ~np.isnan(pB) & (np.abs(pA - pB) <= agree)
        p = np.where(okp, (pA + pB) / 2, np.nan)
        for i in range(len(L)):
            if not okp[i]:
                continue
            dt = ta[i] - ta[:i]
            dd = np.abs(delta[:i] - delta[i])
            own_idx = [j for j in range(i) if dt[j] > 0 and dt[j] <= ow and dd[j] <= same and okp[j]]
            oth_idx = [j for j in range(i) if dt[j] > 0 and dt[j] <= xw and dd[j] >= other and okp[j]]
            if not own_idx or not oth_idx:
                continue
            o, x = max(own_idx, key=lambda j: ta[j]), max(oth_idx, key=lambda j: ta[j])
            if abs(p[o] - p[x]) < 0.10:
                continue
            allcases.append((day, abs(p[i] - p[o]) < abs(p[i] - p[x]), ta[o] > ta[x]))
    k = len(allcases)
    sp = sum(c[1] for c in allcases); r1 = sum(c[2] for c in allcases)
    later = [c for c in allcases if not c[2]]
    days = sorted({c[0] for c in allcases})
    print(f"same<={same} other>={other}: cases {k} on {len(days)} pairs; spacing {sp}, R1 {r1};"
          f" other later {len(later)} (spacing {sum(c[1] for c in later)}); P1 {k >= 30 and len(days) >= 3}")


for day, (tg, L) in sorted(chosen.items()):
    print(day, tg, "links", len(L))
run(2.0, 6.0)
run(0.5, 1.5)

if len(sys.argv) > 2 and sys.argv[2] == "--review":
    # Post hoc after review (2026-12-25): per-pair links of every same-day pair,
    # per-date R1 counts, P4/P5, and the label-by-delay table, all without score.py.
    print("-- post hoc after review --")
    for day, g in df.groupby("day"):
        tags = sorted(g["Tag"].unique())
        for x in range(len(tags)):
            for y in range(x + 1, len(tags)):
                L = pair_links(g.index[g["Tag"] == tags[x]].to_numpy(), g.index[g["Tag"] == tags[y]].to_numpy())
                print(f"  all pairs: {day} {tags[x]}-{tags[y]} links {len(L)}")
    from collections import Counter
    lab = Counter()
    for day, (tg, L) in chosen.items():
        L = sorted(L, key=lambda z: t[z[0]])
        ta = np.array([t[a] for a, _, _ in L]); raw = np.array([d for _, _, d in L])
        for i, (a, b, _) in enumerate(L):
            dl = (raw[i] - np.median(raw[np.abs(ta - ta[i]) <= 600])) * 1000
            fa = str(df.at[a, "Focal"]) in ("1", "1.0"); fb = str(df.at[b, "Focal"]) in ("1", "1.0")
            side = "A first" if dl < -0.5 else ("B first" if dl > 0.5 else "middle")
            lab[(("A" if fa else "-") + ("B" if fb else "-"), side)] += 1
    for k in sorted(lab):
        print("  label", k, lab[k])

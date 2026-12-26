"""Independent recount for plan.md (written separately from score.py; shares only the fault/end tables of tools/s06.py).

    python3 -I experiments/cause-logged-listener/recount.py S19A_CSV S06_DIR

Recomputes the eligibility counts, both exposures, the SMDs, the placebo and response differences,
and the verdict, with pandas and scipy.io.loadmat instead of score.py's own readers.
"""
import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
TOOLS = (ROOT / "tools" / "s06.py").read_text()
TABLES = {}
for node in ast.parse(TOOLS).body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("FAULTS", "END"):
        TABLES[node.targets[0].id] = ast.literal_eval(node.value)

PAIRS = {"2014-04-29": ("sw14_119a", "sw14_119b", -1870.161), "2015-03-19": ("sw15_078a", "sw15_078c", -2466.838),
         "2015-03-31": ("sw15_090a", "sw15_090b", -1449.715), "2015-04-01": ("sw15_091a", "sw15_091b", -2000.202)}


def short(tag):
    return "sw" + tag.split("_")[1]


def depth(s06dir, tag):
    m = loadmat(str(Path(s06dir) / f"{tag}prh10.mat"), variable_names=["p"])
    p = np.asarray(m["p"], float).ravel()
    good = np.ones(len(p), bool)
    for a, b in TABLES["FAULTS"].get(tag, []):
        good[max(0, round(a * 10) - 10):round(b * 10) + 11] = False
    p[~good] = np.interp(np.flatnonzero(~good), np.flatnonzero(good), p[good])
    if tag in TABLES["END"]:
        p = p[:int(TABLES["END"][tag] * 10)]
    return p


def ivals(r):
    return np.array([r[f"ICI{k}"] for k in range(1, int(r["nClicks"]))])


def match(r, q):
    if int(r["nClicks"]) != int(q["nClicks"]):
        return False
    a, b = ivals(r), ivals(q)
    return len(a) > 0 and np.all(a > 0) and np.all(b > 0) and np.max(np.abs(a - b)) <= 0.002


def main():
    csv_path, s06dir = sys.argv[1:3]
    df = pd.read_csv(csv_path)
    df["own"] = df["Focal"] == 1.0
    out, counts = [], {"total": 0, "double": 0, "span": 0, "move": 0, "shallow": 0}
    for date, (a, b, off) in PAIRS.items():
        P = {t: depth(s06dir, t) for t in (a, b)}
        T = {t: df[df["Tag"] == short(t)].sort_values("TsTo").reset_index(drop=True) for t in (a, b)}
        for X, Y, k in ((a, b, off), (b, a, -off)):
            tx, ty = T[X], T[Y]
            yown, yoth = ty[ty["own"]], ty[~ty["own"]]
            xown = tx[tx["own"]]
            # listener own coda starts, minus those credited to both wearers
            keep = [i for i, q in yown.iterrows()
                    if not any(match(q, r) and abs(r["TsTo"] - (q["TsTo"] - k)) <= 2 for _, r in xown.iterrows())]
            ystarts = yown.loc[keep, "TsTo"].to_numpy()
            yown_iv = [(q["TsTo"], q["TsTo"] + ivals(q).sum()) for _, q in yown.iterrows()]
            for _, r in xown.iterrows():
                counts["total"] += 1
                s = r["TsTo"]; dur = ivals(r).sum(); e = s + dur; arr = s + k; eb = e + k
                if any(match(r, q) and abs(q["TsTo"] - arr) <= 2 for _, q in yown.iterrows()):
                    counts["double"] += 1; continue
                if not (ty["TsTo"].min() <= arr - 60 and ty["TsTo"].max() >= arr + 30
                        and tx["TsTo"].min() <= s - 60 and tx["TsTo"].max() >= s + 30):
                    counts["span"] += 1; continue
                okmove = all(t0 >= 0 and round(t1 * 10) < len(P[t]) for t, t0, t1 in ((X, e - 60, e + 30), (Y, eb - 60, eb + 30)))
                for t, t0, t1 in ((X, e - 60, e + 30), (Y, eb - 60, eb + 30)):
                    if t == "sw15_091a" and not (t1 < 6420 or t0 > 6450):
                        okmove = False
                if not okmove:
                    counts["move"] += 1; continue
                dX, dY = P[X][round(s * 10)], P[Y][round(arr * 10)]
                if dX < 5 or dY < 5:
                    counts["shallow"] += 1; continue
                win = yoth[(yoth["TsTo"] - arr).abs() <= 1.0]
                out.append(dict(date=date, L=int(len(win) > 0), Ls=int(any(match(r, q) for _, q in win.iterrows())),
                                depthB=dY, vspeedB=(dY - P[Y][round((arr - 10) * 10)]) / 10, gap=abs(dX - dY),
                                ownB60=int(((ystarts >= arr - 60) & (ystarts < arr)).sum()),
                                heardB60=int(((yoth["TsTo"] >= arr - 60) & (yoth["TsTo"] < arr - 1)).sum()),
                                overlapB=int(any(st <= arr + dur + 1 and en >= arr - 1 for st, en in yown_iv)),
                                nclicks=int(r["nClicks"]),
                                placebo=int(((ystarts >= arr - 10) & (ystarts < arr)).any()),
                                y=int(((ystarts > eb) & (ystarts <= eb + 10)).any())))
    d = pd.DataFrame(out)
    print("counts:", counts, "used", len(d))
    for col in ("L", "Ls"):
        n1 = int(d[col].sum())
        print(f"\nexposure {col}: logged {n1}, unlogged {len(d) - n1}")
        if min(n1, len(d) - n1) < 2:
            print("  one arm empty -> natural experiment absent; Cause 'found' not passed")
            continue
        g1, g0 = d[d[col] == 1], d[d[col] == 0]
        fails = []
        for c in ["depthB", "vspeedB", "gap", "ownB60", "heardB60", "overlapB", "nclicks", "placebo"]:
            sm = (g1[c].mean() - g0[c].mean()) / np.sqrt((g1[c].var() + g0[c].var()) / 2)
            fails += [c] if abs(sm) > 0.25 else []
            print(f"  {c:9s} SMD {sm:+.3f}")
        print(f"  placebo diff {g1['placebo'].mean() - g0['placebo'].mean():+.3f}")
        print(f"  response {g1['y'].sum()}/{len(g1)} vs {g0['y'].sum()}/{len(g0)}, diff {g1['y'].mean() - g0['y'].mean():+.3f}")
        print(f"  balance failures (SMD rule only; bootstrap placebo CI not recomputed): {fails or 'none'}")
        print("  verdict:", "assumptions fail -> Cause 'found' not passed" if fails else "SMD balance holds")


if __name__ == "__main__":
    main()

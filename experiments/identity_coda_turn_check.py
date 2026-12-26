"""Independent recount of the identity-coda-turn plan (experiments/identity-coda-turn/plan.md).

Written from the plan only. Imports neither identity_coda_turn.py nor unanswered_turn.py.
Rebuilds moments from the raw S19A table and S06 prh files, the class and episode counts,
the primary F with an episode bootstrap, the backward placebo and the planned verdict.

  python3 -I experiments/identity_coda_turn_check.py RETAG_CSV S06_DIR
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
PAIRS = {"2014-04-29": ("119a", "119b", "sw14", -1870.161), "2015-03-19": ("078a", "078c", "sw15", -2466.838),
         "2015-03-31": ("090a", "090b", "sw15", -1449.715), "2015-04-01": ("091a", "091b", "sw15", -2000.202)}


def sha_ok(p):
    h = hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if h not in (HERE / "inputs.sha256").read_text():
        sys.exit(f"unlisted input {p}")


def ici_list(row):
    n = int(row["nClicks"])
    return np.array([row[f"ICI{k}"] for k in range(1, n)], float)


def match(c, d, tol=0.002):
    return len(c) == len(d) and len(c) > 0 and float(np.max(np.abs(c - d))) <= tol


class Tag:
    def __init__(self, path):
        sha_ok(path)
        m = loadmat(path, squeeze_me=True)
        self.p = np.asarray(m["p"], float)
        self.pitch = np.degrees(np.asarray(m["pitch"], float))
        self.roll = np.degrees(np.asarray(m["roll"], float))
        self.head = np.asarray(m["head"], float)
        A = np.asarray(m["A"], float)
        sm = np.column_stack([np.convolve(A[:, j], np.ones(10) / 10, "same") for j in range(3)])
        self.dyn = np.sqrt(((A - sm) ** 2).sum(1))

    def i(self, t):
        return int(round(t * 10))

    def flat(self, a, b):
        return bool(np.all(np.abs(self.pitch[self.i(a):self.i(b) + 1]) <= 70))

    def hmean(self, a, b):
        h = self.head[self.i(a):self.i(b) + 1]
        return np.arctan2(np.nanmean(np.sin(h)), np.nanmean(np.cos(h)))

    def dturn(self, a, b):
        if not (self.flat(a, a + 2) and self.flat(b - 2, b)):
            return None
        d = self.hmean(b - 2, b) - self.hmean(a, a + 2)
        return abs(np.degrees(np.arctan2(np.sin(d), np.cos(d))))

    def z(self, t):
        return self.p[self.i(t)]

    def mabs(self, arr, a, b):
        return float(np.nanmean(np.abs(arr[self.i(a):self.i(b) + 1])))


def main():
    csvp, s06 = sys.argv[1], Path(sys.argv[2])
    sha_ok(csvp)
    df = pd.read_csv(csvp, encoding="utf-8-sig", low_memory=False)
    out = []
    excl = {}
    for date, (ta, tb, yr, pub) in PAIRS.items():
        sub = {t: df[df["Tag"] == "sw" + t].sort_values("TsTo").reset_index(drop=True) for t in (ta, tb)}
        for t in sub:
            sub[t] = sub[t][sub[t]["nClicks"] >= 2]
        ic = {t: [ici_list(r) for _, r in sub[t].iterrows()] for t in sub}
        # clock offset from shared codas of >= 4 clicks
        diffs = [sub[tb]["TsTo"].iloc[j] - sub[ta]["TsTo"].iloc[i]
                 for i in range(len(sub[ta])) if len(ic[ta][i]) >= 3
                 for j in range(len(sub[tb])) if match(ic[ta][i], ic[tb][j])]
        diffs = np.array(diffs)
        vals, cnt = np.unique(np.round(diffs), return_counts=True)
        mode = vals[cnt.argmax()]
        off = float(np.median(diffs[np.abs(diffs - mode) <= 2]))
        assert abs(off - pub) < 1
        tag = {t: Tag(s06 / f"{yr}_{t}prh10.mat") for t in (ta, tb)}
        for C, L, sh in ((ta, tb, off), (tb, ta, -off)):
            dC, dL = sub[C], sub[L]
            iL = ic[L]
            fL = (dL["Focal"] == 1.0).values
            sL = dL["TsTo"].values
            loL, hiL = sL.min(), sL.max()
            loC, hiC = dC["TsTo"].min() + sh, dC["TsTo"].max() + sh
            on = dL["TagOnTime"].iloc[0].split(":")
            on = int(on[0]) * 3600 + int(on[1]) * 60 + int(on[2])
            hC, hL = tag[C], tag[L]
            for k, (_, r) in enumerate(dC.iterrows()):
                if r["Focal"] != 1.0:
                    continue
                ici = ic[C][k]
                s = r["TsTo"] + sh
                t = s + ici.sum()
                both = any(fL[j] and abs(sL[j] - s) <= 2 and match(ici, iL[j]) for j in range(len(sL)))
                if both:
                    excl["double"] = excl.get("double", 0) + 1
                    continue
                if s - 60 < 0 or s - sh - 60 < 0 or hL.i(t + 30) >= len(hL.p) or hC.i(t - sh + 30) >= len(hC.p):
                    excl["prh"] = excl.get("prh", 0) + 1
                    continue
                if not (loL <= s and t + 30 <= hiL and loC <= s and t + 30 <= hiC):
                    excl["span"] = excl.get("span", 0) + 1
                    continue
                if hL.z(s) > 20 or hL.z(t) > 20:
                    excl["gate"] = excl.get("gate", 0) + 1
                    continue
                y, pr, pc = hL.dturn(t, t + 30), hL.dturn(t - 30, t), hC.dturn(t - sh - 30, t - sh)
                if y is None or pr is None or pc is None:
                    excl["pitch"] = excl.get("pitch", 0) + 1
                    continue
                cnt = lambda d, a, b, foc: int(((d["TsTo"] >= a) & (d["TsTo"] < b) & ((d["Focal"] == 1.0) == foc)).sum())
                hr = ((on + t) / 3600) % 24
                out.append(dict(date=date, L=L, cue=int(r["guy_coda_type"] == "1+1+3"), y=y,
                                clock=t if L == ta else t - sh,
                                plac=hL.dturn(s - 30, s), placp=hL.dturn(s - 60, s - 30),
                                pr=pr, zL=hL.z(t), vL=(hL.z(t) - hL.z(t - 10)) / 10,
                                rL=hL.mabs(hL.roll, t - 10, t), pL=hL.mabs(hL.pitch, t - 10, t),
                                aL=hL.mabs(hL.dyn, t - 10, t), oL=cnt(dL, s - 60, s, True),
                                nL=cnt(dL, s - 60, s, False), zC=hC.z(t - sh),
                                vC=(hC.z(t - sh) - hC.z(t - sh - 10)) / 10, tC=pc,
                                oC=cnt(dC, s - sh - 60, s - sh, True), dz=abs(hC.z(t - sh) - hL.z(t)),
                                ts=np.sin(2 * np.pi * hr / 24), tc=np.cos(2 * np.pi * hr / 24)))
    m = pd.DataFrame(out).sort_values(["date", "clock"]).reset_index(drop=True)
    m["ep"] = ((m["date"] != m["date"].shift()) | (m["clock"].diff() > 120)).cumsum()
    print("exclusions:", excl, "used:", len(m))
    n1, n0 = int(m["cue"].sum()), int((1 - m["cue"]).sum())
    e1, e0 = m[m.cue == 1]["ep"].nunique(), m[m.cue == 0]["ep"].nunique()
    print(f"1+1+3 {n1} moments in {e1} episodes; other {n0} in {e0}")
    print("raw mean turn: 1+1+3 %.2f, other %.2f" % (m[m.cue == 1].y.mean(), m[m.cue == 0].y.mean()))
    cov = ["pr", "zL", "vL", "rL", "pL", "aL", "oL", "nL", "zC", "vC", "tC", "oC", "dz", "ts", "tc"]

    def fit(d, yname="y", prior="pr"):
        cols = [prior if c == "pr" else c for c in cov]
        X = np.column_stack([np.ones(len(d)), d[cols].values.astype(float),
                             pd.get_dummies(d["date"], drop_first=True).values.astype(float), d["cue"].values])
        return float(np.linalg.lstsq(X, d[yname].values.astype(float), rcond=None)[0][-1])

    F = fit(m)
    mp = m.dropna(subset=["plac", "placp"])
    P = fit(mp, "plac", "placp")
    rng = np.random.default_rng(7)
    eps = {d: g["ep"].unique() for d, g in m.groupby("date")}
    bF, bD = [], []
    for _ in range(1000):
        pick = np.concatenate([rng.choice(v, len(v)) for v in eps.values()])
        b = pd.concat([m[m.ep == e] for e in pick])
        if b.cue.nunique() < 2:
            continue
        f = fit(b)
        bp = b.dropna(subset=["plac", "placp"])
        bF.append(f)
        bD.append(f - fit(bp, "plac", "placp"))
    print(f"F {F:+.2f} [{np.percentile(bF, 2.5):+.2f}, {np.percentile(bF, 97.5):+.2f}]; "
          f"P {P:+.2f}; D {F - P:+.2f} [{np.percentile(bD, 2.5):+.2f}, {np.percentile(bD, 97.5):+.2f}]")
    enough = n1 >= 20 and n0 >= 20 and e1 >= 6 and e0 >= 6
    print("minimum sample met:", enough, "->", "verdict INSUFFICIENT" if not enough else "go on to the pass rule")

    # ---- POST HOC, added after the pre-publication review: the rest of the pass rule ----
    print("\nPOST HOC (after review): rest of the pass rule, recounted")
    print(f"bootstrap draws kept {len(bF)} of 1000 (draws without both classes dropped)")

    def fit_nofe(d, cue=True):
        X = np.column_stack([np.ones(len(d)), d[cov].values.astype(float)] + ([d["cue"].values] if cue else []))
        return X

    pos = inf = 0
    for dt, g in m.groupby("date"):
        a1 = int(g.cue.sum())
        f = float(np.linalg.lstsq(fit_nofe(g), g.y.values, rcond=None)[0][-1]) if g.cue.nunique() == 2 and len(g) >= 21 else np.nan
        ok = a1 >= 5 and len(g) - a1 >= 5 and not np.isnan(f)
        inf += ok
        pos += ok and f > 0
        print(f"  {dt}: n {len(g)} (1+1+3 {a1}) per-date F {f:+.2f}{'' if ok else ' (not informative)'}; "
              f"F without this date {fit(m[m.date != dt]):+.2f}")
    s0 = s1 = 0.0
    for dt in m.date.unique():
        tr, te = m[m.date != dt], m[m.date == dt]
        for cue in (False, True):
            b = np.linalg.lstsq(fit_nofe(tr, cue), tr.y.values, rcond=None)[0]
            e = float(((fit_nofe(te, cue) @ b - te.y.values) ** 2).sum())
            if cue:
                s1 += e
            else:
                s0 += e
    lo = np.percentile(bF, 2.5)
    crit = dict(a=bool(F > 0 and lo > 0), b=bool(np.percentile(bD, 2.5) > 0), c=bool(s1 < s0),
                d=bool(inf >= 2 and pos == inf))
    print(f"  held-out SSE {s0:.0f} -> {s1:.0f}; criteria {crit} (positive informative dates {pos}/{inf})")

if __name__ == "__main__":
    main()

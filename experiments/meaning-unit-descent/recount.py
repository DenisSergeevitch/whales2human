"""Separately written recount of the primary verdict of score.py (pandas, own matching, own excursions, own MH sum and bootstrap).

python3 -I recount.py --s19a S19A.csv --s06 S06_DIR --out results/recount.txt
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import s06  # noqa: E402

FAM = dict(A="061b 106a 106b 115b", F="078c 090a", J="100a 100b 114b 133a 134a", S="091a 091b 097a 119a 119b", U="078a 085a 090b")
FAM = {"sw" + t: u for u, ts in FAM.items() for t in ts.split()}
PRH = {"sw061b": "sw15_061b", "sw078a": "sw15_078a", "sw078c": "sw15_078c", "sw085a": "sw15_085a", "sw090a": "sw15_090a", "sw090b": "sw15_090b",
       "sw091a": "sw15_091a", "sw091b": "sw15_091b", "sw097a": "sw15_097a", "sw100a": "sw15_100a", "sw100b": "sw15_100b", "sw106a": "sw14_106a",
       "sw106b": "sw14_106b", "sw114b": "sw14_114b", "sw115b": "sw16_115b", "sw119a": "sw14_119a", "sw119b": "sw14_119b", "sw133a": "sw16_133a",
       "sw134a": "sw16_134a"}


def shared(d):
    """rows credited to their own wearer on two tags of one day: same clicks, 12 gaps within 3 ms, >=3 such at one offset (+-3 s)"""
    gaps = [f"ICI{i}" for i in range(1, 13)]
    drop = set()
    d = d.assign(day=d.Tag.str[:-1])
    for _, g in d.groupby("day"):
        tags = sorted(g.Tag.unique())
        for i, a in enumerate(tags):
            for b in tags[i + 1:]:
                A, B = g[g.Tag == a], g[g.Tag == b]
                same_n = A.nClicks.values[:, None] == B.nClicks.values[None, :]
                close = (np.abs(A[gaps].values[:, None, :] - B[gaps].values[None, :, :]).max(2) < .003) & same_n
                ia, ib = np.nonzero(close)
                if not len(ia):
                    continue
                off = B.TsTo.values[ib] - A.TsTo.values[ia]
                support = (np.abs(off[:, None] - off[None, :]) < 3).sum(1)
                k = np.argmax(support)  # first offset with the largest support, as max() in score.py
                if support[k] >= 3:
                    ok = np.abs(off - off[k]) < 3
                    drop |= set(A.index[ia[ok]]) | set(B.index[ib[ok]])
    return drop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--s06", required=True)
    ap.add_argument("--out", required=True)
    # added post hoc after review (2026-12-26); defaults reproduce the committed recount.txt
    ap.add_argument("--vmin", type=float, default=.5)
    ap.add_argument("--mindepth", type=float, default=10)
    ap.add_argument("--add114a", action="store_true")
    ap.add_argument("--sha")
    a = ap.parse_args()
    if a.add114a:
        FAM["sw114a"], PRH["sw114a"] = "J", "sw14_114a"
    if a.sha:
        import hashlib
        ref = dict(reversed(l.split()) for l in open(a.sha) if l.strip())
        chk = [(k, hashlib.sha256(open(os.path.join(os.path.dirname(a.s06) if k.startswith("S06") else os.path.dirname(os.path.dirname(a.s19a)), k), "rb").read()).hexdigest() == ref[k])
               for k in ["S19A/" + os.path.basename(a.s19a)] + ["S06/" + f for f in sorted(os.listdir(a.s06)) if any(f.startswith(s + "prh") for s in PRH.values())]]
        shaline = "checksums: " + ("all match" if all(ok for _, ok in chk) else "DIFFER " + str([k for k, ok in chk if not ok]))
    d = pd.read_csv(a.s19a)
    d = d[d.Focal == 1.0].fillna({f"ICI{i}": 0 for i in range(1, 13)})
    drop = shared(d)
    out = [f"wearer rows {len(d)}, shared between two wearers {len(drop)}"]
    if a.sha:
        out.insert(0, f"options: vmin {a.vmin}, mindepth {a.mindepth}, add114a {a.add114a}; " + shaline)
    recs = []
    for tag, g in d.drop(index=list(drop)).groupby("Tag"):
        if tag not in FAM:
            continue
        stem = PRH[tag]
        fn = [f for f in os.listdir(a.s06) if f.startswith(stem + "prh")][0]
        m = s06.loadmat(os.path.join(a.s06, fn))
        fs = float(np.squeeze(m["fs"]))
        z = np.ravel(m["p"]).astype(float)
        for _, r in g.iterrows():
            if r.TsTo > s06.END.get(stem, 1e12):
                continue
            j = int(round(r.TsTo * fs))
            w = int(round(10 * fs))
            if j < w or j + w >= len(z) or not z[j] > 10 or not z[j] >= a.mindepth:
                continue
            k = j
            while k > 0 and z[k - 1] > 10:  # walk back to the first sample of this run deeper than 10 m
                k -= 1
            g4 = [r[f"ICI{i}"] for i in range(1, 5)]
            recs.append(dict(fam=FAM[tag], exc=f"{tag}:{k}", fast=int(r.nClicks >= 5 and sum(g4) < .5),
                             down=int((z[j + w] - z[j - w]) / 20 > a.vmin),
                             st=f"{np.digitize(z[j], [60, 250])}-{np.digitize((j - k) / fs, [60, 180])}"))
    R = pd.DataFrame(recs)
    out.append(f"kept {len(R)} calls below 10 m in families A F J S U")

    def mhor(x):
        num = den = 0.0
        for _, s in x.groupby("st"):
            if s.fast.nunique() < 2:
                continue
            c = pd.crosstab(s.fast, s.down).reindex(index=[1, 0], columns=[1, 0], fill_value=0).values + .5
            n = c.sum()
            num += c[0, 0] * c[1, 1] / n
            den += c[0, 1] * c[1, 0] / n
        return num / den if den else np.nan

    res = {}
    rng = np.random.default_rng(7)
    for f, x in R.groupby("fam"):
        inf = x.groupby("st").fast.transform("nunique") == 2
        ex = x.exc.unique()
        boots = []
        groups = {e: x[x.exc == e] for e in ex}
        for _ in range(2000):
            pick = rng.choice(ex, len(ex))
            boots.append(mhor(pd.concat([groups[e] for e in pick])))
        lo = np.nanquantile(boots, .025)
        res[f] = (mhor(x), lo, int(x[inf].fast.sum()), int((1 - x[inf].fast).sum()), x[inf].exc.nunique())
        out.append(f"{f}: n {len(x)}, MH OR {res[f][0]:.2f}, bootstrap 2.5% {lo:.2f}, informative cue {res[f][2]} other {res[f][3]} excursions {res[f][4]}")
    LA = np.log(res["A"][0])
    passed = failed = wrong = 0
    for f in "FJSU":
        o, lo, nc, no, ne = res[f]
        if nc < 10 or no < 10 or ne < 5:
            out.append(f"{f}: abstains")
            continue
        ok = np.log(o) >= LA / 2 and lo > 1
        passed += ok
        failed += not ok
        wrong += o < 1
        out.append(f"{f}: {'pass' if ok else 'fail'} (log OR {np.log(o):+.3f}, needed {LA / 2:+.3f})" if (a.vmin, a.mindepth, a.add114a) != (.5, 10, False) else f"{f}: {'pass' if ok else 'fail'}")
    v = "HELD ACROSS FAMILIES (exploratory)" if passed >= 3 and not wrong else "FAILED" if failed >= 2 else "INCONCLUSIVE"
    out.append(f"verdict: passed {passed}, failed {failed}, wrong side {wrong} -> {v}")
    with open(a.out, "w") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

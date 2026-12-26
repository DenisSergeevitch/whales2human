"""Re-check of Hear . held on a new survey: do rhythm+tempo templates frozen on
the 2005-2012 Dominica catalogue (S01) cover the 2019-2020 codas of Vachon et
al. (S28V), compared with same-length random-rhythm surrogates?

Plan: experiments/hear-new-survey/plan.md (committed before this script).
Reads the two public tables given on the command line, writes aggregates only.
"""
import argparse
import hashlib
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

SHA = {
    "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "s28v": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}
NB = 9999
NSUR = 20
EC2 = {"3", "4", "5", "6", "15", "16", "21", "22", "EE", "H", "K", "P", "X", "12-Y", "20-Y"}
EXCL = {"12", "A", "UNK"}


def check(path, key):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA[key]:
        raise SystemExit(f"{key}: checksum {h} does not match {SHA[key]}")


def gaps(df, ncol):
    out = []
    cols = [f"ICI{i}" for i in range(1, 12) if f"ICI{i}" in df.columns]
    for row in df[[ncol] + cols].itertuples(index=False):
        n = int(row[0])
        out.append(np.array(row[1:n], dtype=float))
    return out


def feat(g):
    d = g.sum()
    return np.concatenate([g / d, [np.log(d)]])


class Library:
    def __init__(self, labels, glist, min_n=20):
        cnt = Counter(labels)
        ns = [len(g) + 1 for g in glist]
        self.types = sorted(t for t, c in cnt.items() if c >= min_n)
        self.n_of = {t: Counter(n for l, n in zip(labels, ns) if l == t).most_common(1)[0][0]
                     for t in self.types}
        self.by_n = defaultdict(list)
        for t in self.types:
            self.by_n[self.n_of[t]].append(t)
        self.mean, self.scale, self.r2 = {}, {}, {}
        X = {}
        for t in self.types:
            X[t] = np.array([feat(g) for l, g, n in zip(labels, glist, ns)
                             if l == t and n == self.n_of[t]])
            self.mean[t] = X[t].mean(axis=0)
        for n, ts in self.by_n.items():
            R = np.vstack([X[t] - self.mean[t] for t in ts])
            self.scale[n] = np.sqrt((R ** 2).sum(axis=0) / max(len(R) - len(ts), 1))
        for t in self.types:
            d2 = (((X[t] - self.mean[t]) / self.scale[self.n_of[t]]) ** 2).sum(axis=1)
            self.r2[t] = float(np.percentile(d2, 95))

    def assign(self, g):
        n = len(g) + 1
        best = None
        for t in self.by_n.get(n, []):
            d2 = float((((feat(g) - self.mean[t]) / self.scale[n]) ** 2).sum())
            if d2 <= self.r2[t] and (best is None or d2 / self.r2[t] < best[0]):
                best = (d2 / self.r2[t], t)
        return None if best is None else best[1]


def boot_share(num, den, nb=NB, seed=1):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(num), size=(nb, len(num)))
    v = num[idx].sum(1) / den[idx].sum(1)
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


def boot_diff(a, b, den, nb=NB, seed=1):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(nb, len(a)))
    v = (a[idx].sum(1) - b[idx].sum(1)) / den[idx].sum(1)
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


def encounters(h):
    """Chain dates of one FVUnit up to 3 days apart into one encounter."""
    enc = {}
    nxt = 0
    for u, sub in h.groupby("FVUnit"):
        ds = sorted(sub["date"].unique())
        prev = None
        for d in ds:
            if prev is None or (d - prev).days > 3:
                nxt += 1
            enc[(u, d)] = nxt
            prev = d
    return [enc[(u, d)] for u, d in zip(h["FVUnit"], h["date"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--s28v", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    check(a.dominica, "dominica")
    check(a.s28v, "s28v")
    lines = []
    say = lines.append

    d = pd.read_csv(a.dominica)
    d["Y"] = d["Date"].str[-4:].astype(int)
    tr = d[(d.Y >= 2005) & (d.Y <= 2012) & ~d.CodaType.str.contains("NOISE")].reset_index(drop=True)
    gtr = gaps(tr, "nClicks")
    dev = np.abs(tr["Duration"].values - np.array([g.sum() for g in gtr]))
    say(f"train rows {len(tr)}; |Duration-sum gaps| > 1 ms on {int((dev > 0.001).sum())} rows, max {dev.max():.6f} s")
    lib = Library(list(tr.CodaType), gtr)
    say(f"library {len(lib.types)} types: " + ", ".join(f"{t}({lib.n_of[t]})" for t in lib.types))
    say("click counts with a template: " + str(sorted(lib.by_n)))
    cov_tr = np.mean([lib.assign(g) is not None for g in gtr])
    say(f"S3 in-sample coverage on training rows: {cov_tr:.4f}")

    f = pd.read_excel(a.s28v, "FULL")
    f["FVUnit"] = f["FVUnit"].astype(str)
    old = f[(f.Year >= 2005) & (f.Year <= 2012) & (f.NumClicks <= 10)].reset_index(drop=True)
    gold = gaps(old, "NumClicks")
    say(f"S3 coverage on S28V 2005-2012 rows (<=10 clicks, same DSWP codas as S01): "
        f"{np.mean([lib.assign(g) is not None for g in gold]):.4f} of {len(old)}")

    h = f[f.Year.isin([2019, 2020])].reset_index(drop=True)
    h["date"] = pd.to_datetime(dict(year=h.Year, month=h.Month, day=h.Day))
    gh = gaps(h, "NumClicks")
    dv = np.abs(h["TotalDur"].values - np.array([g.sum() for g in gh]))
    say(f"test rows {len(h)} on {h.date.nunique()} dates; |TotalDur-sum gaps| > 1 ms on "
        f"{int((dv > 0.001).sum())} rows, max {dv.max():.6f} s")
    say("test click counts: " + str(h.NumClicks.value_counts().sort_index().to_dict()))
    bad = [i for i, g in enumerate(gh) if np.any(~np.isfinite(g)) or np.any(g <= 0)]
    say(f"test rows with a missing or non-positive gap: {len(bad)}")

    # copies
    seen = defaultdict(list)
    copy = np.zeros(len(h), bool)
    for i, (dt, g) in enumerate(zip(h.date, gh)):
        key = (dt, len(g))
        for k in seen[key]:
            if np.all(np.abs(gh[k] - g) < 0.0001):
                copy[i] = True
                break
        if not copy[i]:
            seen[key].append(i)
    say(f"exact later copies (same date, n, every gap within 0.1 ms): {int(copy.sum())}")

    asg = [lib.assign(g) if np.all(g > 0) else None for g in gh]
    cov = np.array([x is not None for x in asg], float)

    rng = np.random.default_rng(20261226)
    sur1 = np.zeros(len(h))
    sur5 = np.zeros(len(h))
    for i, g in enumerate(gh):
        n1 = len(g)
        D = g.sum()
        if n1 + 1 not in lib.by_n or not np.isfinite(D) or D <= 0:
            continue
        w1 = rng.dirichlet(np.ones(n1), NSUR)
        w5 = rng.dirichlet(5 * np.ones(n1), NSUR)
        sur1[i] = np.mean([lib.assign(D * w) is not None for w in w1])
        sur5[i] = np.mean([lib.assign(D * w) is not None for w in w5])

    def block(mask, cl, title):
        keys = sorted(set(np.array(cl)[mask]))
        pos = {k: j for j, k in enumerate(keys)}
        num = np.zeros(len(keys)); s1 = np.zeros(len(keys)); den = np.zeros(len(keys))
        for c, x, s, m in zip(cl, cov, sur1, mask):
            if m:
                j = pos[c]; num[j] += x; s1[j] += s; den[j] += 1
        F = num.sum() / den.sum(); S = s1.sum() / den.sum()
        lo, hi = boot_share(num, den)
        dlo, dhi = boot_diff(num, s1, den)
        say(f"{title}: n={int(den.sum())} groups={len(keys)} coverage {F:.4f} "
            f"[{lo:.4f}, {hi:.4f}]; surrogate a=1 {S:.4f}; difference {F - S:.4f} [{dlo:.4f}, {dhi:.4f}]")
        return F, lo, F - S, dlo

    dates = list(h.date.dt.strftime("%Y-%m-%d"))
    allm = np.ones(len(h), bool)
    say("")
    say("PRIMARY (all 2019-2020 rows, date bootstrap)")
    F, lo, G, glo = block(allm, dates, "all")
    say(f"surrogate a=5 (secondary, not scored): {sur5.mean():.4f}")
    yrs = {}
    for y in (2019, 2020):
        yrs[y] = block((h.Year == y).values, dates, f"year {y}")[0]
    p1 = F >= 0.80 and lo >= 0.75
    p2 = G >= 0.30 and glo >= 0.25
    p3 = all(v >= 0.70 for v in yrs.values())
    say(f"P1 {'pass' if p1 else 'FAIL'}  P2 {'pass' if p2 else 'FAIL'}  P3 {'pass' if p3 else 'FAIL'}")
    verdict = "REPRODUCED" if (p1 and p2 and p3) else ("BROKEN" if not (p1 and p2) else "QUALIFIED")
    say(f"VERDICT {verdict}")

    say("")
    say("SENSITIVITIES")
    block(allm, encounters(h), "encounter bootstrap (FVUnit, dates <=3 days chained)")
    block(~copy, dates, "later exact copies dropped")
    le10 = (h.NumClicks <= 10).values
    block(le10, dates, "3-10 click codas only (counts with templates)")

    say("")
    say("S1 NEW CLAN (unit 12 = EC3 days)")
    u12 = (h.FVUnit == "12").values
    block(u12, dates, "unit 12")
    block(~u12, dates, "all other units")

    say("")
    say("ASSIGNED TYPES (covered test codas)")
    c = Counter(x for x in asg if x is not None)
    say(", ".join(f"{t} {k}" for t, k in c.most_common()))
    say("uncovered by click count: " + str(Counter(int(n) for n, x in zip(h.NumClicks, cov) if not x).most_common()))

    say("")
    say("S2 CLAN IDENTITY CODA (consistency check, same codas Vachon et al. clustered)")
    rows = []
    for (dt, u), sub in h.assign(asg=asg).groupby(["date", "FVUnit"]):
        if u in EXCL:
            continue
        clan = "EC2" if u in EC2 else "EC1"
        a113 = int((sub.asg == "1+1+3").sum()); a5r3 = int((sub.asg == "5R3").sum())
        if a113 + a5r3 < 10:
            continue
        call = "EC1" if a113 > a5r3 else "EC2"
        rows.append((dt.strftime("%Y-%m-%d"), u, clan, a113, a5r3, call == clan))
    ok = sum(r[5] for r in rows)
    say(f"date x unit groups scored: {len(rows)}; agree {ok}")
    for r in rows:
        if not r[5]:
            say(f"  disagree: {r[0]} unit {r[1]} figure clan {r[2]} 1+1+3={r[3]} 5R3={r[4]}")

    say("")
    say("PER DATE (coverage, n)")
    pd_ = pd.DataFrame({"date": dates, "unit": h.FVUnit, "cov": cov})
    t = pd_.groupby("date").agg(n=("cov", "size"), cov=("cov", "mean"),
                                units=("unit", lambda s: "/".join(sorted(set(s)))))
    say(f"dates below 0.80: {int((t['cov'] < 0.80).sum())} of {len(t)}; minimum {t['cov'].min():.4f}")
    for dt, r in t.sort_values("cov").iterrows():
        say(f"  {dt} n={int(r.n)} cov={r['cov']:.4f} units={r.units}")

    open(a.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()

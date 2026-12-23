"""Independent recount and post hoc diagnosis for the sonar-rate positive control.

    python3 -I experiments/sonar-rate/check.py Supplementary_data.Rdata

Written from experiments/sonar-rate/plan.md with pandas, without importing
rate.py. Part 1 recounts the planned score. Parts 2 and 3 were added after
the planned result and have no vote: unexposed placebo windows scored by the
same rule, and an expectation matched to the session length.
Needs rdata 1.1.0, pandas and NumPy.
"""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GROUP = {"241a": "241", "241b": "241", "243a": "243", "244a": "244-245", "245a": "244-245", "248b": "248",
         "250a": "250", "253b": "253", "253c": "253", "254a": "254", "255b": "255", "255c": "255",
         "255d": "255", "259a": "259", "259b": "259"}


def load(path):
    if sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("unexpected SHA-256")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        raw = rdata.read_rda(path)
    m = raw["mtab"].copy()
    m["base"] = np.asarray(raw["fitBool_baseline"], bool)
    m["expo"] = np.asarray(raw["fitBool_exposures"], bool)
    m["row"] = np.arange(1, len(m) + 1)
    m["tag"] = m["ind"].astype(str).str.replace("sw19_", "")
    out = {}
    for tag, g in m.groupby("tag", sort=True):
        if not (g.base | g.expo).any():
            continue
        g = g.sort_values("datetime").reset_index(drop=True)
        son = (g.SEL_max_incr > 0).to_numpy()
        ns = g.NS.astype(bool).to_numpy()
        event = son | ns
        first = int(np.argmax(event)) if event.any() else len(g)
        buzz = g.BUZZ_pres.to_numpy(float)
        known = ~np.isnan(buzz)
        # ok[i]: minutes i-5..i are annotated, so the five-minute history and the minute itself exist
        ok = np.array([i >= 5 and known[i - 5:i + 1].all() for i in range(len(g))])
        hist = np.array([np.nansum(buzz[i - 5:i]) if i >= 5 else np.nan for i in range(len(g))])
        baseline = g.base.to_numpy() & ~g.TS.astype(bool).to_numpy() & ~event & (np.arange(len(g)) < first) & known
        out[tag] = dict(buzz=buzz, son=son, ns=ns, ok=ok, hist=hist, baseline=baseline, known=known,
                        row=g.row.to_numpy(), n=len(g))
    return out


def stratum(k):
    return int(min(k, 2))


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    return list(zip(edges[::2], edges[1::2]))        # [start, stop)


def flat_rate(t, start, s):
    """#449 rule: add-one rate from earlier baseline minutes in the same stratum."""
    pick = t["baseline"][:start] & t["ok"][:start] & (np.vectorize(stratum)(np.nan_to_num(t["hist"][:start])) == s)
    n, b = int(pick.sum()), int(t["buzz"][:start][pick].sum())
    return n, b, (b + 1) / (n + 2)


def matched(t, start, s, m):
    """Post hoc: mean buzz minutes over the next m minutes after earlier baseline minutes in the same stratum."""
    vals = []
    for r in range(5, start - m + 1):
        if t["baseline"][r] and t["ok"][r] and stratum(t["hist"][r]) == s and t["baseline"][r:r + m].all():
            vals.append(t["buzz"][r:r + m].sum())
    return len(vals), (float(np.mean(vals)) if vals else float("nan"))


def episodes(tags):
    rows = []
    for tag, t in tags.items():
        for kind, mask in (("SON", t["son"]), ("NS", t["ns"])):
            for a, b in runs(mask & t["known"]):
                if a < 5 or not t["ok"][a]:
                    rows.append(dict(tag=tag, kind=kind, a=a, m=b - a, excl="incomplete_prior"))
                    continue
                s = stratum(t["hist"][a])
                n, bz, p = flat_rate(t, a, s)
                k, mu = matched(t, a, s, b - a)
                rows.append(dict(tag=tag, kind=kind, a=a, row=int(t["row"][a]), m=b - a, s=s, n=n, b=bz,
                                 O=int(t["buzz"][a:b].sum()), E=(b - a) * p if n >= 20 else np.nan,
                                 k=k, Em=mu if k >= 20 else np.nan, excl="" if n >= 20 else "baseline<20"))
    return pd.DataFrame(rows)


def placebo(tags, m=41):
    rows = []
    for tag, t in tags.items():
        for a0, b0 in runs(t["baseline"]):
            a = a0 + 5
            while a + m <= b0:
                if t["ok"][a]:
                    s = stratum(t["hist"][a])
                    n, bz, p = flat_rate(t, a, s)
                    k, mu = matched(t, a, s, m)
                    rows.append(dict(tag=tag, kind="PLACEBO", a=a, m=m, s=s, n=n, O=int(t["buzz"][a:a + m].sum()),
                                     E=m * p if n >= 20 else np.nan, k=k, Em=mu if k >= 20 else np.nan))
                a += m
    return pd.DataFrame(rows)


def pooled(d, col):
    d = d.dropna(subset=[col])
    if d.empty:
        return "none scored"
    g = d.assign(g=d.tag.map(GROUP)).groupby("g")[["O", col]].sum()
    zero = list(g.index[g[col] <= 0])             # a group whose reference never buzzed has no z
    z = ((g.O - g[col]) / np.sqrt(g[col]))[g[col] > 0].to_numpy()
    sums = [np.dot(s, z) for s in product((-1, 1), repeat=len(z))]
    p = np.mean([x <= z.sum() + 1e-12 for x in sums])
    rng = np.random.default_rng(0)
    boot = [g.iloc[rng.integers(0, len(g), len(g))].sum() for _ in range(10000)]
    ratios = np.array([b.O / b[col] for b in boot])
    loo = [(g.O.sum() - r.O) / (g[col].sum() - r[col]) for _, r in g.iterrows()] if len(g) > 1 else [np.nan]
    return (f"episodes={len(d)} groups={len(g)} O={int(g.O.sum())} E={g[col].sum():.2f} "
            f"ratio={g.O.sum() / g[col].sum():.3f} sign-flip p={p:.4f} "
            f"boot95=({np.quantile(ratios, .025):.3f},{np.quantile(ratios, .975):.3f}) "
            f"leave-one-out={min(loo):.3f}..{max(loo):.3f}"
            + (f" | zero expectation, left out of p: {zero} O={int(g.O[zero].sum())}" if zero else ""))


def by_stratum(d, col, name):
    for s, x in d.dropna(subset=[col]).groupby("s"):
        print(f"  {name} stratum {['0', '1', '2+'][int(s)]}: windows={len(x)} O={int(x.O.sum())} "
              f"E={x[col].sum():.2f} ratio={x.O.sum() / x[col].sum():.3f}")


def main():
    tags = load(sys.argv[1])
    ep = episodes(tags)
    son, ns = ep[ep.kind == "SON"], ep[ep.kind == "NS"]
    print("== 1. Recount of the planned score")
    print("sonar:   ", pooled(son, "E"))
    print("no-sonar:", pooled(ns, "E"))
    print("exclusions:", ep.excl[ep.excl != ""].value_counts().to_dict())
    print("\n== 2. Post hoc: the same rule on unexposed 41-minute windows before any session")
    pl = placebo(tags)
    print("placebo: ", pooled(pl, "E"))
    by_stratum(pl, "E", "placebo")
    by_stratum(son, "E", "sonar")
    by_stratum(ns, "E", "no-sonar")
    print("\n== 3. Post hoc: expectation matched to the session length")
    print("sonar:   ", pooled(son, "Em"))
    print("no-sonar:", pooled(ns, "Em"))
    print("placebo: ", pooled(pl, "Em"))
    by_stratum(son, "Em", "sonar")
    by_stratum(pl, "Em", "placebo")
    print("\ntag kind first_row minutes stratum n O E_flat k E_matched")
    for r in ep.itertuples():
        if r.excl != "incomplete_prior":
            print(r.tag, r.kind, r.row, r.m, ["0", "1", "2+"][int(r.s)], r.n, r.O,
                  "-" if np.isnan(r.E) else f"{r.E:.3f}", r.k, "-" if np.isnan(r.Em) else f"{r.Em:.3f}")


if __name__ == "__main__":
    main()

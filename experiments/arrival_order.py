"""T-902. On the wearer's own tag, do other-voice onsets arrive shortly BEFORE
the wearer's coda starts (a heard cue) more than a rhythm-preserving null
predicts, and more than the mirror window after it?

Plan: experiments/arrival-order-plan.md (frozen before any statistic).
Input: S19A retagged table, outside the checkout. Requires numpy.

    python -I experiments/arrival_order.py "$D/S19A/retag.csv" --reps 1000 --reused --splits
"""
import argparse
import csv
import hashlib
import sys

import numpy as np

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
       "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
       "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
       "sw090b": "2015-03-31"}
REUSED = {"sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
          "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw103a": "2016-04-12",
          "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw134a": "2016-05-13"}
LARGEST = "2015-03-02"
H = (-0.50, -0.05)   # [lo, hi): other onset arrived 50-500 ms before the wearer's start
M = (0.05, 0.50)     # (lo, hi]: mirror window
CORE = 0.05
SPLITS = [(0.05, 0.15), (0.15, 0.30), (0.30, 0.50)]


def read(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        sys.exit("S19A checksum mismatch")
    recs = {}
    for r in csv.DictReader(raw.decode("utf-8").splitlines()):
        tag = r["Tag"]
        date = DEV.get(tag) or REUSED.get(tag)
        if date is None or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        ici = [float(r[f"ICI{k}"]) for k in range(1, 41)][: n - 1]
        s = float(r["TsTo"])
        dur = sum(ici) if len(ici) == n - 1 and all(g > 0 for g in ici) else float(r["Duration"])
        recs.setdefault((tag, r["REC"]), dict(date=date, w=[], o=[], lo=s, hi=s + dur))
        g = recs[(tag, r["REC"])]
        g["lo"], g["hi"] = min(g["lo"], s), max(g["hi"], s + dur)
        (g["w"] if r["Focal"] == "1.0" else g["o"]).append((s, n, ici))
    return recs


def prepare(recs, tags):
    out, excluded, short = [], 0, 0
    for key, g in recs.items():
        if key[0] not in tags or not g["w"]:
            continue
        keep = []
        for o in g["o"]:
            dup = any(o[1] == w[1] and abs(o[0] - w[0]) <= 2.0 and len(o[2]) == len(w[2])
                      and all(abs(a - b) <= 0.010 for a, b in zip(o[2], w[2])) for w in g["w"])
            if dup:
                excluded += 1
            else:
                keep.append(o[0])
        span = g["hi"] - g["lo"]
        short += span < 20.0
        out.append(dict(key=key, date=g["date"], w=np.array(sorted(x[0] for x in g["w"])),
                        o=np.array(sorted(keep)), lo=g["lo"], span=span))
    return out, excluded, short


def deltas(w, o):
    if len(w) == 0 or len(o) == 0:
        return np.empty(0)
    d = (o[None, :] - w[:, None]).ravel()
    return d[np.abs(d) <= 2.0]


def windows(d):
    return dict(H=int(np.sum((d >= H[0]) & (d < H[1]))), M=int(np.sum((d > M[0]) & (d <= M[1]))),
                core=int(np.sum(np.abs(d) < CORE)))


def by_date(items, shift=None, rng=None):
    res = {}
    for it in items:
        o = it["o"]
        if shift and len(o) and it["span"] > 0:
            off = rng.uniform(2.0, 10.0) * (1 if rng.random() < 0.5 else -1)
            o = (o - it["lo"] + off) % it["span"] + it["lo"]
        c = windows(deltas(it["w"], o))
        r = res.setdefault(it["date"], dict(H=0, M=0, core=0))
        for k in c:
            r[k] += c[k]
    return res


def tot(res, skip=None):
    return {k: sum(v[k] for d, v in res.items() if d != skip) for k in ("H", "M", "core")}


def analyse(items, reps, seed, label, splits=False):
    obs = by_date(items)
    dates = sorted(obs)
    rng = np.random.default_rng(seed)
    nulls = [by_date(items, True, rng) for _ in range(reps)]
    O = tot(obs)
    EH = np.mean([tot(n)["H"] for n in nulls])
    EM = np.mean([tot(n)["M"] for n in nulls])
    s_null = np.array([tot(n)["H"] + tot(n)["M"] for n in nulls])
    h_null = np.array([tot(n)["H"] for n in nulls])
    a_null = np.array([(tot(n)["H"] - EH) - (tot(n)["M"] - EM) for n in nulls])
    XH, XM = O["H"] - EH, O["M"] - EM
    A = XH - XM
    print(f"\n== {label} ==")
    print(f"wearer starts {sum(len(i['w']) for i in items)}, other-voice starts {sum(len(i['o']) for i in items)}, "
          f"tag-recordings {len(items)}")
    print(f"window H [-500,-50) ms: observed {O['H']}, null mean {EH:.1f}, excess {XH:+.1f} "
          f"(null 97.5% {np.quantile(h_null, .975):.1f}, share >= obs {np.mean(h_null >= O['H']):.3f})")
    print(f"window M (+50,+500] ms: observed {O['M']}, null mean {EM:.1f}, excess {XM:+.1f}")
    print(f"H+M observed {O['H'] + O['M']}, null 97.5% {np.quantile(s_null, .975):.1f}, "
          f"share >= obs {np.mean(s_null >= O['H'] + O['M']):.3f}")
    print(f"asymmetry A = XH - XM {A:+.1f}, null 97.5% {np.quantile(a_null, .975):+.1f}, "
          f"share >= obs {np.mean(a_null >= A):.3f}")
    ecore = np.mean([tot(n)["core"] for n in nulls])
    print(f"core |delta| < 50 ms: observed {O['core']}, null mean {ecore:.1f}")
    print("per date: H obs/null/excess | M obs/null/excess | XH > XM")
    pos = 0
    xd = {}
    for d in dates:
        eh = np.mean([n[d]["H"] for n in nulls])
        em = np.mean([n[d]["M"] for n in nulls])
        xh, xm = obs[d]["H"] - eh, obs[d]["M"] - em
        xd[d] = xh - xm
        pos += xh > xm
        print(f"  {d}  {obs[d]['H']:4d}/{eh:6.1f}/{xh:+6.1f} | {obs[d]['M']:4d}/{em:6.1f}/{xm:+6.1f} | {xh > xm}")
    drop = sum(v for d, v in xd.items() if d != LARGEST)
    print(f"dates with XH > XM: {pos}/{len(dates)}; A without {LARGEST}: {drop:+.1f}")
    c1 = O["H"] + O["M"] > np.quantile(s_null, .975)
    c2a = O["H"] > np.quantile(h_null, .975)
    c2b = A > np.quantile(a_null, .975)
    if not c1:
        v = "no co-onset"
    elif c2a and c2b and pos >= 5 and drop > 0:
        v = "reaction by the wearer supported (exploratory)"
    elif not c2b:
        v = "co-onset without a hearing order"
    else:
        v = "inconclusive"
    print(f"VERDICT: {v}")
    # histogram
    bins = np.round(np.arange(-2.0, 2.0001, 0.05), 3)
    allo = np.concatenate([deltas(i["w"], i["o"]) for i in items])
    ho = np.histogram(allo, bins)[0]
    rng2 = np.random.default_rng(seed + 1)
    hn = []
    for _ in range(min(reps, 200)):
        ds = []
        for i in items:
            o = i["o"]
            if len(o) and i["span"] > 0:
                off = rng2.uniform(2.0, 10.0) * (1 if rng2.random() < 0.5 else -1)
                o = (o - i["lo"] + off) % i["span"] + i["lo"]
            ds.append(deltas(i["w"], o))
        hn.append(np.histogram(np.concatenate(ds), bins)[0])
    hn = np.array(hn)
    print("delta histogram, 50 ms bins from -1.0 to +1.0 s: start, observed, null mean, null 2.5-97.5%")
    for k in range(len(ho)):
        if -1.0 <= bins[k] < 1.0:
            print(f"  {bins[k]:+.2f} {ho[k]:4d} {hn[:, k].mean():6.1f} [{np.quantile(hn[:, k], .025):.0f}, "
                  f"{np.quantile(hn[:, k], .975):.0f}]")
    if splits:
        print("POST HOC splits (observed / null mean), before = H side, after = M side:")
        rng3 = np.random.default_rng(seed + 2)
        nl = []
        for _ in range(min(reps, 200)):
            ds = []
            for i in items:
                o = i["o"]
                if len(o) and i["span"] > 0:
                    off = rng3.uniform(2.0, 10.0) * (1 if rng3.random() < 0.5 else -1)
                    o = (o - i["lo"] + off) % i["span"] + i["lo"]
                ds.append(deltas(i["w"], o))
            nl.append(np.concatenate(ds))
        for a, b in SPLITS:
            ob = np.sum((allo >= -b) & (allo < -a))
            oa = np.sum((allo > a) & (allo <= b))
            nb = np.mean([np.sum((x >= -b) & (x < -a)) for x in nl])
            na = np.mean([np.sum((x > a) & (x <= b)) for x in nl])
            print(f"  {int(a * 1000)}-{int(b * 1000)} ms: before {ob}/{nb:.1f}, after {oa}/{na:.1f}")
    return v


def per_tag(recs, seed, reps=1000):
    """POST HOC: on dates with two or more tags, the H and M excess seen from each tag."""
    items, _, _ = prepare(recs, {**DEV, **REUSED})
    tags_by_date = {}
    for it in items:
        tags_by_date.setdefault(it["date"], set()).add(it["key"][0])
    print("\nPOST HOC per-tag excess on dates with two or more tags (H before / M after; obs - null mean):")
    rng = np.random.default_rng(seed + 3)
    for d in sorted(tags_by_date):
        if len(tags_by_date[d]) < 2:
            continue
        for t in sorted(tags_by_date[d]):
            sub = [it for it in items if it["key"][0] == t]
            o = tot(by_date(sub))
            ns = [tot(by_date(sub, True, rng)) for _ in range(reps)]
            eh, em = np.mean([n["H"] for n in ns]), np.mean([n["M"] for n in ns])
            print(f"  {d} {t}: H {o['H']}/{eh:.1f} ({o['H'] - eh:+.1f}) | M {o['M']}/{em:.1f} ({o['M'] - em:+.1f})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("retag")
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=902)
    ap.add_argument("--reused", action="store_true")
    ap.add_argument("--splits", action="store_true")
    ap.add_argument("--per-tag", action="store_true", help="post hoc: excess by tag on two-tag dates")
    a = ap.parse_args()
    recs = read(a.retag)
    items, ex, short = prepare(recs, DEV)
    print(f"development: double-credit or echo exclusions {ex}; tag-recordings with span < 20 s {short}")
    analyse(items, a.reps, a.seed, "primary: development dates", a.splits)
    if a.per_tag:
        per_tag(recs, a.seed)
    if a.reused:
        items, ex, short = prepare(recs, REUSED)
        print(f"\nreused: double-credit or echo exclusions {ex}; tag-recordings with span < 20 s {short}")
        analyse(items, a.reps, a.seed, "secondary: reused dates (not confirmation)", a.splits)


if __name__ == "__main__":
    main()

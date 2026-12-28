"""POST HOC (added 2026-12-26 after an independent review, outcomes known). Does not change the
frozen plan, scorer or verdict. It takes exchanges, features and fits from score.py (unchanged) and adds:
 1 forecasts without the rival (constant, gap alone)      2 how much of each excerpt an exchange fills
 3 one exchange listed on two tags                        4 prior activity read across excerpts of a tag
 5 pace imputed exactly as plan item 6 reads              6 dropping any one scored exchange
 7 what this design prints when the size of the effect is known (simulation, seed 5)
 8 left-out exchanges whose end shows in the next excerpt of the tag, and simulation 7 on them (seed 8)
 9 development without the exchanges after the release cutoff of the tag sw106a
Parts 8 and 9 were added after a second review on the same day.
Usage: python3 -I posthoc.py PATH/sperm-whale-dialogues.csv
"""
import csv
import importlib.util
import itertools
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("frozen_score", os.path.join(here, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

path = sys.argv[1]
recs, _ = S.load(path)
res, dev, test, bR, bF, Zd, yd = S.run(recs, 10.0)
K = res["K"]
every = S.exchanges(recs, 10.0)
yt = np.array([x["Y"] for x in test], float)
key = lambda x: (x["rec"], x["entry_row"])


def pace_mean(xs):
    return float(np.mean([math.log(x["pace"]) for x in xs if x["pace"]]))


def refit(dv, te, pm=None):
    """Frozen model and penalty on other rows or features: per-case losses of rival and full, cue coefficient."""
    pm = pace_mean(dv) if pm is None else pm
    Xd, Xt = S.design(dv, pm), S.design(te, pm)
    mu, sd = Xd.mean(0), Xd.std(0)
    sd[sd == 0] = 1
    a, b = (Xd - mu) / sd, (Xt - mu) / sd
    ya, yb = np.array([x["Y"] for x in dv], float), np.array([x["Y"] for x in te], float)
    r, f = S.fit(a[:, :-1], ya), S.fit(a, ya)
    return S.ll(r, b[:, :-1], yb), S.ll(f, b, yb), float(f[-1]), b


lR, lF, cue, Zt = refit(dev, test)
gain = lR - lF
print(f"frozen result again: scored {len(test)}, rival {lR.mean():.5f}, with gap {lF.mean():.5f}, "
      f"gain {gain.mean():+.5f}, cue {cue:+.4f}")

print("\n1 FORECASTS WITHOUT THE RIVAL")
p0 = yd.mean()
const = lambda y: -(y * np.log(p0) + (1 - y) * np.log(1 - p0))
g1 = S.fit(Zd[:, -1:], yd)
lG = S.ll(g1, Zt[:, -1:], yt)
print(f"constant {p0:.3f} (development share): later dates {const(yt).mean():.5f}, development {const(yd).mean():.5f}")
print(f"rival, 9 features fitted on {len(dev)} exchanges with {int((yd == 0).sum())} short: "
      f"later dates {lR.mean():.5f}, development (fitting rows) {S.ll(bR, Zd[:, :-1], yd).mean():.5f}")
print(f"gap alone: later dates {lG.mean():.5f}, coefficient {g1[-1]:+.4f}, gain over constant {(const(yt) - lG).mean():+.5f}")

print("\n2 HOW MUCH OF ITS EXCERPT EACH USED EXCHANGE FILLS")
for name, xs in (("later", test), ("development", dev)):
    whole = [x for x in xs if x["first"] and x["last_is_rec_end"]]
    long_ = [x for x in xs if x["Y"]]
    print(f"{name}: {len(xs)} used, {len(whole)} run from the first to the last listed coda of the excerpt; "
          f"{len(long_)} long, of which {sum(x['last_is_rec_end'] for x in long_)} run to the last listed coda; "
          f"{len(xs) - len(long_)} short")
for x, g in zip(test, gain):
    if not x["Y"]:
        print(f"  short, later: {x['rec']} line {x['entry_row']} entry gap {x['E_raw']:+.3f} s, "
              f"{x['further']} more codas, gain {g:+.4f}")

print("\n3 ONE EXCHANGE LISTED ON TWO TAGS")
print("shared coda: same click count, every gap within 3 ms, and one clock offset per tag pair (densest 2 s window, >= 3 codas).\n"
      "pairs below: excerpt:CSV line of the entry = the same on the other tag (shared codas)")
rows = {}
with open(path, encoding="utf-8-sig", newline="") as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        n = int(r["nClicks"])
        rows[i] = (r["REC"], n, float(r["TsTo"]), np.array([float(r[f"ICI{k}"]) for k in range(1, n)]))
owner = {}
for x in every:
    x["Y"] = int(x["further"] >= K)
    x["cens"] = int(x["last_is_rec_end"] and x["further"] < K)
    lines = [q[4] for q in recs[x["rec"]]]
    j = k = lines.index(x["entry_row"])
    s = [q[0] for q in recs[x["rec"]]]
    while j > 0 and s[j] - s[j - 1] <= 10:
        j -= 1
    while k < len(s) - 1 and s[k + 1] - s[k] <= 10:
        k += 1
    for q in lines[j:k + 1]:
        owner[q] = key(x)
info = {key(x): x for x in every}
bydep = defaultdict(list)
for i, r in rows.items():
    bydep[r[0][:6]].append(i)
links = Counter()
for a, b in itertools.combinations(sorted(bydep), 2):
    if a[:5] != b[:5]:
        continue
    m = [(rows[j][2] - rows[i][2], i, j) for i in bydep[a] for j in bydep[b]
         if rows[i][1] == rows[j][1] >= 3 and np.abs(rows[i][3] - rows[j][3]).max() <= 0.003]
    off = np.sort([q[0] for q in m])
    if not len(off):
        print(f"  {a}/{b}: no coda with equal gaps")
        continue
    size, lo = max((int(np.searchsorted(off, v + 2.0, "right")) - n, float(v)) for n, v in enumerate(off))
    if size < 3:
        print(f"  {a}/{b}: {len(m)} pairs with equal gaps, no common offset")
        continue
    hit = [(i, j) for o, i, j in m if lo <= o <= lo + 2.0]
    both = [(owner[i], owner[j]) for i, j in hit if i in owner and j in owner]
    links.update(both)
    print(f"  {a}/{b}: {len(hit)} shared codas, {len(both)} of them inside an exchange with a second voice on both tags")
used = {key(x) for x in test} | {key(x) for x in dev}
for name, pool in (("scored later", {key(x) for x in test}),
                   ("all later", {key(x) for x in every if x["split"] == "test"}),
                   ("used development", {key(x) for x in dev}),
                   ("all development", {key(x) for x in every if x["split"] == "dev"})):
    pr = [(q, n) for q, n in sorted(links.items()) if q[0] in pool and q[1] in pool]
    comp = {q: q for q in pool}

    def root(q):
        while comp[q] != q:
            q = comp[q]
        return q
    for (u, v), _n in pr:
        comp[root(u)] = root(v)
    print(f"{name}: {len(pool)} exchanges, {len(pr)} repeated pairs, {len({root(q) for q in pool})} distinct events; pairs "
          + (", ".join(f"{u[0]}:{u[1]}={v[0]}:{v[1]} ({n})" for (u, v), n in pr) or "none"))
for keep, drop in (("first", 1), ("second", 0)):
    out = {q[drop] for q in links if q[0] in used and q[1] in used}
    dv, te = [x for x in dev if key(x) not in out], [x for x in test if key(x) not in out]
    a, b, c, _z = refit(dv, te)
    print(f"keeping the {keep} tag's view: development {len(dv)}, scored {len(te)}, rival {a.mean():.5f}, "
          f"with gap {b.mean():.5f}, gain {(a - b).mean():+.5f}, cue {c:+.4f}")

print("\n4 EARLIER CALLING LISTED IN OTHER EXCERPTS OF THE SAME TAG")
span = defaultdict(list)
for rec, rr in recs.items():
    span[rec[:6]].append((rr[0][0], max(q[1] for q in rr), rec))
overlap = 0
for d in span:
    span[d].sort()
    overlap += sum(v[0] < u[1] for u, v in zip(span[d], span[d][1:]))
print(f"tags {len(span)}, excerpts {len(recs)}, neighbouring excerpts of a tag that overlap in time: {overlap}")
start = {q[4]: q[0] for rr in recs.values() for q in rr}
stamps = {d: [q[0] for rec, rr in recs.items() if rec[:6] == d for q in rr] for d in span}
for name, xs in (("later", test), ("development", dev)):
    gaps, wrong = [], 0
    for x in xs:
        t0 = start[x["entry_row"]] - x["T"]
        x["prior_tag"] = sum(t0 - 120 <= s < t0 - 1e-6 for s in stamps[x["dep"]])
        wrong += x["prior_tag"] != x["prior"]
        if x["first"] and x["prior_tag"]:
            gaps.append(t0 - max(e for s, e, _r in span[x["dep"]] if s < t0 - 1e-6))
    print(f"{name}: {wrong} of {len(xs)} used exchanges have listed codas in the 120 s before them that the frozen feature "
          f"misses; {len(gaps)} of the {sum(x['first'] for x in xs)} that open an excerpt start {min(gaps):.1f} to {max(gaps):.1f} s "
          f"after the previous excerpt's last coda, {sum(g < 20 for g in gaps)} of them under 20 s")
sw = lambda xs: [dict(x, prior=x["prior_tag"]) for x in xs]
a, b, c, _z = refit(sw(dev), sw(test))
print(f"prior activity counted over the whole tag: rival {a.mean():.5f}, with gap {b.mean():.5f}, "
      f"gain {(a - b).mean():+.5f}, cue {c:+.4f}")

print("\n5 PACE IMPUTED AS PLAN ITEM 6 READS (mean over all development exchanges, censored ones included)")
a, b, c, _z = refit(dev, test, pace_mean([x for x in every if x["split"] == "dev"]))
print(f"rival {a.mean():.5f}, with gap {b.mean():.5f}, gain {(a - b).mean():+.5f}, cue {c:+.4f}")

print("\n6 DROPPING ANY ONE SCORED EXCHANGE")
one = (gain.sum() - gain) / (len(gain) - 1)
print(f"mean gain from {one.min():+.5f} to {one.max():+.5f}")

print("\n7 WHAT THE DESIGN PRINTS WHEN THE EFFECT IS KNOWN")
RUNS, BOOT, SHUF = 1000, 2000, 500
print(f"the {len(dev)} development and {len(test)} later exchanges and their features are kept; outcomes are drawn from the "
      f"rival as fitted on development plus an effect of the gap per development SD; both models refitted; {RUNS} runs, "
      f"{BOOT} bootstrap and {SHUF} shuffle draws per run")


def simulate(dv, te, seed):
    pm = pace_mean(dv)
    Xd, Xt = S.design(dv, pm), S.design(te, pm)
    mu, sd = Xd.mean(0), Xd.std(0)
    sd[sd == 0] = 1
    Zd, Zt = (Xd - mu) / sd, (Xt - mu) / sd
    y = np.array([x["Y"] for x in dv], float)
    bR, fitted = S.fit(Zd[:, :-1], y), float(S.fit(Zd, y)[-1])
    rng = np.random.default_rng(seed)
    dates = np.array([x["date"] for x in te])
    ud = sorted(set(dates))
    M = np.array([dates == d for d in ud], float)
    W = rng.multinomial(len(ud), [1 / len(ud)] * len(ud), size=BOOT).astype(float)
    perm = np.tile(np.arange(len(te)), (SHUF, 1))
    for d in ud:
        ix = np.flatnonzero(dates == d)
        for s in range(SHUF):
            perm[s, ix] = rng.permutation(ix)
    base = lambda Z: bR[0] + Z[:, :-1] @ bR[1:]
    for eff in (0.0, fitted, -1.0, -2.0):
        n = Counter()
        for _ in range(RUNS):
            ya = (rng.random(len(dv)) < 1 / (1 + np.exp(-base(Zd) - eff * Zd[:, -1]))).astype(float)
            yb = (rng.random(len(te)) < 1 / (1 + np.exp(-base(Zt) - eff * Zt[:, -1]))).astype(float)
            r, f = S.fit(Zd[:, :-1], ya), S.fit(Zd, ya)
            lr = S.ll(r, Zt[:, :-1], yb)
            g = lr - S.ll(f, Zt, yb)
            fail = g.mean() <= 0 or f[-1] > 0
            n["fail"] += fail
            if fail:
                continue
            if np.percentile(W @ (M @ g) / (W @ M.sum(1)), 2.5) <= 0:
                continue
            n["interval"] += 1
            eta = f[0] + Zt[:, :-1] @ f[1:-1] + f[-1] * Zt[:, -1][perm]
            sh = (lr - (np.logaddexp(0, eta) - yb * eta)).mean(1)
            n["shuffle"] += (sh >= g.mean() - 1e-12).mean() < 0.05
        print(f"  effect {eff:+.2f}: prints FAIL {n['fail'] / RUNS:.1%}; gain, sign and interval pass "
              f"{n['interval'] / RUNS:.1%}; shuffle passes too {n['shuffle'] / RUNS:.1%}")


simulate(dev, test, 5)
print(f"with {len(test)} scored the first condition (at least 30) fails in every run, so HELD could not be printed")

print("\n8 LEFT-OUT EXCHANGES WHOSE END SHOWS IN THE NEXT EXCERPT OF THE TAG")
step = [(v[0] - recs[u[2]][-1][0], u[2]) for d in span for u, v in zip(span[d], span[d][1:])]
join = sorted((g, r) for g, r in step if g <= 10)
print(f"start of an excerpt's last coda to the first start in the tag's next excerpt: {len(step)} steps, {len(join)} of at most "
      f"10 s ({', '.join(f'{g:.1f} after {r}' for g, r in join)}), the next smallest {min(g for g, _r in step if g > 10):.1f} s, "
      f"{sum(10 < g <= 20 for g, _r in step)} from 10 to 20 s, {sum(g <= 60 for g, _r in step)} up to 60 s")
after = {r: g for g, r in step}
for x in every:
    x["wait"] = after.get(x["rec"], math.inf) if x["last_is_rec_end"] else None
cut = [x for x in every if x["cens"]]
print(f"left out: {len(cut)}, of which the exchange would go on in the next excerpt (at most 10 s): "
      f"{sum(x['wait'] <= 10 for x in cut)}")
for name, xs in (("development", [x for x in cut if x["split"] == "dev"]), ("later", [x for x in cut if x["split"] == "test"]),
                 ("both", cut)):
    w = sorted(x["wait"] for x in xs if 10 < x["wait"] <= 120)
    print(f"  {name}: {len(xs)} left out, next listed coda of the tag after more than 10 s and within 120 s: {len(w)} "
          f"({w[0]:.1f} to {w[-1]:.1f} s)")
tail = [x for x in every if x["split"] == "test" and not x["cens"] and x["last_is_rec_end"]]
print(f"scored later exchanges that reach the excerpt's last coda: {len(tail)}, followed the same way within 120 s: "
      f"{sum(10 < x['wait'] <= 120 for x in tail)}")
for limit in (60, 120):
    keep = [x for x in every if not x["cens"] or 10 < x["wait"] <= limit]
    dv, te = [x for x in keep if x["split"] == "dev"], [x for x in keep if x["split"] == "test"]
    a, b, c, _z = refit(dv, te)
    g = a - b
    y, q = np.array([x["Y"] for x in te], float), float(np.mean([x["Y"] for x in dv]))
    flat = -(y * np.log(q) + (1 - y) * np.log(1 - q)).mean()
    dd = np.array([x["date"] for x in te])
    ud = sorted(set(dd))
    sums, cnts = np.array([g[dd == d].sum() for d in ud]), np.array([(dd == d).sum() for d in ud])
    k = np.random.default_rng(1).integers(0, len(ud), (10000, len(ud)))
    lo, hi = np.percentile(sums[k].sum(1) / cnts[k].sum(1), [2.5, 97.5])
    names = {key(x) for x in te}
    twice = sum(u in names and v in names for u, v in links)
    print(f"kept when the next listed coda comes within {limit} s: development {len(dv)} ({sum(not x['Y'] for x in dv)} short), "
          f"later {len(te)} ({sum(not x['Y'] for x in te)} short, {twice} repeated pairs) on {len(ud)} dates; rival {a.mean():.5f}, "
          f"with gap {b.mean():.5f}, constant {flat:.5f}, gain {g.mean():+.5f}, cue {c:+.4f}, "
          f"date bootstrap 95% {lo:+.5f} .. {hi:+.5f}; the scorer's order of tests gives "
          f"{'FAIL' if g.mean() <= 0 or c > 0 else 'not FAIL'}")
    simulate(dv, te, 8)

print("\n9 WITHOUT THE EXCHANGES AFTER THE RELEASE CUTOFF OF sw106a (30,625 s, the earlier of two in T-298)")
off_tag = lambda x: x["dep"] == "sw106a" and start[x["entry_row"]] - x["T"] >= 30625
gone = [x for x in dev if off_tag(x)]
rest = [x["further"] for x in every if x["split"] == "dev" and not off_tag(x)]
a, b, c, _z = refit([x for x in dev if not off_tag(x)], test)
print(f"used development exchanges that begin after it: {len(gone)} ({', '.join(x['rec'] for x in gone)}); "
      f"K without them {max(2, math.ceil(float(np.median(rest))))}; gain {(a - b).mean():+.5f}, cue {c:+.4f}")

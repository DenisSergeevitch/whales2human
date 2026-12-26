"""Post hoc, after a second review: how much do the peer-model results depend on
the training sea, the bootstrap seed, the ridge and the way the gap is written?

Not part of the frozen plan (w01-peer-model-plan.md) and it changes no verdict.
Selection, peers, features and fitting come from w01_peer_model.py and
w01_count_hazard.py, both unchanged. Same reused recordings, outcomes known.

Intervals here are exact percentile-bootstrap intervals: every way of drawing
the groups with replacement is listed with its probability, so no seed is used.
The models are not refitted inside the bootstrap.

python3 -I experiments/w01_peer_model_posthoc2.py --dominica S01.csv --pacific S02.csv --out FILE
"""
import argparse
from math import ceil, exp, lgamma, log as ln
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

PM = run_path(str(Path(__file__).resolve().with_name("w01_peer_model.py")))
HZ = PM["HZ"]
SEEDS = range(1000)


def fitted(train, model, ridge, ratio):
    """T-1177 fit; ratio writes the current gap as log(e_now / e_before)."""
    def row(f):
        x = HZ["design"](f, model)
        if ratio and model != "R1":
            x[9] -= f["e_before"]
        return x
    X, y = [], []
    for c in train:
        for _, f, yy in HZ["opportunities"](c):
            X.append(row(f))
            y.append(yy)
    space = HZ["fit"].__globals__
    old, space["RIDGE"] = space["RIDGE"], ridge
    try:
        params = HZ["fit"](np.array(X, float), np.array(y, float))
    finally:
        space["RIDGE"] = old

    def p(codas, j):
        return HZ["predict"](params, np.array([row(PM["features_at"](c, j)[0]) for c in codas], float))
    return p


def excess(cases, key, train_for, model, ridge=1.0, ratio=False):
    """Per case: model probability at the forecast, and mean over its peers."""
    models, out = {}, []
    for m in cases:
        g = m["c"][key]
        if g not in models:
            models[g] = fitted(train_for(g), model, ridge, ratio)
        q = models[g]([m["c"]] + m["peers"], m["k"] + 1)
        out.append((q[0], q[1:].mean()))
    return np.array(out)


def observed(cases):
    return np.array([m["hit"] - mean(m["peer_hits"]) for m in cases], float)


def exact(u, groups):
    """2.5 and 97.5 percentiles and P(sum >= 0) over all draws of the groups."""
    names = sorted(set(groups))
    t = np.array([sum(x for x, g in zip(u, groups) if g == n) for n in names])
    n, value, weight = len(t), [], []

    def walk(i, left, total, lw):
        if i == n - 1:
            value.append(total + left * t[i])
            weight.append(exp(lw - lgamma(left + 1)))
            return
        for k in range(left + 1):
            walk(i + 1, left - k, total + k * t[i], lw - lgamma(k + 1))
    walk(0, n, 0.0, lgamma(n + 1) - n * ln(n))
    v, w = np.array(value), np.array(weight)
    order = np.argsort(v)
    cum = np.cumsum(w[order])
    lo, hi = (v[order][np.searchsorted(cum, q)] for q in (.025, .975))
    return lo, hi, w[v >= 0].sum()


def last_gap_support(codas, limit=.010):
    """Forecasts that keep a peer when the last gap before the trigger must match too."""
    kept = late = 0
    for m in PM["matched"](codas):
        c, k = m["c"], m["k"]
        near = [h for h in codas if h["day"] == c["day"] and len(h["gaps"]) >= k
                and max(h["gaps"][7:k]) < .100
                and abs(sum(h["gaps"][:k]) - sum(c["gaps"][:k])) <= .100
                and abs(h["pace"] - c["pace"]) <= .010
                and abs(h["gaps"][k - 2] - c["gaps"][k - 2]) <= limit]
        kept += bool(near)
        late += bool(near) and k + 1 >= 12
    return kept, late


def rule(share, lo, hi):
    if share >= .75 and lo <= 0 <= hi:
        return "accounts for"
    if lo > 0 and share <= .50:
        return "exceeds"
    return "partial, undecided"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    dom, pac = HZ["load"]("dominica", a.dominica), HZ["load"]("pacific", a.pacific)
    mp, md = PM["matched"](pac), PM["matched"](dom)
    op, od = observed(mp), observed(md)
    assert (len(mp), round(op.sum(), 2), len(md), round(od.sum(), 2)) == (129, 17.83, 54, 19.33)
    log("POST HOC, after a second review. No frozen number or verdict changes.")
    log("Exact intervals: all draws of whole years (Pacific) or dates (Dominica), models not refitted.")

    def line(label, cases, o, key, train_for, model="R2", ridge=1.0, ratio=False, groups=None):
        q = excess(cases, key, train_for, model, ridge, ratio)
        e = q[:, 0] - q[:, 1]
        lo, hi, ge0 = exact(o - e, groups or [m["c"][key] for m in cases])
        s = e.sum() / o.sum()
        log(f"  {label:<44} {model:<2} expects {e.sum():+6.2f} of {o.sum():+.2f}, share {s:.3f}; "
            f"O - E {o.sum() - e.sum():+.2f} ({lo:+.2f} to {hi:+.2f}); mean p {q[:, 0].mean():.3f} at forecasts, "
            f"{q[:, 1].mean():.3f} at peers")
        return e, s, lo, hi, ge0

    log("\n1. Dominica peers: does the 56% depend on fitting in the Pacific?")
    sizes = {d: sum(c["day"] != d for c in dom) for d in sorted({m["c"]["day"] for m in md})}
    log("  codas left for training, by date held out: " + ", ".join(
        f"{d} {n} ({sum(m['c']['day'] == d for m in md)} forecasts)" for d, n in sizes.items()))
    others = lambda d: [c for c in dom if c["day"] != d]
    both = lambda d: pac + others(d)
    for model in ("R1", "R2", "W"):
        line("fit on the Pacific (split D)", md, od, "day", lambda d: pac, model)
        line("fit on the other Dominica dates", md, od, "day", others, model)
        line("fit on the Pacific and the other dates", md, od, "day", both, model)
    line("Pacific, gap written as a log ratio", md, od, "day", lambda d: pac, ratio=True)
    line("other Dominica dates, log ratio", md, od, "day", others, ratio=True)
    for r in (.1, 10.0):
        line(f"other Dominica dates, ridge {r:g}", md, od, "day", others, ridge=r)

    log("\n2. Pacific split B: seed, ridge and form (R2)")
    rest = lambda y: [c for c in pac if c["year"] != y]
    e, s, lo, hi, ge0 = line("frozen setting, ridge 1", mp, op, "year", rest)
    log(f"  exact chance that a draw of nine years gives O - E(R2) >= 0: {ge0:.4f}; frozen rule: {rule(s, lo, hi)}")
    years = sorted({m["c"]["year"] for m in mp})
    t = np.array([sum(x for x, m in zip(op - e, mp) if m["c"]["year"] == y) for y in years])

    def simulated(seed):
        pick = np.random.default_rng(seed).integers(0, len(t), (PM["DRAWS"], len(t)))
        return np.percentile(t[pick].sum(1), [2.5, 97.5])
    assert [round(x, 2) for x in simulated(PM["SEED"])] == [-24.33, -0.09]
    ends = np.array([simulated(k) for k in SEEDS])
    flips = sum(rule(s, *x) == "accounts for" for x in ends)
    log(f"  {PM['DRAWS']} draws with seeds 0 to {len(SEEDS) - 1} in place of {PM['SEED']}: upper end "
        f"{ends[:, 1].min():+.2f} to {ends[:, 1].max():+.2f}; {flips} of {len(SEEDS)} seeds turn the frozen "
        f"rule's answer into 'accounts for'")
    for r in (.1, 3.0, 10.0, 100.0):
        _, s, lo, hi, _ = line(f"ridge {r:g}", mp, op, "year", rest, ridge=r)
        log(f"    frozen rule would say: {rule(s, lo, hi)}")
    _, s, lo, hi, _ = line("gap written as a log ratio, ridge 1", mp, op, "year", rest, ratio=True)
    log(f"    frozen rule would say: {rule(s, lo, hi)}")
    _, s, lo, hi, _ = line("split A, fit on Dominica", mp, op, "year", lambda y: dom)
    log(f"    frozen rule would say (split A does not decide): {rule(s, lo, hi)}")
    line("Ogasawara 2007 and 2008 as one group", mp, op, "year", rest,
         groups=["2007-08" if m["c"]["year"] in ("2007", "2008") else m["c"]["year"] for m in mp])
    # CSV rows 19537 and 19539 list the same call almost gap for gap.
    twin = {c["row"]: c["gaps"] for c in pac if c["row"] in (19537, 19539)}
    x, y = twin[19537], twin[19539]
    assert len(x) == len(y)
    pac1 = [c for c in pac if c["row"] != 19539]
    mp1 = PM["matched"](pac1)
    log(f"  rows 19537 and 19539 differ by at most {1000 * max(abs(p - q) for p, q in zip(x, y)):.3f} ms at any gap")
    line(f"without row 19539 ({len(mp1)} forecasts)", mp1, observed(mp1), "year",
         lambda y: [c for c in pac1 if c["year"] != y])
    short = np.array([max(len(c["gaps"]) + 1 for c in [m["c"]] + m["peers"]) <= 11 for m in mp])
    log(f"  forecasts whose call and peers all have at most 11 clicks: {short.sum()}, O {op[short].sum():+.2f} "
        f"by arithmetic, R2 expects {e[short].sum():+.2f}; the other {(~short).sum()}: O {op[~short].sum():+.2f}, "
        f"R2 expects {e[~short].sum():+.2f} (split by the outcome, descriptive)")

    log("\n3. What already differs before the trigger gap (forecast against the mean of its peers)")
    parts = (("elapsed time to the click before", lambda g, j: sum(g[:j - 2])),
             ("last gap before the trigger gap", lambda g, j: g[j - 3]),
             ("mean of the three gaps before it", lambda g, j: sum(g[j - 5:j - 2]) / 3))
    for sea, cases in (("Pacific", mp), ("Dominica", md)):
        for name, f in parts:
            own = np.array([1000 * f(m["c"]["gaps"], m["k"] + 1) for m in cases])
            peers = np.array([1000 * mean(f(h["gaps"], m["k"] + 1) for h in m["peers"]) for m in cases])
            log(f"  {sea:<8} {name:<34} {own.mean():6.1f} ms against {peers.mean():6.1f} ms; "
                f"larger in {(own > peers).sum()} of {len(cases)}")

    log("\n4. Counts for planning the next test (no outcome is used in the first two lines)")
    for sea, codas, cases in (("Pacific", pac, mp), ("Dominica", dom, md)):
        kept, late = last_gap_support(codas)
        log(f"  {sea:<8} {len(codas)} eligible codas, {len(cases)} matched forecasts; {kept} keep a peer whose last gap "
            f"before the trigger is within 10 ms, {late} of them with the trigger at click 12 or later")
    loss = {M: np.zeros(len(pac)) for M in ("R2", "W")}
    for y in sorted({c["year"] for c in pac}):
        idx = [i for i, c in enumerate(pac) if c["year"] == y]
        for M in loss:
            loss[M][idx] = HZ["coda_losses"](rest(y), [pac[i] for i in idx], M)[0]
    daily = np.array(list(HZ["by_date"](pac, loss["R2"] - loss["W"]).values()))
    r2 = mean(HZ["by_date"](pac, loss["R2"]).values())
    assert (round(daily.mean(), 5), round(r2, 5)) == (.02615, 2.59794)  # T-1177, split B
    sd = daily.std(ddof=1)
    log(f"  gain of W over R2 in T-1177 split B: {daily.mean():+.3f} bits per coda, standard deviation between "
        f"{len(daily)} dates {sd:.3f}")
    log("  dates needed for 80% power (normal approximation, dates independent, two-sided 5%): " + ", ".join(
        f"{ceil(((1.959964 + .841621) * sd / g) ** 2)} for a gain of {g:.3f}" for g in (.01 * r2, .05, .10, .20)))
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

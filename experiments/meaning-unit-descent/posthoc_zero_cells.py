"""POST HOC (2026-12-26, after an independent review): how much of the frozen verdict comes from the 0.5 added to every cell?

python3 -I posthoc_zero_cells.py --s19a S19A.csv --s06 S06_DIR --sha experiments/inputs.sha256 --frozen results/score.txt --t1947 ../way-down/results/fast-opening.txt \
    --out results/posthoc-zero-cells.txt

Not part of the plan. plan.md, score.py and its verdict are unchanged. The call table comes from score.py's own build(); the stratum tables,
estimators, resamples and shuffles below are written anew. A stratum is "able to differ" when it holds both kinds of call (fast, slower) and both
movements (going down, not). In any other stratum the two kinds of call cannot differ, whatever their labels.
"""
import argparse
import importlib.util
import math
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("frozen_score", os.path.join(HERE, "score.py"))
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)

FAMS, TESTS = "AFJSU", "FJSU"
NSHUF, SHUFSEED = 2000, 20261226
STRATA = [f"{d} m, {t}" for d in ("10-60", "60-250", "250+") for t in ("< 60 s", "60-180 s", "> 180 s")]
RUNS = [("PRIMARY", "fast", .5, 10, False), ("LABEL MAP 5R1", "5R1", .5, 10, False), ("GOING DOWN > 0.3 m/s", "fast", .3, 10, False),
        ("WITHOUT THE 10-60 m BAND", "fast", .5, 60, False), ("WITH sw114a IN J", "fast", .5, 10, True)]


def ratio(T, how):
    """Mantel-Haenszel odds ratio of T[..., stratum, (cue, other), (down, not)].
    half: 0.5 added to each cell (frozen); able: the same, but only strata able to differ enter; none: nothing added; size: added in proportion to the size of the group, 2 per stratum in all as with 0.5,
    so that a stratum in which everybody (or nobody) goes down gives exactly 1"""
    both = (T.sum(-1) > 0).all(-1)
    if how == "able":
        both = both & (T.sum(-2) > 0).all(-1)
    if how == "size":
        r = T.sum(-1)
        with np.errstate(all="ignore"):
            X = T + np.nan_to_num(r / r.sum(-1, keepdims=True))[..., None]
    else:
        X = T + (.5 if how in ("half", "able") else 0.)
    n = np.where(both, X.sum((-1, -2)), 1.)
    up = np.where(both, X[..., 0, 0] * X[..., 1, 1] / n, 0).sum(-1)
    dn = np.where(both, X[..., 0, 1] * X[..., 1, 0] / n, 0).sum(-1)
    with np.errstate(all="ignore"):
        return up / dn  # 0/0 is nan (undefined), x/0 is inf


class Family:
    def __init__(self, rows, cue, vmin, rng):
        self.rows = rows
        keys = {}
        self.e = np.array([keys.setdefault(r["exc"], len(keys)) for r in rows], int)
        self.k = np.array([sum(r["z"] >= e for e in (60, 250)) * 3 + sum(r["since"] >= e for e in (60, 180)) for r in rows], int)
        self.c = np.array([(r["fast"] if cue == "fast" else r["type"] == cue) for r in rows], bool)
        self.d = np.array([r["v"] > vmin for r in rows], bool)
        self.E = len(keys)
        self.by = self.table(self.c)
        self.T = self.by.sum(0)
        self.both = (self.T.sum(2) > 0).all(1)
        self.able = self.both & (self.T.sum(1) > 0).all(1)
        # the very resamples of score.py: same generator, same order of families
        self.W = np.zeros((frozen.NBOOT, self.E))
        for i in range(frozen.NBOOT):
            self.W[i] = np.bincount(rng.integers(0, self.E, self.E), minlength=self.E)

    def table(self, c):
        i = self.e * 36 + self.k * 4 + (~c) * 2 + (~self.d)
        return np.bincount(i, minlength=self.E * 36).reshape(self.E, 9, 2, 2).astype(float)

    def boot(self, by, how):
        return ratio((self.W @ by.reshape(self.E, 36)).reshape(-1, 9, 2, 2), how)

    def blind(self):
        """for each resample: does it hold no stratum able to differ?"""
        T = (self.W @ self.by.reshape(self.E, 36)).reshape(-1, 9, 2, 2)
        return ~((T.sum(-1) > 0).all(-1) & (T.sum(-2) > 0).all(-1)).any(-1)

    def count(self, strata):
        """cue calls, other calls and excursions in these strata"""
        return int(self.T[strata, 0].sum()), int(self.T[strata, 1].sum()), int((self.by[:, strata].sum((1, 2, 3)) > 0).sum())


def low(b, undefined_is_one=False, plain=False):
    """2.5% quantile. plain: exactly score.py's (undefined resamples dropped, linear). Else the lower of two neighbours, which allows infinite values"""
    b = np.where(np.isnan(b), 1., b) if undefined_is_one else b[~np.isnan(b)]
    return float(np.nan if not len(b) else np.quantile(b, .025) if plain else np.quantile(b, .025, method="lower"))


def judge(F, how="half", undefined_is_one=False, gate="frozen", drop_blind=False, plain=False, blind=None):
    """the frozen rule (plan.md, steps 5-7) with one thing changed at a time. blind: what to do with resamples that hold no stratum able to differ
    ("one": count them as OR 1; "drop": leave them out)"""
    LA = math.log(ratio(F["A"].T, how)) if np.isfinite(ratio(F["A"].T, how)) else math.inf
    if math.isinf(LA):
        return "threshold not defined: A has no exception, so its ratio is infinite", {}
    res = {}
    for u in TESTS:
        f = F[u]
        o = float(ratio(f.T, how))
        a, b, n = f.count(f.both if gate == "frozen" else f.able)
        if a < 10 or b < 10 or n < 5 or math.isnan(o) or (drop_blind and not f.able.any()):
            res[u] = "abstains"
            continue
        boot = f.boot(f.by, how)
        if blind:
            boot = np.where(f.blind(), 1. if blind == "one" else np.nan, boot)
        lo = low(boot, undefined_is_one, plain)
        if math.isnan(lo):
            res[u] = "abstains"
            continue
        res[u] = "pass" if math.log(o) >= LA / 2 and lo > 1 + 1e-9 else "fail" if o >= 1 - 1e-9 else "fail, wrong side"
    p, q, w = (sum(v.startswith(x) if x != "wrong" else x in v for v in res.values()) for x in ("pass", "fail", "wrong"))
    v = "HELD ACROSS FAMILIES (exploratory)" if p >= 3 and not w else "FAILED" if q >= 2 else "INCONCLUSIVE"
    return f"passed {p}, failed {q}, abstained {4 - p - q} -> {v}", res


def exact(margins, seen):
    """one-sided exact p: labels dealt within strata, share of deals with at least as many cue units going down. margins: (cue, other, down)"""
    p = np.ones(1)
    for a, b, d in margins:
        h = np.array([math.comb(d, x) * math.comb(a + b - d, a - x) / math.comb(a + b, a) if 0 <= a - x <= a + b - d else 0. for x in range(a + 1)])
        p = np.convolve(p, h)
    return float(p[seen:].sum())


def f2(x):
    return "undefined" if np.isnan(x) else "infinite" if np.isinf(x) else f"{x:.2f}"


def one_run(name, cue, vmin, mindepth, add, rows, say, shufrng, known):
    fam = {u: list(v) for u, v in frozen.FAMILY.items()}
    if add:
        fam["J"].append("sw114a")
    rng = np.random.default_rng(frozen.SEED)
    F = {}
    for u in FAMS:
        F[u] = Family([r for r in rows if r["tag"] in fam[u] and r["z"] >= mindepth], cue, vmin, rng)
    say(f"\n\n# {name}")
    word = "fast" if cue == "fast" else cue
    if known is not None:
        ok = all(re.search(rf"^  {u} .* {ratio(F[u].T, 'half'):8.2f}     {np.nanquantile(F[u].boot(F[u].by, 'half'), .025):7.2f} to", known, re.M)
                 for u in FAMS if not np.isnan(ratio(F[u].T, "half")))
        say(f"odds ratios and lower bounds of the frozen rule, recomputed here, are those printed in score.txt: {'yes' if ok else 'NO'}")
    say(f"\nstrata that hold both kinds of call: {word} down/not, other down/not, odds ratio after adding 0.5; * = able to differ")
    for u in FAMS:
        for k in np.flatnonzero(F[u].both):
            t = F[u].T[k].astype(int)
            say(f"  {u}  {STRATA[k]:17} {word} {t[0, 0]:3}/{t[0, 1]:<3} other {t[1, 0]:3}/{t[1, 1]:<3} OR {float(ratio(F[u].T[[k]], 'half')):8.2f} {'*' if F[u].able[k] else ' '}"
                f"  excursions {int((F[u].by[:, k, 0].sum(1) > 0).sum())} and {int((F[u].by[:, k, 1].sum(1) > 0).sum())}")
    say(f"\nfamily  OR +0.5 (frozen)  OR nothing added  OR size-weighted   {word}, other, excursions: counted by the gate | able to differ   undefined resamples of 2000")
    for u in FAMS:
        f = F[u]
        say(f"  {u}     {f2(ratio(f.T, 'half')):>12}  {f2(ratio(f.T, 'none')):>14}  {f2(ratio(f.T, 'size')):>14}        "
            f"{', '.join(map(str, f.count(f.both))):>12} | {', '.join(map(str, f.count(f.able))):<12}   {int(np.isnan(f.boot(f.by, 'half')).sum())}")

    LA = math.log(ratio(F["A"].T, "half"))
    say(f"\nshuffled labels: the {word}/other labels dealt anew among the calls of each stratum, {NSHUF} times, so that by construction there is no link.")
    say(f"OR = frozen estimator; point = share of shuffles with log OR at least half of A's ({LA / 2:.3f}); rule = share that pass the whole family rule (also the 2.5% bound)")
    say("exact p = one-sided, share of deals with at least as many such calls going down (calls taken as independent, which they are not)")
    passed = {}
    for u in FAMS:
        f = F[u]
        if not f.both.any():
            say(f"  {u}: no stratum with both kinds of call")
            passed[u] = np.zeros(NSHUF, bool)
            continue
        o, lo = np.zeros(NSHUF), np.zeros(NSHUF)
        idx = [np.flatnonzero(f.k == k) for k in range(9)]
        for i in range(NSHUF):
            c = f.c.copy()
            for j in idx:
                c[j] = c[j][shufrng.permutation(len(j))]
            by = f.table(c)
            o[i] = ratio(by.sum(0), "half")
            lo[i] = low(f.boot(by, "half"), plain=True)
        a, b, n = f.count(f.both)
        gate = a >= 10 and b >= 10 and n >= 5
        point = np.log(o) >= LA / 2 - 1e-12
        passed[u] = point & (lo > 1) & gate
        p = exact([(int(t[0].sum()), int(t[1].sum()), int(t[:, 0].sum())) for t in f.T[f.both]], int(f.T[f.both, 0, 0].sum()))
        say(f"  {u}: observed OR {f2(ratio(f.T, 'half'))}; shuffled OR median {np.median(o):.2f}, 2.5-97.5% {np.quantile(o, .025):.2f} to {np.quantile(o, .975):.2f}, "
            f"different values {len(np.unique(np.round(o, 9)))}; point {point.mean():.1%}; rule {passed[u].mean():.1%}{'' if gate else ' (abstains on the gate)'}; exact p {p:.2g}")
    n = sum(passed[u].astype(int) for u in TESTS)
    say(f"  passes among F, J, S, U in one shuffle: " + ", ".join(f"{k}: {(n == k).mean():.1%}" for k in range(5)))

    say("\nwhere the 2.5% bounds come from (+0.5, the frozen resamples): a resample with no stratum able to differ is either undefined, so dropped, or scored by the 0.5 alone")
    for u in FAMS:
        f = F[u]
        b, no = f.boot(f.by, "half"), f.blind()
        if np.isnan(b).all():
            say(f"  {u}: no resample is scored")
            continue
        lo = low(b, plain=True)
        at = ~np.isnan(b) & (b <= lo)
        rest = low(np.where(no, np.nan, b), plain=True)
        say(f"  {u}: bound {lo:.2f}; resamples with no stratum able to differ {no.sum()} of {len(b)}, of these undefined {np.isnan(b).sum()}; "
            f"of the {at.sum()} resamples at or below the bound {(at & no).sum()} have none; bound if all such are left out {'none' if np.isnan(rest) else f'{rest:.2f}'}, "
            f"if they count as OR 1 {low(np.where(no, 1., b), plain=True):.2f}")

    say("\nthe frozen rule with one thing changed at a time (post hoc; the frozen verdict stands in score.txt)")
    for label, kw in [("a. as frozen", dict(plain=True)),
                      ("b. as frozen, but a family with no stratum able to differ abstains", dict(plain=True, drop_blind=True)),
                      ("c. as frozen, but undefined resamples count as OR 1 instead of being dropped", dict(plain=True, undefined_is_one=True)),
                      ("d. nothing added; undefined resamples dropped", dict(how="none")),
                      ("e. nothing added; undefined resamples count as OR 1", dict(how="none", undefined_is_one=True)),
                      ("f. nothing added; the gate (10, 10, 5 excursions) counts only strata able to differ", dict(how="none", gate="able")),
                      ("g. as frozen, but the gate counts only strata able to differ", dict(plain=True, gate="able")),
                      ("h. size-weighted constant", dict(how="size")),
                      ("i. as frozen, but every resample with no stratum able to differ counts as OR 1", dict(plain=True, blind="one")),
                      ("j. as frozen, but every resample with no stratum able to differ is left out; a family with none left abstains", dict(plain=True, blind="drop")),
                      ("k. b and i together", dict(plain=True, drop_blind=True, blind="one")),
                      ("l. 0.5 added, but only strata able to differ enter the ratio; the gate as frozen", dict(how="able")),
                      ("m. l, and the gate counts only strata able to differ", dict(how="able", gate="able"))]:
        v, res = judge(F, **kw)
        say(f"  {label}: {v}" + ("  [" + ", ".join(f"{u} {x}" for u, x in res.items()) + "]" if res else ""))
    return F


def main():
    ap = argparse.ArgumentParser()
    for x in ("--s19a", "--s06", "--sha", "--frozen", "--t1947", "--out"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    out = ["POST HOC, 2026-12-26, after an independent review. Not planned. Written by posthoc_zero_cells.py."]
    say = out.append
    rows = frozen.build(a, say)
    known = {b.split("\n", 1)[0]: b for b in open(a.frozen).read().split("\n## ")[1:]}
    match = {"PRIMARY": "PRIMARY", "LABEL MAP 5R1": "SECONDARY", "GOING DOWN > 0.3 m/s": "SENSITIVITY: going", "WITHOUT THE 10-60 m BAND": "SENSITIVITY: without"}
    shufrng = np.random.default_rng(SHUFSEED)
    F = None
    for run in RUNS:
        k = [v for t, v in known.items() if run[0] in match and t.startswith(match[run[0]])]
        G = one_run(*run, rows, say, shufrng, k[0] if k else None)
        F = F or G

    say("\n\n# WHAT T-1947 HAD ALREADY PRINTED: its fast-opening.txt, share going down of fast and of slower calls by whale, beside the counts here")
    say("(T-1947 also asked for the nose more than 45 degrees down and listed whales with at least 3 calls of each kind)")
    line = [x for x in open(a.t1947) if x.startswith("whale by whale")][0].split(": ", 1)[1]
    for who, p1, n1, p2, n2 in re.findall(r"(\w+) (\d+)% of (\d+), (\d+)% of (\d+)", line):
        q = [r for r in rows if r["name"] == who]
        c = ["{}/{}".format(sum(r["v"] > .5 for r in q if r["fast"] == x), sum(r["fast"] == x for r in q)) for x in (True, False)]
        say(f"  {who:8} T-1947: fast {p1:>3}% of {n1:>3}, slower {p2:>3}% of {n2:>3} | here: fast {c[0]:>6}, slower {c[1]:>7}")

    say("\n\n# ONE WHALE AT A TIME (primary): odds ratio after adding 0.5, nothing added, and whether any stratum is able to differ")
    tag2fam = {t: u for u, ts in frozen.FAMILY.items() for t in ts}
    for u, who in sorted({(tag2fam.get(r["tag"], "-"), r["name"]) for r in rows if r["fast"]}):
        f = Family([r for r in rows if r["name"] == who and tag2fam.get(r["tag"], "-") == u], "fast", .5, np.random.default_rng(0))
        if f.both.any():
            c = f.count(f.able)
            say(f"  {u} {who:8} OR {f2(ratio(f.T, 'half')):>7}  nothing added {f2(ratio(f.T, 'none')):>9}  able to differ: " + (f"{c[0]} fast, {c[1]} slower calls" if f.able.any() else "none"))

    say("\n\n# HOW EQUAL ARE DEPTH AND TIME INSIDE THE STRATA ABLE TO DIFFER? (primary)")
    for u in FAMS:
        f = F[u]
        for k in np.flatnonzero(f.able):
            txt = []
            for c, w in ((True, "fast"), (False, "slower")):
                q = [r for r, x, y in zip(f.rows, f.k, f.c) if x == k and y == c]
                txt.append(f"{len(q)} {w} calls in {len({r['exc'] for r in q})} excursions, {min(r['z'] for r in q):.0f}-{max(r['z'] for r in q):.0f} m, {min(r['since'] for r in q):.0f}-{max(r['since'] for r in q):.0f} s")
            say(f"  {u}  {STRATA[k]:17} " + " | ".join(txt))
    say("whole excursions as the unit, in those strata: one-sided exact p, where every excursion is all fast or all slower and all down or all not")
    for u in FAMS:
        f = F[u]
        units = [(k, f.by[e, k]) for k in np.flatnonzero(f.able) for e in range(f.E) if f.by[e, k].sum()]
        if not units:
            say(f"  {u}: no stratum able to differ")
        elif any((t > 0).sum() != 1 for _, t in units):
            say(f"  {u}: some excursions are mixed, not computed")
        else:
            m = [(sum(t[0].sum() > 0 for x, t in units if x == k), sum(t[1].sum() > 0 for x, t in units if x == k), sum(t[:, 0].sum() > 0 for x, t in units if x == k)) for k in np.flatnonzero(f.able)]
            say(f"  {u}: p {exact(m, sum(t[0, 0] > 0 for _, t in units)):.3f}; excursions with fast and with slower calls by stratum: " + ", ".join(f"{x} and {y}" for x, y, _ in m))
    say("near matches: fast calls that have a slower call of the same family within the given depth and time since leaving 10 m; of these, how many have any match that moves otherwise")
    for dz, dt in ((10, 30), (20, 60)):
        tot = [0, 0, 0]
        line = []
        for u in FAMS:
            S = [r for r in F[u].rows if not r["fast"]]
            n = m = o = 0
            for r in F[u].rows:
                if r["fast"]:
                    n += 1
                    near = [x for x in S if abs(x["z"] - r["z"]) <= dz and abs(x["since"] - r["since"]) <= dt]
                    m += bool(near)
                    o += any((x["v"] > .5) != (r["v"] > .5) for x in near)
            line.append(f"{u} {m} of {n}, {o} otherwise")
            if u != "A":
                tot = [x + y for x, y in zip(tot, (n, m, o))]
        say(f"  within {dz} m and {dt} s: " + "; ".join(line) + f"; F, J, S and U together {tot[1]} of {tot[0]}, {tot[2]} otherwise")

    say("\n\n# ABOVE AND BELOW 60 m (primary): calls going down / calls")
    for u in FAMS:
        for who in sorted({r["name"] for r in F[u].rows if r["fast"]}) + ["all"]:
            q = [r for r in F[u].rows if who in ("all", r["name"])]
            g = lambda fast, deep: "{}/{}".format(sum(r["v"] > .5 for r in q if r["fast"] == fast and (r["z"] >= 60) == deep), sum(r["fast"] == fast and (r["z"] >= 60) == deep for r in q))
            say(f"  {u} {who:8} 10-60 m: fast {g(True, False):>6}, slower {g(False, False):>7} | 60 m and deeper: fast {g(True, True):>6}, slower {g(False, True):>7}")

    say("\n\n# WITHOUT U (one whale, FORK, whose 33 of 33 the plan lists as already seen), primary")
    for label, kw in (("as frozen", dict(plain=True)), ("and F, which cannot differ, abstains", dict(plain=True, drop_blind=True))):
        _, res = judge(F, **kw)
        r3 = [x for u, x in res.items() if u != "U"]
        say(f"  {label}: " + ", ".join(f"{u} {x}" for u, x in res.items() if u != "U") + f" -> {sum(x == 'pass' for x in r3)} pass of the 3 that the rule needs")

    say("\n\n# RECORD GAPS that tools/s06.py leaves in place: calls after the gap moved by the length of the gap, both ways")
    for tag, stem, t0, shifts in (("sw091a", "sw15_091a", 6432, (11.23, -11.23)), ("sw078c", "sw15_078c", 16346, (9, 17, -9, -17))):
        m = frozen.s06.loadmat([os.path.join(a.s06, x) for x in sorted(os.listdir(a.s06)) if x.startswith(stem + "prh")][0])
        fs, z = float(np.squeeze(m["fs"])), np.ravel(m["p"]).astype(float)
        q, w = [r for r in rows if r["tag"] == tag and r["s"] > t0], int(round(10 * fs))
        res = []
        for s in shifts:
            j = [int(round((r["s"] + s) * fs)) for r in q]
            res.append(f"{s:+} s: {sum(((z[i + w] - z[i - w]) / 20 > .5) != (r['v'] > .5) or not z[i] > 10 for i, r in zip(j, q))}")
        say(f"  {tag}: {len(q)} kept calls after the gap; calls that change movement or cross 10 m when moved by " + ", ".join(res))

    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

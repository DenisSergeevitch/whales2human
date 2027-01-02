#!/usr/bin/env python3
"""T-4043: is the steadier last gap of Dominica's 1+1+3 codas there inside single whales? All rules are in plan.md.

  score.py DominicaCodas.csv --power    made-up codas only. Prints no score of a named whale
  score.py DominicaCodas.csv --score    the real codas
"""

import collections
import csv
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments/cross-ocean-coda-opening-vs-closing-var")]
import coda_pairs  # T-3074
import score as parent  # T-2953

SEED = 20261227
PUBLISHED = -0.3048
HALF = -0.15
LEAST, OTHERS = 10, 5  # codas in a cell, further codas in the same pooled cell
CUT = 1.25  # shorter opening gap over longer closing gap
TABLES, DRAWS = 400, 1000  # made-up tables, bootstrap draws in each
UNNAMED = "", "0", "NA", "9999"


def load(path):
    if parent.sha256_file(path) != parent.SHAS["DominicaCodas.csv"]:
        sys.exit("not the pinned DominicaCodas.csv")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            gaps = parent.parse_icis(r, 4) if int(float(r["nClicks"])) == 5 else None
            date, unit = parent.parse_s01_date(r["Date"]), r["Unit"].strip()
            if gaps and date and not parent.bad_str(unit):
                who = r["IDN"].strip()
                rows.append({"line": line, "date": date, "unit": unit, "who": "" if who in UNNAMED else who, "type": r["CodaType"].strip(), "icis": gaps})
    return rows


def once(rows):
    """Every coda once. If the twin of a second row is not among these rows, the second row stays"""
    twins, second = coda_pairs.other("DominicaCodas"), coda_pairs.second("DominicaCodas")
    here = {r["line"] for r in rows}
    return [r for r in rows if r["line"] not in second or not twins[r["line"]] & (here - second)]


def two_names(rows):
    """Lines of codas that carry another whale's name on the other tag"""
    twins, who = coda_pairs.other("DominicaCodas"), {r["line"]: r["who"] for r in rows if r["who"]}
    return {a for a in who if any(who.get(b, who[a]) != who[a] for b in twins.get(a, ()))}


def cells(rows, one):
    out = collections.defaultdict(list)
    for r in rows:
        if r["who"] or not one:
            out[r["date"], r["unit"], r["who"] if one else "all"].append(r)
    return {k: out[k] for k in sorted(out) if len(out[k]) >= LEAST}


def ratio(gaps):
    """ln of the spread of the last gap over the spread of the first"""
    s = np.log(np.asarray(gaps)[:, [0, -1]]).std(axis=0, ddof=1)
    return math.log(s[1] / s[0])


def date_mean(keys, v):
    days = collections.defaultdict(list)
    for k, x in zip(keys, v):
        days[k[0]].append(x)
    return float(np.mean([np.mean(x) for x in days.values()]))


def interval(keys, v, by, rng, draws):
    """95% interval of the equal-date mean. by 0: draw dates again. by 2: draw whales again, with all their cells"""
    days, group = sorted({k[0] for k in keys}), sorted({k[by] for k in keys})
    day = np.array([[k[0] == d for d in days] for k in keys], float)
    v = np.asarray(v)
    pick = rng.integers(0, len(group), (draws, len(group)))
    times = (pick[:, :, None] == np.arange(len(group))).sum(1)
    if by == 0:
        means = times @ ((v @ day) / day.sum(0)) / len(days)
    else:
        w = times[:, [group.index(k[by]) for k in keys]].astype(float)
        top, low = (w * v) @ day, w @ day
        means = np.where(low > 0, top / np.where(low > 0, low, 1), 0).sum(1) / (low > 0).sum(1)
    return tuple(float(x) for x in np.quantile(means, [0.025, 0.975]))


def matched(one, pool, twins):
    """{pooled cell: whales in it} where at least OTHERS codas of the pooled cell are not that whale's"""
    out = collections.defaultdict(list)
    for k, rows in one.items():
        p = (*k[:2], "all")
        own = {r["line"] for r in rows}
        own |= {t for a in own for t in twins.get(a, ())}
        if p in pool and sum(r["line"] not in own for r in pool[p]) >= OTHERS:
            out[p].append(k)
    return dict(out)


def judge(keys, v, pairs, vp, rng, draws):
    """All numbers that the verdict needs"""
    v = dict(zip(keys, v))
    diff = [vp[p] - np.mean([v[k] for k in ks]) for p, ks in pairs.items()]
    vals = [v[k] for k in keys]
    r = {
        "mean": date_mean(keys, vals),
        "dates": interval(keys, vals, 0, rng, draws),
        "whales": interval(keys, vals, 2, rng, draws),
        "early": date_mean(*zip(*[(k, v[k]) for k in keys if k[0] < "2013"])),
        "late": date_mean(*zip(*[(k, v[k]) for k in keys if k[0] > "2013"])),
        "diff": date_mean(list(pairs), diff),
        "diff_dates": interval(list(pairs), diff, 0, rng, draws),
    }
    low, high = min(r["dates"][0], r["whales"][0]), max(r["dates"][1], r["whales"][1])
    if high < 0 and r["early"] < 0 and r["late"] < 0:
        r["verdict"] = "WITHIN_WHALE"
    elif low > HALF and r["diff_dates"][1] < 0:
        r["verdict"] = "POOLING"
    else:
        r["verdict"] = "UNDECIDED"
    return r


def power(one, pool, pairs):
    rng = np.random.default_rng(SEED)
    logs = {k: np.log([r["icis"] for r in rows]) for k, rows in pool.items()}
    vp = np.array([ratio(np.exp(x)) for x in logs.values()])
    corr = np.mean([np.corrcoef(x.T) for x in logs.values()], axis=0)
    root = np.linalg.cholesky(corr)
    noise = np.mean([(1 - corr[0, 3] ** 2) / (len(x) - 1) for x in logs.values()])
    tau = math.sqrt(max(vp.var(ddof=1) - noise, 0))
    middle = {k: x.mean(0) for k, x in logs.items()}
    width = {k: math.sqrt(x[:, 0].std(ddof=1) * x[:, 3].std(ddof=1)) for k, x in logs.items()}
    print(f"From the pooled cells: mean correlation of first and last gap {corr[0, 3]:+.3f}, true spread between cells {tau:.3f}")

    # who is in each pooled cell: named whales, and unnamed codas shared out to at most three more whales
    crew = {}
    for p, rows in pool.items():
        named = collections.Counter(r["who"] for r in rows if r["who"])
        rest = len(rows) - sum(named.values())
        k = 3 if rest >= 6 else min(rest, 1)
        crew[p] = [*named.items(), *((f"unnamed{i}", rest // k + (i < rest % k)) for i in range(k))]
    scored = sorted({(*k[:2], "all") for k in one})

    def table(effect, apart, clip):
        whale = collections.defaultdict(lambda: rng.normal(0, tau * math.sqrt(0.5)))
        v1, vall = {}, {}
        for p in scored:
            parts = []
            for who, n in crew[p]:
                k = (*p[:2], who)
                n = max(n, len(one.get(k, ())))
                e = effect + whale[who if who.isdigit() else k] + rng.normal(0, tau * math.sqrt(0.5))
                sd = width[p] * np.exp(np.array([-e, -e, e, e]) / 2)
                centre = middle[p] + np.array([1, 1, 0, 0]) * rng.normal(0, apart * width[p])
                got = np.empty((0, 4))
                for _ in range(20):
                    x = centre + rng.standard_normal((3 * n, 4)) @ root.T * sd
                    got = np.vstack([got, x[np.minimum(x[:, 0], x[:, 1]) - np.maximum(x[:, 2], x[:, 3]) > math.log(CUT)] if clip else x])
                    if len(got) >= n:
                        break
                parts.append(got[:n])
                if k in one and len(got) >= LEAST:
                    v1[k] = ratio(np.exp(got[:n]))
            every = np.vstack(parts)
            if len(every) >= LEAST:
                vall[p] = ratio(np.exp(every))
        return v1, vall

    # how far whales must lie apart, in units of the spread of one whale, for pooling alone to give the published score
    low, high = 0.0, 6.0
    for _ in range(12):
        mid = (low + high) / 2
        got = np.mean([date_mean(*zip(*table(0, mid, False)[1].items())) for _ in range(60)])
        low, high = (mid, high) if got > PUBLISHED else (low, mid)
    print(f"Pooling alone gives the published score if whales differ in the two opening gaps by {mid:.2f} times the spread of one whale\n")
    print(f"{TABLES} made-up tables per line        one whale  pooled minus one   WITHIN_WHALE  POOLING  UNDECIDED")
    rates = {}
    for clip in (False, True):
        for name, effect, apart in (("no effect", 0, 0), ("inside each whale", PUBLISHED, 0), ("pooling alone", 0, mid)):
            res = []
            for _ in range(TABLES):
                v1, vall = table(effect, apart, clip)
                ks = [k for k in one if k in v1]
                pr = {p: [k for k in q if k in v1] for p, q in pairs.items() if p in vall}
                res.append(judge(ks, [v1[k] for k in ks], {p: q for p, q in pr.items() if q}, vall, rng, DRAWS))
            rate = [np.mean([r["verdict"] == w for r in res]) for w in ("WITHIN_WHALE", "POOLING", "UNDECIDED")]
            rates[name, clip] = rate
            label = name + (", clipped" if clip else "")
            print(
                f"{label:32s}{np.mean([r['mean'] for r in res]):+10.3f}{np.mean([r['diff'] for r in res]):+18.3f}{rate[0]:15.1%}{rate[1]:9.1%}{rate[2]:11.1%}"
            )
    good = all(rates["inside each whale", c][0] >= 0.5 and rates["pooling alone", c][0] <= 0.1 for c in (False, True))
    print(f"\nStop rule: {'passed, a verdict may be given' if good else 'NOT passed, the verdict can only be UNDECIDED'}")


def show(name, keys, v, rng):
    d, w = interval(keys, v, 0, rng, 10000), interval(keys, v, 2, rng, 10000)
    n = len({k[0] for k in keys}), len({k[2] for k in keys})
    whales = f"[{w[0]:+.4f}, {w[1]:+.4f}]" if n[1] > 1 else "-"
    print(f"{name:44s}{len(keys):4d} cells {n[0]:3d} dates {n[1]:3d} whales {date_mean(keys, v):+.4f} dates [{d[0]:+.4f}, {d[1]:+.4f}] whales {whales}")


def published(rows, seed=parent.SEED, iqr=False, one=False):
    """The function of T-2953, unchanged. The whale goes into its group"""
    rows = [{"date": r["date"], "group": f"{r['unit']}|{r['who'] if one else ''}", "ctype": "1+1+3", "m": 4, "icis": r["icis"]} for r in rows if r["who"] or not one]
    s = parent.score_dataset(rows, None, iqr, None, seed)
    return f"{s['n_cells']} cells, {s['n_codas']} codas, {s['n_dates']} dates, {s['v_bar']:+.4f} [{s['ci95'][0]:+.4f}, {s['ci95'][1]:+.4f}], p {s['p_date']:.4f}", s["v_bar"]


def sets(rows):
    """One-whale cells, pooled cells and their match, by the rules of the plan"""
    both = two_names(rows)
    one = cells([r for r in once([r for r in rows if r["who"]]) if r["line"] not in both], True)
    pool = cells(once(rows), False)
    return one, pool, matched(one, pool, coda_pairs.other("DominicaCodas"))


def after_scoring(all5, one, v):
    """Added on 27 December 2026 after scoring and review. No part of the verdict"""
    wide = [x for x in all5 if min(x["icis"][:2]) > CUT * max(x["icis"][2:])]
    top = max(zip(v, one))[1]
    print(f"\nADDED AFTER SCORING, no part of the verdict\nWhat the {CUT} cut in place of the label lets in. Same steps as the main result")
    print(f"  shortest 1+1+3 coda of the table {min(sum(x['icis']) for x in all5 if x['type'] == '1+1+3'):.3f} s")
    for name, rows in (
        (f"The {CUT} cut", wide),
        (f"The {CUT} cut without 5R1", [x for x in wide if x["type"] != "5R1"]),
        (f"The {CUT} cut, codas over 0.6 s", [x for x in wide if sum(x["icis"]) > 0.6]),
    ):
        cut, pool, pairs = sets(rows)
        keys = list(cut)
        vc = [ratio([x["icis"] for x in cut[k]]) for k in keys]
        r = judge(keys, vc, pairs, {k: ratio([x["icis"] for x in c]) for k, c in pool.items()}, np.random.default_rng(SEED), 10000)
        used = [x for c in cut.values() for x in c]
        kinds = collections.Counter(x["type"] for x in used)
        print(f"{name}: one whale {r['mean']:+.4f}, {len(keys)} cells, {len(used)} codas: {', '.join(f'{n} {t}' for t, n in kinds.most_common())}")
        if kinds["5R1"]:
            long = [sum(x["icis"]) for x in used if x["type"] == "5R1"]
            print(f"  these 5R1 last {min(long):.3f} to {max(long):.3f} s. Intervals of this score: see the planned side check")
        else:
            print(f"  by dates [{r['dates'][0]:+.4f}, {r['dates'][1]:+.4f}], by whales [{r['whales'][0]:+.4f}, {r['whales'][1]:+.4f}]")
        print(f"  2005-2012 {r['early']:+.4f}, 2014-2016 {r['late']:+.4f}")
        print(f"  pooled minus one whale {r['diff']:+.4f} [{r['diff_dates'][0]:+.4f}, {r['diff_dates'][1]:+.4f}], {len(pairs)} pooled cells")
        print(f"  cell of {top[0]}, whale {top[2]}: {vc[keys.index(top)]:+.2f} with {len(cut[top])} codas")
        print(f"  the rule of the plan would say {r['verdict']}")

    # power again, with cell scores drawn directly: published size plus normal spread as large as in the real one-whale cells
    logs = [np.log([x["icis"] for x in c]) for c in one.values()]
    chance = np.array([(1 - np.corrcoef(x[:, 0], x[:, 3])[0, 1] ** 2) / (len(x) - 1) for x in logs])
    true = np.var(v, ddof=1) - chance.mean()
    keys, rng = list(one), np.random.default_rng(SEED)
    names = sorted({k[2] for k in keys})
    who = np.array([names.index(k[2]) for k in keys])
    early = [i for i, k in enumerate(keys) if k[0] < "2013"]
    late = [i for i, k in enumerate(keys) if k[0] > "2013"]
    print(f"Chance of WITHIN_WHALE for the published size, if cells differ as much as the real ones (SD {np.std(v, ddof=1):.2f}). 1000 made-up sets of scores each")
    for share in (0, 0.5, 1):
        hits = 0
        for _ in range(1000):
            x = PUBLISHED + rng.normal(0, math.sqrt(share * true), len(names))[who] + rng.normal(0, np.sqrt((1 - share) * true + chance))
            parts = [date_mean([keys[i] for i in part], x[part]) for part in (early, late)]
            hits += max(parts) < 0 and all(interval(keys, x, by, rng, DRAWS)[1] < 0 for by in (0, 2))
        print(f"  share of that spread that belongs to the whale {share:3.0%}: {hits / 1000:.0%}")


def main():
    path, what = pathlib.Path(sys.argv[1]), sys.argv[2]
    all5 = load(path)
    rows = [r for r in all5 if r["type"] == "1+1+3"]
    print("T-2953 repeated:", published(rows)[0])
    one, pool, pairs = sets(rows)
    size = lambda c: f"{len(c)} cells, {sum(map(len, c.values()))} codas, {len({k[0] for k in c})} dates"
    print(f"Every coda once: pooled {size(pool)}. One whale {size(one)}, {len({k[2] for k in one})} whales")
    print(f"  up to 2012 {size({k: v for k, v in one.items() if k[0] < '2013'})}. Matched pooled cells {len(pairs)}, with {sum(map(len, pairs.values()))} one-whale cells\n")
    if what == "--power":
        return power(one, pool, pairs)
    if what != "--score":
        sys.exit(__doc__)

    rng = np.random.default_rng(SEED)
    keys = list(one)
    v = [ratio([r["icis"] for r in one[k]]) for k in keys]
    vp = {k: ratio([r["icis"] for r in c]) for k, c in pool.items()}
    r = judge(keys, v, pairs, vp, rng, 10000)
    flat = [x for c in one.values() for x in c]
    assert abs(published(flat, one=True)[1] - r["mean"]) < 1e-12
    print("Pooled, every coda once:     ", published([x for c in pool.values() for x in c])[0])
    print("One whale (main result):     ", published(flat, one=True)[0])
    print("  the interval above is from the T-2953 function, 2,000 draws. The plan uses these two, 10,000 draws each:")
    print(f"  interval by dates  [{r['dates'][0]:+.4f}, {r['dates'][1]:+.4f}]\n  interval by whales [{r['whales'][0]:+.4f}, {r['whales'][1]:+.4f}]")
    print(f"  2005-2012 {r['early']:+.4f}, 2014-2016 {r['late']:+.4f}")
    print(f"  cells below zero {sum(x < 0 for x in v)} of {len(v)}")
    pk = list(pairs)
    print(f"Matched, {len(pk)} pooled cells on {len({k[0] for k in pk})} dates: pooled {date_mean(pk, [vp[k] for k in pk]):+.4f}, one whale in the same cells {date_mean(pk, [vp[k] for k in pk]) - r['diff']:+.4f}")
    print(f"  pooled minus one whale {r['diff']:+.4f} [{r['diff_dates'][0]:+.4f}, {r['diff_dates'][1]:+.4f}]")
    print(f"VERDICT by the plan: {r['verdict']}\n\nPlanned side checks, no part of the verdict")

    val = dict(zip(keys, v))
    show("2005-2012", *zip(*[(k, val[k]) for k in keys if k[0] < "2013"]), rng)
    show("2014-2016, the tag wearers", *zip(*[(k, val[k]) for k in keys if k[0] > "2013"]), rng)
    for i, name in ((0, "date"), (2, "whale"), (1, "unit")):
        left = [(date_mean(*zip(*[(k, val[k]) for k in keys if k[i] != g])), g) for g in sorted({k[i] for k in keys})]
        print(f"One {name} left out: {min(left)[0]:+.4f} (without {min(left)[1]}) to {max(left)[0]:+.4f} (without {max(left)[1]})")
    print("Quartile range in place of SD:", published(flat, iqr=True, one=True)[0])
    print("  pooled:                     ", published([x for c in pool.values() for x in c], iqr=True)[0])
    for name, sub in (
        ("Codas with two names kept once", cells(once([x for x in rows if x["who"]]), True)),
        ("Rows as published, twins not removed", cells(rows, True)),
        (f"Any label, opening/closing gap over {CUT}", sets([x for x in all5 if min(x["icis"][:2]) > CUT * max(x["icis"][2:])])[0]),
    ):
        show(name, list(sub), [ratio([x["icis"] for x in c]) for c in sub.values()], rng)
    print("\nBy whale, mean of its cells")
    for w in sorted({k[2] for k in keys}):
        mine = [k for k in keys if k[2] == w]
        print(f"  {w} unit {mine[0][1]}: {len(mine)} cells, {sum(len(one[k]) for k in mine)} codas, {np.mean([val[k] for k in mine]):+.3f}")
    after_scoring(all5, one, v)


if __name__ == "__main__":
    main()

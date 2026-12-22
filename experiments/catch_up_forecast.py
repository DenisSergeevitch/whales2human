"""Usage: python3 -I experiments/catch_up_forecast.py DATA_DIR [--gate | --test]

Catch-up forecast (T-949): does the time since another whale's coda ended (T-929's bands) forecast the tag
wearer's next start on recording dates held out from fitting? See catch-up-forecast-plan.md. DATA_DIR holds
T-929's inputs (S19A/, S01/, S04/, t465/, t738/) and t929/catch_up.py with t929/catch-up.sha256 from #929 at
d1959e3a. catch_up.py is checked by SHA-256 and imported unchanged; it checks and imports T-465's and T-738's
code. Requires xlrd; otherwise the standard library. Nothing is written.
"""

import argparse
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

T929 = "033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667"
BASE = (5, 6, 7, 8)                    # a, w, run, on
WINDOW = BASE + (9,)                   # + T-465's cue z
BANDS = (0, 1, 2, 3, 4) + BASE         # + b0, b1, b2, b3, zb
MODELS = dict(B=BASE, W=WINDOW, K=BANDS)
BOOT, BOOT_SEED, MIN_SCORED = 2000, 929, 10


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load(data):
    path = data / "t929" / "catch_up.py"
    if sha256(path) != T929:
        raise SystemExit("SHA-256 mismatch for t929/catch_up.py")
    sys.path.insert(0, str(path.parent))
    import catch_up as cu
    m, oc = cu.load(data)
    return cu, m, oc


def rows(cu, ivs, rs, tags):
    """T-929's covariate rows with T-465's cue z appended as column 9 (z = max(b0, b1, zb) off band edges)."""
    return [(d, [x + (max(x[0], x[1], x[4]),) for x in X], pos) for d, X, pos in cu.design(ivs, rs, tags)]


def comp(oc, D, which):
    return oc.compress([(d, [tuple(x[k] for k in which) for x in X], pos) for d, X, pos in D])


def logp(C, beta):
    """Per event: (date, log partial likelihood) on compressed rows."""
    out = []
    for date, Xs, ns, xe in C:
        eta = [sum(b * v for b, v in zip(beta, x)) for x in Xs]
        mx = max(eta)
        out.append((date, sum(b * v for b, v in zip(beta, xe)) - (mx + math.log(sum(n * math.exp(h - mx) for n, h in zip(ns, eta))))))
    return out


def lodo(oc, D):
    """Leave-one-date-out: {model: [(date, held-out log partial likelihood)] in event order}."""
    dates = sorted({d for d, _, _ in D})
    C = {k: comp(oc, D, w) for k, w in MODELS.items()}
    out = {k: [None] * len(D) for k in MODELS}
    for d in dates:
        idx = [n for n, x in enumerate(D) if x[0] == d]
        for k in MODELS:
            beta = oc.fit_w([c for c in C[k] if c[0] != d])
            for n, v in zip(idx, logp([C[k][n] for n in idx], beta)):
                out[k][n] = v
    return out


def gains(lp, a, b):
    """Per event (date, gain of model a over b)."""
    return [(d, x - y) for (d, x), (_, y) in zip(lp[a], lp[b])]


def summary(g, rng_seed=BOOT_SEED):
    by = defaultdict(list)
    for d, v in g:
        by[d].append(v)
    dates = sorted(by)
    pooled = sum(v for _, v in g) / len(g)
    per = {d: (len(by[d]), sum(by[d]) / len(by[d])) for d in dates}
    scored = [d for d in dates if per[d][0] >= MIN_SCORED]
    pos = sum(per[d][1] > 0 for d in scored)
    dom = max(dates, key=lambda d: (per[d][0], d))
    rest = [v for d, v in g if d != dom]
    rng = random.Random(rng_seed)
    sums = {d: sum(by[d]) for d in dates}
    boot = []
    for _ in range(BOOT):
        pick = [rng.choice(dates) for _ in dates]
        boot.append(sum(sums[d] for d in pick) / sum(per[d][0] for d in pick))
    boot.sort()
    return dict(pooled=pooled, per=per, scored=scored, pos=pos, dom=dom, rest=sum(rest) / len(rest),
                lo=boot[int(0.025 * BOOT)], hi=boot[int(0.975 * BOOT) - 1])


def show(label, s):
    print(f"== {label}: pooled {s['pooled']:.6f} nats/start (date bootstrap {s['lo']:.6f} to {s['hi']:.6f}); "
          f"positive on {s['pos']} of {len(s['scored'])} scored dates; without {s['dom']} {s['rest']:.6f}")
    for d, (n, v) in s["per"].items():
        print(f"   {d}: starts {n}, gain {v:.6f}{'' if n >= MIN_SCORED else ' (not scored)'}")


def decide(s, local):
    if s["pooled"] <= 0:
        return "no forecast value"
    if s["lo"] > 0 and 2 * s["pos"] > len(s["scored"]) and s["rest"] > 0 and local > 0:
        return "forecast value"
    return "weak or mixed"


def transfer(oc, D, cohort, train, test, a, b):
    Ca, Cb = comp(oc, D, MODELS[a]), comp(oc, D, MODELS[b])
    tr = [n for n, c in enumerate(cohort) if c == train]
    te = [n for n, c in enumerate(cohort) if c == test]
    ba, bb = oc.fit_w([Ca[n] for n in tr]), oc.fit_w([Cb[n] for n in tr])
    la, lb = logp([Ca[n] for n in te], ba), logp([Cb[n] for n in te], bb)
    return sum(x[1] - y[1] for x, y in zip(la, lb)) / len(te)


def run(cu, m, oc, data, gate_only):
    groups, own, clip_of = cu.cohorts(m, oc, data)
    cohort_of, ivs = {}, []
    for name, (rws, flagged, c_ivs, why, ctx) in groups.items():
        for t in ctx:
            cohort_of[t] = name
        ivs += c_ivs
        print(f"{name}: intervals {len(c_ivs)}, starts {sum(v['event'] for v in c_ivs)}, "
              f"dates {len({v['date'] for v in c_ivs})}")
    ctx = {**groups["S19A"][4], **groups["S04"][4]}
    tags = cu.tags_from(oc, ctx, own)
    rs = oc.risk_sets(ivs)
    rl = oc.risk_sets(ivs, local=True)
    per_date = Counter(ivs[i]["date"] for i, _, _ in rs)
    print("starts per date: " + ", ".join(f"{d} {n}{'' if n >= MIN_SCORED else ' (not scored)'}"
                                          for d, n in sorted(per_date.items())))
    print(f"intervals {len(ivs)}, starts {len(rs)}, dates {len(per_date)}, scored dates "
          f"{sum(n >= MIN_SCORED for n in per_date.values())}")
    clusters = {(ivs[i]["tag"], ivs[i]["cl"]) for i, _, _ in rl}
    single = sum(len(R) == 1 for _, R, _ in rl)
    print(f"same-cluster risk sets: {len(clusters)} activity clusters with starts; {single} starts alone in "
          f"their risk set")
    if gate_only:
        return

    D = rows(cu, ivs, rs, tags)
    for (_, X, _), (i, R, e) in zip(D, rs):          # z is T-465's cue at every risk row
        T = tags[ivs[i]["tag"]]
        for x, j in zip(X, R):
            assert x[9] == oc.covariates(ivs[j]["E"] + e, T.ends, T.own)[0]
    Dl = rows(cu, ivs, rl, tags)
    cohort = [cohort_of[ivs[i]["tag"]] for i, _, _ in rs]
    lp, lpl = lodo(oc, D), lodo(oc, Dl)
    res = {}
    for a, b in (("K", "B"), ("K", "W"), ("W", "B")):
        s, sl = summary(gains(lp, a, b)), summary(gains(lpl, a, b))
        res[(a, b)] = (s, sl)
        show(f"{a} over {b}, tag risk sets", s)
        show(f"{a} over {b}, same-cluster risk sets", sl)
        for name in ("S19A", "S04"):
            g = [v for v, c in zip(gains(lp, a, b), cohort) if c == name]
            print(f"   {name} starts only: pooled {sum(v for _, v in g) / len(g):.6f}")
    s, sl = res[("K", "B")]
    print(f"PRIMARY (bands over base): {decide(s, sl['pooled'])}")
    s, sl = res[("K", "W")]
    print(f"SECONDARY (bands over window): {decide(s, sl['pooled'])}")
    print("-- transfer (tag risk sets), reported")
    for a, b in (("K", "B"), ("K", "W")):
        print(f"   {a} over {b}: fit S19A, score S04 {transfer(oc, D, cohort, 'S19A', 'S04', a, b):.6f}; "
              f"fit S04, score S19A {transfer(oc, D, cohort, 'S04', 'S19A', a, b):.6f}")


def self_test(cu, oc):
    C = [("d", [(0.5,), (0.0,)], [3, 1], (0.5,))]           # 4 rows, predictor 0.5 on three of them
    assert abs(logp([("d", [(0.0,)], [4], (0.0,))], [1.0])[0][1] + math.log(4)) < 1e-12
    lp = {"B": logp(C, [0.3]), "K": logp(C, [0.3])}
    assert gains(lp, "K", "B")[0][1] == 0
    for kind in ("null", "postpone"):
        rows_, dates = cu.world(oc, kind, 7)
        ivs, _, ctx = oc.build(rows_, dates, set(), censor_flags=True)
        own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
        D = rows(cu, ivs, oc.risk_sets(ivs), cu.tags_from(oc, ctx, own))
        g = summary(gains(lodo(oc, D), "K", "B"))["pooled"]
        print(f"synthetic {kind} world: {len(ivs)} intervals, K-over-B leave-one-date-out gain {g:.6f} nats/start")
        assert (g > 0) if kind == "postpone" else (g < 0.005), g
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    cu, m, oc = load(args.data_dir)
    if args.test:
        return self_test(cu, oc)
    run(cu, m, oc, args.data_dir, args.gate)


if __name__ == "__main__":
    main()

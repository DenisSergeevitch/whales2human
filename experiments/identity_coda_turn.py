"""Partner's 1+1+3 coda -> shallow listener's 30 s heading change, on clock-aligned two-tag pairs.

Plan: experiments/identity-coda-turn/plan.md (committed before any heading was computed).

Usage (from the repository root):
  python3 -I experiments/identity_coda_turn.py RETAG_CSV S06_DIR [--quick]

RETAG_CSV is S19A dswp-2014-2016-retagged-maor-2025.csv, S06_DIR holds the prh10 files.
Both are checked against experiments/inputs.sha256.
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I drops the script directory
import unanswered_turn as U  # noqa: E402  (pairs, offsets, loaders and helpers, unchanged)

SEED = 20261223
COVS = ["priorL", "depthL", "vspeedL", "rollL", "pitchL", "dynL", "ownL60", "heardL60",
        "depthC", "vspeedC", "turnC", "ownC60", "ddepth", "tod_sin", "tod_cos"]


def load_types(path):
    types = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            types[(r["Tag"], round(float(r["TsTo"]), 4))] = (r["guy_coda_type"], float(r["Duration"]))
    return types


def heading_ok(h, t0, t1):
    return U.pitch_ok(h, t0, t1)


def build(codas, tagon, prh, offsets, types, horizon=30.0, gate=20.0, lag=0.0,
          long_only=False, heard_only=False, stats=None):
    st = stats if stats is not None else Counter()
    out = []
    for a, b, _, date in U.PAIRS:
        off = offsets[(a, b)]
        for C, L, shift in ((a, b, off), (b, a, -off)):  # t_L = t_C + shift
            cC, cL, hC, hL = codas[C], codas[L], prh[C], prh[L]
            spanC = (cC[0]["start"] + shift, cC[-1]["start"] + shift)
            spanL = (cL[0]["start"], cL[-1]["start"])
            ownL = [d for d in cL if d["focal"]]
            s19 = "sw" + C.split("_")[1]
            for c in cC:
                if not c["focal"]:
                    continue
                st["partner codas"] += 1
                s = c["start"] + shift
                e = c["end"] + shift
                t = e + lag
                if any(U.same_call(c, d) and abs(d["start"] - s) <= 2 for d in ownL):
                    st["x credited to both wearers"] += 1
                    continue
                ty, dur = types[(s19, round(c["start"], 4))]
                cue = int(ty == "1+1+3")
                if long_only and cue and dur < 1.075:
                    st["x short 1+1+3 (long-only)"] += 1
                    continue
                if heard_only and not any(U.same_call(c, d) and abs(d["start"] - s) <= 2
                                          for d in cL if not d["focal"]):
                    st["x not logged on listener tag"] += 1
                    continue
                tC = t - shift  # same moment on C's clock
                sC = s - shift
                if not (s - 60 >= 0 and U.idx(t + horizon) < len(hL["p"]) and
                        sC - 60 >= 0 and U.idx(tC + horizon) < len(hC["p"])):
                    st["x outside prh record"] += 1
                    continue
                if not (spanL[0] <= s and t + horizon <= spanL[1] and
                        spanC[0] <= s and t + horizon <= spanC[1]):
                    st["x outside annotated stretch of a tag"] += 1
                    continue
                if gate is not None and (U.depth(hL, s) > gate or U.depth(hL, t) > gate):
                    st["x listener deeper than gate"] += 1
                    continue
                y = U.turn(hL, t, t + horizon)
                prior = U.turn(hL, t - 30, t)
                turnC = U.turn(hC, tC - 30, tC)
                if y is None or prior is None or turnC is None:
                    st["x heading undefined (|pitch| > 70)"] += 1
                    continue
                st["used"] += 1
                hr = U.clock_hour(tagon[L], t)
                out.append(dict(
                    date=date, L=L, C=C, type=ty, cue=cue, y=y,
                    tA=(t if L == a else t - shift),  # moment on the pair's first-tag clock
                    placebo=U.turn(hL, s - 30, s), placebo_prior=U.turn(hL, s - 60, s - 30),
                    priorL=prior, depthL=U.depth(hL, t), vspeedL=(U.depth(hL, t) - U.depth(hL, t - 10)) / 10,
                    rollL=U.mean_abs(hL["roll"], t - 10, t), pitchL=U.mean_abs(hL["pitch"], t - 10, t),
                    dynL=U.mean_abs(hL["dyn"], t - 10, t, deg=False),
                    ownL60=U.count_in(cL, s - 60, s, True), heardL60=U.count_in(cL, s - 60, s, False),
                    depthC=U.depth(hC, tC), vspeedC=(U.depth(hC, tC) - U.depth(hC, tC - 10)) / 10,
                    turnC=turnC, ownC60=U.count_in(cC, sC - 60, sC, True),
                    ddepth=abs(U.depth(hC, tC) - U.depth(hL, t)),
                    tod_sin=math.sin(2 * math.pi * hr / 24), tod_cos=math.cos(2 * math.pi * hr / 24)))
    out.sort(key=lambda r: (r["date"], r["tA"]))
    ep, last = -1, None
    for r in out:
        if last is None or r["date"] != last[0] or r["tA"] - last[1] > 120:
            ep += 1
        r["episode"] = ep
        last = (r["date"], r["tA"])
    return out


def design(rows, cue=True, fe=True, placebo=False):
    dates = sorted({r["date"] for r in rows})
    X = []
    for r in rows:
        x = [1.0] + [r["placebo_prior"] if (placebo and k == "priorL") else r[k] for k in COVS]
        if fe:
            x += [float(r["date"] == d) for d in dates[1:]]
        if cue:
            x.append(float(r["cue"]))
        X.append(x)
    return np.array(X)


def coef(rows, placebo=False, fe=True):
    use = [r for r in rows if not placebo or (r["placebo"] is not None and r["placebo_prior"] is not None)]
    if len(use) < len(COVS) + 6 or len({r["cue"] for r in use}) < 2:
        return math.nan
    X = design(use, fe=fe, placebo=placebo)
    y = np.array([r["placebo"] if placebo else r["y"] for r in use])
    return float(np.linalg.lstsq(X, y, rcond=None)[0][-1])


def bootstrap(rows, reps, seed=SEED):
    rng = np.random.default_rng(seed)
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["date"]][r["episode"]].append(r)
    F, P = [], []
    for _ in range(reps):
        sample = []
        for date, eps in by.items():
            keys = list(eps)
            for k in rng.choice(len(keys), len(keys), replace=True):
                sample += eps[keys[k]]
        F.append(coef(sample))
        P.append(coef(sample, placebo=True))
    F, P = np.array(F), np.array(P)
    ci = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    return ci(F), ci(F - P), ci(P)


def lodo(rows):
    res = {}
    for d in sorted({r["date"] for r in rows}):
        tr = [r for r in rows if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        if not tr or len({r["cue"] for r in tr}) < 2:
            continue
        ytr = np.array([r["y"] for r in tr])
        yte = np.array([r["y"] for r in te])
        out = []
        for cue in (False, True):
            beta = np.linalg.lstsq(design(tr, cue=cue, fe=False), ytr, rcond=None)[0]
            out.append(float(np.sum((design(te, cue=cue, fe=False) @ beta - yte) ** 2)))
        res[d] = (len(te), out[0], out[1])
    return res


def counts(rows):
    n1 = sum(r["cue"] for r in rows)
    e1 = len({r["episode"] for r in rows if r["cue"]})
    e0 = len({r["episode"] for r in rows if not r["cue"]})
    return n1, len(rows) - n1, e1, e0


def summary(rows, label, reps):
    n1, n0, e1, e0 = counts(rows)
    F = coef(rows)
    P = coef(rows, placebo=True)
    if math.isnan(F):
        print(f"{label}: n {len(rows)} (1+1+3 {n1}, other {n0}); F not estimable")
        return F, (math.nan, math.nan), math.nan, (math.nan, math.nan)
    (fl, fh), (dl, dh), (pl, ph) = bootstrap(rows, reps)
    print(f"{label}: n {len(rows)} (1+1+3 {n1} in {e1} episodes, other {n0} in {e0}); "
          f"F {F:+.2f} deg [{fl:+.2f}, {fh:+.2f}]; P {P:+.2f} [{pl:+.2f}, {ph:+.2f}]; "
          f"D {F - P:+.2f} [{dl:+.2f}, {dh:+.2f}]")
    return F, (fl, fh), F - P, (dl, dh)


def main():
    retag, s06 = sys.argv[1], sys.argv[2]
    quick = "--quick" in sys.argv
    print("S19A sha256", U.check_hash(retag)[:12])
    tags = {t for a, b, _, _ in U.PAIRS for t in (a, b)}
    codas, tagon = U.load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    types = load_types(retag)
    prh = {t: U.load_prh(s06, t) for t in sorted(tags)}
    print("prh files: hashes OK for", len(prh), "tags")
    offsets = {}
    for a, b, pub, date in U.PAIRS:
        est, n = U.estimate_offset(codas[a], codas[b], pub)
        print(f"offset {a}->{b} ({date}): estimated {est:+.3f} s from {n} shared codas, published {pub:+.3f}")
        assert abs(est - pub) <= 1.0
        offsets[(a, b)] = est

    stats = Counter()
    rows = build(codas, tagon, prh, offsets, types, stats=stats)
    print("\nEligibility (planned rule):")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print("\nMoments by date and listener (1+1+3 / other; episodes):")
    for d in sorted({r["date"] for r in rows}):
        for L in sorted({r["L"] for r in rows if r["date"] == d}):
            g = [r for r in rows if r["date"] == d and r["L"] == L]
            print(f"  {d} listener {L}: {sum(r['cue'] for r in g)} / {sum(1 - r['cue'] for r in g)}; "
                  f"episodes {len({r['episode'] for r in g})}")
    print("  other types:", dict(Counter(r["type"] for r in rows if not r["cue"])))

    n1, n0, e1, e0 = counts(rows)
    enough = n1 >= 20 and n0 >= 20 and e1 >= 6 and e0 >= 6
    print(f"\nMinimum sample (>=20 moments and >=6 episodes per class): "
          f"1+1+3 {n1} in {e1}, other {n0} in {e0} -> {'met' if enough else 'NOT met'}")

    reps = 200 if quick else 2000
    print("\nRaw mean heading change over 30 s (deg):")
    for u in (1, 0):
        g = [r["y"] for r in rows if r["cue"] == u]
        if g:
            print(f"  {'1+1+3' if u else 'other'}: {np.mean(g):.2f} (n {len(g)}), "
                  f"prior 30 s {np.mean([r['priorL'] for r in rows if r['cue'] == u]):.2f}")

    print("\nPRIMARY (horizon 30 s, depth gate 20 m, t = coda end):")
    F, Fci, D, Dci = summary(rows, "  all dates", reps)

    print("\nPer date (rival fitted within the date, no date effects):")
    pos, informative = 0, 0
    for d in sorted({r["date"] for r in rows}):
        g = [r for r in rows if r["date"] == d]
        a1 = sum(r["cue"] for r in g)
        f = coef(g, fe=False)
        inf = a1 >= 5 and len(g) - a1 >= 5 and not math.isnan(f)
        informative += inf
        pos += inf and f > 0
        print(f"  {d}: n {len(g)} (1+1+3 {a1}) F {f:+.2f}{'' if inf else '  (not informative)'}")
    print("\nLeaving out one date (with date effects):")
    for d in sorted({r["date"] for r in rows}):
        print(f"  without {d}: F {coef([r for r in rows if r['date'] != d]):+.2f}")
    print("\nHeld-out squared error, leave one date out (rival vs rival + cue):")
    res = lodo(rows)
    tot0 = sum(v[1] for v in res.values())
    tot1 = sum(v[2] for v in res.values())
    for d, (n, a0, a1) in res.items():
        print(f"  {d}: n {n} SSE {a0:.0f} -> {a1:.0f}")
    print(f"  pooled: {tot0:.0f} -> {tot1:.0f}")

    crit = dict(a=bool(F > 0 and Fci[0] > 0), b=bool(Dci[0] > 0), c=bool(tot1 < tot0),
                d=bool(informative >= 2 and pos == informative))
    opp = dict(a=bool(F < 0 and Fci[1] < 0), b=bool(Dci[1] < 0))
    print("\nPass rule:", crit, f"(positive informative dates {pos}/{informative})")
    if not enough:
        verdict = "INSUFFICIENT (minimum sample not met)"
    elif all(crit.values()):
        verdict = "FOUND (pattern beyond rival, expected direction)"
    elif all(opp.values()):
        verdict = "OPPOSITE-SIGN PATTERN (directional prediction failed; check not claimed)"
    else:
        verdict = "NOT SUPPORTED"
    print("VERDICT:", verdict)

    print("\nPlanned sensitivities (verdict unchanged by these):")
    sreps = 200 if quick else 500
    for label, kw in [("horizon 15 s", dict(horizon=15.0)), ("horizon 60 s", dict(horizon=60.0)),
                      ("depth gate 10 m", dict(gate=10.0)), ("no depth gate", dict(gate=None)),
                      ("t = coda end + 2 s", dict(lag=2.0)), ("long 1+1+3 only", dict(long_only=True)),
                      ("also logged on listener tag", dict(heard_only=True))]:
        g = build(codas, tagon, prh, offsets, types, **kw)
        summary(g, "  " + label, sreps)


if __name__ == "__main__":
    main()

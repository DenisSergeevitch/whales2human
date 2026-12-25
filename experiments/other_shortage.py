"""Usage: python3 -I experiments/other_shortage.py DATA_DIR [--gate | --marks | --test] [--procs N]

Do whales that do not carry the tag hold back after the tag wearer's coda ends? Implements other-shortage-plan.md on
the 2014-2016 tags (S19A) with #548's joint model, whose end-of-coda term c is the statistic here. DATA_DIR holds S19A/
and S01/ (checked by #548's SHA-256 list) and t548/join_cycle.py with join-cycle.sha256. #548's script is checked by
SHA-256 and imported unchanged. Standard library only.

--gate prints the anchors and the primary cohort's counts, --marks runs the plan's row 6 (codas missing on a partner's
tag), --test runs the self-tests, and no flag prints the gate and then scores. Nothing is written.
"""

import argparse
import bisect
import hashlib
import importlib.util
import math
import multiprocessing
import random
import statistics
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

JOIN_CYCLE = ("t548/join_cycle.py", "4b59f0fab5757015fc63aab33c7fead3395b527a38f4bd8571b0a6b0cfbaef18")
C = 1  # position of the end cue c in #548's covariates (z, c, w, o, q)
WITHOUT_C = (0, 2, 3, 4)
LATE = 4  # the first 1/LATE s after an end is left out in the (0.25, 2] s row
MIN_STARTS, MIN_E_OWN = 100, 30
ANCHORS = (  # #548's README at ac71332f: cohort, stratum, silences, starts, O, E_own, coefficients or joining HR
    ("all", "tag", 1774, 1617, 275, "156.3488", ("0.711644", "-0.419522", "-0.097600", "-0.065570", "0.296140")),
    ("all", "voice", 1774, 1617, 275, "183.5428", ("1.9233", "1.0288", "3.5954")),
    ("without near", "voice", 1156, 1003, 139, "113.5446", ("1.3766", "0.8249", "2.2971")),
)
PAIRS = (("sw119a", "sw119b"), ("sw090a", "sw090b"), ("sw091a", "sw091b"), ("sw133a", "sw133b"))
SAME_GAP, FOUND, EDGE, AFTER = 0.001, 0.05, 30.0, 2.0  # seconds: gap match, start match, annotated-time margin, cue


def parent(data):
    path = data / JOIN_CYCLE[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != JOIN_CYCLE[1]:
        raise SystemExit(f"SHA-256 mismatch for {JOIN_CYCLE[0]}")
    spec = importlib.util.spec_from_file_location("join_cycle", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- cohorts and designs


def cohorts(jc, rows, flagged):
    """{name: rows}, with non-wearer codas outside a cohort made neither listener nor cue (#548's without())."""
    kind = jc.ipi_classes(rows, jc.signatures(rows, flagged))

    def keep(*names):
        return jc.without(rows, {line for line, k in kind.items() if k not in names})

    return {
        "all": rows,
        "without near": keep("far", "no IPI", "no signature"),
        "far": keep("far"),
        "near": keep("near"),
    }


def twins(jc, rows, tdate):
    """Lines of codas with the same gaps on two tags of one date, whatever their labels."""
    by_date = defaultdict(list)
    for r in rows:
        if tdate.get(r["tag"]):
            by_date[tdate[r["tag"]]].append(r)
    return {
        r["line"]
        for group in by_date.values()
        for a, b in combinations(group, 2)
        if a["tag"] != b["tag"] and jc.same_gaps(a, b)
        for r in (a, b)
    }


def cut(ivs, rows):
    """End, censored, every silence at the first non-wearer coda outside the cohort that starts strictly inside it."""
    out = defaultdict(list)
    for r in rows:
        if r["focal"] == -1:
            out[r["tag"]].append(r["start"])
    for v in out.values():
        v.sort()
    for v in ivs:
        s = out[v["tag"]]
        k = bisect.bisect_right(s, v["E"])
        if k < len(s) and s[k] < v["E"] + v["L"]:
            v.update(L=s[k] - v["E"], event=False, target=None)


def prepare(jc, rows, tdate, flagged, stratum="voice", own=False, cutting=False, late=False):
    """#548's silences, risk sets and design. late replaces the end cue's window (0, 2] s by (0.25, 2] s."""
    ivs, why, ctx, _ = jc.build(rows, tdate, flagged)
    if cutting:
        cut(ivs, rows)
    risk = jc.risk_sets(ivs, stratum)
    wearer = {t: jc.wearer_index(c["group"], flagged) for t, c in ctx.items()}
    others = {t: jc.other_index(c["group"], flagged) for t, c in ctx.items()}
    D = jc.design(ivs, risk, wearer, others, own=own)
    if late:
        D = [
            late_row(jc, d, [(ivs[j], ivs[j]["E"] + e) for j in at], ivs[i], wearer, others, e)
            for d, (i, at, e) in zip(D, risk, strict=True)
        ]
    return {"ivs": ivs, "why": why, "ctx": ctx, "risk": risk, "others": others, "D": D}


def late_row(jc, d, times, event, wearer, others, e):
    def row(v, t):
        won, wen = wearer[v["tag"]]
        x = jc.covariates(t, v["voice"], won, wen, *others[v["tag"]])
        return (x[0], int(jc.count_in(wen, t - jc.END_WIN, t - jc.U // LATE) > 0), *x[2:])

    return d[0], Counter(row(v, t) for v, t in times), row(event, event["E"] + e)


# ---------------------------------------------------------------- the end cue's estimates


def observed(D, k=C):
    return sum(event[k] for _, _, event in D)


def e_own(D, k=C):
    return sum(sum(n * x[k] for x, n in at.items()) / sum(at.values()) for _, at, _ in D)


def estimate(jc, D, which, k=C):
    """(beta, SE, {date: beta without it}) of covariate k, with #548's delete-one-date jackknife."""
    dates = sorted({d for d, _, _ in D})
    left = {d: jc.fit([x for x in D if x[0] != d], which)[k] for d in dates}
    mean = sum(left.values()) / len(dates)
    se = math.sqrt((len(dates) - 1) / len(dates) * sum((b - mean) ** 2 for b in left.values()))
    return jc.fit(D, which)[k], se, left


def limits(beta, se):
    return math.exp(beta), math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se)


_JOB = {}


def rotated(shift):
    """The end cue's coefficient with the wearer's codas rotated inside each cluster."""
    jc, p, flagged = _JOB["jc"], _JOB["p"], _JOB["flagged"]
    wearer = {t: jc.wearer_index(c["group"], flagged, shift[t]) for t, c in p["ctx"].items()}
    return jc.fit(jc.design(p["ivs"], p["risk"], wearer, p["others"]), jc.FULL)[C]


def rotations(jc, p, flagged, procs):
    _JOB.update(jc=jc, p=p, flagged=flagged)
    shifts = jc.rotation_shifts(p["ctx"], jc.ROTATIONS)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        return pool.map(rotated, shifts, chunksize=4)


def verdict(starts, expected, beta, p_lower, interval, gain, without_main):
    hr, lo, hi = interval
    if starts < MIN_STARTS or expected < MIN_E_OWN:
        return "evidence gap"
    if beta < 0 and p_lower <= 0.05 and hi < 1 and gain > 0 and without_main < 0:
        return "supported"
    if hr >= 0.90 and lo > 0.70:
        return "no shortage"
    return "inconclusive"


# ---------------------------------------------------------------- gate and score


def gate(jc, sets, tdate, flagged):
    print("== Anchors: #548 recorded against recomputed")
    ok = True
    for cohort, stratum, silences, starts, o, e, values in ANCHORS:
        p = prepare(jc, sets[cohort], tdate, flagged, stratum)
        beta = jc.fit(p["D"], jc.FULL)
        got = beta if len(values) == 5 else limits(beta[0], estimate(jc, p["D"], jc.FULL, 0)[1])
        shown = tuple(f"{x:.{len(v.split('.')[1])}f}" for x, v in zip(got, values, strict=True))
        counts = (len(p["ivs"]), len(p["D"]), observed(p["D"], 0), f"{e_own(p['D'], 0):.4f}")
        same = counts == (silences, starts, o, e) and shown == values
        ok = ok and same
        print(
            f"  {cohort}, one baseline per {stratum}: silences {counts[0]}, starts {counts[1]}, joining cue O "
            f"{counts[2]}, E_own {counts[3]}; {', '.join(shown)}: {'pass' if same else 'FAIL'}"
        )
    p = prepare(jc, sets["far"], tdate, flagged)
    print(
        f"== Primary cohort (far codas, one baseline per voice): silences {len(p['ivs'])}, starts {len(p['D'])}, voices "
        f"{len({v['voice'] for v in p['ivs']})}, starts alone in their risk set "
        f"{sum(len(at) == 1 for _, at, _ in p['risk'])}"
    )
    print("  non-wearer codas: " + ", ".join(f"{k} {n}" for k, n in sorted(p["why"].items())))
    print("  starts by date: " + ", ".join(f"{d} {n}" for d, n in sorted(Counter(d for d, _, _ in p["D"]).items())))
    print(f"GATE: {'pass' if ok else 'failed instrument'}")
    return ok, p


def show(jc, name, D, which):
    beta, se, _ = estimate(jc, D, which)
    hr, lo, hi = limits(beta, se)
    print(
        f"  {name}: starts {len(D)}, O {observed(D)}, E_own {e_own(D):.6f} (O/E_own {observed(D) / e_own(D):.6f}); "
        f"c {beta:.6f}, HR {hr:.6f} (date jackknife {lo:.6f} to {hi:.6f})"
    )


def score(jc, rows, sets, tdate, flagged, p, procs):
    D = p["D"]
    print("== Primary: the end cue c after the wearer's coda")
    show(jc, "far codas, one baseline per voice", D, jc.FULL)
    print("  full fit (z, c, w, o, q): " + ", ".join(f"{b:.6f}" for b in jc.fit(D, jc.FULL)))
    beta, se, left = estimate(jc, D, jc.FULL)
    gain, per = jc.heldout(D, jc.FULL, WITHOUT_C)
    scored = [g for n, g in per.values() if n >= 10]
    print(
        f"  held-out gain of c {gain:.6f} nats per start, positive on {sum(g > 0 for g in scored)} of {len(scored)} dates: "
        + ", ".join(f"{d} {g:.6f} ({n})" for d, (n, g) in per.items())
    )
    main_date = Counter(d for d, _, _ in D).most_common(1)[0][0]
    print(f"  without {main_date}: c {left[main_date]:.6f} (HR {math.exp(left[main_date]):.6f})")
    null = rotations(jc, p, flagged, procs)
    p_lower = (1 + sum(b <= beta for b in null)) / (1 + len(null))
    print(f"  rotations {len(null)}: median c {statistics.median(null):.6f}, p_lower {p_lower:.4f}")
    result = verdict(len(D), e_own(D), beta, p_lower, limits(beta, se), gain, left[main_date])
    print(f"VERDICT: {result}")

    print("== Reported, never in the verdict")
    for name in ("all", "near"):
        show(jc, f"1. {name} labelled codas", prepare(jc, sets[name], tdate, flagged)["D"], jc.FULL)
    far = sets["far"]
    show(jc, "2. end cue window (0.25, 2] s", prepare(jc, far, tdate, flagged, late=True)["D"], jc.FULL)
    show(jc, "3. with the voice's own recent rate", prepare(jc, far, tdate, flagged, own=True)["D"], jc.FULL_R)
    show(
        jc, "4. codas outside the cohort end the silence", prepare(jc, far, tdate, flagged, cutting=True)["D"], jc.FULL
    )
    both = flagged | twins(jc, rows, tdate)
    show(jc, f"5. stricter duplicate rule ({len(both)} codas)", prepare(jc, far, tdate, both)["D"], jc.FULL)


# ---------------------------------------------------------------- row 6: codas missing on the wearer's tag


def seconds(jc, ticks):
    return float(F(ticks, jc.U))


def clock(jc, a, b):
    """(offset, drift) of tag b's clock against tag a's, from codas with the same clicks and gaps."""
    pairs = [
        (seconds(jc, x["start"]), seconds(jc, y["start"] - x["start"]))
        for x in a
        for y in b
        if x["n"] == y["n"] >= 4
        and x["complete"]
        and y["complete"]
        and all(abs(p - q) < SAME_GAP * jc.U for p, q in zip(x["gaps"], y["gaps"], strict=True))
    ]
    n = Counter(round(o) for _, o in pairs)
    best = max(n, key=lambda k: n[k - 1] + n[k] + n[k + 1])
    pairs = [(t, o) for t, o in pairs if abs(o - best) <= 1.5]
    slopes = [(o2 - o1) / (t2 - t1) for i, (t1, o1) in enumerate(pairs) for t2, o2 in pairs[i + 1 :] if t2 - t1 > 60]
    drift = statistics.median(slopes)
    return statistics.median(o - drift * t for t, o in pairs), drift


def marks(jc, rows):
    """For each coda known from the partner tag that is not the wearer's: is it marked on the wearer's tag?"""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    total = Counter()
    for a, b in PAIRS:
        offset, drift = clock(jc, by_tag[a], by_tag[b])
        for source, tag in ((b, a), (a, b)):
            here = sorted((seconds(jc, r["start"]), seconds(jc, r["last"]), r["focal"]) for r in by_tag[tag])
            if not any(who == 1 for _, _, who in here):
                continue
            starts = [s for s, _, _ in here]
            on = [(seconds(jc, s) - EDGE, seconds(jc, e) + EDGE) for s, e, _ in jc.clusters(by_tag[tag])]
            n = Counter()
            for r in by_tag[source]:
                t = seconds(jc, r["start"])
                at = t + offset + drift * t if source == a else (t - offset) / (1 + drift)
                if not any(lo <= at <= hi for lo, hi in on):
                    continue
                k = bisect.bisect_left(starts, at)
                near = min((j for j in (k - 1, k) if 0 <= j < len(starts)), key=lambda j: abs(starts[j] - at))
                found = abs(starts[near] - at) <= FOUND
                if found and here[near][2] == 1:
                    continue  # the wearer's own coda
                close = any(s <= at <= e + AFTER for s, e, who in here if who == 1)
                n[close, found] += 1
            total += n
            print(
                f"  {source} codas not the wearer's on {tag}: marked there {n[True, True]} of "
                f"{n[True, True] + n[True, False]} during or within 2 s after the wearer's coda, {n[False, True]} of "
                f"{n[False, True] + n[False, False]} otherwise"
            )
    for close, name in ((True, "during or within 2 s after the wearer's coda"), (False, "otherwise")):
        f, m = total[close, True], total[close, False]
        print(f"all pairs, {name}: {f} of {f + m} ({f / (f + m):.3f})")


# ---------------------------------------------------------------- self-tests


def self_test(jc):
    ok = (200, 40.0)
    good = (*ok, -0.4, 0.01, (0.67, 0.50, 0.90), 0.01, -0.3)
    assert verdict(*good) == "supported"
    for change in ((2, 0.1), (3, 0.06), (4, (0.67, 0.44, 1.02)), (5, -0.01), (6, 0.1)):
        bad = list(good)
        bad[change[0]] = change[1]
        assert verdict(*bad) != "supported", change
    assert verdict(*ok, -0.05, 0.3, (0.95, 0.75, 1.2), -0.001, 0.0) == "no shortage"
    assert verdict(*ok, -0.05, 0.3, (0.95, 0.70, 1.2), -0.001, 0.0) == "inconclusive"
    assert verdict(99, 40.0, *good[2:]) == verdict(200, 29.9, *good[2:]) == "evidence gap"

    # A voice on its own clock beside a wearer: ignoring it gives HR near 1, holding back for 2 s after its codas a
    # clear shortage, and wearer codas credited to the voice fake one.
    def world(mode, seed):
        rng = random.Random(seed)
        rows, line, day = [], 0, "2030-01-01"

        def add(t, focal):
            nonlocal line
            line += 1
            rows.append(jc.make_row(line, "s", 3, ["0.2", "0.2"], round(t * 1000) * (jc.U // 1000), focal, day))

        wearer, t = [], 0.0
        while t < 4000:
            t += 2.5 + rng.expovariate(0.5)
            wearer.append(t)
        for w in wearer:
            add(w, 0 if mode == "credited" and rng.random() < 0.3 else 1)
        t = 1.0
        while t < 4000:
            t += 0.8 + rng.expovariate(0.4)
            while mode == "holds back" and any(0 <= t - (w + 0.4) <= 2 for w in wearer):
                t += 0.5
            add(t, 0)
            t += 0.4
        return rows

    got = {}
    for mode in ("ignores", "holds back", "credited"):
        betas = [
            jc.fit(prepare(jc, world(mode, s), {"s": "2030-01-01"}, set())["D"], jc.FULL)[C]
            for s in range(20261222, 20261226)
        ]
        got[mode] = math.exp(sum(betas) / len(betas))
        print(f"synthetic voice, {mode}: HR {got[mode]:.3f}")
    assert 0.85 < got["ignores"] < 1.15 and got["holds back"] < 0.3 and got["credited"] < 0.8
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=4)
    mode = ap.add_mutually_exclusive_group()
    for name in ("--gate", "--marks", "--test"):
        mode.add_argument(name, action="store_true")
    args = ap.parse_args()
    jc = parent(args.data)
    if args.test:
        self_test(jc)
        return
    rows = jc.load(args.data, jc.manifest())
    if args.marks:
        marks(jc, rows)
        return
    tdate = jc.tag_dates(rows)
    flagged = jc.flag_duplicates(rows, tdate)
    sets = cohorts(jc, rows, flagged)
    ok, primary = gate(jc, sets, tdate, flagged)
    if ok and not args.gate:
        score(jc, rows, sets, tdate, flagged, primary, args.procs)


if __name__ == "__main__":
    main()

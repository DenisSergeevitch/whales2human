"""POST HOC corrections for third-voice-turn, 26 December 2026, after the independent review.

Nothing here decides the verdict. The plan, the scorer and its output stay as they were. This program
imports the frozen scorer (third_voice_turn.py) and changes one input at a time:
  1. the 430 heard codas that the 2 ms rule finds on the listener's tag only: how many have a row at the
     same moment on the partner's tag, against the same count with the clock shifted;
  2. how many different codas stand behind the 90 and 50 moments;
  3. the clock hour: TagOnTime of 078a, 090b, 091a and 091b is one hour early (theories/current/dive-order.md),
     so the score is repeated with the hour added;
  4. the caller class by time of onset instead of by equal intervals;
  5. the rival without the cue in its counts, and a placebo whose covariates end before its window;
  6. moments with a coda of the other class inside their own outcome window;
  7. how large an added turn would have had to be to pass (a), (b) and (c);
  8. the other same-day tag pairs of S19A and the codas credited to both wearers.
Points 3 and 4 are repeated with the code of the separate recount. Only counts, coefficients and clock
offsets are printed, no coda or click times.

Usage: python3 -I experiments/third_voice_turn_corrected.py RETAG_CSV S06_DIR --out FILE
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import third_voice_turn as S  # noqa: E402  (frozen scorer)
import third_voice_turn_posthoc as Q  # noqa: E402  (separate recount code)

ONSET = 0.10        # s, on the pair clock; every pair matched by the 2 ms rule lies closer (part 1)
SHIFTS = (-37, -23, -11, -7, 7, 11, 23, 37)
HOUR = {"sw15_078a", "sw15_090b", "sw15_091a", "sw15_091b"}
REPS = 2000
OUT = []


def say(s=""):
    print(s)
    OUT.append(s)


# ---------------------------------------------------------------- helpers
def near(d, cA, shift, tol=ONSET):
    return [x for x in cA if abs(x["start"] - (d["start"] + shift)) <= tol]


def by_onset(tol):
    def rule(d, cA, shift):
        m = near(d, cA, shift, tol)
        return "partner" if any(x["focal"] for x in m) else "third" if m else "single"
    return rule


def views(offsets):
    for a, b, _, date in S.PAIRS:
        yield date, a, b, offsets[(a, b)]
        yield date, b, a, -offsets[(a, b)]


def add_hour(tagon):
    out = dict(tagon)
    for t in HOUR:
        h, m, s = tagon[t].split(":")
        out[t] = f"{int(h) + 1}:{m}:{s}"
    return out


def seconds(clock):
    return sum(int(v) * w for v, w in zip(clock.split(":"), (3600, 60, 1)))


def attach(rows, codas, offsets):
    """Give every moment its coda, its partner tag and the clock shift to it."""
    side = {B: (A, shift) for _, B, A, shift in views(offsets)}
    for r in rows:
        r["A"], r["shift"] = side[r["B"]]
        first = any(r["B"] == a for a, _, _, _ in S.PAIRS)
        t = r["tA"] if first else r["tA"] - r["shift"]
        hit = [c for c in codas[r["B"]] if not c["focal"] and abs(c["end"] - t) < 1e-6]
        assert len(hit) == 1, "moment without exactly one coda"
        r["coda"] = hit[0]
    return rows


def fit(rows, placebo=False, group="date", covs=S.COVS, cue=True):
    """The scorer's regression, with the fixed effects and the covariates as arguments."""
    use = [r for r in rows if not placebo or (r["placebo"] is not None and r["placebo_prior"] is not None)]
    if len(use) < len(S.COVS) + 6 or len({r["third"] for r in use}) < 2:
        return np.nan
    levels = sorted({r[group] for r in use}) if group else []
    X = np.array([[1.0] + [r["placebo_prior"] if placebo and k == "prior_turn" else r[k] for k in covs] +
                  [float(r[group] == v) for v in levels[1:]] + ([float(r["third"])] if cue else []) for r in use])
    y = np.array([r["placebo"] if placebo else r["y"] for r in use])
    return float(np.linalg.lstsq(X, y, rcond=None)[0][-1])


def boot(rows, reps=REPS, before=None, **kw):
    """The scorer's episode bootstrap (same seed, same draws). `before`: the same moments with other
    covariates for the placebo (None entries are left out of the placebo only)."""
    rng = np.random.default_rng(S.SEED)
    by = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rows):
        by[r["date"]][r["episode"]].append(i)
    F, P = [], []
    for _ in range(reps):
        pick = []
        for eps in by.values():
            keys = list(eps)
            for k in rng.choice(len(keys), len(keys), replace=True):
                pick += eps[keys[k]]
        F.append(fit([rows[i] for i in pick], **kw))
        P.append(fit([(before or rows)[i] for i in pick if (before or rows)[i] is not None], placebo=True, **kw))
    F, P = np.array(F), np.array(P)
    q = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    return q(F), q(P), q(F - P), int(np.isnan(F - P).sum())


def heldout(rows):
    res = S.lodo(rows)
    n = sum(v[0] for v in res.values())
    return sum(v[0] * v[1] for v in res.values()) / n, sum(v[0] * v[2] for v in res.values()) / n


def per_date(rows):
    out = {}
    for d in sorted({r["date"] for r in rows}):
        g = [r for r in rows if r["date"] == d]
        nt = sum(r["third"] for r in g)
        f = S.coef(g, fe=False)
        out[d] = (len(g), nt, f, nt >= 5 and len(g) - nt >= 1 and not np.isnan(f))
    return out


def score(rows, label, reps=REPS, before=None, full=True, **kw):
    F, P = fit(rows, **kw), fit([r for r in before or rows if r is not None], placebo=True, **kw)
    f, p, d, lost = boot(rows, reps, before, **kw)
    nt = sum(r["third"] for r in rows)
    say(f"  {label}: n {len(rows)} ({nt} third, {len(rows) - nt} partner), episodes {len({r['episode'] for r in rows})}")
    say(f"    F {F:+.2f} [{f[0]:+.2f}, {f[1]:+.2f}]  P {P:+.2f} [{p[0]:+.2f}, {p[1]:+.2f}]  "
        f"D {F - P:+.2f} [{d[0]:+.2f}, {d[1]:+.2f}]  resamples lost {lost} of {reps}")
    if full:
        e0, e1 = heldout(rows)
        dates = per_date(rows)
        pos = sum(ok and v > 0 for _, _, v, ok in dates.values())
        say(f"    held-out error {e0:.2f} -> {e1:.2f} (variance of the outcome {np.var([r['y'] for r in rows]):.0f}); by date left out " +
            ", ".join(f"{k} {a:.0f} -> {b:.0f}" for k, (_, a, b) in S.lodo(rows).items()))
        say("    F per date " +
            ", ".join(f"{k} {v:+.2f} ({nt} third of {n})" if ok else f"{k} not counted ({nt} third of {n})"
                      for k, (n, nt, v, ok) in dates.items()))
        crit = dict(a=F > 0 and f[0] > 0, b=d[0] > 0, c=e1 < e0, d=pos >= 3)
        say("    planned criteria on this input: " + ", ".join(f"({k}) {'met' if v else 'not met'}" for k, v in crit.items()))
    return F, f, d


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    out = args[args.index("--out") + 1]
    retag, s06dir = args[0], args[1]
    S.check_hash(retag)
    tags = {t for a, b, _, _ in S.PAIRS for t in (a, b)}
    codas, tagon = S.load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    prh = {t: S.load_prh(s06dir, t) for t in sorted(tags)}
    offsets = {(a, b): S.estimate_offset(codas[a], codas[b])[0] for a, b, _, _ in S.PAIRS}
    say("POST HOC, 26 December 2026, after the independent review. Nothing here decides the verdict.")
    say("Input hashes checked against inputs.sha256 for the coda table and 8 tag records.")
    frozen_rule = S.classify

    def moments(hours=tagon, rule=frozen_rule, **kw):
        S.classify = rule
        try:
            return attach(S.build(codas, hours, prh, offsets, stats=Counter(), **kw), codas, offsets)
        finally:
            S.classify = frozen_rule

    base = moments()
    fixed = add_hour(tagon)
    f, p, d, _ = boot(base)
    same = (S.coef(base), S.coef(base, placebo=True)) + S.bootstrap(base, REPS)
    assert np.allclose([fit(base), fit(base, placebo=True), *f, *d, *p], [same[0], same[1], *same[2], *same[3], *same[4]])
    say("The regression and bootstrap used below give the frozen scorer's F, P and intervals on its own input: True")

    # 1 ------------------------------------------------------------
    say("\n1. The heard codas without a copy under the 2 ms rule (called 'listener tag only' before)")
    single, gap = [], 0.0
    for date, B, A, sh in views(offsets):
        for c in codas[B]:
            if c["focal"]:
                continue
            if frozen_rule(c, codas[A], sh) == "single":
                single.append((date, B, A, sh, c))
            else:
                gap = max(gap, min(abs(x["start"] - c["start"] - sh) for x in codas[A]
                                   if abs(x["start"] - c["start"] - sh) <= 2 and S.same_call(c, x)))
    say(f"  codas {len(single)}; codas the 2 ms rule does match differ in onset by at most {gap:.3f} s")
    for tol in (0.05, ONSET, 0.15):
        hit = [near(c, codas[A], sh, tol) for _, _, A, sh, c in single]
        ctl = [[near(c, codas[A], sh + k, tol) for _, _, A, sh, c in single] for k in SHIFTS]
        own = lambda hs: sum(any(x["focal"] for x in h) for h in hs)
        say(f"  a row on the partner's tag within {tol:.2f} s: {sum(map(bool, hit))}, of them credited to the partner's "
            f"wearer {own(hit)}; clock shifted by 7 to 37 s, mean of {len(SHIFTS)}: "
            f"{np.mean([sum(map(bool, h)) for h in ctl]):.1f} and {np.mean([own(h) for h in ctl]):.1f}")
    both = [(date, c, min(near(c, codas[A], sh), key=lambda x: abs(x["start"] - c["start"] - sh)))
            for date, B, A, sh, c in single if near(c, codas[A], sh)]
    diff = [max(abs(u - v) for u, v in zip(c["ici"], x["ici"])) for _, c, x in both if c["n"] == x["n"]]
    say(f"  of the {len(both)} within {ONSET:.2f} s: same click count {len(diff)} (largest interval difference, median "
        f"{1000 * np.median(diff):.1f} ms, range {1000 * min(diff):.1f} to {1000 * max(diff):.1f}), other click count {len(both) - len(diff)}")
    rest = [(B, A, sh, c) for _, B, A, sh, c in single if not near(c, codas[A], sh)]
    inside = sum(codas[A][0]["start"] <= c["start"] + sh <= codas[A][-1]["start"] for _, A, sh, c in rest)
    say(f"  no row within {ONSET:.2f} s: {len(rest)}, {inside} of them between the first and last coda of the partner's tag")
    tab = Counter((date, bool(near(c, codas[A], sh))) for date, B, A, sh, c in single)
    say("  by date, with a row / without: " + ", ".join(f"{k} {tab[(k, True)]} / {tab[(k, False)]}" for _, _, _, k in S.PAIRS))
    cls = Counter(by_onset(ONSET)(c, codas[A], sh) for _, B, A, sh in views(offsets) for c in codas[B] if not c["focal"])
    say(f"  classes of the {sum(cls.values())} by onset: partner {cls['partner']}, third {cls['third']}, listener tag only {cls['single']}")
    moved = Counter((frozen_rule(c, codas[A], sh), by_onset(ONSET)(c, codas[A], sh))
                    for _, B, A, sh in views(offsets) for c in codas[B] if not c["focal"])
    say(f"  third by the 2 ms rule but partner by onset: {moved[('third', 'partner')]}; the reverse: {moved[('partner', 'third')]}")

    # 2 ------------------------------------------------------------
    say("\n2. Different codas behind the moments")
    for u, name in ((1, "third voice"), (0, "partner")):
        g = [r for r in base if r["third"] == u]
        ids = Counter()
        for r in g:
            m = [x for x in codas[r["A"]] if abs(x["start"] - r["coda"]["start"] - r["shift"]) <= 2 and S.same_call(r["coda"], x)]
            x = min(m, key=lambda x: abs(x["start"] - r["coda"]["start"] - r["shift"]))
            ids[(r["date"], frozenset(((r["B"], r["coda"]["start"]), (r["A"], x["start"]))))] += 1
        dates = Counter(k[0] for k in ids)
        say(f"  {name}: {len(g)} moments from {len(ids)} codas ({', '.join(f'{k} {v}' for k, v in sorted(dates.items()))}); "
            f"counted once per listener: {sum(v == 2 for v in ids.values())}")

    # 3 ------------------------------------------------------------
    say("\n3. Clock hour. Written tag-on times against the clock offset from shared codas")
    for a, b, _, date in S.PAIRS:
        say(f"  {a}/{b} ({date}): off by {seconds(tagon[a]) - seconds(tagon[b]) - offsets[(a, b)]:+.1f} s")
    say(f"  one hour added to {', '.join(sorted(HOUR))}; moments with a changed hour: {sum(r['B'] in HOUR for r in base)} of {len(base)}")
    right = moments(fixed)
    assert [r["y"] for r in right] == [r["y"] for r in base]
    score(base, "FROZEN, hour as written (repeats output.txt)")
    F, Fci, Dci = score(right, "HOUR CORRECTED")
    say("  Planned sensitivities, 500 resamples as in the scorer. First as frozen, then with the hour corrected:")
    for label, kw in (("horizon 15 s", dict(horizon=15.0)), ("horizon 60 s", dict(horizon=60.0)),
                      ("depth gate 10 m", dict(depth_gate=10.0))):
        for h, tag in ((tagon, "frozen"), (fixed, "hour corrected")):
            g = moments(h, **kw)
            f, p, d, _ = boot(g, 500)
            say(f"    {label}, {tag}: n {len(g)}, F {fit(g):+.2f} [{f[0]:+.2f}, {f[1]:+.2f}]" +
                ("" if "horizon" in label else f", D {fit(g) - fit(g, placebo=True):+.2f} [{d[0]:+.2f}, {d[1]:+.2f}]"))
    say(f"    click count in the rival: frozen {fit(base, covs=S.COVS + ['n']):+.2f}, hour corrected {fit(right, covs=S.COVS + ['n']):+.2f}")
    say("  Other models, hour corrected:")
    score(right, "listener effects in place of date effects", full=False, group="B")
    g = [r for r in right if r["B"] != "sw15_090a"]
    say(f"  without listener sw15_090a (all third): n {len(g)}, F {fit(g):+.2f}")
    f, _, _, _ = boot(right, covs=[])
    say(f"  date effects only, no rival: F {fit(right, covs=[]):+.2f} [{f[0]:+.2f}, {f[1]:+.2f}]")

    # 4 ------------------------------------------------------------
    say(f"\n4. Caller class by onset (a row on the partner's tag within {ONSET:.2f} s) in place of the 2 ms rule")
    loose = moments(fixed, by_onset(ONSET))
    key = lambda r: (r["B"], r["coda"]["start"])
    old = {key(r): r["third"] for r in base}
    say(f"  the {len(base)} frozen moments kept: {sum(key(r) in old for r in loose)}, with another class: "
        f"{sum(old[key(r)] != r['third'] for r in loose if key(r) in old)}")
    score(moments(tagon, by_onset(ONSET)), "by onset, hour as written")
    score(loose, "by onset, HOUR CORRECTED")
    score(moments(fixed, by_onset(0.15)), "by onset within 0.15 s, HOUR CORRECTED", full=False)
    allc = moments(tagon, single_as_third=True)
    extra = [r for r in allc if key(r) not in old]
    c2 = Counter(by_onset(ONSET)(r["coda"], codas[r["A"]], r["shift"]) for r in extra)
    say(f"  planned sensitivity 'listener-only codas counted as third' added {len(extra)} moments: on both tags "
        f"{c2['partner'] + c2['third']} (partner's own {c2['partner']}), listener's tag only {c2['single']}")
    score(allc, "that sensitivity as frozen", 500, full=False)
    score(moments(tagon, by_onset(ONSET), single_as_third=True), "same moments, classes by onset, hour as written", 500, full=False)
    score(moments(fixed, by_onset(ONSET), single_as_third=True), "same moments, classes by onset, HOUR CORRECTED", 500, full=False)

    # 5 ------------------------------------------------------------
    say("\n5. The cue inside the rival, and the time at which the placebo's covariates are read (hour corrected)")
    m = {u: [r["ownA60"] for r in right if r["third"] == u] for u in (0, 1)}
    say(f"  partner's own codas in the last 60 s, frozen count: partner moments at least {min(m[0])}, third-voice moments at least {min(m[1])}")

    def counts(r, end):
        s, sh = r["coda"]["start"], r["shift"]
        return dict(ownB60=S.count_in(codas[r["B"]], end - 60, end, True), heardB60=S.count_in(codas[r["B"]], end - 60, end, False),
                    ownA60=S.count_in(codas[r["A"]], end + sh - 60, min(end + sh, s + sh - ONSET), True))

    clean = [{**r, **counts(r, r["coda"]["start"])} for r in right]
    early = []
    for r in right:
        hB, hA, sh, u = prh[r["B"]], prh[r["A"]], r["shift"], r["coda"]["start"] - 30
        turnA = S.turn(hA, u - 30 + sh, u + sh)
        if turnA is None or r["placebo"] is None or r["placebo_prior"] is None:
            early.append(None)
            continue
        zB, zA = S.depth(hB, u), S.depth(hA, u + sh)
        early.append({**r, **counts(r, u), "depthB": zB, "vspeedB": (zB - S.depth(hB, u - 10)) / 10,
                      "rollB": S.mean_abs(hB["roll"], u - 10, u), "pitchB": S.mean_abs(hB["pitch"], u - 10, u),
                      "dynB": S.mean_abs(hB["dyn"], u - 10, u, deg=False), "depthA": zA,
                      "vspeedA": (zA - S.depth(hA, u + sh - 10)) / 10, "turnA": turnA, "ddepth": abs(zA - zB)})
    say(f"  moments with a placebo: {sum(r['placebo'] is not None and r['placebo_prior'] is not None for r in right)} of {len(right)} "
        f"in the frozen score, {sum(r is not None for r in early)} with covariates read before its window")
    score(clean, "counts end before the cue")
    score(clean, "counts end before the cue, placebo covariates read before the placebo window", before=early, full=False)

    # 6 ------------------------------------------------------------
    say("\n6. A coda of the other class inside the moment's own outcome window (start of the cue to 30 s after it)")
    for label, rule in (("2 ms rule", frozen_rule), ("by onset", by_onset(ONSET))):
        mixed = []
        for r in right:
            c0 = r["coda"]
            kinds = {rule(c, codas[r["A"]], r["shift"]) for c in codas[r["B"]]
                     if not c["focal"] and c is not c0 and c0["start"] < c["start"] < c0["end"] + 30}
            mixed.append(("partner" if r["third"] else "third") in kinds)
        n1 = sum(x for x, r in zip(mixed, right) if r["third"])
        say(f"  {label}: {sum(mixed)} of {len(right)} (third {n1} of {sum(r['third'] for r in right)}, "
            f"partner {sum(mixed) - n1} of {sum(1 - r['third'] for r in right)})")
        g = [r for x, r in zip(mixed, clean) if not x]
        small = ["prior_turn", "depthB", "vspeedB"]
        f, _, _, _ = boot(g)
        f2, _, _, _ = boot(g, covs=small)
        say(f"    without them, counts before the cue: n {len(g)} ({sum(r['third'] for r in g)} third), episodes "
            f"{len({r['episode'] for r in g})}, F {fit(g):+.2f} [{f[0]:+.2f}, {f[1]:+.2f}]; rival of prior turn, depth and "
            f"vertical speed only {fit(g, covs=small):+.2f} [{f2[0]:+.2f}, {f2[1]:+.2f}]")
    keep, last = [], {}
    for r in sorted(right, key=lambda r: (r["B"], r["coda"]["start"])):
        if r["coda"]["end"] >= last.get(r["B"], -1e9):
            keep.append(r)
            last[r["B"]] = r["coda"]["end"] + 30
    say(f"  outcome windows of one listener that do not overlap (first come, first kept): {len(keep)} of {len(right)} "
        f"({sum(r['third'] for r in keep)} third)")

    # 7 ------------------------------------------------------------
    say("\n7. What could have passed: a constant added to the outcome of every third-voice moment (degrees)")
    for label, rows in (("frozen", base), ("hour corrected", right)):
        f, _, d, _ = boot(rows)
        g = [{**r, "y": r["y"] + 10 * r["third"]} for r in rows]
        f10, _, d10, _ = boot(g)
        assert np.allclose([f10[0] - f[0], d10[0] - d[0]], 10)  # the regression is linear: the interval moves with the constant
        c = next((k for k in range(0, 61) if np.subtract(*heldout([{**r, "y": r["y"] + k * r["third"]} for r in rows])) > 0), None)
        say(f"  {label}: (a) needs more than +{-f[0]:.2f}, (b) more than +{-d[0]:.2f}, (c) +{c} in whole degrees; (d) never, two dates")
    say(f"  mean turn after a third voice {np.mean([r['y'] for r in base if r['third']]):.2f}, after a partner "
        f"{np.mean([r['y'] for r in base if not r['third']]):.2f}")
    eps = defaultdict(set)
    for r in base:
        if r["date"] == "2014-04-29":
            eps[r["episode"]].add(r["third"])
    k, n = sum(1 in v for v in eps.values()), len(eps)
    say(f"  2014-04-29 has {n} episodes, {k} of them with a third voice: a resample holds none of it with chance {((n - k) / n) ** n:.3f}")

    # 8 ------------------------------------------------------------
    say("\n8. Same-day pairs of S19A left out, same 2 ms rule, codas of at least 4 clicks")
    others = [("106a", "106b"), ("114a", "114b"), ("078a", "078b"), ("078b", "078c"), ("100a", "100b"), ("133a", "133b")]
    more, _ = S.load_codas(retag, {"sw" + t: t for p in others for t in p})
    for a, b in others:
        diffs = np.array([y["start"] - x["start"] for x in more[a] for y in more[b] if len(x["ici"]) >= 3 and S.same_call(x, y)])
        top = 0
        if len(diffs):
            v, c = np.unique(np.round(diffs), return_counts=True)
            top = int((np.abs(diffs - v[c.argmax()]) <= 2).sum())
        say(f"  {a}/{b}: rows {len(more[a])} and {len(more[b])}, credited to the wearer {sum(c['focal'] for c in more[a])} and "
            f"{sum(c['focal'] for c in more[b])}; codas with equal intervals at the commonest clock difference {top}")
    say("  Codas that both tags of a used pair credit to their own wearer, of the codas matched at the offset:")
    for a, b, _, _ in S.PAIRS:
        m = [(x, y) for x in codas[a] for y in codas[b] if len(x["ici"]) >= 3 and S.same_call(x, y)
             and abs(y["start"] - x["start"] - offsets[(a, b)]) <= 2]
        say(f"  {a}/{b}: {sum(x['focal'] and y['focal'] for x, y in m)} of {len(m)}")

    # check ---------------------------------------------------------
    say("\nThe same with the code of the separate recount (third_voice_turn_posthoc.py), episode intervals from its own bootstrap")
    df = Q.C.read_table(retag)
    H = {}
    for t in sorted(tags):
        m = Q.C.s06.loadmat(str(Path(s06dir) / f"{t}prh10.mat"), variable_names=["p", "pitch", "roll", "head", "A", "fs"])
        A = np.asarray(m["A"], float)
        sm = Q.pd.DataFrame(A).rolling(10, center=True, min_periods=1).mean().to_numpy()
        H[t] = dict(p=np.ravel(m["p"]), pitch=np.ravel(m["pitch"]), roll=np.ravel(m["roll"]),
                    head=np.ravel(m["head"]), dyn=np.linalg.norm(A - sm, axis=1))
    df["TagOnTime"] = [fixed[t] if t in HOUR else v for t, v in zip(df["tag"], df["TagOnTime"])]
    strict = Q.C.twin

    def onset_twin(r, other, lag):
        return other[(other["t0"] - (r.t0 + lag)).abs() <= ONSET]

    for label, rule in (("hour corrected", strict), ("hour corrected, class by onset", onset_twin)):
        Q.C.twin = rule
        try:
            R, _ = Q.build(df, H, True)
        finally:
            Q.C.twin = strict
        f0, p0 = Q.coef(R)[0], Q.coef(R, "pre", "pre_prior")[0]
        e0, e1 = Q.heldout(R)
        (fl, fh), (dl, dh), lost = Q.boot(R, "day")
        say(f"  {label}: n {len(R)} ({int(R.third.sum())} third), F {f0:+.2f} [{fl:+.2f}, {fh:+.2f}]  P {p0:+.2f}  "
            f"D {f0 - p0:+.2f} [{dl:+.2f}, {dh:+.2f}]  held-out {e0:.2f} -> {e1:.2f}  resamples lost {lost}")
    say("\nFrozen verdict: NOT SUPPORTED (output.txt). It is not changed by anything above.")
    Path(out).write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()

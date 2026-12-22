"""Usage: python3 -I experiments/remote_join_posthoc.py DATA_DIR [--overlaps | --test] [--procs N]

T-1068, post hoc, added after an internal review before merging; the reviewer's figures came first.
Nothing here enters the frozen verdict (inconclusive). Imports the scorer remote_join.py unchanged and
its pinned modules from DATA_DIR (see remote_join.py). Prints:

(a) censoring and role sensitivities, each a refit of the primary model with other roles for the codas
    the primary leaves unknown, and whether the frozen 'failed transfer' condition would hold;
(b) listener own starts in (o, o + 1] per other-coda first click o, by that coda's role;
(c) exp(beta_end) with its profile interval from the primary fit;
(d) the approximate power at HR 2.0 and 1.5 (may_wearer_join.approx_power's formula);
(e) an approximate z-test of the primary HR against T-737's 2018 holdout HR.

--overlaps runs Addendum J1 (remote-join-checks.md, written before it ran): unannotated click groups that
overlap annotated codas, found with T-1056's C2 picks and C3 estimator, and the primary refitted with the
listener-like ones inserted as codas, as T-1056's --insert does. --test runs its self-test.

Nothing is written.
"""

import argparse
import bisect
import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_join as rj

# T-737's 2018 holdout, theories/current/may-wearer-join.md line 49 at 28335894 (Takexito/whales2human)
HOLDOUT_HR, HOLDOUT_LO, HOLDOUT_HI = 2.10, 1.51, 2.89
Z975 = 1.959963984540054
# Addendum J1 (--overlaps). Picks and grouping as T-1056's C2 and C3, copied from its
# remote_shortage_posthoc.py at f1ae7d8a (lemonleks/whales2human, research/remote-shortage): +-2 ms running
# maximum, picks >= 30 ms apart above the 10th percentile of annotated clicks' levels, groups split at gaps
# > 0.7 s with 3-15 picks over at most 3 s. New here: picks within 3 ms of an annotated click are dropped, and
# only picks inside an annotated row's span (first click to last click + 0.5 s) are kept.
WINDOW, SPACING, PERCENTILE = 0.002, 0.030, 10
GROUP_GAP, CLICKS, SPAN = 0.7, (3, 15), 3.0
NEAR_CLICK, SPAN_TAIL = 0.003, 0.5
J1_HR = 1.5  # the reading: HR with insertion at least this means a tag-sized excess could be hidden


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def sheets_by(rs, recs, kind, extra=None):
    """rj.listener_sheets with the role of each coda given by kind(c, centre): 'own', 'cue', 'unknown'
    (not a row; censors a case at its first click) or None (ignored: neither a row nor a censor). extra
    (--overlaps): codas added per recording, as T-1056's --insert; listeners still come from the annotated codas."""
    out = []
    for name in sorted(recs):
        codas = recs[name]
        if extra:
            codas = sorted(codas + extra.get(name, []), key=lambda c: (c["times"][0], c["line"]))
        for centre, _ in rs.listeners(recs[name], rs.PRIMARY):
            tag = f"{name} {centre:.3f}"
            rows, unknown = [], []
            for c in codas:
                r = kind(c, centre)
                if r == "unknown":
                    unknown.append(c["times"][0])
                elif r is not None:
                    rows.append(
                        {
                            "line": c["line"],
                            "size": float(c["n"]),
                            "focal": float(r == "own"),
                            "times": list(c["times"]),
                        }
                    )
            out.append(({"stem": tag, "tag": tag, "date": rs.encounter(name), "rows": rows}, sorted(unknown)))
    return out


def fit_all(mw, sheets):
    ivs, _, ctx, _ = rj.cases(mw, sheets)
    D = mw.make_design(ivs, ctx)
    b = mw.fit(D, mw.FULL)
    ci = mw.profile_ci(D, b)
    return ivs, ctx, D, b, (math.exp(ci[0]), math.exp(ci[1]))


def variants(rs):
    near = rs.PRIMARY[2]

    def primary(c, m):
        return rs.role(c, m, near)

    return {
        "T-1056's variant: unknown codas with no IPI or >= 0.10 ms as cues": lambda c, m: rs.role(c, m, near, True),
        "close-IPI joiners as cues (reliable, > 0.05 ms)": lambda c, m: (
            "cue" if primary(c, m) == "unknown" and c["reliable"] else primary(c, m)
        ),
        "unknown codas ignored (no censoring)": lambda c, m: None if primary(c, m) == "unknown" else primary(c, m),
        "every non-own coda a cue, nothing censored": lambda c, m: "own" if primary(c, m) == "own" else "cue",
    }


def failed_transfer(mw, b, hi, ivs, ctx, procs):
    """The frozen 'failed transfer' condition (remote-join-plan.md), with rotations only when it needs them."""
    if b <= 0 and hi < mw.HR_REFUTE:
        return "holds (beta_on <= 0 and upper bound < 1.5)"
    if b > 0:
        return "does not hold (beta_on > 0)"
    bs, _ = mw.run_rotations(ivs, ctx, mw.ROTATIONS, procs)
    p_lower = (1 + sum(x <= b for x in bs)) / (mw.ROTATIONS + 1)
    return f"{'holds' if p_lower <= 0.05 else 'does not hold'} (upper bound >= 1.5; p_lower {p_lower:.6f})"


# ---------------------------------------------------------------- Addendum J1 (--overlaps)


def picks_of(y, rate, clicks):
    """T-1056's C2 picks (s) on the band-passed signal y: peaks of |y| at least SPACING apart, above the
    PERCENTILE-th percentile of the +-WINDOW running maximum of |y| at the annotated clicks (s)."""
    env = np.abs(y)
    maxed = maximum_filter1d(env, 2 * round(WINDOW * rate) + 1)
    index = np.round(np.asarray(clicks, dtype=float) * rate).astype(int)
    threshold = np.percentile(maxed[index[(index >= 0) & (index < len(env))]], PERCENTILE)
    return find_peaks(env, height=threshold, distance=round(SPACING * rate))[0] / rate


def overlap_groups(picks, codas):
    """J1's candidates: picks more than NEAR_CLICK from every annotated click and inside some annotated row's
    span (first click to last click + SPAN_TAIL), grouped at gaps <= GROUP_GAP; a candidate has CLICKS picks over
    at most SPAN s and its first pick inside a span."""
    clicks = sorted(float(t) for c in codas for t in c["times"])
    spans = [(float(c["times"][0]), float(c["times"][-1]) + SPAN_TAIL) for c in codas]

    def inside(t):
        return any(a <= t <= b for a, b in spans)

    def near(t):
        k = bisect.bisect_left(clicks, t - NEAR_CLICK)
        return k < len(clicks) and clicks[k] <= t + NEAR_CLICK

    groups, cur = [], []
    for t in (float(p) for p in picks):
        if near(t) or not inside(t):
            continue
        if cur and t - cur[-1] > GROUP_GAP:
            groups.append(cur)
            cur = []
        cur.append(t)
    if cur:
        groups.append(cur)
    return [g for g in groups if CLICKS[0] <= len(g) <= CLICKS[1] and g[-1] - g[0] <= SPAN and inside(g[0])]


def as_coda(rs, y, rate, group, name, line):
    """A candidate as a coda through T-1056's coda(), its picks as click times (as T-1056's --insert)."""
    return rs.coda(y, rate, group, name=name, row=None, line=line, times=[round(Fraction(repr(s)), 12) for s in group])


def centre_of(rs, c, centres):
    """The listener centre within the own window (0.05 ms) of a reliable candidate's IPI (T-1056's C3
    'listener-like'), or None."""
    if not c["reliable"]:
        return None
    return next((m for m in centres if abs(c["ipi"] - m) <= rs.PRIMARY[2]), None)


def run_overlaps(rs, mw, recs, data, procs):
    near = rs.PRIMARY[2]
    digests = {k: v for k, v in rs.manifest("paired-opening.sha256").items() if k.startswith("Remote/")}
    names = sorted(n for n in recs if rs.listeners(recs[n], rs.PRIMARY))
    print(
        f"== Addendum J1 (written before it ran; post hoc, reported only, never in the verdict): click groups "
        f"overlapping annotated codas in the {len(names)} recordings with a listener. Picks: T-1056's C2 "
        f"(+-{WINDOW * 1000:g} ms running maximum, >= {SPACING * 1000:g} ms apart, above the {PERCENTILE}th "
        f"percentile of annotated clicks' levels); dropped within {NEAR_CLICK * 1000:g} ms of an annotated click; "
        f"kept inside an annotated span (first click to last click + {SPAN_TAIL} s); groups at gaps <= {GROUP_GAP} s, "
        f"{CLICKS[0]}-{CLICKS[1]} picks, <= {SPAN} s. Listener-like: T-1056's estimator, >= {rs.MIN_CLICKS} picks, "
        f"agreement >= {rs.MIN_AGREE}, within {near} ms of a listener centre"
    )
    extra, line, total = {}, 1 + sum(map(len, recs.values())), Counter()
    for name in names:
        y, rate = rs.prep(rs.checked(data / f"Remote/{name}.WAV", digests[f"Remote/{name}.WAV"]))
        picks = picks_of(y, rate, [float(t) for c in recs[name] for t in c["times"]])
        groups = overlap_groups(picks, recs[name])
        centres = [m for m, _ in rs.listeners(recs[name], rs.PRIMARY)]
        found = []
        for g in groups:
            c = as_coda(rs, y, rate, g, name, line)
            line += 1
            m = centre_of(rs, c, centres)
            if m is not None:
                found.append((c, m))
        extra[name] = [c for c, _ in found]
        total.update(picks=len(picks), candidates=len(groups), like=len(found))
        print(f"  {name}: picks {len(picks)}, candidates {len(groups)}, listener-like {len(found)}")
        for c, m in found:
            s = float(c["times"][0])
            onsets = sorted(float(o["times"][0]) for o in recs[name] if rs.role(o, m, near) == "cue")
            k = bisect.bisect_left(onsets, s)
            lag = s - onsets[k - 1] if k else None
            total.update(within_1=lag is not None and lag <= 1, within_02=lag is not None and lag <= 0.2)
            print(
                f"    at {s:.3f} s: picks {c['n']}, IPI {c['ipi']:.4f} ms, listener {m:.3f}; "
                + (
                    "no earlier cue onset"
                    if lag is None
                    else f"{lag:.3f} s after the latest cue onset of that listener"
                )
            )
    print(
        f"  all: picks {total['picks']}, candidates {total['candidates']}, listener-like {total['like']}; "
        f"listener-like starting within 1 s after a cue first click of their listener {total['within_1']}, "
        f"within 0.2 s {total['within_02']}"
    )
    sheets = sheets_by(rs, recs, lambda c, m: rs.role(c, m, near), extra)
    added = {c["line"] for cs in extra.values() for c in cs}
    roles = Counter("own" if r["focal"] == 1 else "cue" for s, _ in sheets for r in s["rows"] if r["line"] in added)
    ivs, why, ctx, _ = rj.cases(mw, sheets)
    D = mw.make_design(ivs, ctx)
    b = mw.fit(D, mw.FULL)
    lo, hi = (math.exp(x) for x in mw.profile_ci(D, b))
    bs, Os = mw.run_rotations(ivs, ctx, mw.ROTATIONS, procs)
    p_upper = (1 + sum(x >= b[0] for x in bs)) / (mw.ROTATIONS + 1)
    p_lower = (1 + sum(x <= b[0] for x in bs)) / (mw.ROTATIONS + 1)
    cause = Counter(v["stop"] for v in ivs if not v["event"])
    print(
        f"== J1 insertion: the {total['like']} listener-like candidates added to their recordings' codas through "
        f"T-1056's coda() and role() (as its --insert); listener rows taking them: own {roles['own']}, cue "
        f"{roles['cue']}; own codas: "
        + ", ".join(f"{k} {why[k]}" for k in mw.REASONS)
        + f"; cases {len(ivs)}, events {len(D)}, censored "
        + ", ".join(f"{k} {n}" for k, n in sorted(cause.items()))
    )
    HR = math.exp(b[0])
    print(
        f"O {mw.observed(D)}, E_own {mw.e_own(D):.8f}, beta_on {b[0]:.8f} (HR {HR:.8f}, profile 95% {lo:.8f} to "
        f"{hi:.8f}); rotations {mw.ROTATIONS}: E_rot {sum(Os) / mw.ROTATIONS:.8f}, p_upper {p_upper:.6f}, "
        f"p_lower {p_lower:.6f}"
    )
    print(
        f"READING J1 (reported only; the frozen verdict stays inconclusive): HR with insertion {HR:.6f} is "
        + (
            f"at least {J1_HR}, so missed overlapping codas could hide a joining excess of the tag size"
            if HR >= J1_HR
            else f"below {J1_HR}, so the remote null survives this check"
        )
    )


def self_test(rs):
    # picks within 3 ms of an annotated click go, and so do picks outside every span (last click + 0.5 s)
    row = {"times": [1.0, 1.2, 1.4]}
    assert overlap_groups([0.9, 1.002, 1.0035, 1.1, 1.3, 1.85, 1.95], [row]) == [[1.0035, 1.1, 1.3, 1.85]]
    assert overlap_groups([0.998, 1.1, 1.3, 1.402], [row]) == []  # two picks left: no candidate
    # a synthetic overlapping train (3.0 ms) inside a quieter annotated coda's span (4.0 ms) is found and is
    # listener-like for a 3.02 ms listener only; annotated clicks are picked (all but the quietest, which sets the
    # 10th-percentile threshold) and then dropped
    rate, rng = 96000, np.random.default_rng(1068)
    ann, over = [0.50, 0.70, 0.90, 1.10, 1.30], [0.61, 0.81, 1.01, 1.21, 1.41]
    a, o = rs.synth_train(rate, 4.0, ann, rng), rs.synth_train(rate, 3.0, over, rng)
    y = np.zeros(max(len(a), len(o)))
    y[: len(a)] += 0.5 * a
    y[: len(o)] += o
    picks = picks_of(y, rate, ann)
    assert sum(any(abs(p - t) <= NEAR_CLICK for p in picks) for t in ann) >= 4, picks
    groups = overlap_groups(picks, [{"times": ann}])
    assert len(groups) == 1 and all(abs(p - t) <= 0.001 for p, t in zip(groups[0], over, strict=True)), groups
    c = as_coda(rs, y, rate, groups[0], "T", 1)
    assert centre_of(rs, c, [2.0, 3.02]) == 3.02 and centre_of(rs, c, [3.2]) is None, c
    print("remote_join_posthoc self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--overlaps", action="store_true")
    mode.add_argument("--test", action="store_true")
    parser.add_argument("--procs", type=int, default=1)
    args = parser.parse_args()
    rs, _, _, mw = rj.modules(args.data_dir)
    if args.test:
        return self_test(rs)
    recs = rs.load(args.data_dir)
    near = rs.PRIMARY[2]
    primary = rj.listener_sheets(rs, recs, rs.PRIMARY)
    assert sheets_by(rs, recs, lambda c, m: rs.role(c, m, near)) == primary  # the generic builder is the scorer's

    print("== Primary (reproduced from remote_join.py's functions)")
    ivs, _, D, b, ci = fit_all(mw, primary)
    print(
        f"cases {len(ivs)}, events {len(D)}, O {mw.observed(D)}, E_own {mw.e_own(D):.8f}, beta_on {b[0]:.8f} "
        f"(HR {math.exp(b[0]):.8f}, profile 95% {ci[0]:.8f} to {ci[1]:.8f})"
    )
    if args.overlaps:
        return run_overlaps(rs, mw, recs, args.data_dir, args.procs)

    print("== (a) Censoring and role sensitivities (post hoc, reported only, never in the verdict)")
    for name, kind in variants(rs).items():
        v_ivs, v_ctx, v_D, v_b, v_ci = fit_all(mw, sheets_by(rs, recs, kind))
        cens = Counter(v["stop"] for v in v_ivs if not v["event"])
        print(
            f"  {name}: cases {len(v_ivs)}, events {len(v_D)}, censored at an unknown coda {cens['unknown coda']}, "
            f"O {mw.observed(v_D)}, E_own {mw.e_own(v_D):.8f}, beta_on {v_b[0]:.8f} (HR {math.exp(v_b[0]):.8f}, "
            f"profile 95% {v_ci[0]:.8f} to {v_ci[1]:.8f}); frozen 'failed transfer' condition: "
            + failed_transfer(mw, v_b[0], v_ci[1], v_ivs, v_ctx, args.procs)
        )

    print("== (b) Listener own starts in (o, o + 1] per other-coda first click o (post hoc, reported only)")
    tally = Counter()
    for name in sorted(recs):
        for centre, _ in rs.listeners(recs[name], rs.PRIMARY):
            role = {c["line"]: rs.role(c, centre, near) for c in recs[name]}
            own = sorted(c["times"][0] for c in recs[name] if role[c["line"]] == "own")
            for c in recs[name]:
                r = role[c["line"]]
                if r == "own":
                    continue
                if r == "unknown":
                    r = "unknown, 0.05-0.10 ms band" if c["reliable"] else "unknown, unreliable or no IPI"
                o = c["times"][0]
                tally[r, "onsets"] += 1
                tally[r, "starts"] += bisect.bisect_right(own, o + 1) - bisect.bisect_right(own, o)
    for r in ("cue", "unknown, unreliable or no IPI", "unknown, 0.05-0.10 ms band"):
        n, s = tally[r, "onsets"], tally[r, "starts"]
        print(f"  {r}: onsets {n}, own starts {s}, per onset {s / n:.6f}")

    print("== (c) End cue z_end in the primary fit (post hoc)")
    # z_end moved to position 0 so that may_wearer_join.profile_ci, which profiles position 0, profiles it
    D_end = [dict(d, xs=[(x[1], x[0], *x[2:]) for x in d["xs"]], xe=(d["xe"][1], d["xe"][0], *d["xe"][2:])) for d in D]
    b_end = mw.fit(D_end, mw.FULL)
    assert abs(b_end[0] - b[1]) < 1e-8 and abs(b_end[1] - b[0]) < 1e-8
    lo, hi = mw.profile_ci(D_end, b_end)
    print(
        f"beta_end {b_end[0]:.8f}, exp(beta_end) {math.exp(b_end[0]):.8f}, "
        f"profile 95% {math.exp(lo):.8f} to {math.exp(hi):.8f}"
    )

    print("== (d) Approximate power (post hoc for HR 1.5)")
    print(
        "definition: power = Phi(ln HR / SE - 1.6449), SE = sqrt of the beta_on entry of the inverse ridge-penalised "
        "Hessian at the fitted beta (may_wearer_join.approx_power): a one-sided Wald test at alpha 0.05, not the "
        "power of the frozen rule"
    )
    se, pw = mw.approx_power(D, b)
    print(
        f"SE(beta_on) {se:.8f}; power at HR {mw.POWER_HR}: {pw:.8f}; at HR 1.5: {phi(math.log(1.5) / se - mw.Z95):.8f}"
    )

    print("== (e) Primary HR against T-737's 2018 holdout HR (post hoc, approximate)")
    se_here = math.log(ci[1] / ci[0]) / (2 * Z975)
    se_tag = math.log(HOLDOUT_HI / HOLDOUT_LO) / (2 * Z975)
    z = (math.log(HOLDOUT_HR) - b[0]) / math.hypot(se_here, se_tag)
    print(
        f"SEs from the 95% intervals as ln(hi / lo) / (2 * 1.96): here {se_here:.6f} (HR {math.exp(b[0]):.6f}, "
        f"{ci[0]:.6f} to {ci[1]:.6f}), holdout {se_tag:.6f} (HR {HOLDOUT_HR}, {HOLDOUT_LO} to {HOLDOUT_HI}); "
        f"difference in ln HR {math.log(HOLDOUT_HR) - b[0]:.6f}, z {z:.4f}, two-sided p {2 * (1 - phi(z)):.4f}"
    )


if __name__ == "__main__":
    main()

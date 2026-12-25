"""Usage: python3 -I experiments/who_adjusts.py DATA_DIR [--gate | --test]

Who adjusts (T-901)? Splits T-465's post-coda cue by whether the other coda began at or before the end of
the wearer coda that opened the silence interval. See who-adjusts-plan.md. DATA_DIR holds S19A/ and S01/
(checked against who-adjusts.sha256), S04/*.xls, t465/own_cycle.py and own-cycle.sha256 from #465 at
82356744, and t738/own_cycle_2018.py from #738 at b9d73c0a with inputs.sha256 and sensor-shape.sha256.
Both code files are checked by SHA-256 and imported unchanged. Requires xlrd; otherwise the standard
library. Nothing is written.
"""

import argparse
import hashlib
import math
import random
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

T738 = "75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c"
NEAR = Fraction(1, 10)             # ms, T-465's caller check
PRIMARY = (0, 1, 2, 3, 4, 5)       # z_pre, z_post, a, w, run, on
NAMES = ("pre", "post", "a", "w", "run", "on")


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load(data):
    path = data / "t738" / "own_cycle_2018.py"
    if sha256(path) != T738:
        raise SystemExit("SHA-256 mismatch for t738/own_cycle_2018.py")
    sys.path.insert(0, str(path.parent))
    import own_cycle_2018 as m
    return m, m.load_t465(data / "t465")


class Tag:
    """Per-tag lists for the covariates, from complete other-voice rows (start, end, ipi) and own ends."""

    def __init__(self, oc, others, own):
        self.oc = oc
        rows = sorted(others, key=lambda r: (r[1], r[0]))
        self.ends = [r[1] for r in rows]
        self.starts = [r[0] for r in rows]
        self.ipis = [r[2] for r in rows]
        self.onsets = sorted(r[0] for r in rows)
        self.running = oc.running_index([(r[0], r[1]) for r in rows])
        self.own = own

    def cov(self, t, E, sig=None):
        oc = self.oc
        pre = post = 0
        for k in range(bisect_right(self.ends, t - oc.CUE), bisect_right(self.ends, t)):
            if sig is not None and self.ipis[k] is not None and abs(self.ipis[k] - sig) <= NEAR:
                continue
            if self.starts[k] <= E:
                pre = 1
            else:
                post = 1
        return (pre, post, math.log1p(oc.count_in(self.ends, t - oc.HORIZON, t - oc.CUE)),
                math.log1p(oc.count_in(self.own, t - oc.HORIZON, t)), oc.running(self.running, t),
                1 if oc.count_in(self.onsets, t - oc.U, t) else 0)


def others_of(group):
    return {r["line"]: (r["start"], r["end"], r["ipi"]) for r in group if r["focal"] == 0 and r["complete"]}


def tags_from(oc, ctx, own, shift=None):
    out = {}
    for tag, c in ctx.items():
        rows = others_of(c["group"])
        if shift is not None:
            rows = {line: (s + shift[tag][line] - e, shift[tag][line], ipi) for line, (s, e, ipi) in rows.items()}
        out[tag] = Tag(oc, list(rows.values()), own[tag])
    return out


def design(ivs, rs, tags, sig=None, events_only=False):
    """Per event: (date, covariate rows of its risk set, position of the event). events_only keeps just the
    event's own row (enough for rotated cue counts)."""
    out = []
    for i, R, e in rs:
        T = tags[ivs[i]["tag"]]
        members = [i] if events_only else R
        X = [T.cov(ivs[j]["E"] + e, ivs[j]["E"], sig(ivs[j]) if sig else None) for j in members]
        out.append((ivs[i]["date"], X, members.index(i)))
    return out


def banded(oc, D, rs):
    """z_pre and z_post each split at 3 s of elapsed time: (pre_early, pre_late, post_early, post_late, a, w, run, on)."""
    out = []
    for (date, X, pos), (_, _, e) in zip(D, rs):
        early = e <= 3 * oc.U
        out.append((date, [(x[0] * early, x[0] * (not early), x[1] * early, x[1] * (not early)) + x[2:] for x in X], pos))
    return out


def fit(oc, D, which):
    return oc.fit_w(oc.compress([(d, [tuple(x[k] for k in which) for x in X], pos) for d, X, pos in D]))


def intervals_from(b, bs):
    """T-465's jackknife formula for every coefficient: [(HR low, HR high)]."""
    out = []
    for k in range(len(b)):
        v = [x[k] for x in bs]
        mean = sum(v) / len(v)
        se = math.sqrt((len(v) - 1) / len(v) * sum((x - mean) ** 2 for x in v))
        out.append((math.exp(b[k] - 1.96 * se), math.exp(b[k] + 1.96 * se)))
    return out


def jackknife(oc, D, which):
    """Delete-one-date jackknife: (beta, [(HR low, HR high)] per coefficient)."""
    b = fit(oc, D, which)
    return b, intervals_from(b, [fit(oc, [x for x in D if x[0] != date], which) for date in sorted({d for d, _, _ in D})])


def clip_jackknife(oc, ivs, clip_of, build, which, b):
    """Delete-one-clip jackknife with rebuilt risk sets (S04, as in T-738): [(HR low, HR high)]."""
    keys = sorted({clip_of[v["line"]] for v in ivs if v["event"]})
    return intervals_from(b, [fit(oc, build([v for v in ivs if clip_of[v["line"]] != key]), which) for key in keys])


def counts(D, k):
    return sum(X[pos][k] for _, X, pos in D), sum(sum(x[k] for x in X) / len(X) for _, X, _ in D)


def sign(x):
    return (x > 0) - (x < 0)


def cohorts(m, oc, data):
    """S19A (T-465, post hoc censor rule) and S04 (T-738) intervals, contexts, own ends and clip map."""
    entries = Path(__file__).with_name("who-adjusts.sha256").read_text().split()
    for digest, name in zip(entries[0::2], entries[1::2]):
        if sha256(data / name) != digest:
            raise SystemExit(f"SHA-256 mismatch for {name}")
    rows = oc.load(data, oc.manifest())
    tdate = oc.tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        assert tdate[t].startswith("2016"), (t, tdate[t])
    flagged = oc.flag_duplicates(rows, tdate)
    ivs, why, ctx = oc.build(rows, tdate, flagged, censor_flags=True)
    rows4, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged4 = oc.flag_duplicates(rows4, m.DATES)
    ivs4, why4, ctx4 = oc.build(sample, m.DATES, flagged4, censor_flags=True)
    own = {}
    for c_ctx, fl in ((ctx, flagged), (ctx4, flagged4)):
        for t, c in c_ctx.items():
            own[t] = sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in fl)
    return dict(S19A=(rows, flagged, ivs, why, ctx), S04=(rows4, flagged4, ivs4, why4, ctx4)), own, clip_of


def window_counts(ivs, tags, oc):
    """Outcome-free: other codas within 60 s of each origin, by when they began and ended."""
    c = Counter()
    for v in ivs:
        T, E = tags[v["tag"]], v["E"]
        for k in range(bisect_right(T.ends, E - oc.CUE), bisect_right(T.ends, E + oc.HORIZON)):
            s, e = T.starts[k], T.ends[k]
            if e <= E:
                c["ended in the 2 s before"] += 1
            elif s <= E:
                c["began before, ended after"] += 1
                c["of which end more than 1 s after"] += e > E + oc.U
            else:
                c["began after"] += 1
    return c


def run(m, oc, data, gate_only):
    groups, own, clip_of = cohorts(m, oc, data)
    cohort_of, ivs = {}, []
    for name, (rows, flagged, c_ivs, why, ctx) in groups.items():
        for t in ctx:
            cohort_of[t] = name
        ivs += c_ivs
        print(f"{name}: rows {len(rows)}, duplicate-flagged {len(flagged)}; candidate wearer rows: "
              + ", ".join(f"{k} {why[k]}" for k in oc.REASONS) + f"; intervals {len(c_ivs)}, events "
              f"{sum(v['event'] for v in c_ivs)}, dates {len({v['date'] for v in c_ivs})}, tags with cases "
              f"{len({v['tag'] for v in c_ivs})}")
    ctx = {**groups["S19A"][4], **groups["S04"][4]}
    tags = tags_from(oc, ctx, own)
    rs = oc.risk_sets(ivs)
    ev_cohort = [cohort_of[ivs[i]["tag"]] for i, _, _ in rs]
    for name in groups:
        c = window_counts([v for v in ivs if cohort_of[v["tag"]] == name], tags, oc)
        print(f"{name} other codas within 60 s of an origin (pairs): " + ", ".join(f"{k} {n}" for k, n in c.items()))
    shifts = oc.rotation_shifts(ctx, oc.ROTATIONS)
    rot_pre, rot_post, betas = [0.0] * len(rs), [0.0] * len(rs), []
    for shift in shifts:
        Dr = design(ivs, rs, tags_from(oc, ctx, own, shift), events_only=gate_only)
        for n, (_, X, pos) in enumerate(Dr):
            rot_pre[n] += X[pos][0]
            rot_post[n] += X[pos][1]
        if not gate_only:
            b = fit(oc, Dr, PRIMARY)
            betas.append((b[0], b[1]))
    R = len(shifts)
    E_rot = {}
    for name in ("S19A", "S04", "pooled"):
        pick = [n for n, c in enumerate(ev_cohort) if name in (c, "pooled")]
        E_rot[name] = (sum(rot_pre[n] for n in pick) / R, sum(rot_post[n] for n in pick) / R)
        print(f"{name}: events {len(pick)}; rotations {R}: E_rot_pre {E_rot[name][0]:.6f}, "
              f"E_rot_post {E_rot[name][1]:.6f}")
    floor = len(rs) >= 100 and E_rot["pooled"][0] >= 20
    print(f"evidence floor (pooled events >= 100, E_rot_pre >= 20): {'met' if floor else 'not met'}")
    if gate_only:
        return

    D = design(ivs, rs, tags)
    for (_, X, _), (i, R_, e) in zip(D, rs):    # T-465's cue and covariates are recovered exactly
        T = tags[ivs[i]["tag"]]
        for x, j in zip(X, R_):
            z, a, w = oc.covariates(ivs[j]["E"] + e, T.ends, T.own)
            assert (max(x[0], x[1]), x[2], x[3]) == (z, a, w)
    print("== Reproduction: T-465's model (z, a, w) on each cohort")
    for name, (rows, flagged, c_ivs, why, c_ctx) in groups.items():
        c_rs = oc.risk_sets(c_ivs)
        oth = {t: oc.ends_index(c["group"]) for t, c in c_ctx.items()}
        Dz = oc.design(c_ivs, c_rs, oth, {t: own[t] for t in c_ctx})
        print(f"   {name}: O {oc.observed(Dz)}, E_own {oc.e_own(Dz):.6f}, HR {math.exp(oc.fit(Dz, oc.FULL)[0]):.6f}")

    beta = oc.fit(D, PRIMARY)
    assert max(abs(x - y) for x, y in zip(beta, fit(oc, D, PRIMARY))) < 1e-8
    _, ci = jackknife(oc, D, PRIMARY)
    p_lo = [(1 + sum(r[k] <= beta[k] for r in betas)) / (1 + R) for k in (0, 1)]
    p_hi = [(1 + sum(r[k] >= beta[k] for r in betas)) / (1 + R) for k in (0, 1)]
    p_two = [min(1.0, 2 * min(lo, hi)) for lo, hi in zip(p_lo, p_hi)]
    dom = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = fit(oc, [x for x in D if x[0] != dom], PRIMARY)
    D04 = [x for x, c in zip(D, ev_cohort) if c == "S04"]
    beta_04 = fit(oc, D04, PRIMARY)
    print("== Primary (pooled): x = (z_pre, z_post, a, w, run, on), strata = tag")
    print(f"intervals {len(ivs)}, events {len(D)}")
    for k, name in ((0, "pre"), (1, "post")):
        O, E_own = counts(D, k)
        print(f"{name}: O {O}, E_own {E_own:.6f}, E_rot {E_rot['pooled'][k]:.6f}; beta {beta[k]:.6f}, HR "
              f"{math.exp(beta[k]):.6f} (date jackknife {ci[k][0]:.6f} to {ci[k][1]:.6f}); rotation p_lower "
              f"{p_lo[k]:.4f}, p_upper {p_hi[k]:.4f}, "
              f"p_two {p_two[k]:.4f}")
    print("all coefficients: " + ", ".join(f"{n} {v:.6f}" for n, v in zip(NAMES, beta)))
    print(f"without the dominant date {dom}: beta_pre {beta_dom[0]:.6f}, beta_post {beta_dom[1]:.6f}")
    print(f"S04 alone: beta_pre {beta_04[0]:.6f}, beta_post {beta_04[1]:.6f}; S04 E_rot_pre {E_rot['S04'][0]:.6f}")

    Db = banded(oc, D, rs)
    band = tuple(range(8))
    bb, cis = jackknife(oc, Db, band)
    print("== Band model (pooled): z_pre and z_post split at 3 s since the wearer's own end")
    for k, name in enumerate(("pre, early", "pre, late", "post, early", "post, late")):
        O = sum(X[pos][k] for _, X, pos in Db)
        E_own = sum(sum(x[k] for x in X) / len(X) for _, X, _ in Db)
        print(f"   {name}: O {O}, E_own {E_own:.6f}, HR {math.exp(bb[k]):.6f} (date jackknife {cis[k][0]:.6f} "
              f"to {cis[k][1]:.6f})")

    if not floor:
        verdict = "evidence gap"
    elif (p_two[0] <= 0.05 and sign(beta_dom[0]) == sign(beta[0]) != 0
          and (E_rot["S04"][0] < 5 or sign(beta_04[0]) == sign(beta[0]))):
        verdict = "the wearer adjusts to ends the caller could not time: " + ("holds back" if beta[0] < 0 else "starts sooner")
    elif (p_two[0] > 0.05 and ci[0][0] <= 1 <= ci[0][1] and beta[1] < 0 and p_lo[1] <= 0.05 and cis[2][1] < 1):
        verdict = "consistent with caller timing"
    else:
        verdict = "not separable with these data"
    print(f"VERDICT: {verdict}")

    print("-- reported, not decisive")
    for name in ("S19A", "S04"):
        Dc = [x for x, c in zip(D, ev_cohort) if c == name]
        bc = fit(oc, Dc, PRIMARY)
        if name == "S19A":
            _, cc = jackknife(oc, Dc, PRIMARY)
            unit = "date"
        else:
            iv4 = [v for v in ivs if cohort_of[v["tag"]] == "S04"]

            def build(iv):
                return design(iv, oc.risk_sets(iv), tags)
            cc = clip_jackknife(oc, iv4, clip_of, build, PRIMARY, bc)
            unit = "clip"
        (lo, hi), (lo2, hi2) = cc[0], cc[1]
        print(f"   primary on {name} alone: O_pre {counts(Dc, 0)[0]}, E_own_pre {counts(Dc, 0)[1]:.6f}, HR_pre "
              f"{math.exp(bc[0]):.6f} ({unit} jackknife {lo:.6f} to {hi:.6f}); O_post {counts(Dc, 1)[0]}, E_own_post "
              f"{counts(Dc, 1)[1]:.6f}, HR_post {math.exp(bc[1]):.6f} ({lo2:.6f} to {hi2:.6f})")
    b4 = fit(oc, D, (0, 1, 2, 3))
    print(f"   primary without run and on: HR_pre {math.exp(b4[0]):.6f}, HR_post {math.exp(b4[1]):.6f}")
    sigs = signatures(groups, clip_of)
    Ds = design(ivs, rs, tags, sig=lambda v: sigs.get(key_of(v, cohort_of, clip_of)))
    bs, ci_s = jackknife(oc, Ds, PRIMARY)
    print(f"   caller check (IPI-near codas removed from both cues): O_pre {counts(Ds, 0)[0]}, E_own_pre "
          f"{counts(Ds, 0)[1]:.6f}, HR_pre {math.exp(bs[0]):.6f} ({ci_s[0][0]:.6f} to {ci_s[0][1]:.6f}); O_post "
          f"{counts(Ds, 1)[0]}, E_own_post {counts(Ds, 1)[1]:.6f}, HR_post {math.exp(bs[1]):.6f} "
          f"({ci_s[1][0]:.6f} to {ci_s[1][1]:.6f})")


def key_of(v, cohort_of, clip_of):
    return (v["tag"], "cl", v["cl"]) if cohort_of[v["tag"]] == "S19A" else (v["tag"], "clip", clip_of[v["line"]])


def signatures(groups, clip_of):
    """Median coda IPI of the tag's wearer rows outside the case's cluster (S19A) or clip (S04), >= 10 rows."""
    out = {}
    for name, (_, _, _, _, ctx) in groups.items():
        for tag, c in ctx.items():
            if name == "S19A":
                where = {r["line"]: ci for ci, (_, _, members) in enumerate(c["clusters"]) for r in members}
                kind, keys = "cl", range(len(c["clusters"]))
            else:
                where = {r["line"]: clip_of[r["line"]] for r in c["group"]}
                kind, keys = "clip", sorted(set(where.values()))
            wear = [(where[r["line"]], r["ipi"]) for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None]
            for k in keys:
                v = sorted(x for w, x in wear if w != k)
                if len(v) >= 10:
                    n = len(v)
                    out[(tag, kind, k)] = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return out


def world(oc, kind, seed, tags=4, n=400):
    """Synthetic rows. Wearer: 4-click codas, gaps 1 s + Exp(3 s). Other: 3-click codas (0.4 s).
    listener: others at random; the wearer never starts within 2 s after any other end.
    caller: wearer gaps ignore others; half the wearer codas get an other coda beginning during them;
    codas beginning in the pause end only if the wearer stays quiet at least 2 s longer."""
    rng = random.Random(seed)
    ms = oc.U // 1000
    rows, dates = [], {}
    for k in range(tags):
        tag, line, t = f"syn{k}", 0, 10_000
        dates[tag] = f"2020-01-{k + 1:02d}"
        wear, oth = [], []

        def coda(start, focal, clicks):
            nonlocal line
            line += 1
            gap = "0.25" if focal else "0.2"
            rows.append(oc.make_row(k * 100000 + line, tag, clicks, [gap] * (clicks - 1), start * ms, focal, dates[tag]))

        if kind == "listener":
            s = t
            for _ in range(n * 3):
                s += rng.randint(400, 6000)
                oth.append(s)
            ends = [s + 400 for s in oth]
            for s in oth:
                coda(s, 0, 3)
            start = t
            for _ in range(n):
                start += 750 + 1000 + round(rng.expovariate(1 / 3000))
                k2 = bisect_right(ends, start) - 1
                while k2 >= 0 and start - ends[k2] <= 2000:
                    start = ends[k2] + 2000 + rng.randint(10, 1000)
                    k2 = bisect_right(ends, start) - 1
                coda(start, 1, 4)
            continue
        start = t
        for _ in range(n):
            wear.append(start)
            start += 750 + 1000 + round(rng.expovariate(1 / 3000))
        for a, b in zip(wear, wear[1:]):
            E = a + 750
            if rng.random() < 0.5:
                coda(rng.randint(a - 300, E), 0, 3)
            if b - 2400 > E + 1 and rng.random() < 0.7:
                coda(rng.randint(E + 1, b - 2400), 0, 3)
        for s in wear:
            coda(s, 1, 4)
    return rows, dates


def self_test(oc):
    U = oc.U
    T = Tag(oc, [(10 * U, 11 * U, None), (11 * U, 12 * U, None)], [])
    assert T.cov(25 * U // 2, 11 * U)[:2] == (1, 0)              # both began at or before E: pre only
    assert T.cov(25 * U // 2, 11 * U - 1)[:2] == (1, 1)          # the second began 1 tick after E: post too
    assert T.cov(139 * U // 10, 11 * U - 1)[:2] == (0, 1)        # only the second end is in (t - 2, t]
    assert T.cov(14 * U, 0)[:2] == (0, 0)                        # an end exactly 2 s before t is outside the window
    S = Tag(oc, [(10 * U, 11 * U, None)], [])
    assert S.cov(10 * U, 0)[4:] == (1, 1) and S.cov(11 * U - 1, 0)[4] == 1 and S.cov(11 * U, 0)[4] == 0
    assert S.cov(11 * U, 0)[5] == 0 and S.cov(11 * U - 1, 0)[5] == 1   # onset window (t - 1, t]
    rot = tags_from(oc, {"x": {"group": [dict(line=1, focal=0, complete=True, start=10 * U, end=11 * U, ipi=None)]}},
                    {"x": []}, {"x": {1: 21 * U}})["x"]
    assert rot.starts == [20 * U] and rot.ends == [21 * U]       # a rotated row moves as a block
    for kind in ("listener", "caller"):
        rows, dates = world(oc, kind, 7)
        ivs, _, ctx = oc.build(rows, dates, set(), censor_flags=True)
        own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
        rs = oc.risk_sets(ivs)
        b = fit(oc, design(ivs, rs, tags_from(oc, ctx, own)), PRIMARY)
        print(f"synthetic {kind} world: {len(ivs)} intervals, beta_pre {b[0]:.3f}, beta_post {b[1]:.3f}")
        if kind == "listener":
            assert b[0] < 0 and b[1] < 0, b
        else:
            assert b[1] < 0 and abs(b[0]) < 0.2, b
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    m, oc = load(args.data_dir)
    if args.test:
        return self_test(oc)
    run(m, oc, args.data_dir, args.gate)


if __name__ == "__main__":
    main()

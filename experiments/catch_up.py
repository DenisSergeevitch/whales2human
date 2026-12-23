"""Usage: python3 -I experiments/catch_up.py DATA_DIR [--gate | --test]

Catch-up (T-929): do the starts a tag wearer withholds after another whale's coda come back? Bands of time
since the latest other-coda end in the wearer's pause, in T-465's own-cycle model on #901's pooled S19A + S04
cohorts. See catch-up-plan.md. DATA_DIR holds S19A/ and S01/ (checked against catch-up.sha256), S04/*.xls,
t465/own_cycle.py and own-cycle.sha256 from #465 at 82356744, and t738/own_cycle_2018.py from #738 at b9d73c0a
with inputs.sha256 and sensor-shape.sha256. Both code files are checked by SHA-256 and imported unchanged.
Requires xlrd; otherwise the standard library. Nothing is written.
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
NEAR = Fraction(1, 10)                     # ms, T-465's caller check
NAMES = ("b0", "b1", "b2", "b3", "zb", "a", "w", "run", "on")
ALL = tuple(range(9))
BANDS = (0, 1, 2, 3)
NBIN = 16                                  # profile: 0.5 s bins of tau over (0, 8] s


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


def edges(oc):
    """Band upper edges: b0 [0, .25], b1 (.25, 2], b2 (2, 4], b3 (4, 8] s."""
    return (oc.U // 4, 2 * oc.U, 4 * oc.U, 8 * oc.U)


def band_of(oc, tau):
    if tau is None:
        return None
    for k, hi in enumerate(edges(oc)):
        if tau <= hi:
            return k
    return None


def bin_of(oc, tau):
    if tau is None or tau > 8 * oc.U:
        return None
    return 0 if tau <= oc.U // 2 else -(-tau // (oc.U // 2)) - 1


class Tag:
    """Per-tag lists from complete other-voice rows (start, end, ipi) and the wearer's own ends."""

    def __init__(self, oc, others, own):
        self.oc = oc
        rows = sorted(others, key=lambda r: (r[1], r[0]))
        self.ends = [r[1] for r in rows]
        self.starts = [r[0] for r in rows]
        self.ipis = [r[2] for r in rows]
        self.onsets = sorted(r[0] for r in rows)
        self.running = oc.running_index([(r[0], r[1]) for r in rows])
        self.own = own

    def near(self, k, sig):
        return sig is not None and self.ipis[k] is not None and abs(self.ipis[k] - sig) <= NEAR

    def latest(self, t, E, sig=None):
        """x*: the latest end x with E < x <= t (IPI-near rows skipped when sig is given), or None."""
        k = bisect_right(self.ends, t) - 1
        while k >= 0 and self.ends[k] > E:
            if not self.near(k, sig):
                return self.ends[k]
            k -= 1
        return None

    def cov(self, t, E, sig=None, quiet=False, profile=False):
        oc = self.oc
        x = self.latest(t, E, sig)
        tau = None if x is None else t - x
        if quiet and x is not None and oc.count_in(self.onsets, x, t):
            tau = None
        if profile:
            b = bin_of(oc, tau)
            head = tuple(1 if b == k else 0 for k in range(NBIN))
        else:
            b = band_of(oc, tau)
            head = tuple(1 if b == k else 0 for k in BANDS)
        zb = 0
        for k in range(bisect_right(self.ends, t - oc.CUE), bisect_right(self.ends, min(t, E))):
            if not self.near(k, sig):
                zb = 1
                break
        return head + (zb, math.log1p(oc.count_in(self.ends, t - oc.HORIZON, t - oc.CUE)),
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


def design(ivs, rs, tags, sig=None, events_only=False, **kw):
    """Per event: (date, covariate rows of its risk set, position of the event)."""
    out = []
    for i, R, e in rs:
        T = tags[ivs[i]["tag"]]
        members = [i] if events_only else R
        X = [T.cov(ivs[j]["E"] + e, ivs[j]["E"], sig(ivs[j]) if sig else None, **kw) for j in members]
        out.append((ivs[i]["date"], X, members.index(i)))
    return out


def comp(oc, D, which=ALL):
    return oc.compress([(d, [tuple(x[k] for k in which) for x in X], pos) for d, X, pos in D])


def expected(C, beta, bands):
    """O_k and E*_k for k in bands: E* zeroes the band coefficients and keeps the others at beta."""
    O, E = [0] * len(bands), [0.0] * len(bands)
    for _, Xs, ns, xe in C:
        w = [n * math.exp(sum(b * v for k, (b, v) in enumerate(zip(beta, x)) if k not in bands))
             for n, x in zip(ns, Xs)]
        S = sum(w)
        for q, k in enumerate(bands):
            O[q] += xe[k]
            E[q] += sum(wt * x[k] for wt, x in zip(w, Xs)) / S
    return O, E


def catch_up(C, beta):
    """(C, C_8, O, E*) with bands 0..3; C is None when there is no deficit in b1."""
    O, E = expected(C, beta, BANDS)
    deficit = E[1] - O[1]
    if deficit <= 0:
        return None, None, O, E
    return (O[2] - E[2]) / deficit, (O[2] + O[3] - E[2] - E[3]) / deficit, O, E


def jack(values, centre):
    """T-465's jackknife formula: centre +- 1.96 se."""
    mean = sum(values) / len(values)
    se = math.sqrt((len(values) - 1) / len(values) * sum((v - mean) ** 2 for v in values))
    return centre - 1.96 * se, centre + 1.96 * se


def date_jackknife(oc, C):
    """(beta, [HR interval per coefficient], C interval or None)."""
    beta = oc.fit_w(C)
    full = catch_up(C, beta)[0]
    bs, cs = [], []
    for d in sorted({c[0] for c in C}):
        sub = [c for c in C if c[0] != d]
        b = oc.fit_w(sub)
        bs.append(b)
        cs.append(catch_up(sub, b)[0])
    hr = []
    for k in range(len(beta)):
        lo, hi = jack([b[k] for b in bs], beta[k])
        hr.append((math.exp(lo), math.exp(hi)))
    c_int = None if full is None or any(c is None for c in cs) else jack(cs, full)
    return beta, hr, c_int


def sign(x):
    return (x > 0) - (x < 0)


def cohorts(m, oc, data):
    """S19A (T-465, post hoc censor rule) and S04 (T-738) intervals, contexts, own ends and clip map."""
    entries = Path(__file__).with_name("catch-up.sha256").read_text().split()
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


def key_of(v, cohort_of, clip_of):
    return (v["tag"], "cl", v["cl"]) if cohort_of[v["tag"]] == "S19A" else (v["tag"], "clip", clip_of[v["line"]])


def signatures(groups, clip_of):
    """Median coda IPI of the tag's wearer rows outside the case's cluster (S19A) or clip (S04), >= 10 rows."""
    out = {}
    for name, (rows, flagged, ivs, why, ctx) in groups.items():
        for tag, c in ctx.items():
            wear = [r for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None]
            if name == "S19A":
                cl_of = {}
                for ci, (_, _, members) in enumerate(c["clusters"]):
                    for r in members:
                        cl_of[r["line"]] = ci
                keys = {("cl", cl_of[r["line"]]) for r in wear} | {("cl", v["cl"]) for v in ivs if v["tag"] == tag}
                part = {k: [r["ipi"] for r in wear if ("cl", cl_of[r["line"]]) != k] for k in keys}
            else:
                keys = {("clip", clip_of[r["line"]]) for r in wear} | {("clip", clip_of[v["line"]]) for v in ivs if v["tag"] == tag}
                part = {k: [r["ipi"] for r in wear if ("clip", clip_of[r["line"]]) != k] for k in keys}
            for k, vals in part.items():
                if len(vals) >= 10:
                    vals = sorted(vals)
                    n = len(vals)
                    out[(tag,) + k] = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    return out


def prev_gap_strata(groups, ivs):
    """Intervals with cl replaced by the tercile of the wearer's previous gap (3 = none), and the two cuts."""
    prev = {}
    for name, (rows, flagged, c_ivs, why, ctx) in groups.items():
        for tag, c in ctx.items():
            wear = sorted((r for r in c["group"] if r["focal"] == 1), key=lambda r: (r["start"], r["line"]))
            for k in range(1, len(wear)):
                p_ = wear[k - 1]
                if p_["complete"] and wear[k]["start"] > p_["end"]:
                    prev[(tag, wear[k]["line"])] = wear[k]["start"] - p_["end"]
    gaps = sorted(prev[(v["tag"], v["line"])] for v in ivs if (v["tag"], v["line"]) in prev)
    c1, c2 = gaps[len(gaps) // 3], gaps[2 * len(gaps) // 3]
    out = []
    for v in ivs:
        g = prev.get((v["tag"], v["line"]))
        out.append(dict(v, cl=3 if g is None else (0 if g <= c1 else 1 if g <= c2 else 2)))
    return out, c1, c2


def show(oc, label, C, beta, hr=None, c_int=None, unit="date"):
    c, c8, O, E = catch_up(C, beta)
    print(f"== {label}")
    for k in BANDS:
        extra = f" ({unit} jackknife {hr[k][0]:.6f} to {hr[k][1]:.6f})" if hr else ""
        print(f"   {NAMES[k]}: O {O[k]}, E* {E[k]:.6f}, HR {math.exp(beta[k]):.6f}{extra}")
    if c is None:
        print("   C undefined (no deficit in b1)")
    else:
        extra = "" if c_int is None else f" ({unit} jackknife {c_int[0]:.6f} to {c_int[1]:.6f})"
        print(f"   C {c:.6f}{extra}; C_8 {c8:.6f}")
    print("   all coefficients: " + ", ".join(f"{n} {v:.6f}" for n, v in zip(NAMES, beta)))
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

    # outcome-free: risk-set rows per band, and exact band-edge coincidences
    rows_per, on_edge = Counter(), 0
    for i, R, e in rs:
        T = tags[ivs[i]["tag"]]
        for j in R:
            t, E = ivs[j]["E"] + e, ivs[j]["E"]
            x = T.latest(t, E)
            b = band_of(oc, None if x is None else t - x)
            rows_per[(cohort_of[ivs[j]["tag"]], b)] += 1
            on_edge += x is not None and (t - x) in edges(oc)
    for name in groups:
        print(f"{name} risk-set rows by band: " + ", ".join(
            f"{'none' if b is None else NAMES[b]} {rows_per[(name, b)]}" for b in (0, 1, 2, 3, None)))
    print(f"risk-set rows with tau exactly on a band edge: {on_edge}")

    shifts = oc.rotation_shifts(ctx, oc.ROTATIONS)
    rot = [[0] * 4 for _ in rs]
    betas = []
    for shift in shifts:
        tr = tags_from(oc, ctx, own, shift)
        Dr = design(ivs, rs, tr, events_only=gate_only)
        for n, (_, X, pos) in enumerate(Dr):
            for k in BANDS:
                rot[n][k] += X[pos][k]
        if not gate_only:
            betas.append(oc.fit_w(comp(oc, Dr)))
    R = len(shifts)
    E_rot = {}
    for name in ("S19A", "S04", "pooled"):
        pick = [n for n, c in enumerate(ev_cohort) if name in (c, "pooled")]
        E_rot[name] = [sum(rot[n][k] for n in pick) / R for k in BANDS]
        print(f"{name}: events {len(pick)}; rotations {R}: " + ", ".join(
            f"E_rot_{NAMES[k]} {E_rot[name][k]:.6f}" for k in BANDS))
    floor = len(rs) >= 100 and E_rot["pooled"][1] >= 40 and E_rot["pooled"][2] >= 40
    print(f"evidence floor (pooled events >= 100, E_rot_b1 >= 40, E_rot_b2 >= 40): {'met' if floor else 'not met'}")
    if gate_only:
        return

    D = design(ivs, rs, tags)
    for (_, X, _), (i, R_, e) in zip(D, rs):     # T-465's covariates are recovered; its cue unless on an edge
        T = tags[ivs[i]["tag"]]
        for x, j in zip(X, R_):
            z, a, w = oc.covariates(ivs[j]["E"] + e, T.ends, T.own)
            assert (x[5], x[6]) == (a, w)
            assert max(x[0], x[1], x[4]) == z or on_edge
    print("== Reproduction: T-465's model (z, a, w) on each cohort")
    for name, (rows, flagged, c_ivs, why, c_ctx) in groups.items():
        c_rs = oc.risk_sets(c_ivs)
        oth = {t: oc.ends_index(c["group"]) for t, c in c_ctx.items()}
        Dz = oc.design(c_ivs, c_rs, oth, {t: own[t] for t in c_ctx})
        print(f"   {name}: O {oc.observed(Dz)}, E_own {oc.e_own(Dz):.6f}, HR {math.exp(oc.fit(Dz, oc.FULL)[0]):.6f}")

    C = comp(oc, D)
    beta, hr, c_int = date_jackknife(oc, C)
    p_lo = (1 + sum(r[1] <= beta[1] for r in betas)) / (1 + R)
    p_hi = (1 + sum(r[2] >= beta[2] for r in betas)) / (1 + R)
    print(f"intervals {len(ivs)}, events {len(D)}")
    c = show(oc, "Primary (pooled): x = (b0, b1, b2, b3, zb, a, w, run, on), strata = tag", C, beta, hr, c_int)
    for k in BANDS:
        print(f"   {NAMES[k]}: E_rot {E_rot['pooled'][k]:.6f}")
    print(f"   rotation p_lower(b1) {p_lo:.4f}; p_upper(b2) {p_hi:.4f}")
    dom = Counter(d for d, _, _ in D).most_common(1)[0][0]
    b_dom = oc.fit_w([x for x in C if x[0] != dom])
    C04 = comp(oc, [x for x, k in zip(D, ev_cohort) if k == "S04"])
    b04 = oc.fit_w(C04)
    print(f"   without the dominant date {dom}: beta_b2 {b_dom[2]:.6f}; S04 alone: beta_b2 {b04[2]:.6f} "
          f"(S04 E_rot_b2 {E_rot['S04'][2]:.6f})")

    shortage = beta[1] < 0 and p_lo <= 0.05
    if not floor:
        verdict = "evidence gap"
    elif not shortage:
        verdict = "no shortage to recover in this model"
    elif (beta[2] > 0 and p_hi <= 0.05 and c is not None and c >= 0.5 and b_dom[2] > 0
          and (E_rot["S04"][2] < 10 or b04[2] > 0)):
        verdict = "withheld starts return"
    elif p_hi > 0.05 and c is not None and c <= 0.25 and c_int is not None and c_int[1] < 0.5:
        verdict = "withheld starts are lost"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")

    print("-- reported, not decisive")
    for name in ("S19A", "S04"):
        Dc = [x for x, k in zip(D, ev_cohort) if k == name]
        Cc = comp(oc, Dc)
        if name == "S19A":
            bc, hc, ci = date_jackknife(oc, Cc)
            unit = "date"
        else:
            bc = oc.fit_w(Cc)
            iv4 = [v for v in ivs if cohort_of[v["tag"]] == "S04"]
            keys = sorted({clip_of[v["line"]] for v in iv4 if v["event"]})
            bs, cs = [], []
            for key in keys:
                sub = [v for v in iv4 if clip_of[v["line"]] != key]
                Cs = comp(oc, design(sub, oc.risk_sets(sub), tags))
                b = oc.fit_w(Cs)
                bs.append(b)
                cs.append(catch_up(Cs, b)[0])
            hc = []
            for k in range(len(bc)):
                lo, hi = jack([b[k] for b in bs], bc[k])
                hc.append((math.exp(lo), math.exp(hi)))
            full = catch_up(Cc, bc)[0]
            ci = None if full is None or any(x is None for x in cs) else jack(cs, full)
            unit = "clip"
        show(oc, f"{name} alone ({unit} jackknife)", Cc, bc, hc, ci, unit)
    b7 = oc.fit_w(comp(oc, D, ALL[:7]))
    show(oc, "Without run and on", comp(oc, D, ALL[:7]), b7 + [0.0, 0.0])
    Cq = comp(oc, design(ivs, rs, tags, quiet=True))
    show(oc, "Quiet-since bands", Cq, oc.fit_w(Cq))
    ivt, c1, c2 = prev_gap_strata(groups, ivs)
    rst = oc.risk_sets(ivt, local=True)
    Ct = comp(oc, design(ivt, rst, tags))
    show(oc, f"Previous-gap strata (tag x tercile, cuts {float(Fraction(c1, oc.U)):.3f} and "
         f"{float(Fraction(c2, oc.U)):.3f} s; level 3 = no previous gap)", Ct, oc.fit_w(Ct))
    sigs = signatures(groups, clip_of)
    Cs = comp(oc, design(ivs, rs, tags, sig=lambda v: sigs.get(key_of(v, cohort_of, clip_of))))
    show(oc, "Caller check (IPI-near codas ignored for x* and zb)", Cs, oc.fit_w(Cs))
    Dp = design(ivs, rs, tags, profile=True)
    Cp = comp(oc, Dp, tuple(range(NBIN + 5)))
    bp = oc.fit_w(Cp)
    bsp = [oc.fit_w([x for x in Cp if x[0] != d]) for d in sorted({x[0] for x in Cp})]
    print("== Profile: 16 bins of tau (0.5 s; first closed at 0), same other covariates")
    for k in range(NBIN):
        lo, hi = jack([b[k] for b in bsp], bp[k])
        n_ev = sum(X[pos][k] for _, X, pos in Dp)
        print(f"   ({k / 2:.1f}, {(k + 1) / 2:.1f}] s: O {n_ev}, HR {math.exp(bp[k]):.6f} "
              f"(date jackknife {math.exp(lo):.6f} to {math.exp(hi):.6f})")


def world(oc, kind, seed, tags=4, n=400):
    """Synthetic rows, times in ms. Wearer: 4-click codas (0.75 s), gaps 1 s + Exp(3 s). Other: 3-click
    codas (0.4 s). null and postpone: other codas begin every 1-10 s at random. postpone: a wearer start
    0.25-2 s after the latest other end in its pause moves to that end + U(2, 4) s, repeated. caller: an
    other coda ends 0.5-2 s into each wearer gap longer than 6 s, with probability 0.7, and nowhere else."""
    rng = random.Random(seed)
    ms = oc.U // 1000
    rows, dates = [], {}
    for k in range(tags):
        tag, line = f"syn{k}", 0
        dates[tag] = f"2020-01-{k + 1:02d}"

        def coda(start, focal, clicks):
            nonlocal line
            line += 1
            gap = "0.25" if focal else "0.2"
            rows.append(oc.make_row(k * 100000 + line, tag, clicks, [gap] * (clicks - 1), start * ms, focal, dates[tag]))

        oth = []
        if kind != "caller":
            s = 10_000
            for _ in range(n * 3):
                s += rng.randint(1000, 10000)
                oth.append(s)
                coda(s, 0, 3)
        ends = [s + 400 for s in oth]
        start, prev_end, wear = 10_000, None, []
        for _ in range(n):
            if prev_end is not None:
                start = prev_end + 1000 + round(rng.expovariate(1 / 3000))
                while kind == "postpone":
                    j = bisect_right(ends, start) - 1
                    if j < 0 or ends[j] <= prev_end or not 250 < start - ends[j] <= 2000:
                        break
                    start = ends[j] + rng.randint(2000, 4000)
            wear.append(start)
            coda(start, 1, 4)
            prev_end = start + 750
        if kind == "caller":
            for a, b in zip(wear, wear[1:]):
                E = a + 750
                if b - E > 6000 and rng.random() < 0.7:
                    coda(E + rng.randint(500, 2000) - 400, 0, 3)
    return rows, dates


def self_test(oc):
    U = oc.U
    T = Tag(oc, [(9 * U, 10 * U, None), (11 * U, 12 * U, None)], [])
    assert T.latest(13 * U, 9 * U) == 12 * U and T.latest(13 * U, 12 * U) is None
    assert T.cov(12 * U, 11 * U)[:5] == (1, 0, 0, 0, 0)                 # tau 0: b0
    assert T.cov(12 * U + U // 4, 11 * U)[:5] == (1, 0, 0, 0, 0)        # tau 0.25: still b0
    assert T.cov(12 * U + U // 4 + 1, 11 * U)[:5] == (0, 1, 0, 0, 0)    # just after: b1
    assert T.cov(14 * U, 11 * U)[:5] == (0, 1, 0, 0, 0)                 # tau 2: b1
    assert T.cov(14 * U + 1, 11 * U)[:5] == (0, 0, 1, 0, 0)             # b2
    assert T.cov(16 * U + 1, 11 * U)[:5] == (0, 0, 0, 1, 0)             # b3
    assert T.cov(20 * U + 1, 11 * U)[:5] == (0, 0, 0, 0, 0)             # beyond 8 s
    assert T.cov(13 * U, 12 * U)[:5] == (0, 0, 0, 0, 1)                 # end at E: zb, no band
    assert T.cov(14 * U, 12 * U)[:5] == (0, 0, 0, 0, 0)                 # zb window (t - 2, t] excludes t - 2
    assert T.cov(105 * U // 10, 9 * U)[:5] == (0, 1, 0, 0, 0)           # earlier end only: tau 0.5
    assert T.cov(125 * U // 10, 9 * U)[:5] == (0, 1, 0, 0, 0)           # the later end replaces it (b2 -> b1)
    Q = Tag(oc, [(9 * U, 10 * U, None), (11 * U, 12 * U, None)], [])
    assert Q.cov(115 * U // 10, 9 * U, quiet=True)[:4] == (0, 0, 0, 0)  # another coda began after x*
    assert Q.cov(115 * U // 10, 9 * U)[:4] == (0, 1, 0, 0)
    S = Tag(oc, [(9 * U, 10 * U, Fraction(5, 2)), (11 * U, 12 * U, Fraction(31, 10))], [])
    assert S.cov(13 * U, 9 * U, sig=Fraction(31, 10))[:4] == (0, 0, 1, 0)   # near row skipped: x* = 10 s
    assert bin_of(oc, 0) == 0 and bin_of(oc, U // 2) == 0 and bin_of(oc, U // 2 + 1) == 1
    assert bin_of(oc, 8 * U) == 15 and bin_of(oc, 8 * U + 1) is None
    assert Tag(oc, [(10 * U, 11 * U, None)], []).cov(11 * U - 1, 0)[7:] == (1, 1)
    rot = tags_from(oc, {"x": {"group": [dict(line=1, focal=0, complete=True, start=10 * U, end=11 * U, ipi=None)]}},
                    {"x": []}, {"x": {1: 21 * U}})["x"]
    assert rot.starts == [20 * U] and rot.ends == [21 * U]              # a rotated row moves as a block
    for kind in ("null", "postpone", "caller"):
        rows, dates = world(oc, kind, 7)
        ivs, _, ctx = oc.build(rows, dates, set(), censor_flags=True)
        own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
        rs = oc.risk_sets(ivs)
        C = comp(oc, design(ivs, rs, tags_from(oc, ctx, own)))
        b = oc.fit_w(C)
        c, c8, O, E = catch_up(C, b)
        cs = "undefined" if c is None else f"{c:.3f}"
        print(f"synthetic {kind} world: {len(ivs)} intervals, beta_b1 {b[1]:.3f}, beta_b2 {b[2]:.3f}, C {cs} "
              f"(O_b1 {O[1]}, E*_b1 {E[1]:.1f}, O_b2 {O[2]}, E*_b2 {E[2]:.1f})")
        if kind == "null":
            assert abs(b[1]) < 0.25 and abs(b[2]) < 0.25, b
        elif kind == "postpone":
            assert b[1] < 0 and b[2] > 0 and c is not None and c >= 0.5, (b, c)
        else:
            assert b[1] < 0 and c is not None and c <= 0.25, (b, c)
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

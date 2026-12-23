"""Usage: python3 -I experiments/matched_wearer.py DATA_DIR [--gate | --test | --placebo-wj | --null LABELS]

Matched replies and the tag wearer (T-959): does another voice's coda that copies the wearer's last coda (T-131's
rule) change the wearer's start rate at equal time in its own calling cycle? See matched-wearer-plan.md. DATA_DIR
holds T-929's inputs (S19A/, S01/, S04/, t465/, t738/) and t929/catch_up.py with t929/catch-up.sha256 from #929 at
d1959e3a. catch_up.py is checked by SHA-256 and imported unchanged; it checks and imports T-465's and T-738's code.
Requires xlrd; otherwise the standard library. Nothing is written.
"""

import argparse
import hashlib
import math
import random
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

T929 = "033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667"
NAMES = ("m", "u", "x", "b0", "zb", "a", "w", "run", "on")
PERMS, SEED = 499, 131
MATCHED, UNMATCHED, UNKNOWN = 1, 0, None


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


def match(q, W, rule="rhythm"):
    """T-131's rule: MATCHED, UNMATCHED or UNKNOWN (fewer than 3 clicks or an incomplete gap vector)."""
    if q["n"] < 3 or W["n"] < 3 or not q["complete"] or not W["complete"]:
        return UNKNOWN
    if q["n"] != W["n"]:
        return UNMATCHED
    if rule == "count":
        return MATCHED
    Dq, DW = q["end"] - q["start"], W["end"] - W["start"]
    ok = all(10 * abs(gq * DW - gw * Dq) <= Dq * DW for gq, gw in zip(q["gaps"], W["gaps"]))
    return MATCHED if ok else UNMATCHED


def wclass(n):
    """Click-count level of the wearer coda: 0 = 3-4, 1 = 5, 2 = 6-40, 3 = fewer than 3."""
    return 3 if n < 3 else 0 if n <= 4 else 1 if n == 5 else 2


class Setup:
    """Cue codas (complete other rows ending inside a retained silence), their silence and risk-row links."""

    def __init__(self, cu, oc, groups, own, clip_of):
        self.cu, self.oc = cu, oc
        self.ivs = groups["S19A"][2] + groups["S04"][2]
        self.ctx = {**groups["S19A"][4], **groups["S04"][4]}
        self.cohort_of = {t: name for name in groups for t in groups[name][4]}
        self.tags = cu.tags_from(oc, self.ctx, own)
        self.row = {(t, r["line"]): r for t, c in self.ctx.items() for r in c["group"]}
        self.others = {}                     # tag -> other rows sorted by (end, start, line)
        for t, c in self.ctx.items():
            self.others[t] = sorted((r for r in c["group"] if r["focal"] == 0 and r["complete"]),
                                    key=lambda r: (r["end"], r["start"], r["line"]))
        by_tag = defaultdict(list)
        for j, v in enumerate(self.ivs):
            by_tag[v["tag"]].append(j)
        self.silence = {}                    # (tag, other index) -> interval index it ends in
        for t, js in by_tag.items():
            js = sorted(js, key=lambda j: self.ivs[j]["E"])
            Es = [self.ivs[j]["E"] for j in js]
            for k, r in enumerate(self.others[t]):
                p = bisect_right(Es, r["end"] - 1) - 1   # largest E < end
                if p >= 0:
                    j = js[p]
                    if r["end"] <= self.ivs[j]["E"] + self.ivs[j]["L"]:
                        self.silence[(t, k)] = j
        self.ends = {t: [r["end"] for r in rows] for t, rows in self.others.items()}

    def status(self, rule="rhythm", placebo=False, near=None):
        """{(tag, k): status} for cue codas, against the silence's opening wearer coda (or the placebo coda)."""
        out = {}
        for (t, k), j in self.silence.items():
            q = self.others[t][k]
            if near is not None and near(t, j, q):
                out[(t, k)] = UNKNOWN
                continue
            if placebo:
                W = self.placebo_coda(t, q)
                out[(t, k)] = UNKNOWN if W is None else match(q, W, rule)
            else:
                out[(t, k)] = match(q, self.row[(t, self.ivs[j]["line"])], rule)
        return out

    def placebo_coda(self, t, q):
        """The wearer's latest complete coda ending at least 60 s before q's end, or None."""
        wear = [r for r in self.ctx[t]["group"] if r["focal"] == 1 and r["complete"]
                and r["end"] <= q["end"] - 60 * self.oc.U]
        return max(wear, key=lambda r: (r["end"], r["line"])) if wear else None

    def base(self, rs):
        """Per event: (date, [(cue key or None, in window, b0, zb, a, w, run, on)], pos)."""
        oc, U = self.oc, self.oc.U
        out = []
        for i, R, e in rs:
            t = self.ivs[i]["tag"]
            T, ends = self.tags[t], self.ends[t]
            X = []
            for j in R:
                E, tt = self.ivs[j]["E"], self.ivs[j]["E"] + e
                c = T.cov(tt, E)
                k = bisect_right(ends, tt) - 1
                key, tau = None, None
                if k >= 0 and ends[k] > E:
                    key, tau = (t, k), tt - ends[k]
                X.append((key, tau is not None and U // 4 < tau <= 8 * U, c[0]) + c[4:])
            out.append((self.ivs[i]["date"], X, R.index(i)))
        return out


def design(B, status):
    """Rows (m, u, x, b0, zb, a, w, run, on) from base rows and cue-coda statuses."""
    out = []
    for d, X, pos in B:
        rows = []
        for key, win, *rest in X:
            s = status.get(key, UNKNOWN) if win else "out"
            rows.append((1 if s == MATCHED else 0, 1 if s == UNMATCHED else 0, 1 if s is UNKNOWN else 0) + tuple(rest))
        out.append((d, rows, pos))
    return out


def comp(oc, D):
    return oc.compress(D)


def jack(values, centre):
    mean = sum(values) / len(values)
    se = math.sqrt((len(values) - 1) / len(values) * sum((v - mean) ** 2 for v in values))
    return centre - 1.96 * se, centre + 1.96 * se


def delta_fit(oc, D):
    b = oc.fit_w(comp(oc, D))
    return b[0] - b[1], b


def delta_jackknife(oc, D):
    C = comp(oc, D)
    b = oc.fit_w(C)
    ds = [(lambda bb: bb[0] - bb[1])(oc.fit_w([c for c in C if c[0] != d])) for d in sorted({c[0] for c in C})]
    return b[0] - b[1], jack(ds, b[0] - b[1]), b


def units(S, status):
    """Permutation groups: sorted (tag, cluster) -> cue keys with known status in end order."""
    g = defaultdict(list)
    for key, j in S.silence.items():
        if status[key] is not UNKNOWN:
            g[(S.ivs[j]["tag"], S.ivs[j]["cl"])].append(key)
    for k in g:
        g[k].sort(key=lambda key: (S.others[key[0]][key[1]]["end"], S.others[key[0]][key[1]]["line"]))
    return [g[k] for k in sorted(g)]


def permute(oc, B, status, groups, n=PERMS, seed=SEED):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        st = dict(status)
        for keys in groups:
            labels = [status[k] for k in keys]
            rng.shuffle(labels)
            for k, lab in zip(keys, labels):
                st[k] = lab
        out.append(delta_fit(oc, design(B, st))[0])
    return out


def pvals(d, null):
    lo = (1 + sum(x <= d for x in null)) / (1 + len(null))
    hi = (1 + sum(x >= d for x in null)) / (1 + len(null))
    return lo, hi, min(1.0, 2 * min(lo, hi))


def cue_counts(S, status, label):
    c = Counter()
    for (t, k), j in S.silence.items():
        W = S.row[(t, S.ivs[j]["line"])]
        s = {MATCHED: "matched", UNMATCHED: "unmatched", UNKNOWN: "unknown"}[status[(t, k)]]
        c[(S.cohort_of[t], s)] += 1
        c[("W clicks " + ("3-4", "5", "6-40", "1-2")[wclass(W["n"])], s)] += 1
    rows = sorted({k[0] for k in c})
    print(f"{label} cue codas ending inside retained silences: " + "; ".join(
        f"{r}: matched {c[(r, 'matched')]}, unmatched {c[(r, 'unmatched')]}, unknown {c[(r, 'unknown')]}" for r in rows))
    return sum(c[(r, 'matched')] for r in ("S19A", "S04")), sum(c[(r, 'unmatched')] for r in ("S19A", "S04"))


def run(cu, m, oc, data, gate_only):
    groups, own, clip_of = cu.cohorts(m, oc, data)
    S = Setup(cu, oc, groups, own, clip_of)
    for name in groups:
        iv = groups[name][2]
        print(f"{name}: intervals {len(iv)}, starts {sum(v['event'] for v in iv)}, dates {len({v['date'] for v in iv})}")
    ties = sum(1 for t, e in S.ends.items() for a, b in zip(e, e[1:]) if a == b)
    print(f"other codas sharing an end time with the previous one: {ties}")
    st = S.status()
    n_m, n_u = cue_counts(S, st, "Primary rule:")
    st2 = S.status(rule="count")
    cue_counts(S, st2, "Secondary rule (click count):")
    G = units(S, st)
    print(f"permutation units (tag x cluster with a known-status cue coda): {len(G)}")
    floor = n_m >= 50 and n_u >= 50
    print(f"evidence floor (>= 50 matched and >= 50 unmatched cue codas): {'met' if floor else 'not met'}")
    if gate_only:
        return

    rs = oc.risk_sets(S.ivs)
    B = S.base(rs)
    D = design(B, st)
    for (_, X, _), (i, R, e) in zip(D, rs):            # b0, zb and the rest equal T-929's columns
        T = S.tags[S.ivs[i]["tag"]]
        for x, j in zip(X, R):
            c = T.cov(S.ivs[j]["E"] + e, S.ivs[j]["E"])
            assert x[3:] == (c[0],) + c[4:] and x[0] + x[1] + x[2] == c[1] + c[2] + c[3]
    d, ci, beta = delta_jackknife(oc, D)
    null = permute(oc, B, st, G)
    lo, hi, two = pvals(d, null)
    dates = Counter(dd for dd, _, _ in D)
    dom = dates.most_common(1)[0][0]
    d_dom = delta_fit(oc, [x for x in D if x[0] != dom])[0]
    cohort = [S.cohort_of[S.ivs[i]["tag"]] for i, _, _ in rs]
    d04 = delta_fit(oc, [x for x, c in zip(D, cohort) if c == "S04"])[0]
    m04 = sum(1 for (t, k) in S.silence if S.cohort_of[t] == "S04" and st[(t, k)] == MATCHED)
    O = [sum(X[pos][k] for _, X, pos in D) for k in range(3)]
    Eo = [sum(sum(x[k] for x in X) / len(X) for _, X, _ in D) for k in range(3)]
    print("== Primary (pooled): x = (m, u, x, b0, zb, a, w, run, on), strata = tag")
    for k in range(3):
        print(f"   {NAMES[k]}: O {O[k]}, E_own {Eo[k]:.6f}, HR {math.exp(beta[k]):.6f}")
    print("   all coefficients: " + ", ".join(f"{n} {v:.6f}" for n, v in zip(NAMES, beta)))
    print(f"   Delta {d:.6f} (ratio {math.exp(d):.6f}; date jackknife {ci[0]:.6f} to {ci[1]:.6f}); permutation "
          f"p_lower {lo:.4f}, p_upper {hi:.4f}, p_two {two:.4f}")
    print(f"   without the dominant date {dom}: Delta {d_dom:.6f}; S04 alone: Delta {d04:.6f} (S04 matched cue codas {m04})")
    if not floor:
        verdict = "evidence gap"
    elif two <= 0.05 and d > 0 and d_dom > 0 and (m04 < 15 or d04 > 0):
        verdict = "a matched coda brings the wearer's next coda sooner"
    elif two <= 0.05 and d < 0 and d_dom < 0 and (m04 < 15 or d04 < 0):
        verdict = "a matched coda delays the wearer's next coda"
    else:
        verdict = "no difference detected"
    print(f"VERDICT: {verdict}")

    print("-- reported, not decisive")
    D2 = design(B, st2)
    d2, ci2, _ = delta_jackknife(oc, D2)
    lo2, hi2, two2 = pvals(d2, permute(oc, B, st2, units(S, st2)))
    print(f"   secondary rule (click count): Delta {d2:.6f} (jackknife {ci2[0]:.6f} to {ci2[1]:.6f}); permutation p_two {two2:.4f}")
    U = oc.U
    Dsplit = []
    for (i, R, e), (dd, X, pos) in zip(rs, D):
        t = S.ivs[i]["tag"]
        ends = S.ends[t]
        rows = []
        for j, x in zip(R, X):
            tt, E = S.ivs[j]["E"] + e, S.ivs[j]["E"]
            k = bisect_right(ends, tt) - 1
            band = [0, 0, 0]
            if k >= 0 and ends[k] > E:
                tau = tt - ends[k]
                if U // 4 < tau <= 2 * U:
                    band[0] = 1
                elif 2 * U < tau <= 4 * U:
                    band[1] = 1
                elif 4 * U < tau <= 8 * U:
                    band[2] = 1
            rows.append(tuple(x[0] * b for b in band) + tuple(x[1] * b for b in band) + x[2:])
        Dsplit.append((dd, rows, pos))
    bs = oc.fit_w(comp(oc, Dsplit))
    print("   band split HR (matched | unmatched): " + "; ".join(
        f"{lab} {math.exp(bs[q]):.6f} | {math.exp(bs[3 + q]):.6f}" for q, lab in enumerate(("0.25-2 s", "2-4 s", "4-8 s"))))
    ivt = [dict(v, cl=wclass(S.row[(v["tag"], v["line"])]["n"])) for v in S.ivs]
    rst = oc.risk_sets(ivt, local=True)
    dst, _ = delta_fit(oc, design(S.base(rst), st))
    print(f"   strata tag x W click class (3-4, 5, 6-40): Delta {dst:.6f}")
    for name in ("S19A", "S04"):
        Dc = [x for x, c in zip(D, cohort) if c == name]
        dc, bc = delta_fit(oc, Dc)
        print(f"   {name} alone: Delta {dc:.6f} (HR m {math.exp(bc[0]):.6f}, u {math.exp(bc[1]):.6f})")
    stp = S.status(placebo=True)
    dp, cip, _ = delta_jackknife(oc, design(B, stp))
    print(f"   placebo (wearer coda ending >= 60 s before the cue): Delta {dp:.6f} (jackknife {cip[0]:.6f} to {cip[1]:.6f})")
    sigs = cu.signatures(groups, clip_of)

    def near(t, j, q):
        sig = sigs.get(cu.key_of(S.ivs[j], S.cohort_of, clip_of))
        return sig is not None and q["ipi"] is not None and abs(q["ipi"] - sig) <= cu.NEAR
    stc = S.status(near=near)
    dc_, cic, bc_ = delta_jackknife(oc, design(B, stc))
    print(f"   caller check (IPI-near cue codas unknown): Delta {dc_:.6f} (jackknife {cic[0]:.6f} to {cic[1]:.6f}); "
          f"HR m {math.exp(bc_[0]):.6f}, u {math.exp(bc_[1]):.6f}")
    cue_counts(S, stc, "   caller check:")


def placebo_wj(cu, m, oc, data):
    """Post hoc, added after scoring following review: can the placebo coda be W_j itself? Follow-up is capped at
    T-465's HORIZON (60 s), so a cue coda ends at most 60 s after E_j and only W_j could end >= 60 s before it."""
    groups, own, clip_of = cu.cohorts(m, oc, data)
    S = Setup(cu, oc, groups, own, clip_of)
    U = oc.U
    lag = max(S.others[t][k]["end"] - S.ivs[j]["E"] for (t, k), j in S.silence.items())
    print(f"longest retained follow-up {max(v['L'] for v in S.ivs) / U:.2f} s (HORIZON {oc.HORIZON / U:.0f} s); "
          f"latest cue coda end {lag / U:.2f} s after E_j")
    same = sum(1 for (t, k), j in S.silence.items()
               if (W := S.placebo_coda(t, S.others[t][k])) is not None and W["line"] == S.ivs[j]["line"])
    print(f"placebo coda is the silence's opening coda W_j: {same} of {len(S.silence)} cue codas")
    cue_counts(S, S.status(placebo=True), "Placebo:")


def null_shape(cu, m, oc, data, labels):
    """Post hoc, added after the maintainer's review: where the permuted Delta lie, for the real cue ("copied") or for
    the placebo coda's labels, by the scored run's own permutation procedure."""
    groups, own, clip_of = cu.cohorts(m, oc, data)
    S = Setup(cu, oc, groups, own, clip_of)
    B, status = S.base(oc.risk_sets(S.ivs)), S.status(placebo=labels == "placebo")
    d, _ = delta_fit(oc, design(B, status))
    null = sorted(permute(oc, B, status, units(S, status)))

    def at(share):
        i, rest = divmod(share * (len(null) - 1), 1)
        return null[int(i)] + rest * (null[min(int(i) + 1, len(null) - 1)] - null[int(i)])
    lo, hi, two = pvals(d, null)
    print(f"{labels} labels: Delta {d:.6f}; {len(null)} permutations: mean {sum(null) / len(null):.6f}, central 95% "
          f"{at(0.025):.6f} to {at(0.975):.6f}, range {null[0]:.6f} to {null[-1]:.6f}; permutation p_lower {lo:.4f}, "
          f"p_upper {hi:.4f}, p_two {two:.4f}")


def world(oc, kind, seed, tags=4, n=400):
    """Wearer 4-click codas (gaps 0.25 s), gaps 1 s + Exp(3 s). Other codas begin every 1-10 s, half 4-click with
    the wearer's rhythm, half 3-click at 0.2 s. match: a wearer start planned more than 0.25 s after the latest
    matched other end in its silence moves, with probability 0.5, to that end + U(0.25, 2) s."""
    rng = random.Random(seed)
    ms = oc.U // 1000
    rows, dates = [], {}
    for k in range(tags):
        tag, line = f"syn{k}", 0
        dates[tag] = f"2020-01-{k + 1:02d}"

        def coda(start, focal, clicks, gap):
            nonlocal line
            line += 1
            rows.append(oc.make_row(k * 100000 + line, tag, clicks, [gap] * (clicks - 1), start * ms, focal, dates[tag]))

        s, mends = 10_000, []
        for _ in range(n * 3):
            s += rng.randint(1000, 10000)
            if rng.random() < 0.5:
                coda(s, 0, 4, "0.25")
                mends.append(s + 750)
            else:
                coda(s, 0, 3, "0.2")
        start, prev_end = 10_000, None
        for _ in range(n):
            if prev_end is not None:
                start = prev_end + 1000 + round(rng.expovariate(1 / 3000))
                if kind == "match":
                    j = bisect_right(mends, start) - 1
                    if j >= 0 and mends[j] > prev_end and start - mends[j] > 250 and rng.random() < 0.5:
                        start = mends[j] + rng.randint(250, 2000)
            coda(start, 1, 4, "0.25")
            prev_end = start + 750
    return rows, dates


def self_test(cu, oc):
    U = oc.U
    W = oc.make_row(1, "t", 4, ["0.2", "0.2", "0.4"], 0, 1)
    assert match(oc.make_row(2, "t", 4, ["0.2", "0.2", "0.4"], 0, 0), W) == MATCHED
    assert match(oc.make_row(3, "t", 4, ["0.1", "0.1", "0.2"], 0, 0), W) == MATCHED          # same proportions
    # normalised gaps 0.25, 0.25, 0.5 vs 0.36, 0.25, 0.39: first differs by 0.11
    assert match(oc.make_row(4, "t", 4, ["0.36", "0.25", "0.39"], 0, 0), W) == UNMATCHED
    assert match(oc.make_row(5, "t", 4, ["0.35", "0.25", "0.40"], 0, 0), W) == MATCHED       # 0.10 exactly
    assert match(oc.make_row(6, "t", 5, ["0.2", "0.2", "0.2", "0.4"], 0, 0), W) == UNMATCHED
    assert match(oc.make_row(7, "t", 2, ["0.2"], 0, 0), W) is UNKNOWN
    assert match(oc.make_row(8, "t", 5, ["0.2", "0.2", "0.2", "0.4"], 0, 0), W, "count") == UNMATCHED
    assert match(oc.make_row(9, "t", 4, ["0.36", "0.25", "0.39"], 0, 0), W, "count") == MATCHED
    for kind in ("null", "match"):
        rows, dates = world(oc, kind, 7)
        ivs, why, ctx = oc.build(rows, dates, set(), censor_flags=True)
        own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
        S = Setup(cu, oc, {"S19A": (rows, set(), ivs, why, ctx), "S04": (rows[:0], set(), [], Counter(), {})}, own, {})
        st = S.status()
        B = S.base(oc.risk_sets(S.ivs))
        d, b = delta_fit(oc, design(B, st))
        nm = sum(1 for s in st.values() if s == MATCHED)
        print(f"synthetic {kind} world: {len(ivs)} intervals, matched cue codas {nm}, Delta {d:.3f} "
              f"(HR m {math.exp(b[0]):.3f}, u {math.exp(b[1]):.3f})")
        assert (d > 0) if kind == "match" else (abs(d) < 0.25), d
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--placebo-wj", action="store_true", help="post hoc check, added after scoring")
    mode.add_argument("--null", choices=("copied", "placebo"), help="post hoc: where the permuted Delta lie")
    args = parser.parse_args()
    cu, m, oc = load(args.data_dir)
    if args.test:
        return self_test(cu, oc)
    if args.placebo_wj:
        return placebo_wj(cu, m, oc, args.data_dir)
    if args.null:
        return null_shape(cu, m, oc, args.data_dir, args.null)
    run(cu, m, oc, args.data_dir, args.gate)


if __name__ == "__main__":
    main()

"""Post hoc review diagnostics for T-532 (prolong.py). Not part of the frozen plan.

Added after the independent recount by @siriusfreak on #532. Every analysis here
was chosen after the frozen result was known, on the same recordings, so all of
it is exploratory and none of it changes the frozen verdict.

    python3 -I experiments/prolong_review.py "$D" [--rotations 199] [--jobs 3] [--part all]

Parts (--part): two | delay | split | ladder | power | all.

Reuses the frozen scorer's loader, selection, features, ridge fit, jackknife and
rotation draws (same seed and draw order), so the step table is identical to the
one prolong.py scores.
"""
import argparse
import bisect
import csv
import importlib.util
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

_spec = importlib.util.spec_from_file_location("prolong", Path(__file__).with_name("prolong.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

EARLY = P.U // 2                  # post hoc split: first entry < 0.5 s after the wearer's c1
NEAR = P.U // 5                   # 0.2 s, for the delay description only


# ---------------------------------------------------------------- helpers

def jk_or(X, Y, D, p, col=-1):
    """Fit on all, date jackknife on column col; returns (beta, lo, hi, se)."""
    b = P.fit(X, Y, p)[col]
    dates = sorted(set(D))
    bs = []
    for d in dates:
        idx = [i for i, dd in enumerate(D) if dd != d]
        bs.append(P.fit([X[i] for i in idx], [Y[i] for i in idx], p)[col])
    k = len(bs)
    mb = sum(bs) / k
    se = math.sqrt((k - 1) / k * sum((x - mb) ** 2 for x in bs))
    return b, math.exp(b - 1.96 * se), math.exp(b + 1.96 * se), se


def fmt(b, lo=None, hi=None):
    s = f"OR {math.exp(b):.3f}"
    if lo is not None:
        s += f" ({lo:.3f}-{hi:.3f})"
    return s


def first_entry(steps, O):
    """Per step: onset of the first unflagged other-voice row in (c1, t], or None."""
    out = []
    for s in steps:
        on = O[s["tag"]][0]
        i = bisect.bisect_right(on, s["c1"])
        out.append(on[i] if i < len(on) and on[i] <= s["t"] else None)
    return out


def split_cols(steps, O, X):
    """Replace z by (z_early, z_late) by the delay of the first entry."""
    fe = first_entry(steps, O)
    Xs = []
    for s, x, e in zip(steps, X, fe):
        ze = 1.0 if e is not None and e - s["c1"] < EARLY else 0.0
        zl = 1.0 if e is not None and e - s["c1"] >= EARLY else 0.0
        Xs.append(x[:-1] + [ze, zl])
    return Xs


def drop_cols(X, names, keep_z=True):
    """Remove named base columns (by FULL_NAMES index)."""
    idx = [P.FULL_NAMES.index(n) for n in names]
    return [[v for j, v in enumerate(x) if j not in idx] for x in X]


# ---------------------------------------------------------------- parts

def part_two(ctx_all, out, R, jobs):
    steps, ctx, flagged, O, X, Y, D = ctx_all
    Xc, Yc = P.features(steps, O, "two")
    p = P.NB + 1
    b, lo, hi, se = jk_or(Xc, Yc, D, p)
    out(f"[two] 2-click cue: cue steps {int(sum(x[-1] for x in Xc))}, beta_z {b:+.6f}, "
        f"{fmt(b, lo, hi)}, jackknife SE {se:.6f}")
    if R:
        start = P.fit(Xc, Yc, p)
        shifts = P.rotation_shifts(ctx, R)
        rb = []
        for rot in shifts:
            Or = P.other_index(ctx, flagged, rot)
            Xr, Yr = P.features(steps, Or, "two")
            rb.append(P.fit(Xr, Yr, p, start=start)[-1])
        pp = (1 + sum(1 for v in rb if v <= b)) / (1 + R)
        pr = (1 + sum(1 for v in rb if v >= b)) / (1 + R)
        out(f"[two] rotations {R}: mean beta_rot {sum(rb) / R:+.6f}; p_pred {pp:.4f}; p_rev {pr:.4f}")


def ipi_rule(rows_csv):
    """#71 rule pieces: coda IPI (median nonzero IPI, ms), tag signature, delta."""
    ipi, devs = {}, []
    with open(rows_csv, encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            v = []
            for j in range(1, 41):
                s = r[f"IPI{j}"].strip()
                if s:
                    try:
                        x = float(s)
                    except ValueError:
                        continue
                    if x > 0:
                        v.append(x)
            if v:
                m = statistics.median(v)
                ipi[line] = (r["Tag"], r["Focal"].strip(), m)
                devs.extend(abs(x - m) for x in v)
    delta = max(0.05, 3 * statistics.median(devs))
    sig = {}
    by = defaultdict(list)
    for line, (tag, foc, m) in ipi.items():
        if foc == "1.0":
            by[tag].append(m)
    for tag, v in by.items():
        if len(v) >= 10:
            sig[tag] = statistics.median(v)
    return ipi, sig, delta


def coda_types(rows_csv):
    with open(rows_csv, encoding="utf-8-sig", newline="") as f:
        return {line: r["guy_coda_type"].strip() for line, r in enumerate(csv.DictReader(f), 2)}


def part_delay(ctx_all, out, R, root):
    steps, ctx, flagged, O, X, Y, D = ctx_all
    fe = first_entry(steps, O)
    # first entry per entered coda = entry at its first cue step
    first = {}
    for s, x, e in zip(steps, X, fe):
        if x[-1] and s["line"] not in first:
            first[s["line"]] = (s, e)
    dl = sorted((e - s["c1"]) / P.U for s, e in first.values())
    n = len(dl)
    q = lambda f: dl[min(n - 1, int(f * (n - 1) + 0.5))]
    out(f"[delay] entered codas {n}; delay of first entry after c1 (s): "
        f"min {dl[0]:.3f}, q25 {q(.25):.3f}, median {statistics.median(dl):.3f}, "
        f"q75 {q(.75):.3f}, max {dl[-1]:.3f}")
    for lim in (0.1, 0.2, 0.3, 0.5, 1.0, 2.0):
        c = sum(1 for v in dl if v < lim)
        out(f"[delay]   < {lim:.1f} s: {c}/{n} ({100 * c / n:.1f}%)")
    early_obs = sum(1 for s, x, e in zip(steps, X, fe) if x[-1] and e - s["c1"] < EARLY)
    out(f"[delay] cue steps whose first entry is < 0.5 s after c1: {early_obs} of "
        f"{int(sum(x[-1] for x in X))}")
    if R:
        cnt, tot = [], []
        for rot in P.rotation_shifts(ctx, R):
            Or = P.other_index(ctx, flagged, rot)
            Xr, _ = P.features(steps, Or)
            fr = first_entry(steps, Or)
            cnt.append(sum(1 for s, x, e in zip(steps, Xr, fr) if x[-1] and e - s["c1"] < EARLY))
            tot.append(sum(x[-1] for x in Xr))
        out(f"[delay] rotations {R}: early cue steps mean {sum(cnt) / R:.1f} "
            f"(min {min(cnt)}, max {max(cnt)}); all cue steps mean {sum(tot) / R:.1f}")
    # same-voice share by the #71 IPI rule
    ipi, sig, delta = ipi_rule(Path(root) / P.S19A)
    # entering row = the other-voice row whose onset is the first entry
    rows_by = {}
    for tag, c in ctx.items():
        for r in c["others"]:
            if r["line"] not in flagged:
                rows_by.setdefault((tag, r["start"]), []).append(r["line"])
    same = scored = 0
    for s, e in first.values():
        tag = s["tag"]
        if tag not in sig:
            continue
        lines = [l for l in rows_by.get((tag, e), []) if l in ipi]
        if not lines:
            continue
        scored += 1
        if abs(ipi[lines[0]][2] - sig[tag]) <= 2 * delta:
            same += 1
    out(f"[delay] #71 IPI rule (delta {delta:.4f} ms; same voice if |coda IPI - wearer "
        f"signature| <= 2 delta): {same}/{scored} first entries "
        f"({100 * same / max(1, scored):.1f}%) look like the wearer's own voice; "
        f"{n - scored} not scorable (no IPI or no signature)")


def part_split(ctx_all, out, R, root):
    steps, ctx, flagged, O, X, Y, D = ctx_all
    Xs = split_cols(steps, O, X)
    p = P.NB + 2
    ne = int(sum(x[-2] for x in Xs))
    nl = int(sum(x[-1] for x in Xs))
    be, loe, hie, _ = jk_or(Xs, Y, D, p, -2)
    bl, lol, hil, _ = jk_or(Xs, Y, D, p, -1)
    out(f"[split] early cue steps {ne}: {fmt(be, loe, hie)}; late cue steps {nl}: {fmt(bl, lol, hil)}")
    if R:
        start = P.fit(Xs, Y, p)
        re_, rl = [], []
        for rot in P.rotation_shifts(ctx, R):
            Or = P.other_index(ctx, flagged, rot)
            Xr, Yr = P.features(steps, Or)
            b = P.fit(split_cols(steps, Or, Xr), Yr, p, start=start)
            re_.append(b[-2])
            rl.append(b[-1])
        two = lambda obs, v: min(1.0, 2 * min((1 + sum(1 for x in v if x <= obs)) / (1 + R),
                                              (1 + sum(1 for x in v if x >= obs)) / (1 + R)))
        out(f"[split] rotations {R}: early p (two-sided) {two(be, re_):.4f}; "
            f"late p_pred {(1 + sum(1 for x in rl if x <= bl)) / (1 + R):.4f}, "
            f"two-sided {two(bl, rl):.4f}")
    # without lg / lr
    Xn = drop_cols(Xs, ["lg", "lr"])
    pn = p - 2
    be2, lo2, hi2, _ = jk_or(Xn, Y, D, pn, -2)
    bl2, lo3, hi3, _ = jk_or(Xn, Y, D, pn, -1)
    out(f"[split] without lg, lr: early {fmt(be2, lo2, hi2)}; late {fmt(bl2, lo3, hi3)}")
    # pre-entry pace: percentile of the last completed wearer gap before the entry,
    # among all retained steps at the same click index (lg ranks)
    by_k = defaultdict(list)
    for s, x in zip(steps, X):
        by_k[s["k"]].append(x[P.FULL_NAMES.index("lg")])
    for k in by_k:
        by_k[k].sort()
    fe = first_entry(steps, O)
    seen, pe, pl, none_e = set(), [], [], 0
    for s, x, e in zip(steps, X, fe):
        if not x[-1] or s["line"] in seen:
            continue
        seen.add(s["line"])
        wc = s["W"]["clicks"]
        j = bisect.bisect_right(wc, e)       # clicks at or before the entry onset
        if j < 2:
            if e - s["c1"] < EARLY:
                none_e += 1
            continue
        k = j
        g = math.log((wc[j - 1] - wc[j - 2]) / P.U)
        ref = by_k.get(k) or by_k[max(by_k)]
        pct = bisect.bisect_left(ref, g) / len(ref)
        (pe if e - s["c1"] < EARLY else pl).append(pct)
    out(f"[split] pre-entry gap percentile (same click index): early median "
        f"{statistics.median(pe):.2f} (n {len(pe)}; {none_e} early entries before click 2 have no gap), "
        f"late median {statistics.median(pl):.2f} (n {len(pl)})")
    # own coda type x click diagnostic (type label uses the whole coda: look-ahead)
    ct = coda_types(Path(root) / P.S19A)
    top = [t for t, _ in Counter(ct[s["line"]] for s in steps).most_common(6)]
    Xt = []
    for s, x in zip(steps, Xs):
        t = ct[s["line"]]
        extra = []
        for ty in top:
            for kk in range(2, 9):
                extra.append(1.0 if (t == ty and s["k"] == kk) else 0.0)
        Xt.append(x[:P.NB] + extra + x[P.NB:])
    pt = len(Xt[0])
    bte, lte, hte, _ = jk_or(Xt, Y, D, pt, -2)
    btl, ltl, htl, _ = jk_or(Xt, Y, D, pt, -1)
    out(f"[split] + own coda type x click (top 6 types {top}; diagnostic, look-ahead): "
        f"early {fmt(bte, lte, hte)}; late {fmt(btl, ltl, htl)}")
    idx = [i for i, s in enumerate(steps) if ct[s["line"]] == "1+1+3"]
    Xi, Yi, Di = [Xs[i] for i in idx], [Y[i] for i in idx], [D[i] for i in idx]
    bi = P.fit(Xi, Yi, p)
    out(f"[split] within 1+1+3 codas ({len({steps[i]['line'] for i in idx})} codas, {len(idx)} steps, "
        f"early cue {int(sum(x[-2] for x in Xi))}, late cue {int(sum(x[-1] for x in Xi))}): "
        f"early OR {math.exp(bi[-2]):.3f}, late OR {math.exp(bi[-1]):.3f}")


def part_ladder(ctx_all, out, root):
    steps, ctx, flagged, O, X, Y, D = ctx_all
    kcols = ["k2", "k3", "k4", "k5", "k6", "k7", "k8", "k9+", "kl"]
    sets = [
        ("click index only", kcols),
        ("+ own previous length (eq, gt, mm)", kcols + ["eq", "gt", "mm"]),
        ("+ gaps (lg, lr)", kcols + ["eq", "gt", "mm", "lg", "lr"]),
        ("full frozen model (+ a, act)", P.BASE_NAMES),
        ("full minus lg", [n for n in P.BASE_NAMES if n != "lg"]),
        ("full minus lg, lr", [n for n in P.BASE_NAMES if n not in ("lg", "lr")]),
    ]
    for label, names in sets:
        idx = [P.FULL_NAMES.index(n) for n in names] + [len(P.FULL_NAMES) - 1]
        Xn = [[x[j] for j in idx] for x in X]
        b, lo, hi, _ = jk_or(Xn, Y, D, len(idx))
        out(f"[ladder] {label}: {fmt(b, lo, hi)}")
    tags = sorted({s["tag"] for s in steps})
    Xt = [x[:-1] + [1.0 if s["tag"] == t else 0.0 for t in tags[1:]] + [x[-1]]
          for s, x in zip(steps, X)]
    b = P.fit(Xt, Y, len(Xt[0]))[-1]
    out(f"[ladder] full + tag fixed effects: OR {math.exp(b):.3f}")
    # click x previous own length (m capped at 9, missing as its own level)
    Xm = []
    for s, x in zip(steps, X):
        W = s["W"]
        m = None
        if x[P.FULL_NAMES.index("mm")] == 0.0:
            m = "eq" if x[P.FULL_NAMES.index("eq")] else ("gt" if x[P.FULL_NAMES.index("gt")] else "lt")
        extra = [1.0 if (s["k"] == kk and m == lev) else 0.0
                 for kk in range(2, 9) for lev in ("eq", "gt")]
        Xm.append(x[:-1] + extra + [x[-1]])
    b = P.fit(Xm, Y, len(Xm[0]))[-1]
    out(f"[ladder] full + click x previous-length interactions: OR {math.exp(b):.3f}")


def part_power(ctx_all, out):
    steps, ctx, flagged, O, X, Y, D = ctx_all
    se, _ = P.jackknife(X, Y, D)
    z80 = 1.96 + 0.8416
    out(f"[power] jackknife SE {se:.4f}; OR detectable with 80% power at two-sided 5%: "
        f"{math.exp(-z80 * se):.3f} and {math.exp(z80 * se):.3f}")
    nd = statistics.NormalDist()
    # refutation branch 1: beta >= 0 and exp(beta - 1.96 se) > 0.75
    thr = max(0.0, math.log(0.75) + 1.96 * se)
    for true_or in (1.0, 0.9, 0.8, 0.75):
        mu = math.log(true_or)
        pr = 1 - nd.cdf((thr - mu) / se)
        out(f"[power] true OR {true_or:.2f}: P(refutation rule 1 fires) ~ {pr:.2f} (normal approx.)")
    tags = Counter(s["tag"] for s, x in zip(steps, X) if x[-1])
    out(f"[power] cue steps by tag (top 4): {tags.most_common(4)} of {sum(tags.values())}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--rotations", type=int, default=P.ROTATIONS)
    ap.add_argument("--part", default="all")
    a = ap.parse_args()
    rows = P.load(Path(a.root), P.manifest())
    tdate = P.tag_dates(rows)
    flagged = P.flag_duplicates(rows, tdate)
    steps, why, swhy, ctx = P.build(rows, tdate, flagged)
    O = P.other_index(ctx, flagged)
    X, Y = P.features(steps, O)
    D = [s["date"] for s in steps]
    print(f"steps {len(X)}, stops {sum(Y)}, cue steps {int(sum(x[-1] for x in X))} (as prolong.py)")
    c = (steps, ctx, flagged, O, X, Y, D)
    parts = ["two", "delay", "split", "ladder", "power"] if a.part == "all" else a.part.split(",")
    for part in parts:
        if part == "two":
            part_two(c, print, a.rotations, 1)
        elif part == "delay":
            part_delay(c, print, a.rotations, a.root)
        elif part == "split":
            part_split(c, print, a.rotations, a.root)
        elif part == "ladder":
            part_ladder(c, print, a.root)
        elif part == "power":
            part_power(c, print)
        else:
            raise SystemExit(f"unknown part {part}")


if __name__ == "__main__":
    main()

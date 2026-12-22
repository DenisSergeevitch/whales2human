"""Does the tag wearer follow the coda it just heard? A time-mirror test.

Scores the frozen plan in heard-coda-plan.md on the Sharma et al. dialogue
table (S01). Pass the original CSV. Standard library only. Times in seconds.

For each eligible wearer coda w the forward forecast uses the wearer's
previous coda and the last coda from another role that ended before w began.
The mirror control predicts the same w from the wearer's next coda and the
first other-role coda that began after w ended. Shared drift looks the same
in both directions. Following the heard coda does not.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict, namedtuple
from itertools import product
from pathlib import Path
from statistics import fmean

SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
WINDOW = 16.0   # seconds, the W03 window for a previous call
ECHO_LAG = 1.0  # an echo-like copy starts within 1 s after a wearer coda
ECHO_GAP = .002 # and repeats all of its gaps within 2 ms

# Development dates from experiments/README.md. The later six were opened for
# F04. Their dates come from the Date field of the S19A retagged table
# (corrected in review: sw115, sw133 and sw134 are 2016, not 2015).
DAY = {
    "sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
    "sw061": "2015-03-02", "sw078": "2015-03-19", "sw085": "2015-03-26",
    "sw090": "2015-03-31",
    "sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10",
    "sw115": "2016-04-24", "sw133": "2016-05-12", "sw134": "2016-05-13",
}
# One view per date, the tag with the most eligible targets (counted from
# timing and roles only, before any relation between whales was computed).
PRIMARY = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
OTHER_VIEWS = ["sw106b", "sw119b", "sw078b", "sw078c", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133a", "sw134a"]
REASONS = ["no previous", "no next", "no heard", "no unheard", "different roles"]

Coda = namedtuple("Coda", "row role on end x n gaps")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{path.name} differs from the S01 release in SOURCES.md")
    files = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        # Row numbers count the header as row one, as elsewhere in the project.
        for row, r in enumerate(csv.DictReader(stream), start=2):
            n, on, dur = int(r["nClicks"]), float(r["TsTo"]), float(r["Duration"])
            if n < 2:
                # Deviation recorded in the plan: eight one-click rows have no
                # duration. They are dropped before eligibility.
                continue
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            files[r["REC"][:9]].append(Coda(row, r["Whale"], on, on + dur, math.log(dur), n, gaps))
    for codas in files.values():
        codas.sort(key=lambda c: (c.on, c.row))
    return files


def is_echo(c, wearer):
    return any(v.on < c.on <= v.on + ECHO_LAG and v.n == c.n
               and all(abs(a - b) < ECHO_GAP for a, b in zip(v.gaps, c.gaps)) for v in wearer)


def disputed_rows(files):
    """Wearer codas that another tag on the same date also credits to its wearer.

    Added in review. Same click count and every gap within 2 ms, on any clock.
    Both rows of a match are flagged, because either credit may be wrong.
    """
    by_day = defaultdict(list)
    for name, codas in files.items():
        if name[:5] in DAY:
            by_day[name[:5]] += [(name[:6], c) for c in codas if c.role == "1"]
    out = set()
    for items in by_day.values():
        for i, (tag, c) in enumerate(items):
            for tag2, d in items[i + 1:]:
                if tag != tag2 and c.n == d.n and all(abs(a - b) < ECHO_GAP for a, b in zip(c.gaps, d.gaps)):
                    out.update((c.row, d.row))
    return out


def opportunities(files, tag, disputed=frozenset()):
    """Return paired targets, abstentions, echo exclusions and unpaired sets.

    With `disputed`, a window abstains if w⁻, w or w⁺ carries a disputed credit.
    The frozen run passes none.
    """
    paired, forward, mirror = [], [], []
    abstain, echoes = Counter(), 0
    date = DAY[tag[:5]]
    for name in sorted(f for f in files if f.startswith(tag)):
        W = [c for c in files[name] if c.role == "1"]
        others = [c for c in files[name] if c.role != "1"]
        O = [c for c in others if not is_echo(c, W)]
        echoes += len(others) - len(O)
        for i, w in enumerate(W):
            wm = W[i - 1] if i > 0 and w.on - W[i - 1].on <= WINDOW else None
            wp = W[i + 1] if i + 1 < len(W) and W[i + 1].end - w.end <= WINDOW else None
            H = [c for c in O if wm and c.on > wm.on and c.end < w.on]
            U = [c for c in O if wp and c.on > w.end and c.end < wp.end]
            h = max(H, key=lambda c: (c.end, c.row)) if H else None
            u = min(U, key=lambda c: (c.on, c.row)) if U else None
            base = dict(date=date, tag=tag, file=name, w=w)
            if h:
                forward.append(dict(base, wm=wm, h=h))
            if u:
                mirror.append(dict(base, wp=wp, u=u))
            reason = ("no previous" if not wm else "no next" if not wp
                      else "disputed wearer" if {wm.row, w.row, wp.row} & disputed
                      else "no heard" if not h else "no unheard" if not u
                      else "different roles" if h.role != u.role else None)
            if reason:
                abstain[reason] += 1
                continue
            # Screening history: the wearer's coda before w⁻ and h's role in between.
            wmm = W[i - 2] if i > 1 and wm.on - W[i - 2].on <= WINDOW else None
            wmm = None if wmm and wmm.row in disputed else wmm
            Hm = [c for c in O if wmm and c.role == h.role and c.on > wmm.on and c.end < wm.on]
            hm = max(Hm, key=lambda c: (c.end, c.row)) if Hm else None
            paired.append(dict(base, wm=wm, h=h, wp=wp, u=u, wmm=wmm, hm=hm))
    return paired, abstain, echoes, forward, mirror


def solve(A, b):
    """Gaussian elimination with partial pivoting for a small normal system."""
    k = len(b)
    M = [row[:] + [v] for row, v in zip(A, b)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            raise ValueError("Singular design")
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[i][k] / M[i][i] for i in range(k)]


def fit(rows, y):
    X = [[1.0, *r] for r in rows]
    k = len(X[0])
    A = [[sum(x[p] * x[q] for x in X) for q in range(k)] for p in range(k)]
    return solve(A, [sum(x[p] * t for x, t in zip(X, y)) for p in range(k)])


def predict(beta, r):
    return beta[0] + sum(b * v for b, v in zip(beta[1:], r))


MODELS = {
    "B": lambda t: [t["wm"].x],
    "H": lambda t: [t["wm"].x, t["h"].x],
    "B'": lambda t: [t["wp"].x],
    "U'": lambda t: [t["wp"].x, t["u"].x],
    "Bu": lambda t: [t["wm"].x, t["u"].x],
    "H4": lambda t: [t["wm"].x, t["h"].x, t["wmm"].x, t["hm"].x],
}


def lodo(targets, names, override=None):
    """Leave one date out. Returns squared errors per target per model."""
    feats = {m: [(override or MODELS)[m](t) for t in targets] for m in names}
    y = [t["w"].x for t in targets]
    err = {m: [None] * len(targets) for m in names}
    for d in sorted({t["date"] for t in targets}):
        train = [i for i, t in enumerate(targets) if t["date"] != d]
        test = [i for i, t in enumerate(targets) if t["date"] == d]
        for m in names:
            beta = fit([feats[m][i] for i in train], [y[i] for i in train])
            for i in test:
                err[m][i] = (y[i] - predict(beta, feats[m][i])) ** 2
    return err


def frozen(train, test, names):
    """Fit on one set and score another. Used once for the reused dates."""
    err = {}
    for m in names:
        beta = fit([MODELS[m](t) for t in train], [t["w"].x for t in train])
        err[m] = [(t["w"].x - predict(beta, MODELS[m](t))) ** 2 for t in test]
    return err


def contrasts(targets, err):
    gain = [b - h for b, h in zip(err["B"], err["H"])]
    k = [g - (b - u) for g, b, u in zip(gain, err["B'"], err["U'"])]
    return gain, k


def by_date(targets, values):
    out = defaultdict(list)
    for t, v in zip(targets, values):
        out[t["date"]].append(v)
    return dict(sorted(out.items()))


def sign_flip_tail(targets, k):
    sums = [sum(v) for v in by_date(targets, k).values()]
    observed = sum(sums)
    hits = sum(sum(s * v for s, v in zip(signs, sums)) >= observed - 1e-12
               for signs in product((1, -1), repeat=len(sums)))
    return hits, 2 ** len(sums)


def rotation_tail(targets, err, draws=999, seed=0):
    rng = random.Random(seed)
    observed = fmean(b - h for b, h in zip(err["B"], err["H"]))
    groups = defaultdict(list)
    for i, t in enumerate(targets):
        groups[t["date"]].append(i)
    at_least = 0
    for _ in range(draws):
        rotated = [None] * len(targets)
        for d in sorted(groups):
            idx = groups[d]
            shift = rng.randrange(len(idx))
            for j, i in enumerate(idx):
                rotated[i] = targets[idx[(j + shift) % len(idx)]]["h"].x
        model = {"H": lambda t, r=rotated, pos={id(t): i for i, t in enumerate(targets)}:
                 [t["wm"].x, r[pos[id(t)]]]}
        e = lodo(targets, ["H"], override=model)["H"]
        at_least += fmean(b - h for b, h in zip(err["B"], e)) >= observed - 1e-12
    return (1 + at_least) / (draws + 1)


def summary(label, targets, err=None):
    err = err or lodo(targets, ["B", "H", "B'", "U'"])
    gain, k = contrasts(targets, err)
    dates_g, dates_k = by_date(targets, gain), by_date(targets, k)
    eq_g = fmean(fmean(v) for v in dates_g.values())
    eq_k = fmean(fmean(v) for v in dates_k.values())
    print(f"{label}: {len(targets)} targets on {len(dates_k)} dates. "
          f"G = {fmean(gain):+.5f}, Δ = {fmean(k):+.5f} "
          f"(equal-weight dates G {eq_g:+.5f}, Δ {eq_k:+.5f})")
    return gain, k


def challenge(targets, k, err, later, kl, el, views):
    """Post hoc. Written after the frozen decision had been printed once."""
    print("\nPost hoc challenges (added after seeing the frozen result, not part of the decision)")
    rows = lambda t: "/".join(str(t[c].row) for c in ("wm", "h", "w", "u", "wp"))
    order = sorted(range(len(k)), key=lambda i: -k[i])
    total = sum(k)
    print(f"  a. Targets with k > 0: {sum(v > 0 for v in k)}, k < 0: {sum(v < 0 for v in k)}, "
          f"sum {total:+.4f}")
    for i in order[:3] + order[-3:]:
        t = targets[i]
        print(f"     {t['date']} {t['tag']} rows {rows(t)} clicks "
              + "/".join(str(t[c].n) for c in ("wm", "h", "w", "u", "wp"))
              + f" k {k[i]:+.4f} ({k[i] / total:+.0%} of the sum)")
    for drop in (1, 2, 3):
        keep = [t for j, t in enumerate(targets) if j not in order[:drop]]
        g2, k2 = contrasts(keep, lodo(keep, ["B", "H", "B'", "U'"]))
        hh, nn = sign_flip_tail(keep, k2)
        print(f"  b. Without the {drop} largest positive target(s), refitted: "
              f"G {fmean(g2):+.5f}, Δ {fmean(k2):+.5f}, sign-flip {hh}/{nn}")
    worst = []
    for j in range(len(targets)):
        keep = targets[:j] + targets[j + 1:]
        worst.append(fmean(contrasts(keep, lodo(keep, ["B", "H", "B'", "U'"]))[1]))
    print(f"  c. Dropping any one target, Δ ranges {min(worst):+.5f} to {max(worst):+.5f}")
    ae = {m: [math.sqrt(e) for e in err[m]] for m in ("B", "H", "B'", "U'")}
    ga, ka = contrasts(targets, ae)
    ha, na = sign_flip_tail(targets, ka)
    print(f"  d. Absolute instead of squared error: G {fmean(ga):+.5f}, Δ {fmean(ka):+.5f}, "
          f"sign-flip {ha}/{na}")
    lo = sorted(range(len(kl)), key=lambda i: -kl[i])
    for i in lo[:2]:
        t = later[i]
        print(f"  e. Reused-date top target {t['date']} {t['tag']} rows {rows(t)} clicks "
              + "/".join(str(t[c].n) for c in ("wm", "h", "w", "u", "wp"))
              + f" k {kl[i]:+.4f} of sum {sum(kl):+.4f}")
    ae_l = {m: [math.sqrt(e) for e in el[m]] for m in ("B", "H", "B'", "U'")}
    kal = contrasts(later, ae_l)[1]
    hl, nl = sign_flip_tail(later, kal)
    print(f"     Reused dates without the top target: Δ {fmean(kl[i] for i in lo[1:]):+.5f}; "
          f"absolute error Δ {fmean(kal):+.5f}, sign-flip {hl}/{nl}; "
          f"targets with k > 0: {sum(v > 0 for v in kl)}, k < 0: {sum(v < 0 for v in kl)}")
    # Exploratory, coda type by click count: does the wearer switch to the type
    # it just heard more often than to the type that comes after it?
    for label, group in (("development", targets), ("reused", later)):
        f_sw = [t for t in group if t["h"].n != t["wm"].n]
        m_sw = [t for t in group if t["u"].n != t["wp"].n]
        print(f"  f. {label}: heard type differs from w⁻ in {len(f_sw)}; w takes the heard type "
              f"{sum(t['w'].n == t['h'].n for t in f_sw)}, keeps w⁻ type {sum(t['w'].n == t['wm'].n for t in f_sw)}. "
              f"Mirror: u differs from w⁺ in {len(m_sw)}; w has u's type {sum(t['w'].n == t['u'].n for t in m_sw)}, "
              f"w⁺ type {sum(t['w'].n == t['wp'].n for t in m_sw)}")
    fw = [t for tag in PRIMARY for t in views[tag][3] if t["h"].n != t["wm"].n]
    mr = [t for tag in PRIMARY for t in views[tag][4] if t["u"].n != t["wp"].n]
    print(f"     unpaired development: forward {sum(t['w'].n == t['h'].n for t in fw)}/{len(fw)} take the heard type, "
          f"{sum(t['w'].n == t['wm'].n for t in fw)} keep their own; mirror {sum(t['w'].n == t['u'].n for t in mr)}/{len(mr)} "
          f"share the later type, {sum(t['w'].n == t['wp'].n for t in mr)} share w⁺")


def corrected(files, draws):
    """Review correction (2026-12-21). Screen disputed wearer credits, then refit.

    Printed beside the frozen result, which it does not replace.
    """
    disputed = disputed_rows(files)
    print("\nReview correction, after the frozen result: drop any window whose previous, target or next "
          "wearer coda is also credited to the wearer of another tag that day")
    views = {tag: opportunities(files, tag, disputed) for tag in PRIMARY + LATER}
    for tag in PRIMARY + LATER:
        flagged = sum(c.row in disputed for f in files if f.startswith(tag) for c in files[f])
        paired, abstain = views[tag][:2]
        print(f"  {tag} {DAY[tag[:5]]} disputed wearer codas {flagged:3d} | eligible {len(paired):3d} "
              f"| windows dropped as disputed {abstain['disputed wearer']}")
    targets = [t for tag in PRIMARY for t in views[tag][0]]
    later = [t for tag in LATER for t in views[tag][0]]
    err = lodo(targets, ["B", "H", "B'", "U'"])
    gain, k = summary("  Screened development", targets, err)
    hits, total = sign_flip_tail(targets, k)
    rot = rotation_tail(targets, err, draws) if draws else float("nan")
    print(f"  Date sign-flip tail for Δ: {hits}/{total} = {hits/total:.4f}; rotation tail for G: {rot:.3f}; "
          f"codas with k > 0: {sum(v > 0 for v in k)}, k < 0: {sum(v < 0 for v in k)}")
    dg, dk = by_date(targets, gain), by_date(targets, k)
    drops = []
    for d in dg:
        rest = [t for t in targets if t["date"] != d]
        g2, k2 = contrasts(rest, lodo(rest, ["B", "H", "B'", "U'"]))
        drops.append(fmean(k2))
        print(f"  {d}  n {len(dg[d]):3d}  G {fmean(dg[d]):+.5f}  Δ {fmean(dk[d]):+.5f}"
              f"  | without: G {fmean(g2):+.5f}  Δ {fmean(k2):+.5f}")
    keep = [t for t in targets if t["w"].row != 3419]
    if len(keep) < len(targets):
        g3, k3 = contrasts(keep, lodo(keep, ["B", "H", "B'", "U'"]))
        h3, n3 = sign_flip_tail(keep, k3)
        print(f"  Without the target in row 3419, refitted: G {fmean(g3):+.5f}, Δ {fmean(k3):+.5f}, sign-flip {h3}/{n3}")
    G, D = fmean(gain), fmean(k)
    coverage = sum(len(v) >= 5 for v in dk.values())
    verdict = ("not evaluated, because --draws 0 skips the rotation test" if not draws else
               "coverage gap" if coverage < 3 else
               "H1 supported" if D > 0 and hits / total <= .05 and all(x > 0 for x in drops) and G > 0 and rot <= .05
               else "H1 fails in this sample" if D <= 0 or G <= 0 else "inconclusive")
    print(f"  Frozen rule applied to the screened sample: {verdict}. Dates with at least five targets: {coverage}.")
    same = [t for t in targets if len({t[c].n for c in ("wm", "h", "w", "u", "wp")}) == 1]
    if len({t["date"] for t in same}) > 1:
        summary("  Same click count throughout", same)
    el = frozen(targets, later, ["B", "H", "B'", "U'"])
    gl, kl = summary("  Reused dates, models fitted on the screened development set", later, el)
    hl, nl = sign_flip_tail(later, kl)
    top = max(range(len(kl)), key=lambda i: kl[i])
    rest = [v for i, v in enumerate(kl) if i != top]
    print(f"     sign-flip {hl}/{nl}; largest contribution row {later[top]['w'].row} ({later[top]['tag']}) "
          f"k {kl[top]:+.4f} of {sum(kl):+.4f}; without it Δ {fmean(rest):+.5f}")
    return disputed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dialogues", type=Path, help="S01 sperm-whale-dialogues.csv")
    ap.add_argument("--details", action="store_true", help="print every eligible target")
    ap.add_argument("--draws", type=int, default=999, help="rotation draws (default 999)")
    ap.add_argument("--targets-csv", type=Path, help="write row locators of all scored targets")
    ap.add_argument("--challenge", action="store_true",
                    help="post hoc checks added after the frozen result was seen")
    args = ap.parse_args()
    files = load(args.dialogues)

    views = {tag: opportunities(files, tag) for tag in PRIMARY + OTHER_VIEWS + LATER}
    print("Eligible wearer codas per view, abstentions by first failing reason, echo-like exclusions")
    for tag in PRIMARY + OTHER_VIEWS + LATER:
        paired, abstain, echoes, fw, mr = views[tag]
        kind = "primary" if tag in PRIMARY else "other view" if tag in OTHER_VIEWS else "reused date"
        print(f"  {tag} {DAY[tag[:5]]} {kind:11s} eligible {len(paired):3d} | "
              + ", ".join(f"{r} {abstain[r]}" for r in REASONS)
              + f" | echo {echoes} | forward-only {len(fw)}, mirror-only {len(mr)}")

    targets = [t for tag in PRIMARY for t in views[tag][0]]
    err = lodo(targets, ["B", "H", "B'", "U'", "Bu"])
    print("\nPrimary, leave one date out (log duration, squared error)")
    for m in ["B", "H", "B'", "U'"]:
        print(f"  MSE {m:2s} {fmean(err[m]):.5f}")
    gain, k = summary("  Pooled", targets, err)
    for m, cols in [("H", "intercept, w⁻, h"), ("U'", "intercept, w⁺, u")]:
        beta = fit([MODELS[m](t) for t in targets], [t["w"].x for t in targets])
        print(f"  All-date fit {m}: " + ", ".join(f"{c} {b:+.3f}" for c, b in zip(cols.split(", "), beta)))
    hits, total = sign_flip_tail(targets, k)
    print(f"  Date sign-flip tail for Δ: {hits}/{total} = {hits/total:.4f}")
    rot = rotation_tail(targets, err, args.draws) if args.draws else float("nan")
    print(f"  Rotation tail for G: {rot:.3f} ({args.draws} draws, seed 0)")

    print("\nBy date: n, G, Δ, and both after refitting without that date")
    dg, dk = by_date(targets, gain), by_date(targets, k)
    drops = []
    for d in dg:
        rest = [t for t in targets if t["date"] != d]
        g2, k2 = contrasts(rest, lodo(rest, ["B", "H", "B'", "U'"]))
        drops.append((fmean(g2), fmean(k2)))
        print(f"  {d}  n {len(dg[d]):3d}  G {fmean(dg[d]):+.5f}  Δ {fmean(dk[d]):+.5f}"
              f"  | without: G {fmean(g2):+.5f}  Δ {fmean(k2):+.5f}")

    G, D = fmean(gain), fmean(k)
    coverage = sum(len(v) >= 5 for v in dk.values())
    if not args.draws:
        verdict = "not evaluated, because --draws 0 skips the rotation test"
    elif coverage < 3:
        verdict = "coverage gap"
    elif D > 0 and hits / total <= .05 and all(x[1] > 0 for x in drops) and G > 0 and rot <= .05:
        verdict = "H1 supported"
    elif D <= 0 or G <= 0:
        verdict = "H1 fails in this sample"
    else:
        verdict = "inconclusive"
    print(f"\nDecision (frozen rule): {verdict}. Dates with at least five targets: {coverage}.")

    print("\nSecondary checks")
    same = [t for t in targets if len({t[c].n for c in ("wm", "h", "w", "u", "wp")}) == 1]
    if len({t["date"] for t in same}) > 1:
        g1, k1 = summary("  1. Same click count", same)
        h1, n1 = sign_flip_tail(same, k1)
        print(f"     sign-flip tail {h1}/{n1}")
    fw = [t for tag in PRIMARY for t in views[tag][3]]
    mr = [t for tag in PRIMARY for t in views[tag][4]]
    ef, em = lodo(fw, ["B", "H"]), lodo(mr, ["B'", "U'"])
    gf = fmean(b - h for b, h in zip(ef["B"], ef["H"]))
    gm = fmean(b - u for b, u in zip(em["B'"], em["U'"]))
    print(f"  2. Unpaired: forward {len(fw)} targets G {gf:+.5f}; mirror {len(mr)} targets "
          f"G' {gm:+.5f}; Δ {gf - gm:+.5f}")
    for d in sorted({t["date"] for t in fw}):
        f_ = [b - h for t, b, h in zip(fw, ef["B"], ef["H"]) if t["date"] == d]
        m_ = [b - u for t, b, u in zip(mr, em["B'"], em["U'"]) if t["date"] == d]
        print(f"     {d} forward n {len(f_):3d} G {fmean(f_):+.5f} | mirror n {len(m_):3d} "
              f"G' {fmean(m_) if m_ else float('nan'):+.5f}")
    gu = fmean(b - x for b, x in zip(err["B"], err["Bu"]))
    print(f"  3. Plain unheard control B + u: gain {gu:+.5f} vs heard {G:+.5f}")
    scr = [t for t in targets if t["wmm"] and t["hm"]]
    if len({t["date"] for t in scr}) > 1:
        es = lodo(scr, ["H", "H4"])
        print(f"  4. Screening: {len(scr)} targets on {len({t['date'] for t in scr})} dates. "
              f"MSE H {fmean(es['H']):.5f}, with w⁻⁻ and h⁻ {fmean(es['H4']):.5f}, "
              f"improvement {fmean(es['H']) - fmean(es['H4']):+.5f}")
    print("  5. Substituting another wearer on the same date")
    for alt in OTHER_VIEWS:
        swapped = [t for t in targets if t["date"] != DAY[alt[:5]]] + views[alt][0]
        gs, ks = contrasts(swapped, lodo(swapped, ["B", "H", "B'", "U'"]))
        print(f"     {alt} ({len(views[alt][0])} targets): G {fmean(gs):+.5f}  Δ {fmean(ks):+.5f}")
    later = [t for tag in LATER for t in views[tag][0]]
    el = frozen(targets, later, ["B", "H", "B'", "U'"])
    gl, kl = summary("  6. Reused later dates, frozen models", later, el)
    hl, nl = sign_flip_tail(later, kl)
    print(f"     sign-flip tail {hl}/{nl}")
    for d, v in by_date(later, kl).items():
        print(f"     {d}  n {len(v):3d}  G {fmean(by_date(later, gl)[d]):+.5f}  Δ {fmean(v):+.5f}")

    disputed = corrected(files, args.draws)

    if args.challenge:
        challenge(targets, k, err, later, kl, el, views)

    if args.details:
        print("\nEvery primary target: date tag rows w⁻ h w u w⁺ | squared errors B H B' U' | k")
        for t, *e, kk in zip(targets, err["B"], err["H"], err["B'"], err["U'"], k):
            rows = " ".join(str(t[c].row) for c in ("wm", "h", "w", "u", "wp"))
            print(f"  {t['date']} {t['tag']} {rows} | " + " ".join(f"{v:.4f}" for v in e) + f" | {kk:+.4f}")
    if args.targets_csv:
        with args.targets_csv.open("w", newline="") as out:
            wr = csv.writer(out, lineterminator="\n")
            wr.writerow(["set", "date", "tag", "row_prev", "row_heard", "row_target",
                         "row_unheard", "row_next", "same_clicks", "disputed_wearer"])
            for label, group in (("development", targets), ("reused", later)):
                for t in group:
                    wr.writerow([label, t["date"], t["tag"], *(t[c].row for c in ("wm", "h", "w", "u", "wp")),
                                 int(len({t[c].n for c in ("wm", "h", "w", "u", "wp")}) == 1),
                                 int(bool({t[c].row for c in ("wm", "w", "wp")} & disputed))])


if __name__ == "__main__":
    main()

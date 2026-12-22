"""Does a matched reply keep the other whale calling? See continuation-plan.md."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
LATER = dict(zip("091b 097a 100b 115b 133b 134a".split(),
                 "20150401 20150407 20150410 20160424 20160512 20160513".split()))
HORIZON, MAXLAG, HIST, FAR, TOL = 10.0, 8.0, 60.0, 60.0, 0.10


def check(root, name):
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, n = line.split()
        if n == name and hashlib.sha256((root / n).read_bytes()).hexdigest() == sha:
            return root / n
    raise ValueError(f"Check release of {name}")


def load_s01(root, tags):
    recs = defaultdict(list)
    with check(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag not in tags:
                continue
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
            recs[tags[tag], r["REC"]].append((float(r["TsTo"]), int(r["Whale"]), gaps, row))
    return recs


def load_s05(root):
    recs = defaultdict(list)
    with check(root, "S05/Haifa_annotations.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            gaps = [float(r[f"ICI{k}"]) for k in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            recs["20230708", r["Recording"]].append((float(r["TfS"]), int(r["SegmentWhale"]), gaps, row))
    return recs


def match(g, h, count_only=False):
    if len(g) != len(h):
        return 0
    if count_only:
        return 1
    dg, dh = sum(g), sum(h)
    return int(all(abs(x/dg - y/dh) <= TOL for x, y in zip(g, h)))


def opportunities(recs, counts, count_only=False):
    out = []
    for (day, rec), calls in sorted(recs.items()):
        calls = sorted(calls)
        ends = [s + sum(g) for s, _, g, _ in calls]
        last_start = calls[-1][0]
        for j in range(1, len(calls)):
            sa, A, ga, row = calls[j]
            sb, B, gb, _ = calls[j-1]
            if A == B:
                continue
            counts["cross_role"] += 1
            lag = sa - ends[j-1]
            if lag < 0:
                counts["overlap"] += 1
                continue
            if lag > MAXLAG:
                counts["late"] += 1
                continue
            if len(ga) < 2 or len(gb) < 2:
                counts["short"] += 1
                continue
            t0 = ends[j]
            if any(c[1] == B and sb < c[0] <= t0 for c in calls[j:]):
                counts["already"] += 1
                continue
            if last_start < t0 + HORIZON:
                counts["coverage"] += 1
                continue
            y = int(any(c[1] == B and t0 < c[0] <= t0 + HORIZON for c in calls))
            hist = [c for c in calls if t0 - HIST <= c[0] <= t0]
            x = [math.log(t0 - ends[j-1]),
                 math.log1p(sum(c[1] == B for c in hist)),
                 math.log1p(sum(c[1] == A for c in hist)),
                 math.log1p(sum(c[1] not in (A, B) for c in hist))]
            far = [c for k, c in enumerate(calls) if c[1] == B and ends[k] <= t0 - FAR and len(c[2]) >= 2]
            plac = match(ga, far[-1][2], count_only) if far else None
            out.append(dict(day=day, rec=rec, row=row, x=x, m=match(ga, gb, count_only), p=plac, y=y))
            counts["scored"] += 1
    return out


def fit(X, y, lam=1.0, iters=50):
    k = len(X[0])
    mu = [sum(r[i] for r in X)/len(X) for i in range(k)]
    sd = [max(1e-9, math.sqrt(sum((r[i]-mu[i])**2 for r in X)/len(X))) for i in range(k)]
    Z = [[1.0] + [(r[i]-mu[i])/sd[i] for i in range(k)] for r in X]
    w = [0.0]*(k+1)
    for _ in range(iters):
        g = [lam*w[i] if i else 0.0 for i in range(k+1)]
        H = [[(lam if i == j and i else 0.0) for j in range(k+1)] for i in range(k+1)]
        for z, t in zip(Z, y):
            p = 1/(1+math.exp(-sum(a*b for a, b in zip(w, z))))
            for i in range(k+1):
                g[i] += (p-t)*z[i]
                for j in range(k+1):
                    H[i][j] += p*(1-p)*z[i]*z[j]
        step = solve(H, g)
        w = [a-b for a, b in zip(w, step)]
    return mu, sd, w


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c]/M[c][c]
                M[r] = [a-f*b for a, b in zip(M[r], M[c])]
    return [M[i][n]/M[i][i] for i in range(n)]


def prob(model, x):
    mu, sd, w = model
    z = [1.0] + [(a-m)/s for a, m, s in zip(x, mu, sd)]
    return min(1-1e-9, max(1e-9, 1/(1+math.exp(-sum(a*b for a, b in zip(w, z))))))


def bits(p, y):
    return -math.log2(p if y else 1-p)


def design(o, feat):
    return o["x"] + ([o[feat]] if feat else [])


def lodo(ops, feat):
    days = sorted({o["day"] for o in ops})
    gains = {}
    for d in days:
        tr = [o for o in ops if o["day"] != d]
        te = [o for o in ops if o["day"] == d]
        base = fit([o["x"] for o in tr], [o["y"] for o in tr])
        aug = fit([design(o, feat) for o in tr], [o["y"] for o in tr])
        lb = sum(bits(prob(base, o["x"]), o["y"]) for o in te)/len(te)
        la = sum(bits(prob(aug, design(o, feat)), o["y"]) for o in te)/len(te)
        gains[d] = (lb-la, len(te))
    return gains


def summarize(gains, label):
    used = {d: g for d, (g, n) in gains.items() if n >= 10}
    if not used:
        print(label, "no scorable dates")
        return None
    mean = sum(used.values())/len(used)
    tail = sum(sum(s*g for s, g in zip(sg, used.values()))/len(used) >= mean-1e-15
               for sg in product([-1, 1], repeat=len(used)))
    pos = sum(g > 0 for g in used.values())
    print(f"{label}: mean per-date gain {mean:+.5f} bits, positive {pos}/{len(used)}, "
          f"sign-flip p {tail}/{2**len(used)} = {tail/2**len(used):.4f}")
    print("  per date", {d: (round(g, 5), gains[d][1]) for d, g in used.items()})
    return mean, pos, tail/2**len(used)


def omit_refit(ops, feat, label):
    """Dominant-group sensitivity: drop each scored date entirely, then rerun LODO.

    The earlier version averaged the remaining dates' test gains, whose models had
    still been trained on the omitted date. That was not an analysis without it.
    """
    gains = lodo(ops, feat)
    out = {}
    for d in sorted(d for d, (g, n) in gains.items() if n >= 10):
        rest = lodo([o for o in ops if o["day"] != d], feat)
        used = [g for g, n in rest.values() if n >= 10]
        out[d] = (round(sum(used)/len(used), 5), sum(g > 0 for g in used), len(used)) if used else None
    print(f"{label} omit-date refit (mean gain, positive, scored dates)", out)
    return out


def strat(ops, feat="m", key="day"):
    """Mantel-Haenszel risk difference stratified by `key` ("day" or "rec")."""
    by = defaultdict(lambda: [0, 0, 0, 0])  # y|m1, n|m1, y|m0, n|m0
    for o in ops:
        c = by[o[key]]
        if o[feat]:
            c[0] += o["y"]; c[1] += 1
        else:
            c[2] += o["y"]; c[3] += 1
    num = den = 0.0
    for d, (a, n1, b, n0) in sorted(by.items()):
        print(f"  {d}: match {a}/{n1}, mismatch {b}/{n0}")
        if n1 and n0:
            w = n1*n0/(n1+n0)
            num += w*(a/n1 - b/n0)
            den += w
    tot = [sum(c[i] for c in by.values()) for i in range(4)]
    rd = num/den if den else float("nan")
    pooled = tot[0]/tot[1] - tot[2]/tot[3] if tot[1] and tot[3] else float("nan")
    print(f"  pooled difference {pooled:+.4f}")
    print(f"  total match {tot[0]}/{tot[1]}, mismatch {tot[2]}/{tot[3]}, MH risk difference by {key} {rd:+.4f}")
    return rd, tot


def coverage_bounds(ops, key="day", label=""):
    """Post hoc (after review): no source documents exhaustive annotation of B, so
    y=0 is unknown, not silence. Only y=1 is observed. Report worst-case bounds
    on the stratified difference and the differential under-annotation needed
    to reverse the sign of the frozen-rule value.
    """
    by = defaultdict(lambda: [0, 0, 0, 0])
    for o in ops:
        c = by[o[key]]
        if o["m"]:
            c[0] += o["y"]; c[1] += 1
        else:
            c[2] += o["y"]; c[3] += 1

    def mh(k1=1.0, k0=1.0, lo=None):
        num = den = 0.0
        for a, n1, b, n0 in by.values():
            if n1 and n0:
                if lo is None:
                    r1, r0 = min(1.0, a/n1/k1), min(1.0, b/n0/k0)
                elif lo:
                    r1, r0 = a/n1, 1.0
                else:
                    r1, r0 = 1.0, b/n0
                w = n1*n0/(n1+n0)
                num += w*(r1 - r0); den += w
        return num/den if den else float("nan")
    tot = [sum(c[i] for c in by.values()) for i in range(4)]
    print(f"{label}coverage bounds (post hoc): observed continuations are lower bounds, "
          f"match >= {tot[0]}/{tot[1]}, mismatch >= {tot[2]}/{tot[3]}; "
          f"unknown outcomes {tot[1]-tot[0]} + {tot[3]-tot[2]}")
    lo, hi, obs = mh(lo=True), mh(lo=False), mh()
    # k = share of true continuations annotated after a match / after a mismatch.
    # Equal shares keep the sign; search for the ratio that brings the value to zero.
    a, b = 0.5, 1.0
    if obs < 0:
        f = lambda k: mh(k1=k)
    else:
        f = lambda k: mh(k0=k)
    assert (f(a) < 0) != (f(b) < 0), "no sign change for annotated share in [0.5, 1]"
    for _ in range(60):
        m = (a+b)/2
        if (f(m) < 0) == (f(a) < 0):
            a = m
        else:
            b = m
    arm = "match" if obs < 0 else "mismatch"
    print(f"{label}  stratified difference by {key}: {obs:+.4f} if unannotated = silent; "
          f"worst-case bounds {lo:+.4f} to {hi:+.4f}; sign reverses if a true {arm} "
          f"continuation is annotated {1-a:.1%} less often (relative) than in the other arm")
    return lo, hi, 1-a


def boot_rd(ops, reps=2000, seed=1):
    recs = sorted({(o["day"], o["rec"]) for o in ops})
    groups = defaultdict(list)
    for o in ops:
        groups[o["day"], o["rec"]].append(o)
    rng = random.Random(seed)
    vals = []
    for _ in range(reps):
        sample = [o for r in (rng.choice(recs) for _ in recs) for o in groups[r]]
        a = sum(o["y"] for o in sample if o["m"]); n1 = sum(o["m"] for o in sample)
        b = sum(o["y"] for o in sample if not o["m"]); n0 = len(sample)-n1
        if n1 and n0:
            vals.append(a/n1 - b/n0)
    vals.sort()
    return vals[int(.025*len(vals))], vals[int(.975*len(vals))], len(recs)


def transfer(train, test, label, key="day"):
    base = fit([o["x"] for o in train], [o["y"] for o in train])
    aug = fit([design(o, "m") for o in train], [o["y"] for o in train])
    if not test:
        print(label, "none scored")
        return
    lb = sum(bits(prob(base, o["x"]), o["y"]) for o in test)/len(test)
    la = sum(bits(prob(aug, design(o, "m")), o["y"]) for o in test)/len(test)
    print(f"{label}: n {len(test)}, baseline {lb:.5f}, +match {la:.5f}, gain {lb-la:+.5f} bits; "
          f"match coefficient (std units) {aug[2][-1]:+.4f}")
    strat(test, key=key)
    coverage_bounds(test, key, "  ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--count-only", action="store_true")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--transfer", action="store_true", help="score S05 and later S01 dates once")
    a = ap.parse_args()
    c = Counter()
    ops = opportunities(load_s01(a.root, DEV), c, a.count_only)
    print("development", dict(c))
    if a.details:
        for o in ops:
            print("op", o["day"], o["rec"], o["row"], o["m"], o["p"], o["y"])
    print("descriptive")
    rd, tot = strat(ops)
    lo, hi, nr = boot_rd(ops)
    print(f"  pooled difference, recording bootstrap over {nr} recordings: 95% {lo:+.4f} to {hi:+.4f}")
    coverage_bounds(ops, "day", "  ")
    summarize(lodo(ops, "m"), "primary LODO")
    omit_refit(ops, "m", "  primary")
    both = [o for o in ops if o["p"] is not None]
    print(f"placebo subset n {len(both)}")
    summarize(lodo(both, "m"), "  real on subset")
    omit_refit(both, "m", "  real on subset")
    summarize(lodo(both, "p"), "  placebo on subset")
    omit_refit(both, "p", "  placebo on subset")
    strat(both, "p")
    if a.transfer:
        c2 = Counter()
        s05 = opportunities(load_s05(a.root), c2, a.count_only)
        print("S05", dict(c2))
        transfer(ops, s05, "S05 transfer", key="rec")  # one date, 17 segments
        c3 = Counter()
        later = opportunities(load_s01(a.root, LATER), c3, a.count_only)
        print("S01 later", dict(c3))
        transfer(ops, later, "S01 later-date check")


if __name__ == "__main__":
    main()

"""A joint spacing check with unknown clock rates. See rate-plan.md."""
from collections import defaultdict
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from pathlib import Path
import runpy

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
DEPTHS = list(product((868, 900), repeat=2))
SPANS = [Q(89037, 1000), Q(281)]


def needed(spread):
    # Spread is a ratio, at least one.
    return max(0, min(h*k*(spread+1/spread)-h*h-k*k for h, k in DEPTHS))


def window(records, mode, err):
    out = []
    for r in records:
        if r["reference"] == "E":
            u, v = score["gaps"](r, mode)
            if min(u, v) <= err:
                raise ValueError("only positive E intervals expected")
            out.append((Q(v-err, u+err), Q(v+err, u-err), int(r["pair"])))
    return out


def floor2(w):
    return needed(max(Q(1), max(t[0] for t in w)/min(t[1] for t in w)))


def subset_floors(w):
    """Least squared baseline allowing each count 1..n in one rate group."""
    ceilings = sorted(w, key=lambda t: -t[1])
    best = [None]*len(w)
    for a in {x[0] for x in w}:
        eligible = [b for l, b, _ in ceilings if l <= a]
        for i, b in enumerate(eligible):
            value = needed(max(Q(1), a/b))
            if best[i] is None or value < best[i]:
                best[i] = value
    assert best[-1] == floor2(w) and best == sorted(best)
    return best


def dec(q):
    return Decimal(q.numerator)/q.denominator


def clock_overlap(w, b, h, k):
    """Independent count at fixed spacing by sweeping rate endpoints."""
    t = dec(b*b+h*h+k*k)
    top = ((t+(t*t-4*h*h*k*k).sqrt())/(2*h*h)).sqrt()
    bottom = Decimal(k)/h/top
    intervals = [(bottom/dec(u), top/dec(l)) for l, u, _ in w]
    return max(sum(left <= r <= right for left, right in intervals)
               for r, _ in intervals)


def max_shared(windows, b):
    return max(sum(clock_overlap(g, b, h, k) for g in windows) for h, k in DEPTHS)


def varying_depth(r, mode, b, err):
    u, v = score["gaps"](r, mode)
    return all(score["reject"]((u, v), (b, h, k, err)) for h, k in DEPTHS)


def report(panel, mode, err):
    w = window(panel, mode, err)
    print(f"{mode} E n={len(w)} error={err} samples "
          f"largest L: {max(w)[2]}, smallest U: {min(w,key=lambda z:z[1])[2]}")
    vals = [sqrt(floor2(window([r for r in panel if r["day"] != d], mode, err)))
            for d in sorted({r["day"] for r in panel})]
    print("  leave one date out:", " ".join(f"{v:.3f}" for v in vals))
    for fields in [(), ("day",), ("file384", "file705")]:
        groups = defaultdict(list)
        for r in panel:
            if r["reference"] == "E":
                groups[tuple(r[key] for key in fields)].append(r)
        windows = [window(v, mode, err) for v in groups.values()]
        thresholds = sorted(x for g in windows for x in subset_floors(g))
        fits = []
        for b in SPANS:
            count = sum(x <= b*b for x in thresholds)
            assert max_shared(windows, b) == count
            fits.append(count)
        keep = (9*len(w)+9)//10
        for n in [keep, len(w)]:
            # Bracket each boundary to a micrometre on either side of its truncation.
            low = int(sqrt(thresholds[n-1])*10**6)
            if low > 0:
                assert max_shared(windows, Q(low-1, 10**6)) < n
            assert max_shared(windows, Q(low+1, 10**6)) >= n
        print(f"  {len(groups):2d} rate group(s): all {sqrt(thresholds[-1]):7.3f} m, "
              f"{keep} {sqrt(thresholds[keep-1]):7.3f} m, fits at 89.037/281 m: "
              f"{fits[0]}/{fits[1]}")
    for b in SPANS:
        counts = [sum(varying_depth(r, mode, b, err) for r in panel if r["reference"] == c)
                  for c in "DE"]
        print(f"  equal rates, any depths, {float(b)} m: D/E excluded {counts[0]}/{counts[1]}")


if __name__ == "__main__":
    getcontext().prec = 48
    table = score["rows"]()
    omit = {r["pair"] for r in table if score["missing"](r)}
    complete = [r for r in table if r["pair"] not in omit]
    for records, source in [(table, "table"), (complete, "raw")]:
        for e in (32, 64):
            report(records, source, e)

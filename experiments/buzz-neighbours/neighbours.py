"""Exact order comparison at fixed labels and gaps. No external dependencies."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb
from pathlib import Path


EVENTS = "390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74"
GRAPH = "c7f7f967e8377447fca31685df2590a9c13a8812a78c57014037d8c56e0c978a"


def verified(path, expected):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"input digest mismatch for {path}")
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def tally(seq):
    return Counter(x+y for x, y in zip("S"+seq, seq+"E") if "?" not in (x, y))


def read(events, graph):
    groups = defaultdict(list)
    for r in verified(events, EVENTS):
        groups[r["deployment_id"], r["dive_id"]].append(r)
    dives, counts = [], Counter()
    for _, rows in sorted(groups.items()):
        rows.sort(key=lambda r: float(r["buzz_start_s"]))
        assert len(set(float(r["buzz_start_s"]) for r in rows)) == len(rows)
        assert len(set(r["individual_id"] for r in rows)) == 1
        seq = "".join(r["buzz_type"] if r["buzz_type"] in ("A", "B") else "?" for r in rows)
        direction = [float(r["vertical_direction_before"]) for r in rows]
        assert set(direction) <= {-1, 1}
        dives.append((rows[0]["individual_id"], seq, [int(x > 0) for x in direction]))
        counts.update(tally(seq))
    published = {r["from_state"]+r["to_state"]: int(r["count"]) for r in verified(graph, GRAPH)}
    if dict(counts) != published:
        raise ValueError("graph differs")
    print("Graph verified", dict(sorted(counts.items())))
    print(len({d for d, _ in groups}), "deployments", len(dives), "dives",
          dict(sorted(Counter("".join(x for _, x, _ in dives)).items())))
    return dives


def histogram(seq, fixed=False, strata=None):
    """Map agreement count to number of allowed orders. '?' interrupts an edge."""
    strata = [0]*len(seq) if strata is None else strata
    movable = [x != "?" and not (fixed and i in (0, len(seq)-1)) for i, x in enumerate(seq)]
    groups = max(strata)+1
    free = [sum(v and j == g for v, j in zip(movable, strata)) for g in range(groups)]
    target = [sum(v and j == g and x == "A" for v, j, x in zip(movable, strata, seq))
              for g in range(groups)]
    size = 1
    for n, a in zip(free, target):
        size *= comb(n, a)
    states = {((0,)*groups, "?", 0): 1}
    for x, g, move in zip(seq, strata, movable):
        free[g] -= move
        nxt = Counter()
        for (used, last, total), weight in states.items():
            for label in ("AB" if move else x):
                a = used[g] + (move and label == "A")
                if a <= target[g] <= a + free[g]:
                    now = used[:g] + (a,) + used[g+1:]
                    nxt[now, label, total + (last == label != "?")] += weight
        states = nxt
    result = Counter()
    for (_, _, k), w in states.items():
        result[k] += w
    assert sum(result.values()) == size
    return result


def complete(seq):
    """All labels at '?' are free. Bound observed minus expected count."""
    states = {(0, "", 0)}
    for x in seq:
        states = {(a+(v == "A"), v, k+(v == last))
                  for a, last, k in states for v in ("AB" if x == "?" else x)}
    scores = [F(k) - F(a*(a-1) + (len(seq)-a)*(len(seq)-a-1), len(seq))
              for a, _, k in states]
    return min(scores), max(scores)


def stats(seq):
    counts = tally(seq)
    k = counts["AA"] + counts["BB"]
    return seq.count("A"), seq.count("B"), k, k + counts["AB"] + counts["BA"]


def expected(a, b, k, l):
    return F(l*(a*(a-1)+b*(b-1)), (a+b)*(a+b-1)) if l else F(0)


def summarize(dives):
    overall, pooled, details = Counter(), defaultdict(list), {}
    total_min = total_max = F(0)
    for whale, seq, _ in dives:
        a, b, k, l = stats(seq)
        pooled[whale].append((a, b, k, l))
        overall.update(A=a, B=b, K=k, L=l, full=len(seq)-1)
        low, high = complete(seq)
        total_min += low
        total_max += high
    print("Full sequence edges", overall["full"], "classified edges", overall["L"])
    baseline = expected(*(overall[key] for key in "ABKL"))
    by_whale = F(0)
    for whale, rows in sorted(pooled.items()):
        a, b, k, l = map(sum, zip(*rows))
        by_whale += expected(a, b, k, l)
        details[whale] = len(rows), k, l, sum(expected(*r) for r in rows)
    by_dive = sum(d for _, _, _, d in details.values())
    n, same = overall["L"], overall["K"]
    print("Source                  K       K/L")
    for name, e in [("release", baseline), ("individual", by_whale), ("dive", by_dive), ("observed", same)]:
        print(f"{name:16} {float(e):10.4f} {float(e/n):.6f}")
    print("ID    dives   K    L     K-E    residual fraction without ID")
    for whale, (d, k, l, e) in details.items():
        print(f"{whale} {d:5} {k:4} {l:4} {float(k-e):8.3f} {float((same-by_dive-k+e)/(n-l)):+.6f}")
    print("Complete K-E divided by full edges", *(f"{float(v/overall['full']):+.6f}"
                                                   for v in (total_min, total_max)))


def convolve(p, q):
    result = Counter()
    for a, u in p.items():
        for b, v in q.items():
            result[a+b] += u*v
    return result


def interval(counts, observed, scale=100000):
    """Invert inclusive 2.5% tail tests on a grid, rounding endpoints outwards."""
    lo, hi = min(counts), max(counts)

    def inside(x, lower):
        # Sign of 40 * tail mass - total at theta = x / scale, in integers.
        value, den = 0, 1
        for k in range(hi, lo-1, -1):
            tail = k >= observed if lower else k <= observed
            value = value*x + (39 if tail else -1)*counts[k]*den
            den *= scale
        return value >= 0

    def boundary(lower):
        if observed == (lo if lower else hi):
            return 0 if lower else float("inf")
        left, right = 0, scale
        while inside(right, lower) != lower:
            right *= 2
        while right - left > 1:
            mid = (left + right)//2
            if inside(mid, lower) == lower:
                right = mid
            else:
                left = mid
        return (left if lower else right)/scale

    return boundary(True), boundary(False)


def power(counts, p, q):
    """Exact probability of either inclusive .025 tail under theta = p/q."""
    low, high = min(counts), max(counts)
    null, prior, total, reject = sum(counts.values()), 0, 0, 0
    for k in sorted(counts):
        w = counts[k] * p**(k-low) * q**(high-k)
        if 40*min(prior+counts[k], null-prior) <= null:
            reject += w
        prior += counts[k]
        total += w
    return F(reject, total)


def compare(dives, mode):
    p = {0: 1}
    k = l = vary = 0
    for _, seq, groups in dives:
        if mode == "bridge":
            seq = seq.replace("?", "")
        if not seq:
            continue
        _, _, agreements, edges = stats(seq)
        k += agreements
        l += edges
        h = histogram(seq, mode in ("fixed", "direction"), groups if mode == "direction" else None)
        vary += len(h) > 1
        p = convolve(p, h)
    total = sum(p.values())
    mean = F(sum(j*w for j, w in p.items()), total)
    print(f"{mode}: {vary} variable dives, {k}/{l}, expected {float(mean):.6f},"
          f" excess {float((k-mean)/l):+.6f}")
    tail = min(sum(w for j, w in p.items() if j <= k), sum(w for j, w in p.items() if j >= k))
    print(f"two-sided tail {min(1, 2*tail/total):.8g}")
    if mode == "primary":
        print("histogram sha256", sha256(str(sorted(p.items())).encode()).hexdigest())
        print("95% interval", *interval(p, k))
        print("rejection probability at 5/6, 1, 6/5",
              *(f"{float(power(p,*odds)):.6f}" for odds in [(5, 6), (1, 1), (6, 5)]))
    return p


if __name__ == "__main__":
    data = read(*sys.argv[1:])
    summarize(data)
    for model in ("primary", "fixed", "direction", "bridge"):
        compare(data, model)

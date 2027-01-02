"""One-sided audit design for excess changes on incomplete binary sequences."""
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import groupby
from math import ceil, log
from pathlib import Path
from random import SystemRandom
import sys

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a'.split()
GRID = tuple(Q(j, 100) for j in range(101))


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check S19A version")
    with path.open(encoding="utf-8-sig", newline="") as src:
        rows = list(csv.DictReader(src))
    panel = {}
    for tag in TAGS:
        blocks = []
        last = None
        keep = (r for r in rows if r["Tag"] == "sw"+tag)
        key = lambda row: Decimal(row["TsTo"])
        for stamp, group in groupby(sorted(keep, key=key), key=key):
            bunch = list(group)
            role = Decimal(bunch[0]["Focal"])
            if len(bunch) != 1 or role not in (0, 1):
                last = None
                continue
            rec = bunch[0]["REC"]
            if last is None or rec != last[0] or stamp-last[1] > 10:
                blocks.append([])
            blocks[-1].append(int(role))
            last = (rec, stamp)
        panel[tag] = list(map(tuple, blocks))
    check = inventory([b for runs in panel.values() for b in runs])
    assert check == (2888, 221, 1278), check
    return panel


def changes(word):
    return sum(x != y for x, y in zip(word, word[1:]))


def inventory(blocks):
    return sum(map(len, blocks)), len(blocks), sum(map(changes, blocks))


def reference(n, a):
    return Q(2*a*(n-a), n)


def price(r):
    return (1+r)**2/2


@cache
def terms(n, minority, r):
    # Rejected line at the proposed absolute imbalance. See check.py.
    # Use refine.py for valid prices below 2 per inserted start.
    z = Q(n-2*minority, n)
    t = min(Q(1), r/z) if z else Q(1)
    k = Q(n, 2)*(1-t)*(1-r*r/t if t else 1)
    common = Q((n-1)*(n-2), n)*t
    return t, common+k, common-t*reference(n, minority)


def pair_weights(word, t):
    for i, x in enumerate(word):
        for j in range(i+1, len(word)):
            near = j == i+1
            if (x != word[j]) == near:
                weight = 1-2*t/len(word) if near else 2*t/len(word)
                if weight:
                    yield i, j, near, weight


def public_tickets(blocks, r):
    """Use only the frozen proposal. Outputs are local zero-based indices."""
    for b, word in enumerate(blocks):
        n = len(word)
        t = terms(n, min(sum(word), n-sum(word)), r)[0]
        for i, j, need_different, weight in pair_weights(word, t):
            yield (b, i, j, need_different), weight


def sample(tickets, size, rng=None):
    """Exact independent draws with replacement. Keep repeats. No resampling."""
    from bisect import bisect_right
    from itertools import accumulate
    from math import lcm
    if not isinstance(size, int) or size <= 0:
        raise ValueError("No certification without a positive fixed draw count")
    ids, mass = zip(*tickets)
    if min(mass) <= 0:
        raise ValueError("All tickets need positive mass")
    denom = lcm(*(x.denominator for x in mass))
    totals = list(accumulate(int(x*denom) for x in mass))
    rand = rng if rng is not None else SystemRandom()
    return [ids[bisect_right(totals, rand.randrange(totals[-1]))] for _ in range(size)]


def cost(ratio):
    """Least positive k meeting the risk bound. Logs only suggest a starting point."""
    if ratio >= 1:
        return None
    if not ratio:
        return 1
    k = max(1, ceil(log(.05)/log(float(ratio))))
    while k > 1 and 20*ratio**(k-1) <= 1:
        k -= 1
    while 20*ratio**k > 1:
        k += 1
    return k


def designs(blocks):
    sizes = Counter((len(w), min(sum(w), len(w)-sum(w))) for w in blocks)
    s = sum(map(changes, blocks))
    table = []
    for r in GRID:
        H, F = Q(0), Q(s)
        for (n, b), count in sizes.items():
            _, h, f = terms(n, b, r)
            H += count*h
            F += count*f
        if F > 0:
            table.append((H, F, r))
    return table


def best(table, M):
    return min(((H+M*price(r))/F, r, H+M*price(r), F) for H,F,r in table)


def limit(table):
    return ceil(max((F-H)/price(r) for H,F,r in table))-1


def main(panel):
    full = [w for runs in panel.values() for w in runs]
    tab = designs(full)
    last = limit(tab)
    print("Rejected candidate! Only the r=1 comparator is valid here.")
    print("starts blocks changes", *inventory(full), "last feasible", last)
    print("M r H F candidate_ratio invalid_count valid_baseline_draws")
    H1, F1, r1 = tab[-1]
    assert r1 == 1
    for M in sorted({0, 72, 144, 200, 229, 230, last, last+1}):
        ratio, r, H, F = best(tab, M)
        n = cost(ratio)
        old = cost((H1+2*M)/F1)
        print(M, float(r), round(float(H), 6), round(float(F), 6),
              round(float(ratio), 9), n, old)
        tickets = list(public_tickets(full, r))
        assert sum(m for _,m in tickets) == F
        if M == 144:
            # One systematic error pattern. Reverse credit on every second
            # recorded start in each block. This does not model error prevalence.
            wrong = [tuple(x ^ (i%2) for i,x in enumerate(w)) for w in full]
            kept = sum(m for (b,i,j,d),m in tickets if (wrong[b][i]!=wrong[b][j]) == d)
            score = sum(changes(w)-reference(len(w),sum(w)) for w in wrong)
            print("  alternate errors: E, per-draw and all-pass probabilities",
                  float(score), float(kept/F), float((kept/F)**n) if n else None)
            print("  rejected ratio raised to the two candidate powers",
                  float(ratio**(n-1)),float(ratio**n))
    print("omitted starts bound r invalid_count last_candidate")
    for leave in panel:
        words = [w for tag,group in panel.items() if tag != leave for w in group]
        N = inventory(words)[0]
        grid = designs(words)
        ratio, r, _, _ = best(grid, N//20)
        print(leave, N, N//20, float(r), cost(ratio), limit(grid))
    K = sum(map(len, full))+len(full)
    for cap in (1, 3):
        slots = ceil(Q(145, cap))
        print("gap screen: cap slots bad_min draws", cap, K, slots, cost(1-Q(slots, K)))


if __name__ == "__main__":
    main(load(Path(sys.argv[1])))

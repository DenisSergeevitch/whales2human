"""T-1362. Compare two openings using only differences of local intervals."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
from itertools import combinations, pairwise
from pathlib import Path

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
WEAR = {"061b": (0, 26738), "061c": (0, 21743),
        "091b": (5373, 29500), "091a": (0, D("31515.23"))}
P, E, TOL = D(".000050"), D(".020"), D(".002")


def read(path):
    rows = {tag: set() for tag in WEAR}
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Check clall.txt version")
    with path.open("rb") as stream:
        for line in stream:
            if b"sw15_06" in line or b"sw15_09" in line:
                _, raw, label, _ = line.split()
                tag = label.strip(b'"').decode().removeprefix("sw15_")
                if tag in rows:
                    rows[tag].add(D(raw.decode()))
    return {tag: sorted(times) for tag, times in rows.items()}


def openings(times, offset):
    for i, t in enumerate(times[:-9]):
        if (not i or t - times[i-1] > 300) and times[i+9] - t < 60:
            yield t + offset, i


def locate(a, b, offset, number):
    # Only for lookup. Local A is the nominal leader in both requested rows.
    starts = sorted((t, side, i) for side, (series, shift) in
                    enumerate(((a, 0), (b, offset))) for t, i in openings(series, shift))
    used, pairs = set(), []
    for left, right in pairwise(starts):
        t, side, i = left
        u, other, j = right
        if side == other or left in used or u-t > 600 or t-300 < max(a[0], b[0]+offset):
            continue
        times, shift = (b, offset) if other else (a, 0)
        if bisect_left(times, t-300-shift) != bisect_left(times, t-3-shift):
            continue
        used.update((left, right))
        pairs.append((side, i, j))
    side, i, j = pairs[number-1]
    if side:
        raise ValueError("Unexpected orientation")
    return len(pairs), a[i:i+10], b[j:j+10]


def windows(times):
    gaps = [y-x for x, y in pairwise(times)]
    for i in range(len(times)-7):
        g = gaps[i:i+7]
        if min(g) >= D(".2") and max(g) <= 3:
            if 7*sum(v*v for v in g) - sum(g)**2 > 49*D(".025")**2:
                yield i, g


def match(aw, bw, reverse=False):
    ordered = sorted((g[::-1] if reverse else g, i) for i, g in bw)
    keys = [g[0] for g, _ in ordered]
    hits = []
    for i, g in aw:
        lo, hi = bisect_left(keys, g[0]-TOL), bisect_right(keys, g[0]+TOL)
        for h, j in ordered[lo:hi]:
            if all(abs(x-y) <= TOL for x, y in zip(g, h)):
                hits.append((i, j))
    ca, cb = Counter(i for i, _ in hits), Counter(j for _, j in hits)
    return len(hits), [(i, j) for i, j in hits if ca[i] == cb[j] == 1]


def groups(a, b, hits):
    marks = sorted({(a[i+k], b[j+k]) for i, j in hits for k in range(8)})
    bouts = []
    for x, y in marks:
        if not bouts or x - bouts[-1][-1][0] > 60:
            bouts.append([])
        bouts[-1].append((x, y))
    return bouts


def limits(refs, a, b):
    # Minimum U for a consistent Lipschitz clock, and bounds before charging U.
    points = [((b-y)-(a-x), y) for x, y in refs]
    needed = max([D(0)] + [(abs(d-f)-P*abs(y-z))/2-E
                            for (d, y), (f, z) in combinations(points, 2)])
    low = max(d - P*abs(b-y) - 2*E for d, y in points)
    high = min(d + P*abs(b-y) + 2*E for d, y in points)
    return needed, low, high, max(d for d, _ in points), min(d for d, _ in points)


def show(refs, a, b):
    if not refs:
        print("  no bound (both orders possible)")
        return
    need, low, high, largest, smallest = limits(refs, a, b)
    print(f"  U at tie: mark {max(need,low,-high):.4f}, exposure {max(need,low/2,-high):.4f}")
    for cap in (D(1), D("2.5")):
        if cap < need:
            print(f"  U={cap} conflict")
            continue
        # With a constant clock and no residual, possible target gaps
        # run from max(D)-U to min(D)+U. Both endpoints are witnesses.
        print(f"  U={cap} gap [{low-cap:.4f},{high+cap:.4f}] "
              f"after travel [{low-2*cap:.4f},{high+cap:.4f}] "
              f"constant gap [{largest-cap:.4f},{smallest+cap:.4f}]")


def audit(a, b, first, second):
    aw, bw = list(windows(a)), list(windows(b))
    count, retained = match(aw, bw)
    fake, decoys = match(aw, bw, True)
    bouts = groups(a, b, retained)
    print(f" marks {len(a)}/{len(b)} windows {len(aw)}/{len(bw)} "
          f"pairs/unique {count}/{len(retained)} reversed {fake}/{len(decoys)} "
          f"paired marks by bout {list(map(len,bouts))}")
    for drop in range(-1, len(bouts)):
        refs = [pair for i, group in enumerate(bouts) if i != drop for pair in group]
        print(" full" if drop < 0 else f" omit {drop+1}")
        bad = sum(x >= u or y >= v for (x,y),(u,v) in pairwise(refs))
        if bad:
            print(f"  ambiguous ({bad} non-increasing steps), withhold")
            continue
        for k in (0, 9):
            print(f" click {k+1}", end="")
            show(refs, first[k], second[0])


def main(path):
    rows = read(path)
    for x, y, shift, n in [("061b", "061c", D("3833.84"), 2),
                            ("091b", "091a", D("-2011.47"), 1)]:
        a, b = rows[x], rows[y]
        total, first, second = locate(a, b, shift, n)
        print(f"{x} to {y}: {len(a)}/{len(b)} unique, pair {n}/{total}")
        for tag, marks in ((x, first), (y, second)):
            lo, hi = WEAR[tag]
            if not lo <= marks[0] < marks[-1] <= hi:
                raise ValueError("Opening outside wear")
        for k in (0, 9):
            gap = second[0]+shift-first[k]
            print(f"click {k+1} nominal {gap:.4f} stress [{gap-5-E:.4f},{gap+5+E:.4f}]")
        for later in (False, True):
            print("later only" if later else "earlier only")
            audit(section(a, x, first[0], later), section(b, y, second[0], later),
                  first, second)


def section(series, tag, t, later=False):
    lo, hi = WEAR[tag]
    return [s for s in series if lo <= s <= hi and
            (s > t+300 if later else s < t-300)]


if __name__ == "__main__":
    main(Path(sys.argv[1]))

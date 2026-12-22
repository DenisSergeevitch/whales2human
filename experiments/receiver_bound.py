"""Worst-case clock test on S01. See receiver-bound-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path
from fractions import Fraction
from typing import NamedTuple

SECOND = 10**12  # exact arithmetic on the published decimals
MS = SECOND // 1000
PPM = 10**6


def ticks(s):
    value = Decimal(s) * SECOND
    if int(value) != value:
        raise ValueError("unexpected timing precision")
    return int(value)


class Call(NamedTuple):
    row: int
    rec: str
    gaps: tuple
    marks: tuple
    own: bool


class Link(NamedTuple):
    a: Call
    b: Call

    @property
    def t(self):
        return self.a.marks[0]

    @property
    def d(self):
        return self.b.marks[0] - self.t

    @property
    def label(self):
        return f"{self.a.row}/{self.b.row}"


def read(root):
    name = "S01/sperm-whale-dialogues.csv"
    manifest = Path(__file__).with_name("pair-range.sha256")
    sha, = [s.split()[0] for s in manifest.read_text().splitlines() if s.endswith(name)]
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError("wrong dialogue CSV")
    tags = defaultdict(list)
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            marks = tuple(accumulate(gaps, initial=ticks(r["TsTo"])))
            tags[r["REC"][2:6]].append(Call(i, r["REC"], gaps, marks, r["Whale"] == "1"))
    return tags


def contested(calls):
    marks = sorted((t, c.row) for c in calls for t in c.marks)
    return {row for (t, i), (u, j) in zip(marks, marks[1:])
            if u - t <= 2*MS and i != j for row in (i, j)}


def match(left, right, strict=False, parent=False):
    """Keep #297's matching rule. Test interference before any role restriction."""
    candidates = [Link(a, b) for a, b in product(left, right)
                  if len(a.gaps) == len(b.gaps) >= (3 if strict else 2)
                  and min(a.gaps + b.gaps) > 0
                  and max(abs(i-j) for i, j in zip(a.gaps, b.gaps)) < (1 if strict else 2)*MS]
    top = Counter(round(Fraction(x.d, SECOND)) for x in candidates).most_common(2)
    if not top or top[0][1] < 5 or (len(top) == 2 and top[0][1] == top[1][1]):
        return [], (len(candidates), "no anchor")
    bad = contested(left) | contested(right)

    def window(shift):
        near = [x for x in candidates if 2*abs(x.d-(top[0][0]+shift)*SECOND) <= 3*SECOND]
        counts = Counter(c.row for x in near for c in x)
        unique = [x for x in near if all(counts[c.row] == 1 for c in x)]
        clean = [x for x in unique if all(c.row not in bad for c in x)]
        if parent:
            directed = [x for x in clean if x.a.own != x.b.own]
            lo = min(x.t for x in directed) - 600*SECOND
            hi = max(x.t for x in directed) + 600*SECOND
            clean = directed + [x for x in unique if not (x.a.own or x.b.own)
                                and lo <= x.t <= hi]
        return sorted(clean, key=lambda x: x.t), len(near), len(unique)

    links, near, unique = window(0)
    if parent:
        return links, None
    return links, (len(candidates), near, unique, len(links),
                   len(window(-30)[0]), len(window(30)[0]))


def envelope(links, rate=50, use_median=False, reset=False, shift=0):
    """Twice the minimax error in ticks times one million, with a witness."""
    block = 0
    points = []
    for x in links:
        if reset and points and x.t - points[-1][0] > 120*SECOND:
            block += 1
        d = x.d
        if use_median:
            lags = sorted(b-a for a, b in zip(x.a.marks, x.b.marks))
            m = len(lags) // 2
            d = Fraction(lags[m] + lags[~m], 2)
        points.append((x.t, d + shift, block, x.label))
    best, witness, critical = 0, "-", 0
    for (t, d, k, i), (u, e, h, j) in combinations(points, 2):
        if h != k:
            continue
        gap = abs(e-d)
        excess = gap*PPM - rate*(u-t)
        if excess > best:
            best, witness = excess, f"{i} vs {j}"
        if gap > 6*MS:  # two times (1 ms mark error + 3 m / 1500 m/s)
            critical = max(critical, Fraction((gap-6*MS)*PPM, u-t) if u > t else float("inf"))
    # Explicit feasible clock. Twice its offset in the same scaled units.
    for t, d, k, _ in points:
        clock = max(2*e*PPM - best - 2*rate*abs(u-t) for u, e, h, _ in points if k == h)
        if abs(2*d*PPM-clock) > best:
            raise ArithmeticError("infeasible envelope")
    return best, witness, critical


def metres(result, error=1, speed=1500):
    return speed * max(0, result[0] - 2*error*MS*PPM) / (2*SECOND*PPM)


def score(links, **kwargs):
    return metres(envelope(links, **kwargs)) if len(links) >= 2 else None


def straight(links, allowance=1):
    """Post hoc constant-rate sensitivity, rounding residual up to one tick."""
    pairs = [(b.t-a.t, b.d-a.d) for a, b in combinations(links, 2)]

    def possible(error):
        low, high = Fraction(-50, PPM), Fraction(50, PPM)
        for t, d in pairs:
            if t:
                low = max(low, Fraction(d-2*error, t))
                high = min(high, Fraction(d+2*error, t))
                if low > high:
                    return False
            elif abs(d) > 2*error:
                return False
        return True

    lo, hi = -1, max(abs(d) for _, d in pairs)
    while hi-lo > 1:
        mid = (hi+lo)//2
        if possible(mid):
            hi = mid
        else:
            lo = mid
    return 1500*max(0, hi-allowance*MS)/SECOND


def overlaps(x, y):
    return any(a.marks[0] <= b.marks[-1] and b.marks[0] <= a.marks[-1]
               for a, b in zip(x, y))


def report(tags, details):
    primary = {}
    print("Pair: candidates, in window, unique, clean, decoys -30/+30")
    for a, b in combinations(sorted(tags), 2):
        if a[:3] != b[:3]:
            continue
        links, flow = match(tags[a], tags[b])
        print(a, b, *flow)
        if len(links) < 2:
            continue
        full = envelope(links)
        if full != envelope(links, shift=11270*MS):
            raise ArithmeticError("constant shift changed the result")
        print("  witness", full[1], "E ms %.6f, critical ppm %.6f" %
              (full[0]/(2*MS*PPM), full[2]))
        print("  metres at 0/50/100/500 ppm", *(round(score(links, rate=r), 6)
                                                for r in (0, 50, 100, 500)))
        print("  error 0/2 ms, c=1536, median, resets", *(round(float(v), 6) for v in (
            metres(full, 0), metres(full, 2), metres(full, speed=1536),
            score(links, use_median=True), score(links, reset=True))))
        strict, _ = match(tags[a], tags[b], True)
        for label, subset in [
            ("strict", strict),
            ("one credit", [x for x in links if x.a.own != x.b.own]),
            ("isolated", [x for x in links if not any(
                overlaps(x, y) for y in links if x != y)])]:
            print(" ", label, len(subset), score(subset))
        if len(links) < 3:
            continue
        drops = []
        for x in links:
            result = envelope([y for y in links if x != y])
            drops.append((metres(result), x.label, result[1]))
            if details:
                print("  omit", *drops[-1])
        print("  min, omitted link, new witness", *min(drops))
        if full[1] != "-":
            by_label = {x.label: x for x in links}
            x, y = (by_label[k] for k in full[1].split(" vs "))
            print("  witness elapsed s, absolute lag change ms",
                  (y.t-x.t)/SECOND, abs(y.d-x.d)/MS)
        print("  straight full and same deletion", straight(links),
              straight([x for x in links if x.label != min(drops)[1]]))
        primary[a[:3]] = min(drops)[0]
        if a[:3] in ("090", "119"):
            union, _ = match(tags[a], tags[b], parent=True)
            print("  parent union", len(union), "flexible and straight, each 0/1 ms",
                  *(metres(envelope(union), e) for e in (0, 1)),
                  *(straight(union, e) for e in (0, 1)))
        recs = sorted({c.rec for x in links for c in x})
        values = []
        for rec in recs:
            left = [x for x in links if rec not in (x.a.rec, x.b.rec)]
            value = score(left)
            if details:
                print("  omit REC", rec, len(left), value)
            if value is not None:
                values.append(value)
        print("  REC deletions, scorable, min", len(recs), len(values), min(values, default=None))
    verdict = ("inconclusive" if not {"090", "119"} <= primary.keys() else
               "pass" if min(primary["090"], primary["119"]) > 3 else "fail")
    print("Both dates above 3 m after any one deletion:", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    report(read(args.root), args.details)

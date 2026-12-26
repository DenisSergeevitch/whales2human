"""Independent S01 recount using rational times and subsequence enumeration."""
import csv
import hashlib
import io
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import accumulate, combinations, permutations, product
from pathlib import Path
import argparse

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SLACK = F(1, 500)
DAYS = ("sw119", "sw090", "sw091")
CLOCK_REGIONS = {"sw119b": (F("1019.2"), F("1023.2")), "sw091a": (6432, 6432)}


def safe(rec, first, last):
    limits = CLOCK_REGIONS.get(rec[:6])
    return limits is None or first > limits[1] or last < limits[0]


def read(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("S01 dialogue checksum mismatch")
    tags = {day + channel for day in DAYS for channel in "ab"}
    rows, all_rows = defaultdict(list), defaultdict(list)
    for row, fields in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 2):
        name = fields["REC"].strip()
        if name[:6] not in tags:
            continue
        first, n = F(fields["TsTo"]), F(fields["nClicks"])
        if n.denominator != 1 or n < 1:
            continue
        gaps = []
        for k in range(1, int(n)):
            try:
                gap = F(fields[f"ICI{k}"])
            except (KeyError, ValueError, ZeroDivisionError):
                break
            if gap <= 0:
                break
            gaps.append(gap)
        times = tuple(accumulate(gaps, initial=first))
        value = (row, name, times)
        if safe(name, times[0], times[-1]):
            all_rows[name[:6]].append(value)
            if n >= 5 and len(times) == n:
                rows[name[:6]].append(value)
    return rows, all_rows


@cache
def masked(times, index):
    return tuple(value for i, value in enumerate(times) if i != index)


@cache
def pattern_matches(left, right):
    # The gap discrepancy is the change in cross-view delay between retained marks.
    if len(left) != len(right):
        return False
    delays = [b - a for a, b in zip(left, right)]
    return all(abs(b - a) <= SLACK for a, b in zip(delays, delays[1:]))


def interleaves(x, y):
    for a, b in ((x, y), (y, x)):
        for a0, a1 in combinations(a, 2):
            if any(a0 + SLACK < b0 < a1 - SLACK for b0 in b) and b[-1] > a1 + SLACK:
                return True
    return False


def local_patterns(rows):
    for x, y in combinations(rows, 2):
        if x[1] == y[1] and x[2][0] < y[2][-1] and y[2][0] < x[2][-1]:
            for i, j in product(range(1, len(x[2]) - 1), range(1, len(y[2]) - 1)):
                if interleaves(masked(x[2], i), masked(y[2], j)):
                    yield x, y, i, j


@cache
def linked_patterns(a, b):
    candidates = []
    for x, y in product(a, b):
        if pattern_matches(x[2], y[2]):
            candidates.append((x, y, round(y[2][0] - x[2][0])))
    return tuple(candidates)


def references(candidates, excluded):
    allowed = [item for item in candidates if not excluded.intersection((item[0][0], item[1][0]))]
    votes = Counter(b for _, _, b in allowed).most_common(2)
    if not votes or votes[0][1] < 5 or (len(votes) == 2 and votes[0][1] == votes[1][1]):
        return []
    winners = [(a, b) for a, b, bucket in allowed if bucket == votes[0][0]]
    usage = Counter(item[0] for pair in winners for item in pair)
    return [(a, b) for a, b in winners if usage[a[0]] == usage[b[0]] == 1]


def anchor(refs, x, y):
    before = sorted((a, b) for a, b in refs if a[1] == x[1] and a[2][-1] < x[2][0])
    after = sorted((a, b) for a, b in refs if a[1] == x[1] and a[2][0] > x[2][-1])
    if not before or not after:
        return None
    lo, blo = max(before, key=lambda pair: (pair[0][2][-1], -pair[0][0]))
    hi, bhi = min(after, key=lambda pair: (pair[0][2][0], pair[0][0]))
    if blo[1] != y[1] or bhi[1] != y[1]:
        return None
    for start, middle, end in ((lo, x, hi), (blo, y, bhi)):
        if not safe(start[1], start[2][0], end[2][-1]):
            return None
        if not (0 < middle[2][0] - start[2][-1] <= 180
                and 0 < end[2][0] - middle[2][-1] <= 180):
            return None
    delays = (blo[2][0] - lo[2][0], bhi[2][0] - hi[2][0])
    if abs(delays[0] - delays[1]) <= F(3, 20):
        return sum(delays) / 2
    return None


def unique(a, b, x, y, index, offset):
    def count(pool, rec, endpoint, shape):
        return sum(row[1] == rec and abs(row[2][-1] - endpoint) <= F(1, 4)
                   and pattern_matches(shape, masked(row[2], index)) for row in pool)

    if abs(y[2][-1] - x[2][-1] - offset) > F(1, 4):
        return False
    return (count(b, y[1], x[2][-1] + offset, masked(x[2], index)) == 1
            and count(a, x[1], y[2][-1] - offset, masked(y[2], index)) == 1)


def flagged(a, b):
    differences = {v - u for u, v in product(a, b)}
    if any(abs(difference) <= SLACK for difference in differences):
        return True
    required = max(4, min(len(a), len(b)) - 1)
    for low in differences:
        # Recover the longest in-order matching by dynamic programming.
        lengths = [0] * (len(b) + 1)
        for u in a:
            diagonal = 0
            for j, v in enumerate(b, 1):
                previous = lengths[j]
                lengths[j] = max(lengths[j - 1], lengths[j],
                                 diagonal + 1 if low <= v - u <= low + 2 * SLACK else 0)
                diagonal = previous
        if lengths[-1] >= required:
            return True
    return False


def challenged(a, x, y, i, j):
    left, right = sorted((x[2][i], y[2][j]))
    return any(right - F(1, 20) <= t < right and t <= left + SLACK
               for row in a if row not in (x, y) for t in row[2])


def recount(a, b, all_a, all_b):
    a, b = tuple(a), tuple(b)
    candidates = linked_patterns(a, b)
    patterns_b = defaultdict(list)
    for q, r, i, j in local_patterns(b):
        for u, v in permutations((q, r)):
            k, m = (i, j) if u == q else (j, i)
            patterns_b[len(u[2]), len(v[2]), k, m].append((u, v))
    result = Counter()
    chosen, local_pairs, qualified_pairs = set(), set(), set()
    crossings = []
    comparisons = []
    for x, y, i, j in local_patterns(a):
        result["local_ordinals"] += 1
        local_pairs.add((x[0], y[0]))
        links = defaultdict(list)
        for u, v in patterns_b[len(x[2]), len(y[2]), i, j]:
            if not (pattern_matches(masked(x[2], i), masked(u[2], i))
                    and pattern_matches(masked(y[2], j), masked(v[2], j))):
                continue
            result["fingerprint_proposals"] += 1
            refs = references(candidates, {x[0], y[0], u[0], v[0]})
            ox, oy = anchor(refs, x, u), anchor(refs, y, v)
            if ox is None or oy is None:
                continue
            for shift in (0, -30, 30):
                if unique(a, b, x, u, i, ox + shift) and unique(a, b, y, v, j, oy + shift):
                    links[shift].append((u, v))
        for shift, alternatives in links.items():
            if len(alternatives) != 1:
                continue
            u, v = alternatives[0]
            if (flagged(masked(x[2], i), masked(y[2], j))
                    or flagged(masked(u[2], i), masked(v[2], j))):
                if shift == 0:
                    result["artifact"] += 1
                continue
            if shift:
                result[f"decoy_{shift:+}"] += 1
                continue
            chosen.add(tuple(sorted((x[0], y[0], u[0], v[0]))))
            qualified_pairs.add((x[0], y[0]))
            result["eligible"] += 1
            da, db = y[2][j] - x[2][i], v[2][j] - u[2][i]
            comparisons.append((i + 1, j + 1, da, db))
            if da * db < 0:
                crossings.append(min(abs(da), abs(db)))
            for budget in (F(1, 2000), SLACK, F(1, 250)):
                if min(abs(da), abs(db)) <= budget:
                    result[f"{budget}_tie"] += 1
                elif da * db > 0:
                    result[f"{budget}_same"] += 1
                else:
                    result[f"{budget}_cross"] += 1
                    if budget == SLACK and not (
                        challenged(all_a, x, y, i, j) or challenged(all_b, u, v, i, j)
                    ):
                        result["survivors"] += 1
    result.update(local_pairs=len(local_pairs), one_view=len(local_pairs - qualified_pairs),
                  quartets=len(chosen), nominal_cross=len(crossings))
    return result, crossings, comparisons


def sensitivity(comparisons):
    # A keeps its sign. Solve the strict budget inequality for the shift on B.
    print("POST HOC fixed comparisons", len(comparisons))
    print("Both tested ordinals within 1–5:", sum(i <= 5 and j <= 5 for i, j, _, _ in comparisons))
    absolute = sorted(abs(a) for _, _, a, _ in comparisons)
    middle = (absolute[(len(absolute) - 1) // 2] + absolute[len(absolute) // 2]) / 2
    print("Median absolute tag-A separation (ms):", float(middle * 1000))
    for ms in (0, -5, 5, -10, 10, -20, 20, -50, 50):
        shift = F(ms, 1000)
        count = sum((a > SLACK and shift < -SLACK - b)
                    or (a < -SLACK and shift > SLACK - b)
                    for _, _, a, b in comparisons)
        print(f"Shift {ms:+} ms: {count}/{len(comparisons)}")


def main(path, posthoc):
    rows, all_rows = read(path)
    total = Counter()
    crossings = []
    comparisons = []
    for day in DAYS:
        a, b = day + "a", day + "b"
        counts, margins, cases = recount(rows[a], rows[b], all_rows[a], all_rows[b])
        print(day, dict(sorted(counts.items())))
        total.update(counts)
        crossings.extend(margins)
        comparisons.extend(cases)
    print("TOTAL", dict(sorted(total.items())))
    if crossings:
        print("Smaller nominal crossing margins (ms):",
              [float(1000 * margin) for margin in sorted(crossings)])
    print("Independent recount completed")
    if posthoc:
        sensitivity(comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogue", type=Path)
    parser.add_argument("--posthoc", action="store_true", help="shift tag B after selection")
    config = parser.parse_args()
    main(config.dialogue, config.posthoc)

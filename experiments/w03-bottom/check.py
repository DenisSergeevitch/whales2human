"""Independent exclusion check. Work in integer ns and round every bound outward."""

import csv
import hashlib
import sys
from decimal import Decimal
from itertools import combinations
from pathlib import Path

MS = 10**6
ALL = tuple(range(10))


def source(path, row):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("S01 mismatch")
    entries = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, record in enumerate(csv.DictReader(f), 2):
            if i in (row, row + 1):
                t = Decimal(record["TsTo"])
                for j in range(5):
                    if j:
                        t += Decimal(record[f"ICI{j}"])
                    ns = t * 10**9
                    if ns != int(ns):
                        raise ValueError("nonintegral time")
                    entries.append(int(ns))
    return [x - min(entries) for x in entries]


def possible(times, late, cap):
    # Direct arrival intervals. Sweep A1..5 forward, then B1..5 with B1 >= A2.
    starts = [None if i in late else t - cap - 2 * MS for i, t in enumerate(times)]
    ends = [t + 2 * MS for t in times]
    ends[1] = min(ends[1], ends[5])
    for base in (0, 5):
        if base and starts[1] is not None:
            starts[5] = max(starts[1], starts[5]) if starts[5] is not None else starts[1]
        for j in range(base, base + 5):
            if j != base:
                lo, hi = (200, 320) if j - base <= 2 else (100, 200)
                ends[j] = min(ends[j], ends[j - 1] + (hi * MS * 73 + 71) // 72)
                if starts[j - 1] is not None:
                    low = starts[j - 1] + lo * MS * 72 // 73
                    starts[j] = max(low, starts[j]) if starts[j] is not None else low
            if starts[j] is not None and starts[j] > ends[j]:
                return False
    return True


def exclude(marks, k, cap, free):
    # Without a bottom mark, or within either non-bottom subsequence,
    # 100*72/73 ms exceeds even cap + 4 ms. Those marks cannot cross.
    checked = 0
    for late in combinations(ALL, k):
        if free and k == 1:
            pools = [marks[:i] + marks[i + 1 :] for i in ALL]
            n = 5 - (late[0] < 5)
        else:
            pools, n = [marks], 5
        for i, pool in enumerate(pools):
            for indices in combinations(range(len(pool)), n):
                data = [pool[j] for j in indices]
                data.extend(v for j, v in enumerate(pool) if j not in indices)
                if free and k == 1:
                    data.insert(late[0], marks[i])
                checked += 1
                if possible(data, late, cap):
                    raise ArithmeticError((k, cap, late, data))
    return checked


def fixed_lower(data, cap):
    # Given direct A2 <= marked B1 + 2, the A2 bottom excess must
    # cover at least this much. Transfer it along the same image path.
    need = data[1] - data[5] - 4 * MS
    if need <= cap:
        raise ArithmeticError("A2 not forced")
    forced = 1
    for j in (0, 2, 3, 4):
        # If A1 ordinary, its direct gap to A2 cannot reach the floor.
        if j == 0:
            forced += data[5] + 4 * MS + cap < 200 * MS * 72 // 73
            continue
        # The previous mark was bottom. Can the next be ordinary?
        # Direct span <= bottom span times (73/72)^2.
        span = data[j - 1] - data[1] + (4 * MS if j > 2 else 0)
        previous = data[5] + 2 * MS + (span * 73**2 + 72**2 - 1) // 72**2
        latest = previous + ((320 if j == 2 else 200) * MS * 73 + 71) // 72
        if data[j] - cap - 2 * MS <= latest:
            break
        forced += 1
    return forced


if __name__ == "__main__":
    path = Path(sys.argv[1])
    data = source(path, 1917)
    cap = 30011000
    print(1784, "fixed forced", fixed_lower(source(path, 1784), 24975000))
    print(1917, "fixed forced", fixed_lower(data, cap))
    for k in (0, 1):
        print("free", k, exclude(sorted(data), k, cap, True))
    for k in (0, 1, 2):
        bound = 17180000 if k == 2 else cap
        print("ordered", k, exclude(sorted(data), k, bound, False))

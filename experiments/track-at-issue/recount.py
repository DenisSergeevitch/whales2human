"""Enumerate ordered pairs independently of T-3234 extract, on the same rebuilt rows."""

from itertools import permutations
from math import ceil, isfinite


def distance(x, y):
    d = abs(round(10 * float(x["bearing"])) - round(10 * float(y["bearing"])))
    return min(d, 3600 - d)


def usable(row):
    return (row and int(row["clicks"]) >= 20 and row["interval"]
            and 0.35 <= float(row["interval"]) <= 2 and isfinite(float(row["bearing"])))


def failure(tracks, rows, i, j, a, continuing):
    start = int(tracks[i]["first"]) - 30
    p = a - 2 if continuing else start // 60 - 1
    if continuing:
        if not 3 <= a <= 7:
            return "time"
    elif start < 60 or a != ceil((start + 30) / 60) or p < 1:
        return "start"
    if int(tracks[j]["first"]) > (p - 1) * 60 + 30:
        return "B-start"
    for k, label in ((i, "A"), (j, "B")):
        for m in range(a if k == i and not continuing else p - 1, a + 1):
            row = rows.get((k, m))
            if not row:
                return label + "-missing"
            if not usable(row):
                return label + "-pace"
            if (m == a or (k == j and m <= p)) and float(row["loud"]) < 15:
                return label + "-level"
            if k == j and m > p - 1 and distance(row, rows[k, m - 1]) > 150:
                return "B-turn"
    if distance(rows[i, a], rows[j, a]) < 300:
        return "close"
    for k in set(tracks) - {i, j}:
        for m in ([a] if continuing else [a - 1, a]):
            other = rows.get((k, m))
            if not other or not int(other["clicks"]):
                continue
            if m < a and distance(other, rows[i, a]) <= 150:
                return "continuation"
            if m == a and min(distance(other, rows[h, a]) for h in (i, j)) < 300:
                return "third"
    return None


def verify(tracks, rows, end, seconds, continuing, selected):
    for a in range(min(end + 1, seconds // 60 - 1)):
        for i, j in permutations(sorted(tracks), 2):
            if not failure(tracks, rows, i, j, a, continuing):
                actual = a, i, j
                break
        else:
            continue
        break
    else:
        actual = None
    expected = selected and (selected["a"], selected["source"], selected["recipient"])
    if actual != expected:
        raise ValueError(f"Recount disagrees: {actual} vs {expected}")

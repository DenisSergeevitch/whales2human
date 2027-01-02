"""Independent rational-vertex check of the two sets of cue decisions."""
import csv
import hashlib
import itertools
import subprocess
from collections import Counter
from fractions import Fraction

REF = "17a427defdd6b1d084c02b253203027dbef7eb91"


def records(name, digest, field):
    data = subprocess.run(["git", "show", f"{REF}:experiments/w04-order-align-{name}.csv"],
                          check=True, capture_output=True).stdout
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    rows = {r[field]: r for r in csv.DictReader(data.decode().splitlines())}
    if len(rows) != 42 or "" in rows:
        raise ValueError(name)
    return rows


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def intersection(rows):
    matrix = [[Fraction(v) for v in (*c, bound)] for c, bound, _ in rows]
    for col in range(4):
        pivot = next((r for r in range(col, 4) if matrix[r][col]), None)
        if pivot is None:
            return None
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        denominator = matrix[col][col]
        matrix[col] = [v / denominator for v in matrix[col]]
        for r in range(4):
            if r != col and (scale := matrix[r][col]):
                matrix[r] = [x - scale * y for x, y in zip(matrix[r], matrix[col])]
    return tuple(row[-1] for row in matrix)


def admits(conditions):
    # The perturbations are independent errors in [-1, 1] half-ms units.
    corners = tuple(itertools.product((-1, 1), repeat=4))
    survivors = []
    for c, limit, strict in conditions:
        extreme = sum(map(abs, c))
        if -extreme > limit or (strict and -extreme == limit):
            return False
        if extreme > limit or (strict and extreme == limit):
            survivors.append((c, limit, strict))
    if not survivors:
        return True
    for corner in corners:
        if all(dot(c, corner) + strict <= limit for c, limit, strict in survivors):
            return True
    constraints = list(survivors)
    for col in range(4):
        for sign in (1, -1):
            constraints.append((tuple(sign * (col == j) for j in range(4)), 1, False))

    # Averages of closed-polytope vertices can satisfy all strict rows iff
    # for each strict row at least one vertex has positive slack.
    pending = {i for i, (_, _, strict) in enumerate(survivors) if strict}
    for subset in itertools.combinations(constraints, 4):
        point = intersection(subset)
        if point is None or any(dot(c, point) > limit for c, limit, _ in constraints):
            continue
        pending = {i for i in pending if dot(survivors[i][0], point) == survivors[i][1]}
        if not pending:
            return True
    return False


def decisions(row, n):
    try:
        t = [Fraction(word) * 2000 for word in row["coda_click_times_s"].split(";")]
        if len(t) != n or int(row["N"]) != n or n < 4 or any(v % 2 for v in t):
            return None
    except (ValueError, ZeroDivisionError):
        return None
    if sorted(set(t)) != t:
        return None
    a, b, c = (t[i + 1] - t[i] for i in range(3))
    d = 6 * c - a - b
    lo_a, lo_b, lo_c = ((1, -1, 0, 0), (0, 1, -1, 0), (0, 0, 1, -1))
    bound = [(lo_a, a - 440, False), (lo_b, b - 440, False),
             (lo_c, c - 30, False), (tuple(-v for v in lo_c), 320 - c, True)]
    onset = [(coeffs, gap, True) for coeffs, gap in zip((lo_a, lo_b, lo_c), (a, b, c))]
    options = ""
    if any(admits(onset + [(tuple(-v for v in p), -q, not strict)]) for p, q, strict in bound):
        options += "I"
    turn = (1, 0, -7, 6)
    if admits(onset + bound + [(tuple(-v for v in turn), d, False)]):
        options += "M"
    if admits(onset + bound + [(turn, -d, True)]):
        options += "S"
    central = "I" if not (min(a, b) >= 440 and 30 <= c < 320) else ("M" if d >= 0 else "S")
    if central not in options:
        raise ValueError("center falls outside feasible set")
    return central, options


def main():
    a = records("counts/a", "20f747799960b21a89ca34681e7e2c2538ac6df9db34e61c50cbbdb5d58165e5", "clip_id")
    b = records("counts/b", "78222c4ed2edf1ab928089e8685e9d9f2fabc688c97e2eb4ee5d834db111382d", "clip_id")
    ids = records("scores", "2b59e6b3e1a03f312d5ab8e15874df67ff418cd48bd27d7d9b556534b850e801", "clip")
    if a.keys() != ids.keys() or b.keys() != ids.keys():
        raise ValueError("clip join failed")
    details = []
    counts = Counter()
    for clip in sorted(ids):
        n = int(ids[clip]["annotated"])
        left, right = decisions(a[clip], n), decisions(b[clip], n)
        if left is None or right is None:
            counts["unassessable"] += 1
            continue
        x, u = left
        y, v = right
        if not set(u).intersection(v):
            counts["switch"] += 1
        elif u == v and len(v) == 1:
            counts["agreement"] += 1
        else:
            counts["indeterminate"] += 1
        details.append(f"{clip}:{x}:{y}:{u}:{v}")
    print("counts: switch agreement indeterminate unassessable")
    print("all", *(counts[k] for k in ("switch", "agreement", "indeterminate", "unassessable")))
    print("decision digest", hashlib.sha256("\n".join(details).encode("ascii")).hexdigest())


if __name__ == "__main__":
    main()

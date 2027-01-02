import csv
import hashlib
import io
import subprocess
from collections import Counter
from decimal import Decimal, InvalidOperation
from itertools import pairwise

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
DAYS = {"81031": "1981-11-20", "81032": "1981-11-20", "84015": "1984-03-20", "90039": "1990-10-14"}
INPUTS = (
    ("w04-order-align-counts/a.csv", "clip_id", "20f747799960b21a89ca34681e7e2c2538ac6df9db34e61c50cbbdb5d58165e5"),
    ("w04-order-align-counts/b.csv", "clip_id", "78222c4ed2edf1ab928089e8685e9d9f2fabc688c97e2eb4ee5d834db111382d"),
    ("w04-order-align-scores.csv", "clip", "2b59e6b3e1a03f312d5ab8e15874df67ff418cd48bd27d7d9b556534b850e801"),
)


def load(path, id_field, digest):
    raw = subprocess.check_output(["git", "show", f"{BASE}:experiments/{path}"])
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"digest mismatch: {path}")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    indexed = {row[id_field]: row for row in rows}
    if len(rows) != 42 or len(indexed) != 42 or "" in indexed:
        raise ValueError(f"expected 42 unique clip IDs: {path}")
    return indexed


def marks(row, expected):
    try:
        points = [Decimal(p) * 2000 for p in row["coda_click_times_s"].split(";")]
        if any(not p.is_finite() or p % 2 for p in points):
            return None, "invalid displayed millisecond"
        if int(row["N"]) != expected or len(points) != expected:
            return None, "count mismatch"
    except (ValueError, InvalidOperation):
        return None, "invalid mark or count"
    if len(points) < 4 or any(a >= b for a, b in pairwise(points)):
        return None, "short or unordered mark list"
    return tuple(map(int, points[:4])), None


def nominal(points):
    g1, g2, g3 = (b - a for a, b in pairwise(points))
    if g1 < 440 or g2 < 440 or not 30 <= g3 < 320:
        return "I"
    return "S" if 6 * g3 < g1 + g2 else "M"


def feasible(rows):
    # Eliminate one real variable at a time from c*x <= limit (or <).
    for _ in range(4):
        lower = [row for row in rows if row[0][0] < 0]
        upper = [row for row in rows if row[0][0] > 0]
        reduced = [(c[1:], limit, strict) for c, limit, strict in rows if c[0] == 0]
        for lo, lo_limit, lo_strict in lower:
            for hi, hi_limit, hi_strict in upper:
                c = tuple(hi[0] * a - lo[0] * b for a, b in zip(lo[1:], hi[1:]))
                limit = hi[0] * lo_limit - lo[0] * hi_limit
                reduced.append((c, limit, lo_strict or hi_strict))
        rows = []
        for c, limit, strict in reduced:
            if any(c):
                rows.append((c, limit, strict))
            elif limit < 0 or (limit == 0 and strict):
                return False
    return True


def labels(t):
    g1, g2, g3 = ((-1, 1, 0, 0), (0, -1, 1, 0), (0, 0, -1, 1))
    sharp = (1, 0, -7, 6)
    box = []
    for i, p in enumerate(t):
        for sign in (-1, 1):
            box.append((tuple(sign if j == i else 0 for j in range(4)), sign * p + 1, False))
    box += [(tuple(-v for v in gap), 0, True) for gap in (g1, g2, g3)]
    eligible = [((1, -1, 0, 0), -440, False), ((0, 1, -1, 0), -440, False),
                ((0, 0, 1, -1), -30, False), (g3, 320, True)]
    tests = {"S": [eligible + [(sharp, 0, True)]],
             "M": [eligible + [(tuple(-v for v in sharp), 0, False)]],
             "I": [[(tuple(-v for v in c), -limit, not strict)] for c, limit, strict in eligible]}
    return "".join(code for code in ("I", "M", "S") if any(feasible(box + trial) for trial in tests[code]))


def run():
    a, b, key = (load(*item) for item in INPUTS)
    if set(a) != set(key) or set(b) != set(key) or {r["tape"] for r in key.values()} != set(DAYS):
        raise ValueError("clip join or tape mismatch")
    counts = Counter()
    details = []
    for clip, row in sorted(key.items()):
        expected = int(row["annotated"])
        first, error_a = marks(a[clip], expected)
        second, error_b = marks(b[clip], expected)
        day = DAYS[row["tape"]]
        role = row["role"].lower()
        group = "ordinary" if role.startswith("ordinary") else ("hit" if role == "hit" else "case/peer")
        if error_a or error_b:
            result = "unassessable"
            print(f"unassessable {clip} A={error_a} B={error_b}")
        else:
            x, y = nominal(first), nominal(second)
            u, v = labels(first), labels(second)
            if x not in u or y not in v:
                raise ValueError(f"nominal decision excluded for {clip}")
            if set(u).isdisjoint(v):
                result = "switch"
                counts["sharp switches"] += ("S" in u) != ("S" in v)
            elif u == v and len(u) == 1:
                result = "agreement"
            else:
                result = "indeterminate"
            if result != "agreement" or group == "hit":
                print(f"{result} {clip} coda={row['coda']} tape={row['tape']} role={role} "
                      f"nominal={x}/{y} feasible={u}/{v} count={expected} status={row['status_a']}/{row['status_b']}")
            counts["nominal switches"] += x != y
            details.append(f"{clip}:{x}:{y}:{u}:{v}")
        for label in ("all", day, group):
            counts[label, result] += 1

    kinds = ("switch", "agreement", "indeterminate", "unassessable")
    overall = [counts["all", kind] for kind in kinds]
    print("counts: switch agreement indeterminate unassessable")
    for label in ("all", "hit", "case/peer", "ordinary", *sorted(set(DAYS.values()))):
        print(label, *(counts[label, kind] for kind in kinds))
    for day in sorted(set(DAYS.values())):
        print(f"omit {day}", *(n - counts[day, kind] for n, kind in zip(overall, kinds)))
    print(f"assessable {sum(overall[:3])}/42, nominal switches {counts['nominal switches']}, "
          f"definite sharp switches {counts['sharp switches']}")
    verdict = "SWITCH" if overall[0] else ("AGREEMENT" if overall[1] == 42 else "UNRESOLVED")
    print("verdict", verdict)
    print("decision digest", hashlib.sha256("\n".join(details).encode("ascii")).hexdigest())


if __name__ == "__main__":
    run()

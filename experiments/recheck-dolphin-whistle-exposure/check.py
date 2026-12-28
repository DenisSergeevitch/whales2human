"""Reconstruct the frozen result using SQL counts and a polynomial derivative."""
import csv
from collections import defaultdict
from fractions import Fraction
import hashlib
import io
from pathlib import Path
import sqlite3
import sys

EXPECTED = "85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b"
QUERY = """
WITH eligible AS (
 SELECT pair, day, session, phase,
        CASE WHEN delay = 0 THEN 0 WHEN delay <= 5 THEN 1 ELSE 2 END AS level,
        outcome, whistles
 FROM trials
 WHERE whistles >= 0 AND gap >= 0 AND (
         (outcome = 'Success' AND gap <= 1)
      OR (outcome = 'Failure' AND (gap > 1 AND gap <= 3
          OR pair = 'DR' AND id = '151' AND gap = 1)))
), bins AS (
 SELECT pair, day, session, phase, level, outcome, whistles, COUNT(*) AS frequency
 FROM eligible
 GROUP BY pair, day, session, phase, level, outcome, whistles
), support AS (
 SELECT pair, day, session, phase, level,
        SUM(CASE WHEN outcome = 'Success' THEN frequency ELSE 0 END) AS successes,
        SUM(CASE WHEN outcome = 'Failure' THEN frequency ELSE 0 END) AS failures
 FROM bins
 GROUP BY pair, day, session, phase, level
 HAVING successes > 0 AND failures > 0
)
SELECT bins.*, support.successes, support.failures
FROM bins JOIN support USING (pair, day, session, phase, level)
ORDER BY pair, day, session, phase, level, outcome, whistles
"""


def numeric(value, converter):
    try:
        return converter(value)
    except ValueError:
        return None


def counts(raw):
    data = sqlite3.connect(":memory:")
    data.execute("""CREATE TABLE trials (
        pair TEXT, id TEXT, day TEXT, session TEXT, phase TEXT,
        delay INT, outcome TEXT, gap FLOAT, whistles INT)""")
    parsed = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    next(parsed)
    data.executemany("INSERT INTO trials VALUES (?,?,?,?,?,?,?,?,?)",
                     ((r[0], r[1], r[4], r[5], r[3], int(r[8]), r[9],
                       numeric(r[11], float), numeric(r[13], int)) for r in parsed))
    groups = defaultdict(list)
    for pair, day, session, phase, level, outcome, k, mass, n, m in data.execute(QUERY):
        groups[pair].append((day, (day, session, phase, level), outcome, k, mass, n, m))
    return groups


def evaluate(rows):
    weighted = defaultdict(Fraction)
    dayset = set()
    blockset = set()
    unweighted = defaultdict(int)
    for day, block, outcome, k, mass, n, m in rows:
        dayset.add(day)
        blockset.add(block)
        unweighted[outcome] += mass
        other = m if outcome == "Success" else n
        weighted[outcome, k] += Fraction(mass * other, n + m)
    common_weight = sum(v for (outcome, _), v in weighted.items() if outcome == "Success")
    assert common_weight == sum(v for (outcome, _), v in weighted.items() if outcome == "Failure")
    degrees = range(1 + max(k for _, k in weighted))
    coeff = [float(weighted["Success", k] / common_weight) for k in degrees]
    target_zero = float(weighted["Failure", 0] / common_weight)
    target_one = float(weighted["Failure", 1] / common_weight)
    delta_zero = target_zero - coeff[0]

    def polynomial(x):
        result = 0.0
        for coefficient in reversed(coeff):
            result = result * x + coefficient
        return result

    if len(coeff) == 1 or not any(coeff[1:]):
        q = None
        model_one = 0.0
    else:
        lo, hi = 0.0, 1.0
        if delta_zero <= 0:
            x = 0.0
        elif target_zero == 1.0:
            x = 1.0
        else:
            for _ in range(56):
                x = (lo + hi) * 0.5
                if polynomial(x) < target_zero:
                    lo = x
                else:
                    hi = x
            x = (lo + hi) * 0.5
        q = 1 - x
        derivative = 0.0
        for power in reversed(degrees[1:]):
            derivative = derivative * x + power * coeff[power]
        model_one = q * derivative
    return (dayset, len(blockset), unweighted["Success"], unweighted["Failure"],
            q, delta_zero, target_one - model_one)


def direction(n):
    return (n > 0) - (n < 0)


def main():
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Unexpected S2537K file digest")
    for pair, rows in sorted(counts(raw).items()):
        days, blocks, n, m, q, zero, one = evaluate(rows)
        deletions = [evaluate([row for row in rows if row[0] != removed])
                     for removed in days] if len(days) > 1 else []
        zeros_retain = len(deletions) == len(days) and all(d[5] < 0 for d in deletions)
        shapes_retain = len(deletions) == len(days) and all(
            d[4] is not None and 0 < d[4] < 1 and direction(d[6]) == direction(one)
            for d in deletions)
        q_text = "NA" if q is None else f"{q:.8f}"
        print(f"REPLAY {pair} {len(days)} {blocks} {n} {m} {q_text} "
              f"{zero:.8f} {one:.8f} {zeros_retain:d} {shapes_retain:d}")


if __name__ == "__main__":
    main()

"""Check the T-5591 margin probabilities independently using SQL and NumPy FFT.

Run with python -IB. Inputs are derived tables already in the repository.
No exact counter or code from the parent study is imported.
"""
import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import sqlite3
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / 'experiments'


def read():
    # Read pinned digests as text. Development calendar rows play no part here.
    pins = (ROOT / 'listener-horizons' / 'archive.py').read_text().split('PINS = """')[1].split('"""')[0]
    db = sqlite3.connect(':memory:')
    try:
        for line in pins.splitlines():
            digest, name = line.split()
            if name.startswith('slow-listeners/2023'):
                continue
            path = ROOT / name
            assert sha256(path.read_bytes()).hexdigest() == digest, name
            table = path.stem.split('-')[-1]
            assert table in ('listeners', 'recordings', 'bouts', 'cases')
            with path.open(encoding='utf-8', newline='') as src:
                rows = csv.reader(src)
                names = next(rows)
                assert all(field.isidentifier() for field in names)
                db.execute(f"CREATE TABLE IF NOT EXISTS {table} ({','.join(names)})")
                marks = ','.join('?' for _ in names)
                db.executemany(f"INSERT INTO {table} VALUES ({marks})", rows)
        db.create_function('cs', 1, lambda s: int(Fraction(s) * 100))
        # Apply lag before filtering, even if the preceding start was excluded.
        yield from db.execute("""
           WITH stamped AS (
              SELECT recording,cs(begin) AS t,
                     lag(cs(begin)) OVER (PARTITION BY recording ORDER BY cs(begin)) AS prev
              FROM bouts
           )
           SELECT 'entrance', recording, t, clicks_in_5s
           FROM stamped INNER JOIN recordings USING(recording)
           INNER JOIN listeners USING(recording)
           WHERE who = 'listener'
             AND (prev IS NULL OR t > prev + 9000)
             AND t BETWEEN 6000 AND 100*seconds - 6000
           UNION ALL
           SELECT 'interior', recording, cs(begin), clicks_in_5s
           FROM cases
           WHERE who = 'listener' AND cs(begin) BETWEEN 6000 AND 100*seconds - 6000
        """)
    finally:
        db.close()


def weekly():
    panels = defaultdict(lambda: defaultdict(lambda: np.zeros(13, dtype=int)))
    for label, name, t, counts in read():
        day = date.fromisoformat(name.split('.')[1][:8])
        week = (day - date(1970, 1, 1)).days // 7
        index = round(Fraction(t, 500))
        assert index == round((t / 100) / 5)
        assert index >= 12 and index + 12 <= len(counts)
        values = np.array([c not in '01' for c in counts], dtype=int)
        after = values[index:index+12]
        before = values[index-12:index][::-1]
        panels[label][week] += np.r_[1, np.cumsum(after - before)]
    return panels


def check(panels):
    expected = defaultdict(dict)
    for row in (ROOT / 'listener-horizons' / 'curve.txt').read_text().splitlines():
        if 'units/files/days' in row:
            label = row.split()[0]
        if re.fullmatch(r'\d{4}( -?\d+){4}', row):
            week, n, x, y, z = map(int, row.split())
            assert week not in expected[label]
            expected[label][week] = [n, x, y, z]
    assert set(panels) == set(expected) == {'entrance', 'interior'}
    for label, records in panels.items():
        matched = {w: v[[0, 3, 6, 12]].tolist() for w, v in records.items()}
        assert matched == expected[label]
        assert len(records) == {'entrance': 54, 'interior': 81}[label]
        assert sum(v[0] for v in records.values()) == {'entrance': 1047, 'interior': 386}[label]


def tail(x, pad=1):
    """Probability of a nonpositive sum and of an exact zero in n empirical draws."""
    n = len(x)
    low, high = int(np.min(x)), int(np.max(x))
    if low > 0:
        return 0., 0.
    if high < 0:
        return 1., 0.
    if low == high == 0:
        return 1., 1.
    # Shift each score by -low and zero-pad to prevent circular aliasing.
    width = (high-low)*n + 1
    length = pad * (1 << (width - 1).bit_length())
    pmf = np.bincount(np.asarray(x) - low) / n
    power = np.fft.rfft(pmf, n=length) ** n
    full = np.fft.irfft(power, n=length)
    # Keep small negative roundoff errors to avoid clipping bias.
    assert abs(1 - full[:width].sum()) < 1e-11
    assert -np.minimum(full, 0).sum() < 1e-11
    assert np.abs(full[width:]).sum() < 1e-11
    i = -n*low
    return float(full[:i+1].sum()), float(full[i])


def exercise():
    gen = np.random.default_rng(2301)
    tests = [[-1, 0, 1], [-1, 1, 1, -1], [0, 0], [0, 1], [-1, 0], [0], [1], [9, -4, -4, -1]]
    for n in range(1, 7):
        tests.extend(gen.integers(-6, 7, n).tolist() for _ in range(8))
    for x in tests:
        law = Counter(sum(row) for row in product(x, repeat=len(x)))
        total = len(x) ** len(x)
        exact = sum(count for val, count in law.items() if val <= 0) / total, law[0] / total
        for pad in (1, 2):
            np.testing.assert_allclose(tail(x, pad), exact, atol=1e-12, rtol=0)


def main():
    if not __debug__:
        raise SystemExit('Assertions required. Run without -O.')
    exercise()
    panels = weekly()
    check(panels)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['panel', 'seconds', 'lower', 'upper', 'lower_equal', 'upper_equal'])
    for label, records in sorted(panels.items()):
        a = np.array([records[j] for j in sorted(records)])
        for k in range(1, 13):
            # 100*net/(k*cases) <= -4 or >= 4.
            lower = 25*a[:, k] + k*a[:, 0]
            upper = -25*a[:, k] + k*a[:, 0]
            results = []
            for scores in (lower, upper):
                pair = tail(scores)
                np.testing.assert_allclose(pair, tail(scores, 2), atol=1e-11, rtol=0)
                results.append(pair)
            values = [f'{p:.15g}' for p in np.array(results).T.ravel()]
            writer.writerow([label, 5*k, *values])


if __name__ == '__main__':
    main()

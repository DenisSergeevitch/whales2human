"""Independent reconstruction of the S02/S7 clock, after #4403 and #4409.
Run with -I -B. No file output and no identifying fields in the summaries.
"""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from typing import NamedTuple

import openpyxl


CSV = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S7 = "c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e"
UNIT = 1_000_000_000  # exact nanoseconds for all used durations


class Call(NamedTuple):
    sec: int
    row: int
    kind: str
    n: int
    gaps: tuple

    def span(self, shrink=0):
        x = sum(max(0, g - D(shrink) / UNIT) for g in self.gaps[:self.n-1])
        assert int(x * UNIT) == x * UNIT
        return int(x * UNIT)


def intervals(row, n):
    return tuple(D(str(row[f'ICI{i}'] or 0)) for i in range(1, n+1))


def integer(x):
    val = D(str(x))
    assert val == int(val)
    return int(val)


def read(csv_file, clock_file):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for f, h in [(csv_file, CSV), (clock_file, S7)]:
        if hashlib.sha256(Path(f).read_bytes()).hexdigest() != h:
            raise ValueError("Wrong input version")
    index, out = defaultdict(list), defaultdict(list)
    count_csv, count_s7, linked = Counter(), Counter(), Counter()
    log = Counter()
    with open(csv_file, encoding='utf-8-sig', newline='') as src:
        for i, r in enumerate(csv.DictReader(src)):
            count_csv[r['date']] += 1
            key = r['coda_number'].strip()
            if re.fullmatch(r'\d+(?:\.0+)?', key):
                index[integer(key)].append((i, r, intervals(r, 30)))
            else:
                log['prefixed'] += 1
    seen, keys, doubled, count_bad = set(), set(), set(), set()
    workbook = openpyxl.load_workbook(clock_file, read_only=True, data_only=True)
    try:
        rows = workbook.active.values
        headers = [str(k).strip() for k in next(rows)]
        for fields in rows:
            data = dict(zip(headers, fields, strict=True))
            time = data['FullDateTime']
            if isinstance(time, str):
                time = datetime.strptime(time, '%m/%d/%Y %H:%M:%S')
            assert not time.microsecond
            day = time.date().isoformat()
            count_s7[day] += 1
            key = integer(data['CodaNum'])
            ticks = intervals(data, 11)
            matches = []
            for i, row, gaps in index.get(key, []):
                for scale, tol in [(1, D('.0015')), (2, D('.0055'))]:
                    if all(abs(x - scale*y) <= tol for x, y in zip(ticks, gaps)):
                        matches.append((i, row, gaps, scale))
                        break
            if not matches:
                continue
            (i, row, gaps, scale), = matches
            assert i not in seen and key not in keys
            seen.add(i)
            keys.add(key)
            if scale == 2:
                doubled.add(day)
                log['doubled'] += 1
            n = integer(row['nclicks'])
            if row['date'] != day or integer(row['year']) != time.year:
                log['date_year_mismatch'] += 1
                continue
            if n != integer(data['NumClicks']):
                log['count_mismatch'] += 1
                count_bad.add(i)
            else:
                linked[day] += 1
            if not (2 <= n <= 31 and min(gaps[:n-1]) > 0):
                log['invalid'] += 1
                continue
            if time.year < 2013:
                s = time.hour * 3600 + time.minute * 60 + time.second
                out[day].append(Call(s, i, row['coda_type'].strip(), n, gaps))
    finally:
        workbook.close()
    print("S02 S7 links", count_csv.total(), count_s7.total(), len(seen))
    assert len(seen) == 16219
    print("All links audit", sorted(log.items()), "doubled dates", len(doubled))
    parent = {d: sorted(rows) for d, rows in out.items() if d not in doubled}
    dates = {d: [x for x in rows if x.row not in count_bad] for d, rows in parent.items()}
    complete = {d for d in dates if count_csv[d] == count_s7[d] == linked[d]}
    print("Eligible dates, marks, complete dates", len(dates), sum(map(len, dates.values())), len(complete))
    return dates, complete, parent


def thin(rows, decimal=False, remove=False):
    def copy(x, y):
        if x.n != y.n or x.sec-y.sec > 2:
            return False
        if decimal:
            return all(abs(a-b) <= D('.001') for a,b in zip(x.gaps,y.gaps))
        return all(abs(float(a)-float(b)) <= .001 for a,b in zip(x.gaps,y.gaps))

    kept = []
    for x in rows:
        if x.n < 4 or not any(copy(x,y) for y in kept[-30:]):
            kept.append(x)
    typed = [x for x in kept if x.kind not in ('', '#N/A')]
    if not remove:
        return typed
    bad = set()
    for j, y in enumerate(typed):
        i = j - 1
        while i >= 0 and y.sec - typed[i].sec <= 2:
            x = typed[i]
            if (x.n == y.n and x.n >= 3 and
                    all(abs(x.gaps[k]-y.gaps[k]) <= D('.010') for k in range(x.n-1))):
                bad.update([i, j])
            i -= 1
    return [x for i, x in enumerate(typed) if i not in bad]


def replay(dates, parent=True):
    counts = Counter()
    for rows in dates.values():
        seen = defaultdict(list)
        for x in thin(rows):
            for delta in [0, 1]:
                for y in seen[x.sec-delta]:
                    first = y.span() if delta else min(x.span(), y.span())
                    counts[delta, first >= (1+delta)*UNIT] += 1
            seen[x.sec].append(x)
    for delta, n, f in [(0, 1325, 377), (1, 2368, 50)]:
        observed = counts[delta, True] + counts[delta, False]
        print("Delta, pairs, forced", delta, observed, counts[delta, True])
        if parent:
            assert (observed, counts[delta, True]) == (n, f)


if __name__ == '__main__':
    days, complete, parent = read(*sys.argv[1:])
    print("#4493 selection")
    replay(parent)
    print("Require matching counts")
    replay(days, False)

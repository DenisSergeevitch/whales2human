"""Catalogue illustration. Run from the repository root, Python 3.10+."""
import argparse
import csv
import hashlib
import io
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from weights import weights, ends

DIGEST = {
    'S01': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02': '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'pairs': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
}
COARSE = set("""
1992-06-24 1992-09-11 1992-09-12 1992-09-14 1992-10-02 1992-10-03 1992-10-04
1992-10-22 1993-01-11 1993-02-04 1993-02-26 1993-02-27 1993-03-28 1993-04-13
1993-04-15 1993-04-16 1993-04-23 1993-04-24 1993-04-26 1993-04-27 1993-04-28
""".split())
MISSING = {"", "NA", "#N/A", "NAN", "NONE"}


def read(path, key):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST[key]:
        raise SystemExit(f"{key} checksum mismatch")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))


def eligible(path, src):
    pairs = read(HERE.parents[1] / 'tools/coda-pairs.csv', 'pairs')
    linked = {int(r[k]) for r in pairs if r["table"] == "DominicaCodas"
              for k in ("line", "other_line")}
    counts = Counter()
    out = []
    for line, row in enumerate(read(path, src), 2):
        counts['input'] += 1
        if src == 'S02':
            d, g, t, n = (row[k].strip() for k in ("date", "grpvar", "coda_type", "nclicks"))
        else:
            d, g, t, n = (row[k].strip() for k in ("Date", "Unit", "CodaType", "nClicks"))
        parts = d.replace("/", "-").split("-")
        try:
            day = date(*map(int, parts if src == "S02" else parts[::-1])).isoformat()
        except (ValueError, TypeError):
            counts['date'] += 1
            continue
        if src == 'S02' and line == 19264:
            counts['year_conflict'] += 1
            continue
        if g.upper() in MISSING or t.upper() in MISSING:
            counts['label'] += 1
            continue
        n = int(float(n))
        if not 8 <= n <= 10:
            counts['length'] += 1
            continue
        try:
            x = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
        except (KeyError, ValueError):
            x = ()
        if (not x or min(x) < .001 or not all(map(math.isfinite, x))
                or (src == 'S01' and int(row['codaNUM2018']) in {5734, 6574, 6754})):
            counts['invalid'] += 1
            continue
        if src == 'S01' and line in linked:
            counts['links'] += 1
            continue
        if src == 'S01' and day == '2015-03-02':
            counts['missing_day'] += 1
            continue
        out.append((day, g, t, n, x))
    assert counts['input'] == len(out) + sum(counts.values()) - counts['input']
    return counts, out


@lru_cache(None)
def coefficients(m):
    return ({k: float(v) for k, v in weights(m)[1].items()}, ends(m))


def estimates(group):
    n, m = len(group), len(group[0])
    columns = []
    for col in zip(*group):
        avg = fmean(col)
        columns.append([x-avg for x in col])
    cov = {(i, j): math.fsum(x*y for x, y in zip(columns[i], columns[j])) / (n-1)
           for i in range(m) for j in range(i+2, m)}
    return tuple(math.fsum(v * cov[k] for k, v in w.items()) for w in coefficients(m))


def cells(src, rows, panel):
    counts, groups = Counter(), defaultdict(list)
    for day, g, t, n, x in rows:
        if src == "S02" and day in COARSE and panel != "restore":
            counts['coarse'] += 1
            continue
        if panel == "pool":
            t = "*"
        groups[day, g, t, n].append(tuple(math.log(v) if panel == "log" else 1000*v for v in x))
    result = {}
    for key, group in sorted(groups.items()):
        if len(group) < (10 if panel == "ten" else 2):
            counts['small'] += len(group)
        else:
            result[key] = (len(group), *estimates(group))
    assert len(rows) == sum(counts.values()) + sum(v[0] for v in result.values())
    return counts, result


def unit(src, day):
    if src == "S01" and day in {"2015-03-31", "2015-04-01"}:
        return "2015-03-31/04-01"
    return day


def units(src, table, col):
    by_day, values = defaultdict(list), defaultdict(list)
    for (day, g, t, n), v in table.items():
        by_day[day].append((v[0]-1, v[col]))
    for day, terms in by_day.items():
        key = unit(src, day)
        values[key].append(math.fsum(w*x for w, x in terms)/sum(w for w, _ in terms))
    return {key: fmean(v) for key, v in sorted(values.items())}


def interval(values):
    rng = random.Random(35233555)
    n = len(values)
    samples = sorted(fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(10000))

    def quantile(p):
        pos = p*(len(samples)-1)
        i = int(pos)
        return samples[i] + (pos-i)*(samples[i+1]-samples[i])
    return quantile(.025), quantile(.975)


def span(values):
    return f"{min(values):.8g}:{max(values):.8g}" if values else '-'


def summary(src, panel, table, col, label, verbose):
    if not table:
        print(src, panel, label, 'empty')
        return
    values = units(src, table, col)
    raw = list(values.values())
    years = sorted({d[:4] for d in values})
    n = len(values)
    ci = interval(raw) if n >= 2 else []
    drop_unit = [fmean(x for d, x in values.items() if k != d) for k in values] if n >= 2 else []
    drop_year = [fmean(x for d, x in values.items() if d[:4] != y)
                 for y in years] if len(years) >= 2 else []
    drop_cell = [fmean(units(src, {k:v for k,v in table.items() if k != omit}, col).values())
                 for omit in table] if len(table) >= 2 else []
    print(src, panel, label, sum(v[0] for v in table.values()), len(table),
          len({k[0] for k in table}), len(years), f"{sum(x > 0 for x in raw)}/{n}",
          f"{fmean(raw):.8g}", span(ci), span(drop_unit), span(drop_year), span(drop_cell))
    if verbose:
        for key, x in values.items():
            sizes = [v[0] for k, v in table.items() if unit(src, k[0]) == key]
            print("unit", src, panel, label, sum(sizes), len(sizes), key, f"{x:.9g}")


def run(src, path, mode):
    counts, rows = eligible(path, src)
    if mode != 'cells':
        print(src, dict(counts))
        print("archive panel contrast calls cells dates years +/units mean 95% omit-unit omit-year omit-cell")
    for panel in ['main', 'ten', 'pool', 'restore', 'log']:
        if src == 'S01' and panel == 'restore':
            continue
        extra, table = cells(src, rows, panel)
        if mode == 'cells':
            for key, vals in table.items():
                print(src, panel, *key, *vals, sep="\t")
            continue
        print(panel, dict(extra))
        summary(src, panel, table, 1, "min", mode == 'units')
        summary(src, panel, table, 2, "ends", mode == 'units')
        if panel == 'main':
            for n in (8, 9, 10):
                part = {k:v for k, v in table.items() if k[3] == n}
                for col, label in [(1, "min"), (2, "ends")]:
                    summary(src, str(n), part, col, label, mode == 'units')


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pacific")
    p.add_argument("dominica")
    p.add_argument("--mode", choices=['summary', 'units', 'cells'], default='summary')
    args = p.parse_args()
    run("S02", args.pacific, args.mode)
    run("S01", args.dominica, args.mode)

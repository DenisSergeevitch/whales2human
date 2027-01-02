"""Re-select #2686's single-return comparisons under a fixed budget."""
import csv
import gzip
import hashlib
import math
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from typing import NamedTuple

TABLE = Path(__file__).resolve().parents[1] / "who-clicks" / "voices.csv.gz"
DIGEST = "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1"
VOICE, PACE, LEVEL, EITHER = range(4)
LABEL = ("voice", "pace", "level", "either")


class Row(NamedTuple):
    line: int
    way: float
    cues: tuple
    clear: bool


class Case(NamedTuple):
    cell: tuple
    lines: tuple
    clear: bool
    selected: bool
    separation: tuple
    win: tuple


def arc(x, y):
    return round(abs((x.way - y.way + 180) % 360 - 180), 6)


def gap(x, y):
    return round(abs(x - y), 6)


def forward():
    """Read as floats, join pairs of references to later rows."""
    heard = defaultdict(list)
    with gzip.open(TABLE, "rt") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            if float(r["share"]) < .30:
                cues = tuple(float(r[key]) for key in ("voice", "gap", "level"))
                clear = float(r["quality"]) >= 2 and cues[VOICE] > 5.75
                heard[r["site"], int(r["time"])].append(Row(line, float(r["way"]), cues, clear))
    for (site, time), refs in heard.items():
        evening = datetime.fromtimestamp(time - 20 * 3600, timezone.utc).date().isoformat()
        for i, j in permutations(refs, 2):
            if arc(i, j) < 5:
                continue
            sep = tuple(map(gap, i.cues, j.cues))
            for lag in (60, 120, 180):
                for m in heard.get((site, time + lag), ()):
                    if arc(m, i) <= 2 and arc(m, j) >= 3:
                        ok = i.clear and j.clear and m.clear
                        win = tuple(gap(a, c) < gap(b, c) for a, b, c in zip(i.cues, j.cues, m.cues))
                        yield Case((evening, site, lag), (i.line, j.line, m.line), ok,
                                   ok and sep[VOICE] >= .10, sep, win + (any(win[1:]),))


def reverse():
    """Independent join from each later row. Integer thousandths, no float angles."""
    def units(v):
        if v == "nan":
            return None
        whole, part = v.lstrip("-").split(".")
        assert len(part) == 3
        return int(whole + part) * (-1 if v.startswith("-") else 1)

    def angle(x, y):
        d = abs(x[0] - y[0])
        return min(d, 360000 - d)

    def nearer(a, b, c):
        return None not in (a, b, c) and (a - c)**2 < (b - c)**2

    data = defaultdict(dict)
    with gzip.open(TABLE, "rt") as stream:
        reader = csv.reader(stream)
        next(reader)
        for line, row in enumerate(reader, 2):
            if units(row[9]) >= 300:
                continue
            data[row[1], int(row[0])][line] = tuple(units(row[n]) for n in (6, 5, 4, 11, 12))
    for (site, t), later in data.items():
        for m, z in later.items():
            for dt in range(1, 4):
                earlier = data.get((site, t - dt * 60), {})
                for i, x in earlier.items():
                    if angle(x, z) > 2000:
                        continue
                    for j, y in earlier.items():
                        if angle(y, z) < 3000 or angle(x, y) < 5000:
                            continue
                        clear = all(v[1] >= 2000 and (v[2] or 0) > 5750 for v in (x, y, z))
                        wins = tuple(nearer(x[k], y[k], z[k]) for k in range(2, 5))
                        yield (i, j, m), (clear, clear and abs(x[2]-y[2]) >= 100, wins)


def wins(cases):
    return tuple(sum(c.win[k] for c in cases) for k in range(4))


def bounds(cases, budget):
    assert 0 <= budget <= len(cases)
    result = tuple(min(budget, w) for w in wins(cases)[1:])
    for k in (PACE, LEVEL, EITHER):
        first = sorted((c.win[k] for c in cases), reverse=True)[:budget]
        assert sum(first) == result[k-1]
    return result


def groups(cases, key):
    out = defaultdict(list)
    for c in cases:
        out[key(c)].append(c)
    return out


def quota(cases):
    return sum(c.selected for c in cases)


def by_separation(cases, k, budget):
    assert all(math.isfinite(c.separation[k]) for c in cases)
    cutoff = sorted((c.separation[k] for c in cases), reverse=True)[budget-1]
    above = [c for c in cases if c.separation[k] > cutoff]
    tied = [c for c in cases if c.separation[k] == cutoff]
    take = budget - len(above)
    score = wins(above)[k] + Fraction(take * wins(tied)[k], len(tied))
    print(f"  {LABEL[k]} >= {cutoff}, keep {take}/{len(tied)} boundary cases,"
          f" expected correct {score} ({float(score)/budget:.2%})")


def margin(cases):
    chosen = [c for c in cases if c.selected]
    v = wins(chosen)[VOICE]
    p, l, either = bounds(cases, len(chosen))
    return len(cases), len(chosen), v, p, l, either, v - max(p, l)


def report(name, cases, nights):
    n, k, v, p, l, either, diff = margin(cases)
    print(f"\n{name} panel. K={k}, voice selected={v}, all cases={n}")
    print(f"Correct before selection (voice, pace, level, either) {wins(cases)}")
    print(f"Upper bounds (pace, level, either) {p} {l} {either}. Voice minus stronger single {diff} ({diff/k:+.2%})")
    cells = groups(cases, lambda c: c.cell)
    limits = [bounds(rows, quota(rows)) for rows in cells.values()]
    print("With original night x site x lag quotas", tuple(map(sum, zip(*limits))))
    for cue in (PACE, LEVEL):
        by_separation(cases, cue, k)
    by_night = groups(cases, lambda c: c.cell[0])
    rows = {night: margin(by_night.get(night, [])) for night in nights}
    print("UTC evening, pool K voice best_pace best_level best_either margin | omitted K margin")
    fractions, omitted = [], []
    for night, row in rows.items():
        if row[1]:
            fractions.append(Fraction(row[-1], row[1]))
        rest = margin([c for c in cases if c.cell[0] != night])
        omitted.append(rest[-1])
        print(night, *row, "|", rest[1], rest[-1])
    print(f"Equal night margin {float(sum(fractions)/len(fractions)):+.2%},"
          f" positive/tied/negative {sum(x>0 for x in fractions)}/{fractions.count(0)}/{sum(x<0 for x in fractions)}")
    busy = sorted(nights, key=lambda d: (-rows[d][1], d))[:3]
    rest = margin([c for c in cases if c.cell[0] not in busy])
    print("Range after dropping one night", min(omitted), max(omitted))
    print("Dropping", *busy, "together", *rest)
    print("Positive overall and after all planned omissions?", min(diff, *omitted, rest[-1]) > 0)


def main():
    assert hashlib.sha256(TABLE.read_bytes()).hexdigest() == DIGEST
    full = list(forward())
    readable = [c for c in full if c.clear]
    selected = [c for c in readable if c.selected]
    counts = tuple(map(len, (full, readable, selected)))
    print("Full, readable, selected", counts)
    print("Selected wins (voice, pace, level, either)", wins(selected))
    assert counts == (14353, 3179, 2473) and wins(selected)[:3] == (2078, 1466, 1429)
    check = dict(reverse())
    assert len(check) == len(full)
    for c in full:
        assert check.pop(c.lines) == (c.clear, c.selected, c.win[:3])
    assert not check
    print("Reverse integer join matched every triple, filter and decision.")
    print("Distinct selected later trains", len({c.lines[-1] for c in selected}))
    with gzip.open(TABLE, "rt") as stream:
        nights = sorted({datetime.fromtimestamp(int(r["time"]) - 72000, timezone.utc).date().isoformat()
                         for r in csv.DictReader(stream)})
    print("Recorded nights, nights with triples, nights selected", len(nights),
          len({c.cell[0] for c in full}), len({c.cell[0] for c in selected}))
    report("Readable", readable, nights)
    report("Full", full, nights)
    print("\nFirst selected miss for each cue. Lines i,j,m (header 1), cell, wins (voice,pace,level,either)")
    for k in (VOICE, PACE, LEVEL):
        c = min((c for c in selected if not c.win[k]), key=lambda c: c.lines)
        print(LABEL[k], c.lines, c.cell, tuple(map(int, c.win)))


if __name__ == "__main__":
    main()

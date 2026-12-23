"""Independent T-2105 recount. Rebuild seven-bin words before visiting bouts."""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTIVE = {"110", "101", "011", "111"}


def words(text, duration):
    """Index complete words by the skipped bin's start second."""
    binary = "".join("0" if ch in "01" else "1" for ch in text)
    out = {}
    for pos in range(min(len(binary), duration // 5) - 6):
        word = binary[pos:pos+7]
        if word[:3] in ACTIVE:
            out[5*(pos+3)] = word[:3], int(word[-3:] != "000")
    return out


def rebuild(duration, intervals, text):
    """Blank control words on the basis of interval intersections."""
    candidates = words(text, duration)
    occupied = defaultdict(set)
    for line, (left, right) in intervals.items():
        for t in candidates:
            if right >= t-15 and left < t+20:
                occupied[t].add(line)
    prior = defaultdict(dict)
    for t, (key, y) in candidates.items():
        if 60 <= t <= duration - 60 and t not in occupied:
            prior[key][t+20] = y
    previous = -100
    for line in sorted(intervals, key=lambda i: intervals[i][0]):
        start = intervals[line][0]
        spaced = start - previous > 90
        previous = start
        t = int(start // 5) * 5
        if spaced and 60 <= start <= duration-60 and occupied[t] == {line}:
            key, y = candidates[t]
            times = sorted(stop for stop in prior[key] if stop <= t-15)
            yield line, (t//5, key, y, len(times), sum(prior[key][u] for u in times),
                         " ".join(str((s-20)//5) for s in times))


def original(duration, calls, text, totals):
    """Recount the original comparison by enumerating uniform half-second cells."""
    binary = "".join("0" if ch in "01" else "1" for ch in text)
    starts = sorted(left for left, _ in calls.values())
    selected = [round(t/5) for i, t in enumerate(starts)
                if 60 <= t <= duration-60 and (not i or t-starts[i-1] > 90)]
    if not selected:
        return
    groups = defaultdict(list)
    cells = 2*(duration-120)
    for cell in range(120, 120+cells):
        j = (cell+5)//10  # nearest boundary at the cell midpoint
        history = binary[j-3:j]
        if history in ACTIVE:
            groups[history].append(int(binary[j:j+3] != "000"))
    hits = sum(map(sum, groups.values()))
    n = sum(map(len, groups.values()))
    for j in selected:
        totals["random_y"] += Fraction(hits, cells)
        totals["random_n"] += Fraction(n, cells)
        h = binary[j-3:j]
        if h in ACTIVE:
            totals["n"] += 1
            totals["y"] += int(binary[j:j+3] != "000")
            totals["direction"] += Fraction(hits, n)
            totals["history"] += Fraction(sum(groups[h]), len(groups[h]))


def audit(root, season, totals):
    def rows(suffix):
        with (root / f"{season}-{suffix}.csv").open() as stream:
            sheet = csv.reader(stream)
            next(sheet)
            yield from enumerate(sheet, 2)

    durations = {name: int(s) for _, (name, s, *_) in rows("recordings")}
    calls = defaultdict(dict)
    for idx, (name, begin, end, *_) in rows("bouts"):
        calls[name][idx] = Decimal(begin), Decimal(end)
    for b, (name, who, _, text, _) in rows("listeners"):
        if who == "listener":
            if season != "2023":
                original(durations[name], calls[name], text, totals)
            for a, result in rebuild(durations[name], calls[name], text):
                yield (season, name, a, b), result


def summarize(rows):
    compared = [x for x in rows if x[3]]
    n = len(compared)
    hits = sum(x[2] for x in compared)
    expected = sum((Fraction(x[4], x[3]) for x in compared), Fraction())
    return n, hits, expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--compare", type=Path, help="local case CSV produced by score.py")
    args = parser.parse_args()
    for item in (ROOT / "inputs.sha256").read_text().splitlines():
        expected, filename = item.split()
        with (args.data / filename).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"changed input {filename}")
    cases, ref = {}, defaultdict(Fraction)
    for label in ["2022", "2023", "2024"]:
        for key, row in audit(args.data, label, ref):
            if key in cases:
                raise ValueError("duplicate case")
            cases[key] = row
    print(f"parent {ref['y']}/{ref['n']} random, direction, history, observed",
          *(f"{float(v)*100:.6f}%" for v in (ref["random_y"]/ref["random_n"],
                                             ref["direction"]/ref["n"],
                                             ref["history"]/ref["n"], ref["y"]/ref["n"])))
    for label in ["2022", "2024", "main", "2023"]:
        subset = [v for k, v in cases.items()
                  if (k[0] != "2023" if label == "main" else k[0] == label)]
        n, y, exp = summarize(subset)
        if n:
            print(label, f"eligible={len(subset)} continued={y}/{n} expected={float(exp):.8f}",
                  f"D={float((y-exp)*100/n):+.8f} pp")
        else:
            print(label, "no matches")
    if args.compare:
        with args.compare.open() as f:
            source = csv.reader(f)
            next(source)
            total = len(cases)
            for yr, name, a, b, t, h, y, n, hits, bins in source:
                key = yr, name, int(a), int(b)
                if cases.pop(key, None) != (int(t), h, int(y), int(n), int(hits), bins):
                    raise ValueError(f"row mismatch {key}")
        if cases:
            raise ValueError(f"{len(cases)} missing rows")
        print(total, "case keys, histories, continuations, match counts, hits and control indices agree")


if __name__ == "__main__":
    main()

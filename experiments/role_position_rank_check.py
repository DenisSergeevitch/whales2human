"""Independent row-index recount of the T-1389 rank contrast."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def recount(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise SystemExit("Input is not the published S01 file")
    by_rec, same_day_count = defaultdict(list), defaultdict(list)
    calls = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        columns = {name: index for index, name in enumerate(next(reader))}
        for line, row in enumerate(reader, 2):
            rec = row[columns["REC"]]
            onset = round(1e9 * float(row[columns["TsTo"]]))
            role = row[columns["Whale"]]
            size = int(row[columns["nClicks"]])
            gap = [round(1e9 * float(row[columns[f"ICI{k}"]])) for k in range(1, size)]
            calls[line] = onset, role, gap, sum(gap)
            by_rec[rec].append(line)
            same_day_count[rec[:5], size].append((rec[:6], line, gap))

    removed = set()
    for items in same_day_count.values():
        for (left_tag, left, g), (right_tag, right, h) in combinations(items, 2):
            if left_tag != right_tag and max((abs(x - y) for x, y in zip(g, h)), default=0) <= 2e6:
                removed.update((left, right))

    def start(i):
        return calls[i][0]

    def end(i):
        return start(i) + calls[i][3]

    def valid(i):
        _, role, gaps, _ = calls[i]
        return bool(role.strip() and gaps and all(g > 0 for g in gaps))

    def rank(i, j):
        delta = calls[i][3] - calls[j][3]
        return 0 if abs(delta) <= 2e6 else (1 if delta > 0 else -1)

    date_totals = defaultdict(Counter)
    cases = []
    for rec, lines in by_rec.items():
        ordered = sorted(lines, key=start)
        cuts = [-1] + [k for k, i in enumerate(ordered) if i in removed] + [len(ordered)]
        for lo, hi in zip(cuts, cuts[1:]):
            for t in range(lo + 1, hi - 5, 6):
                indices = ordered[t:t + 6]
                if len(set(map(start, indices))) != 6:
                    continue
                a, b = indices[:2]
                ar, br = calls[a][1], calls[b][1]
                if ar == br or not all(map(valid, (a, b))):
                    continue
                first_rank = rank(a, b)
                if first_rank == 0 or start(indices[2]) <= max(end(a), end(b)):
                    continue
                returns = {}
                for line in indices[2:]:
                    returns.setdefault(calls[line][1], line)
                if ar not in returns or br not in returns:
                    continue
                c, d = returns[ar], returns[br]
                if not all(map(valid, (c, d))) or len({len(calls[i][2]) for i in (a, b, c, d)}) != 1:
                    continue
                swapped = start(d) < start(c)
                earlier, later = (d, c) if swapped else (c, d)
                strict = end(a) < start(b) and end(earlier) < start(later)
                outcome = rank(c, d)
                targets = [first_rank, first_rank * (-1 if swapped else 1)]
                rp, pp = [(1 if outcome == 0 else 2 * (guess == outcome)) for guess in targets]
                cases.append({
                    "day": rec[:5], "rec": rec, "rows": [a, b, c, d], "reversed": swapped,
                    "strict": strict, "opening": first_rank, "target": outcome,
                    "role_points2": rp, "position_points2": pp,
                })
                for prefix in (("relaxed", "strict") if strict else ("relaxed",)):
                    key = prefix + ("_reversed" if swapped else "_same")
                    date_totals[key].update({(rec[:5], "n"): 1, (rec[:5], "r"): rp,
                                             (rec[:5], "p"): pp})
    summaries = {}
    for key in ("strict_reversed", "strict_same", "relaxed_reversed", "relaxed_same"):
        counts = date_totals[key]
        days = sorted({d for d, _ in counts})
        result = [[day, counts[day, "n"], counts[day, "r"], counts[day, "p"]] for day in days]
        summaries[key] = {"days": result, "n": sum(row[1] for row in result)}
        if result:
            for label, column in (("role_date_mean", 2), ("position_date_mean", 3)):
                summaries[key][label] = float(sum(Fraction(row[column], 2 * row[1])
                                                   for row in result) / len(days))
    return sorted(cases, key=lambda case: case["rows"]), summaries, len(removed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases, summaries, disputed = recount(args.input)
    output = {"strata": summaries, "disputed": disputed}
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        output["cases"] = cases
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

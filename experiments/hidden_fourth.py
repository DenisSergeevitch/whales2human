"""At visible click four, rank a simulated deletion against a matched prefix."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

INPUTS = {
    "S02": ("pacific_coda_data.csv",
            "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S03": ("codasp.galapagos.20260423.csv",
            "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


@dataclass(frozen=True)
class Call:
    line: int
    day: str
    group: tuple
    gaps: tuple


def read(folder, source):
    name, pin = INPUTS[source]
    path = folder / source / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"Wrong version of {name}")
    counts, seen = Counter(), set()
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            if source == "S02":
                if len(r["date"]) != 10:
                    counts["incomplete date"] += 1
                    continue
                if r["date"][:4] != r["year"]:
                    counts["conflicting year"] += 1
                    continue
                day = datetime.strptime(r["date"], "%Y-%m-%d").date()
                key = day, r["grpvar"], r["coda_number"]
                group = r["loc"], r["clan_name"]
            else:
                day = datetime.strptime(r["date"], "%Y%m%d").date()
                key = day, r["codanum"]
                group = ()
            if key in seen:
                raise ValueError(f"Repeated key at line {i}")
            seen.add(key)
            g = [F(v or 0) for k, v in r.items() if k.startswith("ICI")]
            while g and not g[-1]:
                g.pop()
            rows.append(Call(i, str(day), group, tuple(g)))
    print(source, dict(counts), "usable", len(rows), "dates", len({r.day for r in rows}))
    return rows


def pool(rows, hide):
    """Return row and distance from two opening beats, using exact decimals."""
    end = 4 if hide else 3  # Number of original gaps needed
    counts = Counter()
    out = {}
    for r in rows:
        g = r.gaps[:end]
        if len(g) < end:
            counts["short"] += 1
            continue
        if min(g) < F(15, 1000):
            counts["too fast"] += 1
            continue
        total = g[0] + g[1]
        if 5 * max(g[:2]) > 6 * min(g[:2]):
            counts["uneven"] += 1
            continue
        error = abs(sum(g[2:]) / total - 1)
        if error > F(1, 8):
            counts["outside window"] += 1
            continue
        out[r] = error
    print("hidden" if hide else "untouched", dict(counts), "eligible", len(out),
          "dates", len({r.day for r in out}), "no visible fifth",
          sum(len(r.gaps) == end for r in out))
    return out


def similar(r, s):
    return all(20 * max(a, b) <= 23 * min(a, b)
               for a, b in zip(r.gaps[:2], s.gaps[:2]))


def steady(s):
    g = s.gaps
    total = g[0] + g[1]
    return all(3 * total <= 8 * x <= 5 * total for x in g[2:4])


def compare(left, right, mode, details):
    groups = defaultdict(list)
    for s in right:
        if mode == "steady" and not steady(s):
            continue
        if mode == "fifth" and len(s.gaps) < 5:
            continue
        groups[s.day, s.group].append(s)

    dates = defaultdict(list)
    nearest = []
    uses, tally = Counter(), Counter()
    repeats = identical = abstain = 0
    for r, unedited in left.items():
        if mode == "fifth" and len(r.gaps) < 4:
            continue
        scores = []
        for s in groups[r.day, r.group]:
            if r.gaps == s.gaps:
                repeats += int(r == s)
                identical += int(r != s)
                continue
            if not similar(r, s):
                continue
            hidden = right[s]
            points = 1 + (hidden < unedited) - (hidden > unedited)
            # Descriptive check added after scoring. No choice of pairs changes.
            if mode == "primary":
                visible = (*s.gaps[:2], sum(s.gaps[2:4]))
                distance = max(abs(x - y) for x, y in zip(r.gaps[:3], visible))
                nearest.append((distance, r.line, s.line, points))
            scores.append(F(points, 2))
            uses[s.line] += 1
            tally[points] += 1
            if details:
                print("pair", mode, r.day, r.line, s.line, float(unedited),
                      float(hidden), ("wrong", "tie", "correct")[points])
        if scores:
            dates[r.day].append(mean(scores))
        else:
            abstain += 1

    values = [mean(dates[d]) for d in sorted(dates)]
    n = sum(map(len, dates.values()))
    print(mode, "self/identical excluded", repeats, identical, "unmatched", abstain,
          "matched", n, "unique donors", len(uses), "max uses", max(uses.values(), default=0),
          "pairs", sum(tally.values()), "correct/tie/wrong", tally[2], tally[1], tally[0])
    if not values:
        print(mode, "no comparisons")
        return
    if mode == "primary" or details:
        for d in sorted(dates):
            print("date", mode, d, len(dates[d]), f"{float(mean(dates[d])):.6f}")
    score = mean(values)
    print(mode, "days", len(values), "date mean", f"{float(score):.6f}",
          "above/equal/below", sum(v > .5 for v in values), values.count(.5),
          sum(v < .5 for v in values))
    if len(values) > 1:
        loo = [(sum(values) - v) / (len(values) - 1) for v in values]
        print(mode, "omit one date", f"{float(min(loo)):.6f}", f"{float(max(loo)):.6f}")
    if mode == "primary":
        if n < 30 or len(values) < 10:
            print("insufficient coverage")
        else:
            print("passes" if score >= F(3, 5) and min(loo) > .5 else "fails")
        describe(dates, nearest)


def describe(dates, nearest):
    """Post hoc summaries. Resample dates, never individual comparisons."""
    scores = [float(mean(dates[d])) for d in sorted(dates)]
    row_score = mean(v for group in dates.values() for v in group)
    print("one-row dates", sum(len(group) == 1 for group in dates.values()),
          "row mean", f"{float(row_score):.6f}")
    rng = random.Random(586)
    n = len(scores)
    draws = sorted(sum(rng.choices(scores, k=n)) / n for _ in range(10000))
    print("date bootstrap 95%", f"{draws[249]:.6f}", f"{draws[9749]:.6f}")
    closest = min(nearest)[0]
    for difference, i, j, points in sorted(nearest):
        if difference > closest:
            break
        print("nearest lines", i, j, "max difference (ms)", float(difference * 1000),
              ("wrong", "tie", "correct")[points])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pairs", action="store_true", help="print line numbers and all outcomes")
    args = parser.parse_args()
    for source in INPUTS:
        rows = read(args.folder, source)
        left, right = pool(rows, False), pool(rows, True)
        for mode in ("primary", "steady", "fifth"):
            compare(left, right, mode, args.pairs)
        # Post hoc: exclude every copy of repeated date and full-gap signatures.
        sizes = Counter((r.day, r.gaps) for r in rows)
        unique = [{r: v for r, v in block.items() if sizes[r.day, r.gaps] == 1}
                  for block in (left, right)]
        print("repeat rows excluded per pool", len(left) - len(unique[0]),
              len(right) - len(unique[1]))
        compare(*unique, "unique", args.pairs)


if __name__ == "__main__":
    main()

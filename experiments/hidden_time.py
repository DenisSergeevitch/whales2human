"""Replace the missing middle mark of seven from the five observed gaps."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}


def inputs(root, src, counts):
    relative = src + "/" + FILES[src]
    file = root / relative
    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    if hashlib.sha256(file.read_bytes()).hexdigest() + "  " + relative not in manifest:
        raise ValueError(f"Check version of {relative}")
    seen = defaultdict(list)
    with file.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["raw"] += 1
            if src == "S01":
                day = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
                if not 2005 <= day.year <= 2012:
                    counts["other years"] += 1
                    continue
                n = int(r["nClicks"])
            elif src == "S02":
                if len(r["date"]) != 10 or r["date"][:4] != r["year"]:
                    counts["bad date"] += 1
                    continue
                day = date.fromisoformat(r["date"])
                n = int(r["nclicks"])
            else:
                day = datetime.strptime(r["date"], "%Y%m%d").date()
                n = 1 + max(int(k[3:]) for k, v in r.items()
                            if k.startswith("ICI") and F(v or 0))
            if n != 7:
                counts["other length"] += 1
                continue
            a, b, c, d, e, last = (F(r[f"ICI{i}"] or 0)*1000 for i in range(1, 7))
            if min(c, d) <= 0 or min(a, b, e, last) < 15 or c+d < 30:
                counts["short or unordered"] += 1
                continue
            obs = a, b, c+d, e, last
            if any(all(abs(x-y) < m for x, y, m in zip(obs, prev, (2, 2, 4, 2, 2)))
                   for prev in seen[day]):
                counts["near copy"] += 1
                continue
            seen[day].append(obs)
            yield day.isoformat(), line, obs, c


def predict(obs):
    a, b, span, e, last = obs
    mid = span / 2
    shift = (5*(a-last) + 3*(b-e)) / 68
    values = mid+shift, mid, mid+(b-e)/6, mid-shift
    return tuple(min(span, max(F(0), x)) for x in values)


def averages(rows):
    return tuple(map(mean, zip(*rows)))


def fmt(seq):
    return " ".join(f"{float(x):.8f}" for x in seq)


def interval(gains):
    rng = random.Random(278)
    data = list(map(float, gains))
    n = len(data)
    draws = sorted(sum(rng.choices(data, k=n))/n for _ in range(10000))
    return fmt((mean(data), draws[249], draws[9749]))


def controls(days, signs):
    """Post hoc: constant direction and the other rows on the same date."""
    always, own, swapped = {}, [], []
    n = 0
    for day, pairs in sorted(signs.items()):
        always[day] = mean(F(1-y, 2) for x, y in pairs)
        if len(pairs) > 1:
            own.append(days[day][-1])
            n += len(pairs)
            swapped.append(mean(F(1+x*y, 2) for i, (x, _) in enumerate(pairs)
                                for j, (_, y) in enumerate(pairs) if i != j))
    print("always early", fmt([mean(always.values())]), "direction gain and limits",
          interval(days[d][-1]-always[d] for d in days))
    print("multi-row dates", n, len(own), "own vs other", fmt([mean(own), mean(swapped)]))
    print("local gain vs mid and limits", interval(r[1]-r[2] for r in days.values()))


def test(src, records, details):
    by_day, clear, results = defaultdict(list), defaultdict(list), []
    signs = defaultdict(list)
    clipped = [0]*4
    for day, line, obs, target in records:
        _, b, span, e, _ = obs
        predicted = predict(obs)
        errors = [abs(x-target) for x in predicted]
        for i, estimate in enumerate(predicted):
            clipped[i] += estimate in (0, span)
        product = (b-e) * (target-span/2)
        direction = F(1, 2) if product == 0 else F(product > 0)
        signs[day].append(((b > e)-(b < e), (2*target > span)-(2*target < span)))
        if abs(target-span/2) >= 2:
            clear[day].append(direction)
        row = [x/span for x in errors] + errors + [direction]
        by_day[day].append(row)
        results.append(row)
        if details:
            print("row", src, day, line, fmt(row))
    days = {d: averages(by_day[d]) for d in sorted(by_day)}
    print(src, "rows and dates", len(results), len(days), "scores", fmt(averages(days.values())))
    print("boundary estimates", *clipped)
    for i, label in enumerate(("midpoint", "local", "reversed"), 1):
        print("full wins/ties/losses vs", label, sum(r[0] < r[i] for r in results),
              sum(r[0] == r[i] for r in results), sum(r[0] > r[i] for r in results))
    print("direction hit/tie/miss", *(sum(x[-1] == v for x in results) for v in (1, .5, 0)))
    print("clear", sum(map(len, clear.values())), len(clear), float(mean(map(mean, clear.values()))))
    largest = max(days, key=lambda d: len(by_day[d]))
    print("omit largest", largest, len(by_day[largest]),
          fmt(averages(v for d, v in days.items() if d != largest)))
    controls(days, signs)
    if details:
        for day, r in days.items():
            print("date", src, day, len(by_day[day]), fmt(r))
    if src == "S02":
        gains = {d: row[1]-row[0] for d, row in days.items()}
        years = sorted(set(d[:4] for d in gains))
        drop = [mean(g for d, g in gains.items() if d[:4] != y) for y in years]
        print("omit year gain range", len(drop), fmt((min(drop), max(drop))))
        print("gain and 95% limits", interval(gains.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    for change in range(-10, 11):
        g = [F(100 + change*i) for i in range(6)]
        x, _, z, _ = predict((g[0], g[1], g[2]+g[3], g[4], g[5]))
        if x != g[2] or z != g[2]:
            raise ArithmeticError("Check linear reconstruction")
    print("21 ramps OK. Columns: full mid local reversed (fraction, then ms), direction")
    for src in FILES:
        counts = Counter()
        data = list(inputs(args.folder, src, counts))
        print(src, dict(counts))
        test(src, data, args.rows)


if __name__ == "__main__":
    main()

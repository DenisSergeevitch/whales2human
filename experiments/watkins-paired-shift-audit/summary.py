"""Calculate arm rates and exact date bootstrap intervals from an audit CSV."""
import csv
import itertools
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

CELLS = ("O", "SS", "SL", "LS", "LL")
HUM, LARGEST = "27-Apr-1995", "22-Oct-1990"
HOUR = 40000 * 3600


def interval(differences):
    """Collapse ordered draws with the same multiplicities, retaining full weight."""
    n = len(differences)
    mass = Counter()
    for draw in itertools.combinations_with_replacement(range(n), n):
        weight = math.factorial(n) // math.prod(math.factorial(k) for k in Counter(draw).values())
        mass[sum(differences[i] for i in draw)/n] += weight
    total = n**n
    if sum(mass.values()) != total:
        raise ArithmeticError("Incomplete bootstrap")
    cdf = 0
    lower = None
    for estimate, weight in sorted(mass.items()):
        cdf += weight
        if lower is None and cdf*40 >= total:
            lower = estimate
        if cdf*40 >= 39*total:
            return lower, estimate


def aggregate(path):
    expected = {line.split()[1]: line.split()[2] for line in
                Path(__file__).with_name("groups.txt").read_text().splitlines()}
    remaining = set(itertools.product(expected, CELLS))
    exposure = {}
    dates = defaultdict(Counter)
    with path.open() as f:
        for row in csv.DictReader(f):
            g, date, cell = row["group"], row["date"], row["cell"]
            remaining.remove((g, cell))
            sizes = int(row["samples"]), int(row["exposed"])
            raw, kept = int(row["raw"]), int(row["kept"])
            if (expected[g] != date or exposure.setdefault(g, sizes) != sizes
                    or not 0 < sizes[1] <= sizes[0] or not 0 <= kept <= raw):
                raise ValueError(row)
            counts = dates[date]
            counts[cell] += kept
            counts["raw_"+cell] += raw
            if cell == "O":
                counts.update(groups=1, samples=sizes[0], exposed=sizes[1])
    if remaining:
        raise ValueError(remaining)
    return dates


def rates(counts, metric):
    factor = (Fraction(HOUR, counts["exposed"]) if metric == "hour"
              else Fraction(100, counts["O"]))
    return ((counts["SS"]+counts["LL"])*factor/2, (counts["SL"]+counts["LS"])*factor/2)


def contrast(dates, metric, omit):
    pairs = [rates(c, metric) for date, c in dates.items()
             if date not in omit and (metric == "hour" or c["O"])]
    if not pairs:
        return None
    coherent, broken = map(mean, zip(*pairs))
    diff = [d-b for d, b in pairs]
    return len(pairs), coherent, broken, mean(diff), *interval(diff)


def report(dates):
    pooled = sum(dates.values(), Counter())
    print("Counts by date, with both arms shown per run")
    print("date groups seconds exposed O SS SL LS LL D/h B/h D/100 B/100")
    for date, counts in [*dates.items(), ("pooled", pooled)]:
        vals = [*rates(counts, "hour")]
        if counts["O"]:
            vals.extend(rates(counts, "original"))
        print(date, counts["groups"], counts["samples"]/40000, counts["exposed"]/40000,
              *(counts[c] for c in CELLS), *(f"{float(x):.4f}" for x in vals))
    print("Unmasked O SS SL LS LL")
    for date, counts in [*dates.items(), ("pooled", pooled)]:
        print(date, *(counts["raw_"+c] for c in CELLS))
    print("Zero-original dates:", [d for d, c in dates.items() if not c["O"]])
    for key in ["groups", "exposed", "O"]:
        print("Largest by", key, max(dates, key=lambda d: dates[d][key]))
    print("metric omitted dates D B D-B lower upper")
    for metric in ["hour", "original"]:
        for omit in [(), *((d,) for d in dates), (HUM, LARGEST)]:
            values = contrast(dates, metric, omit)
            if values:
                n, *numbers = values
                print(metric, ",".join(omit) or "none", n,
                      *(f"{float(x):.6f}" for x in numbers))
    full = contrast(dates, "hour", ())
    passed = (full[3] > 0 and full[4] > 0 and all(
        contrast(dates, "hour", (d,))[3] > 0 for d in (HUM, LARGEST)))
    print("Directional prediction:", "passes" if passed else "rejected")


if __name__ == "__main__":
    report(aggregate(Path(sys.argv[1])))

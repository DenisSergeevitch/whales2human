"""Before scoring a fixed binary forecast, can the planned cutoffs even be reached?"""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from math import prod
from pathlib import Path


def period(x):
    """Smallest positive cyclic shift preserving the word, in linear time."""
    if not x or set(x) - set("01"):
        raise ValueError("each date needs a nonempty string of zeros and ones")
    prefix = [0] * len(x)
    for i in range(1, len(x)):
        j = prefix[i-1]
        while j and x[i] != x[j]:
            j = prefix[j-1]
        prefix[i] = j + (x[i] == x[j])
    r = len(x) - prefix[-1]
    return r if len(x) % r == 0 else len(x)


def limits(days, p=Fraction(1, 22), shared=False):
    """Equal date weights, fixed p and doubled odds. Exhaustive shifts, exact ties."""
    p = Fraction(p)
    if not days or not 0 < p < 1:
        raise ValueError("need at least one date and 0 < p < 1")
    distinct = prod(period(x) for x in days)
    q = 2*p / (1+p)
    gain = (1-p)**2 - (1-q)**2
    values = [gain * Fraction(x.count("1"), len(x)) for x in days]
    peak = sum(values) / len(days)
    drop = (sum(values)-max(values)) / (len(days)-1) if len(days) > 1 else None
    tail = Fraction(1) if shared else Fraction(1, distinct)
    return distinct, tail, peak, drop


def show(days, p=Fraction(1, 22), shared=False):
    distinct, tail, peak, drop = limits(days, p, shared)
    mixed = sum(set(x) == {"0", "1"} for x in days)
    possible = (tail <= Fraction(1, 20) and peak >= Fraction(1, 100)
                and drop is not None and drop > 0 and mixed >= 2 and len(days) >= 3)
    print("sizes", list(map(len, days)), "shifts", prod(map(len, days)), "distinct", distinct,
          "min tail", tail, "max gain", f"{float(peak):.6f}", "worst deletion", drop,
          "can clear #2 gates", possible)


def paired(rows, ms, omit=None):
    # W03 has at most one both-split outcome per recording. Every possible
    # position of that outcome occurs once when it exists.
    groups = defaultdict(list)
    for r in rows:
        if r["date"] != omit:
            groups[r["recording"]].append((Fraction(r["lag_ms"]) <= ms, int(r["both_split"])))
    ties, sizes = [], []
    for g in groups.values():
        if sum(y for _, y in g) > 1:
            raise ValueError("requires at most one joint event per recording")
        scores = [sum(x * g[i-k][1] for i, (x, _) in enumerate(g)) for k in range(len(g))]
        if scores[0] != max(scores):
            raise ValueError("the observed phase no longer attains the ceiling")
        ties.append(scores.count(max(scores)))
        sizes.append(len(g))
    return prod(ties), prod(sizes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("days", nargs="*", help="one time-ordered string per date, 1 fast, 0 slow")
    parser.add_argument("--p", type=Fraction, default=Fraction(1, 22))
    parser.add_argument("--shared", action="store_true", help="one common outcome per date")
    args = parser.parse_args()
    if args.days:
        show(args.days, args.p, args.shared)
    else:
        for sample in (["00", "000", "0"], ["1", "000", "0"], ["100"]*3, ["1010", "1010", "10"]):
            show(sample)
        show(["100"]*3, shared=True)
        path = Path(__file__).resolve().parents[1] / "paired-starts.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        for cutoff in (250, 300):
            for omit in [None, *sorted({r["date"] for r in rows})]:
                k, n = paired(rows, cutoff, omit)
                print("W03", cutoff, "omit", omit, "minimum tail", k, "/", n, "=", Fraction(k, n))

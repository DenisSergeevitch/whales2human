"""T-742. Calibrate the lower bound on S101B using synthetic minute clocks."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_FLOOR
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
FILE = "IsojunnoMiller_2018_btab.csv"


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S101B Data Sheet 1")
    full, fine = defaultdict(set), defaultdict(set)
    counts = Counter()
    with ZipFile(path) as z, z.open(FILE) as source:
        for row in csv.DictReader(TextIOWrapper(source, newline="")):
            tag = row["ind"]
            if tag in ("", "NA"):
                counts["unnamed"] += 1
                continue
            if row["sfromtot"] in ("", "NA"):
                counts["no time"] += 1
                continue
            t = Decimal(row["sfromtot"])
            if not t.is_finite():
                counts["no time"] += 1
                continue
            counts["named finite"] += 1
            counts["duplicate"] += t in full[tag]
            full[tag].add(t)
            if row["filtBool1"] == "TRUE":
                fine[tag].add(t)
    print("input rows", dict(counts))
    return full, {tag: fine[tag] for tag in full}


def measure(starts, phase):
    """An interior run of odd length needs exactly one double-covered bin."""
    if not starts:
        return 0, 0, 0
    flags = []
    for shift in (Decimal(0), Decimal(phase)):
        indices = Counter(int(((t-shift)/60).to_integral_value(rounding=ROUND_FLOOR))
                          for t in starts)
        for k in range(min(indices)-1, max(indices)+2):
            flags.append((60*k+shift, indices[k]))
    known = sum(count >= 2 for _, count in flags)
    lower = run = 0
    for _, count in sorted(flags):
        if count:
            run += 1
        else:
            if run == 1:
                raise ValueError("Both clocks must see every start")
            lower += run % 2
            run = 0
    assert run == 0 and 0 <= lower <= known
    return len(starts), known, lower


def summary(label, results):
    informative = [r for r in results if r[1]]
    listed, known, floor = map(sum, zip(*results))
    passed = sum(2*a >= b for _, b, a in informative)
    value = round(floor/known, 7) if known else None
    print(label, "starts", listed, "known", known, "minimum", floor,
          "fraction", value, "tags at half / informative", passed, len(informative))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    full, fine = read(args.zip)
    for name, phase, data in [("all", "35.2", full), ("all", "0", full),
                              ("all", "10", full), ("all", "20", full),
                              ("all", "30", full), ("fine", "35.2", fine)]:
        by_tag = {tag: measure(times, phase) for tag, times in sorted(data.items())}
        summary((name, phase), list(by_tag.values()))
        if args.details:
            for tag, values in by_tag.items():
                print(name, phase, tag, *values)
        if name == "all" and phase == "35.2":
            for yr in sorted({k[2:4] for k in by_tag}):
                summary("omit 20"+yr, [v for k,v in by_tag.items() if k[2:4] != yr])


if __name__ == "__main__":
    main()

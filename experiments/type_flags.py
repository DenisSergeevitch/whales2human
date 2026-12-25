"""T-840. Separate test confidence from the training filter within file."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from math import dist, log
from pathlib import Path
from random import Random
from statistics import fmean, median, quantiles, stdev
from typing import NamedTuple

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
DRAWS = 199


class Row(NamedTuple):
    row: int
    region: str
    day: date
    file: str
    label: int
    clean: bool
    high: bool
    x: tuple


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S782M release")
    with path.open() as f:
        records = list(csv.DictReader(f))
    assert len({r["codanum"] for r in records}) == len(records)
    keep = []
    for r in records:
        if r["nclicks"] != "4":
            continue
        t = tuple(float(r[f"ICI{i}"]) for i in (1, 2, 3))
        if min(t) <= 0:
            continue
        assert r["codacontam"] in ("clean", "contam")
        d = date(int(r["year"]), int(r["month"]), int(r["day"]))
        keep.append(Row(int(r["codanum"]), r["loc"], d, r["file"],
                        int(r["codatype"]), r["codacontam"] == "clean",
                        float(r["codamax"]) >= .90, tuple(map(log, t))))
    print("rows, eligible four-click calls", len(records), len(keep))
    return keep


def group(seq, key):
    g = defaultdict(list)
    for r in seq:
        g[key(r)].append(r)
    return g


def medians(rows):
    return {label: tuple(map(median, zip(*(r.x for r in rr))))
            for label, rr in group(rows, lambda r: r.label).items()}


def rank(centers, r):
    return sorted((dist(r.x, val), key) for key, val in centers.items())


def score(rows):
    for (area, year), test in sorted(group(rows, lambda r: (r.region, r.day.year)).items()):
        pool = [r for r in rows if r.region != area and r.day.year != year]
        eligible = Counter(r.label for r in pool if r.clean)
        train = [r for r in pool if eligible[r.label] >= 5]
        clean = medians([r for r in train if r.clean])
        if len(clean) < 2:
            continue
        all_rows = medians(train)
        strata = group(train, lambda r: (r.day, r.file, r.label))
        sets = []
        for key in sorted(strata):
            seq = sorted(strata[key])
            sets.append((seq, sum(not r.clean for r in seq)))
        test = [r for r in test if r.label in clean]
        count = Counter()
        run = defaultdict(list)
        for j in range(DRAWS):
            rng = Random(f"840-{year}-{area}-{j}")
            subset = []
            for seq, drop in sets:
                reject = set(rng.sample(seq, drop))
                subset.extend(r for r in seq if r not in reject)
            centers = medians(subset)
            for r in test:
                matched = int(rank(centers, r)[0][1] == r.label)
                count[r.row] += matched
                run[r.row].append(matched)
        for r in test:
            (a, first), (b, _) = rank(clean, r)[:2]
            yield (r, int(first == r.label), int(b >= 2*a),
                   int(rank(all_rows, r)[0][1] == r.label), count[r.row], run[r.row])


def contrasts(cases):
    g = defaultdict(list)
    for r, hit, far, ref, hits, _ in cases:
        key = r.region, r.day, r.file
        yield "filter", key, hit, hits/DRAWS
        yield ("clean-test" if r.clean else "flag-test"), key, hit, hits/DRAWS
        yield "all-rows", key, hit, ref
        for margin in [None, far]:
            g[key, r.label, r.clean, margin].append((r.high, hit))
    for (key, typ, clean, margin), seq in g.items():
        high = [v for h, v in seq if h]
        low = [v for h, v in seq if not h]
        if high and low:
            yield ("confidence" if margin is None else "margin"), key, fmean(high), fmean(low)


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def report(label, cases):
    files = defaultdict(list)
    for _, key, a, b in cases:
        files[key].append((a, b))
    visits = defaultdict(list)
    for (region, day, file), x in files.items():
        visits[region, day].append(average(x))
    by_year, by_area = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for (region, day), x in visits.items():
        by_year[day.year].append(average(x))
        by_area[region][day.year].append(average(x))
    rates = {y: average(g) for y, g in sorted(by_year.items())}
    delta = [a-b for a,b in rates.values()]
    print(label, "comparisons, files, visits, dates, years", len(cases), len(files),
          len(visits), len({d for area, d in visits}), len(rates))
    print("proposed, reference, gain, wins", *average(rates.values()), fmean(delta),
          sum(d > 1e-12 for d in delta))
    if label in ("confidence", "filter"):
        for yr,(a,b) in rates.items():
            print(yr, len(by_year[yr]), *[round(z, 6) for z in (a,b,a-b)])
    regions = {}
    for region, subset in by_area.items():
        a,b = average([average(d) for d in subset.values()])
        regions[region] = a-b
        print(region, len(subset), a,b,a-b)
    rng = Random(840)
    boot = [fmean(rng.choices(delta, k=len(delta))) for _ in range(9999)]
    cuts = quantiles(boot, n=40)
    omit = [(sum(delta)-d)/(len(delta)-1) for d in delta] if len(delta)>1 else [0]
    print("95% year range, omission range", cuts[0], cuts[-1], min(omit), max(omit))
    if label in ("confidence", "filter"):
        verdict = "open"
        if len(cases) >= 20 and len(rates) >= 5:
            if fmean(delta) <= 0:
                verdict = "retire"
            elif (fmean(delta) >= .02 and cuts[0] > 0 and min(omit) > 0
                  and set(regions) == {"BAL", "HEL"} and min(regions.values()) > 0):
                verdict = "keep"
        print("verdict", label, verdict)


def precision(cases):
    # After scoring, check Monte Carlo precision across libraries.
    files = group(cases, lambda row: (row[0].region, row[0].day, row[0].file))
    visits = defaultdict(list)
    for (region, day, file), seq in files.items():
        visits[region, day].append(average([row[-1] for row in seq]))
    years = defaultdict(list)
    for (_, day), seq in visits.items():
        years[day.year].append(average(seq))
    draw = average([average(seq) for seq in years.values()])
    print("draw mean, Monte Carlo SE", fmean(draw), stdev(draw)/len(draw)**.5)
    print("constant agreement over draws", sum(r[-2] in (0,DRAWS) for r in cases))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    calls = read(args.csv)
    cases = list(score(calls))
    print("unrepresented type or library", len(calls)-len(cases))
    precision(cases)
    with args.details.open("x", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow("codanum hit far all correct_of_199".split())
        for r, *scores, _ in cases:
            writer.writerow((r.row, *scores))
    for label, g in group(contrasts(cases), lambda z: z[0]).items():
        report(label, g)


if __name__ == "__main__":
    main()

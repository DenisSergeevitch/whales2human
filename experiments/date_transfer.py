"""Reconstruct daily properties of hidden five-click rows."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}
MS = 1_000_000  # nanoseconds


class Call(NamedTuple):
    line: int
    day: str
    group: str
    gaps: tuple


def load(folder, src):
    rel = src + "/" + FILES[src]
    path = folder / rel
    pins = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    if hashlib.sha256(path.read_bytes()).hexdigest() + "  " + rel not in pins:
        raise ValueError(f"Check version of {rel}")
    seen, counts, rows = defaultdict(list), Counter(), []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["raw"] += 1
            if src == "S01":
                d = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
                if not 2005 <= d.year <= 2012:
                    counts["other years"] += 1
                    continue
                n = int(r["nClicks"])
            elif src == "S02":
                if len(r["date"]) != 10 or r["date"][:4] != r["year"]:
                    counts["date"] += 1
                    continue
                d = date.fromisoformat(r["date"])
                n = int(r["nclicks"])
            else:
                d = datetime.strptime(r["date"], "%Y%m%d").date()
                n = 1+max(int(k[3:]) for k, v in r.items() if k.startswith("ICI") and v and Decimal(v))
            if not 5 <= n <= 10:
                counts["other lengths"] += 1
                continue
            g = tuple(int(Decimal(r[f"ICI{j}"] or 0)*10**9) for j in range(1, n))
            if min(g) < 15*MS:
                counts["short"] += 1
                continue
            history = seen[d, n]
            if any(all(abs(a-b) <= 2*MS for a, b in zip(g, h)) for h in history):
                counts["copy"] += 1
                continue
            history.append(g)
            rows.append(Call(i, d.isoformat(), r.get("Clan", r.get("loc", "S03")), g))
    print(src, dict(counts), "kept", len(rows), "dates", len({r.day for r in rows}))
    return rows


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def interval(gains):
    rng = random.Random(813)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()

def report(src, key, groups, details, sizes):
    by_day = {d: avg(v) for d, v in sorted(groups.items()) if v}
    if not by_day:
        print(src, key, "no support")
        return
    n = sum(len(rows) for rows in groups.values())
    print(src, key, n, len(by_day), fmt(avg(by_day.values())))
    if details:
        for day, v in by_day.items():
            print("date", src, key, day, len(groups[day]), fmt(v))
    if len(by_day) < 2:
        return
    peak = max(by_day, key=sizes.get)
    print("drop largest by hidden calls", peak, sizes[peak], fmt(avg(v for d, v in by_day.items() if d != peak)))
    years = sorted({d[:4] for d in by_day})
    for j in range(1, len(next(iter(by_day.values())))):
        delta = {d: v[j]-v[0] for d, v in by_day.items()}
        print("gain", j, interval(delta.values()), "dates > = <",
              sum(t > 0 for t in delta.values()), sum(t == 0 for t in delta.values()),
              sum(t < 0 for t in delta.values()))
        if src == "S02" and len(years) > 1:
            runs = [[x for d, x in delta.items() if d[:4] != y] for y in years]
            scores = list(map(fmean, runs))
            print("omit years", len(years), "min dates", min(map(len, runs)),
                  fmt((min(scores), max(scores))))


def daily(rows, total):
    first = sorted(log(r.gaps[0]/MS) for r in rows)
    m = len(first)
    # A sorted value enters j positive and m-j-1 negative pair differences.
    spread = sum((2*j+1-m)*x for j, x in enumerate(first))/(m*(m-1)/2)
    return (median(first),
            fmean(10*r.gaps[-1] >= 13*r.gaps[-2] for r in rows),
            spread, total)


def observations(src, rows, details, counts_out=True):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r.day, r.group].append(r)
    counts, history, targets = Counter(), defaultdict(list), Counter()
    for (day, area), calls in sorted(grouped.items()):
        five = [r for r in calls if len(r.gaps) == 4]
        more = [r for r in calls if len(r.gaps) > 4]
        if min(len(five), len(more)) < 3:
            counts["thin groups"] += 1
            continue
        freq = fmean(len(r.gaps) == 5 for r in more)
        a, b = daily(five, len(five)/len(calls)), daily(more, freq)
        window = history[area][-3:]
        history[area].append((a, b))
        if len(window) < 3:
            counts["warmup"] += 1
            continue
        counts["scored groups"] += 1
        counts["scored fives"] += len(five)
        counts["scored longer"] += len(more)
        targets[area] += 1
        old_a, old_b = map(avg, zip(*window))
        last_a, last_b = window[-1]
        for i, (truth, signal) in enumerate(zip(a, b)):
            prior = old_a[i]
            predictions = (prior+(signal-old_b[i])/2, prior, last_a[i],
                           prior+(last_b[i]-old_b[i])/2)
            if i in (1, 3):
                predictions = [min(1, max(0, p)) for p in predictions]
            elif i == 2:
                predictions = [max(0, p) for p in predictions]
            errors = tuple(abs(truth-p)**(2 if i in (1, 3) else 1) for p in predictions)
            if details:
                print("entry", src, i+1, area, day, len(five), len(more),
                      fmt((truth, *predictions, *errors)))
            yield day, area, len(five), i+1, errors
    if counts_out:
        print("groups", dict(counts), "dates by series", dict(sorted(targets.items())))


def evaluate(src, rows, details):
    all_groups = defaultdict(lambda: defaultdict(list))
    outside = defaultdict(lambda: defaultdict(list))
    sizes = Counter()
    for day, area, n, i, losses in observations(src, rows, details):
        if i == 1:
            sizes[day] += n
        all_groups[i][day].append(losses)
        if area != "GAL":
            outside[i][day].append(losses)
    if src == "S02":
        # Additional influence check. Rebuild histories too, rather than just
        # removing target dates from the list of scored errors.
        omitted = defaultdict(list)
        for year in sorted({r.day[:4] for r in rows}):
            retained = (r for r in rows if r.day[:4] != year)
            deltas = defaultdict(lambda: defaultdict(list))
            for day, _, _, i, losses in observations(src, retained, False, False):
                deltas[i][day].append(losses[1]-losses[0])
            for i, dates in deltas.items():
                omitted[i].append(fmean(fmean(v) for v in dates.values()))
    for i in (1, 2, 3, 4):
        report(src, "H"+str(i), all_groups[i], details, sizes)
        if src == "S02":
            print("rebuild histories", len(omitted[i]), fmt((min(omitted[i]), max(omitted[i]))))
            reduced = [avg(g) for g in outside[i].values()]
            print("outside GAL", len(reduced), fmt(avg(reduced)))


if __name__ == "__main__":
    args = arguments()
    print("Loss with today's longer calls, past mean, past latest, previous longer calls")
    for source in FILES:
        evaluate(source, load(args.folder, source), args.rows)

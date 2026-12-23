"""Compare coding lengths of short and long histories for the next timing change."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from math import log2
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

FILES = {"S01": "DominicaCodas.csv", "S02": "pacific_coda_data.csv",
         "S03": "codasp.galapagos.20260423.csv"}
MS = 1_000_000  # nanoseconds


class Call(NamedTuple):
    line: int
    day: str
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
            if n < 5:
                counts["other lengths"] += 1
                continue
            g = tuple(int(Decimal(r[f"ICI{j}"] or 0)*10**9) for j in range(1, n))
            if min(g[:4]) < 15*MS:
                counts["short"] += 1
                continue
            history = seen[d, n]
            if any(all(abs(a-b) <= 2*MS for a, b in zip(g, h)) for h in history):
                counts["copy"] += 1
                continue
            history.append(g)
            rows.append(Call(i, d.isoformat(), g))
    print(src, dict(counts), "kept", len(rows), "dates", len({r.day for r in rows}))
    slots = sum(min(8, len(r.gaps))-3 for r in rows)
    print("not scored from first short gap", slots-sum(1 for r in rows for _ in examples(r)))
    return rows


def avg(rows):
    return tuple(map(fmean, zip(*rows)))


def fmt(v):
    return " ".join(f"{z:.8f}" for z in v)


def interval(gains):
    rng = random.Random(715)
    data = list(gains)
    n = len(data)
    draws = sorted(fmean(rng.choices(data, k=n)) for _ in range(10000))
    return fmt((fmean(data), draws[249], draws[9749]))


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    return parser.parse_args()


def symbol(a, b):
    return 0 if 11*b < 10*a else 2 if 10*b > 11*a else 1


def examples(row):
    g = row.gaps
    for k in range(4, min(len(g), 8)+1):
        a, b, c, d = g[k-4:k]
        if d < 15*MS:
            break
        pace = (c >= 100*MS) + (c >= 250*MS)
        first, second = symbol(a, b), symbol(b, c)
        yield (k, pace), second, first, row.line % 2, symbol(c, d)


def keys(base, recent, older, parity):
    return base, base+(recent,), base+(recent, older), base+(recent, "parity", parity)


def fit(rows):
    counts = defaultdict(Counter)
    for r in rows:
        for *history, y in examples(r):
            for key in keys(*history):
                counts[key][y] += 1
    print("training changes", sum(sum(v.values()) for key, v in counts.items() if len(key) == 2))
    return counts


def score(model, history, target):
    p = []
    for j, key in enumerate(keys(*history)):
        hist = model.get(key, {})
        parent = (1/3 if j == 0 else p[0] if j == 1 else p[1])
        weight = 3 if j == 0 else 9
        p.append((hist.get(target, 0)+weight*parent)/(sum(hist.values())+weight))
    return tuple(-log2(prob) for prob in p)


def report(src, rows, model, details):
    groups, pos = defaultdict(list), defaultdict(list)
    stats = Counter()
    for r in rows:
        losses = []
        for *history, y in examples(r):
            k = history[0][0]
            v = score(model, history, y)
            losses.append(v)
            pos[k].append(v)
            stats[0 if abs(v[1]-v[2]) < 1e-12 else 1 if v[2] < v[1] else -1] += 1
            if details:
                print("change", src, r.line, k, y, fmt(v))
        groups[r.day].append(avg(losses))
    days = {d: avg(groups[d]) for d in sorted(groups)}
    print(src, "changes", sum(map(len, pos.values())), "win tie loss", stats[1], stats[0], stats[-1])
    print("bits", fmt(avg(days.values())))
    for k in sorted(pos):
        print("position", k, len(pos[k]), fmt(avg(pos[k])))
    if details:
        for d, v in days.items():
            print("day", src, d, len(groups[d]), fmt(v))
    gains = {d: v[1]-v[2] for d, v in days.items()}
    print("saving vs recent and date limits", interval(gains.values()))
    peak = max(days, key=lambda d: len(groups[d]))
    print("omit", peak, len(groups[peak]), fmt(avg(v for d, v in days.items() if d != peak)))
    if src == "S02":
        years = {d[:4] for d in days}
        omitted = [fmean(x for d, x in gains.items() if d[:4] != y) for y in years]
        print("year omissions", len(years), fmt((min(omitted), max(omitted))))


if __name__ == "__main__":
    args = arguments()
    print("pace, recent, two changes, recent plus parity")
    trained = fit(load(args.folder, "S01"))
    for source in ("S02", "S03"):
        report(source, load(args.folder, source), trained, args.rows)

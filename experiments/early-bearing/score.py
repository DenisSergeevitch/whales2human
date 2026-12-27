import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

SOURCE = Path(__file__).resolve().parents[1] / "depth-elsewhere"
PINS = {
    "escarpment": "09245e3fe5261b0522f40bdab958be90d65d6e349f07af59cf7126f0feb06f79",
    "elsewhere": "28069a7afca6ce093ce3efd198075082ffa1100992ba7df7fdc33930c87343e3",
}


def read(panel):
    path = SOURCE / (panel + "-halves.csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[panel]:
        raise ValueError(path.name)
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {}
    for line, r in enumerate(rows, 2):
        key = r["deployment"], r["file"], int(r["whale"]), int(r["half"])
        assert key not in data and key[-1] in (0, 1)
        data[key] = (line, int(r["depth"]), int(r["range"]), float(r["bearing"]))
    return data


def separate(a, b):
    return abs((round(10*a)-round(10*b)+1800) % 3600-1800)


def point(row):
    angle = math.radians(row[3])
    return row[2]*math.cos(angle), row[2]*math.sin(angle)


def forecasts(data, degrees):
    early = defaultdict(dict)
    for (deployment, stamp, w, half), row in data.items():
        if half == 0:
            early[deployment, stamp][w] = row
    for (dep, stamp), tracks in early.items():
        for b, row in tracks.items():
            peers = sorted((round(math.dist(point(row), point(q)), 3), a)
                           for a, q in tracks.items()
                           if a != b and separate(row[3], q[3]) >= degrees*10)
            key = dep, stamp, b
            if len(peers) < 2:
                yield key, len(peers), None
                continue
            guesses = [(9*row[1]+tracks[a][1])/10 for _, a in peers]
            yield key, len(peers), dict(early=row[0], day=stamp[:8], near=peers[0][1],
                                        far=peers[-1][1], metres=peers[0][0],
                                        margin=peers[1][0]-peers[0][0], O=row[1],
                                        N=guesses[0], F=guesses[-1], G=fmean(guesses),
                                        singles=guesses)


def score(data, degrees, verify=False):
    frozen = list(forecasts(data, degrees))
    if verify:
        past = {k: v for k, v in data.items() if not k[-1]}
        assert list(forecasts(past, degrees)) == frozen
        past.update({(dep, f, b, 1): (-1, 9999, 0, 0.) for (dep, f, b), _, _ in frozen})
        assert list(forecasts(past, degrees)) == frozen
    coverage, results = Counter(), []
    for key, n, r in frozen:
        outcome = data.get((*key, 1))
        coverage[n, outcome is not None] += 1
        if r is None or outcome is None:
            continue
        line, y, _, _ = outcome
        guesses = r.pop("singles")
        r.update(deployment=key[0], file=key[1], B=key[2], n=n, late=line, y=y,
                 R=fmean((g-y)**2 for g in guesses), gain=(r["G"]-y)**2-(r["N"]-y)**2)
        results.append(r)
    if verify:
        print("neighbours / early / later / missing")
        for n in sorted({k[0] for k in coverage}):
            yes, no = coverage[n, True], coverage[n, False]
            print(n, yes+no, yes, no)
        print("late only", sum(k[3] and (*k[:3], 0) not in data for k in data))
    return results


def blocks(rows):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    previous = -1
    for day in sorted(by_day):
        when = datetime.strptime(day, "%Y%m%d").toordinal()
        if when > previous+1:
            block = day
        previous = when
        for r in by_day[day]:
            r["block"] = block


def aggregate(rows, fn):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["block"], r["day"]].append(fn(r))
    by_block = defaultdict(list)
    for (block, day), values in sorted(by_day.items()):
        by_block[block].append(fmean(values))
    return [fmean(v) for v in by_block.values()]


def tail(n, k, p=.5):
    return sum(math.comb(n, i)*p**i*(1-p)**(n-i) for i in range(k, n+1))


def fmt(values):
    return " ".join(f"{z:.6f}" for z in values)


def totals(label, rows):
    values = aggregate(rows, lambda r: r["gain"])
    wins = sum(v > 1e-9 for v in values)
    print(label, "tracks files days blocks wins G-N", len(rows),
          len({(r["deployment"], r["file"]) for r in rows}),
          len({r["day"] for r in rows}), len(values), wins, fmt([fmean(values)]))
    return values, wins


def report(rows, primary):
    blocks(rows)
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    print("day block tracks G-N")
    for day, group in sorted(by_day.items()):
        print(day, group[0]["block"], len(group), fmt([fmean(r["gain"] for r in group)]))
    values, wins = totals("all", rows)
    n = len(values)
    print("wins misses ties", sum(r["gain"] > 1e-9 for r in rows),
          sum(r["gain"] < -1e-9 for r in rows), sum(abs(r["gain"]) <= 1e-9 for r in rows))
    print("O G N F R", fmt(fmean(aggregate(rows, lambda r: r["R"] if k == "R" else
                                          (r[k]-r["y"])**2)) for k in "OGNFR"))
    for fn in (min, max):
        print(fn(rows, key=lambda r: r["gain"]))
    if not primary:
        return
    p = tail(n, wins)
    print("tail", p, "retire" if wins*2 <= n else "candidate" if p <= .05 else "inconclusive")
    for size in (n, n-1, 5):
        threshold = next(k for k in range(size+2) if tail(size, k) <= .05)
        print("power", size, threshold, fmt(tail(size, threshold, q) for q in (.5, .6, .7, .75)))
    rng = random.Random(2562)
    draws = sorted(fmean(rng.choices(values, k=n)) for _ in range(20000))
    drops = [(sum(values)-v)/(n-1) for v in values]
    print("interval, drop one, track mean", fmt([draws[499], draws[19499], min(drops), max(drops),
                                                  fmean(r["gain"] for r in rows)]))
    busy = max(sorted(by_day), key=lambda k: len(by_day[k]))
    totals("omit "+busy, [r for r in rows if r["day"] != busy])
    totals("500 m margin", [r for r in rows if r["margin"] >= 500])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    panels = {name: read(name) for name in PINS}
    all_rows = []
    for name, data in panels.items():
        print(name, len(data))
        rows = score(data, 15, True)
        report(rows, name == "escarpment")
        if name == "escarpment":
            wide = score(data, 30)
            blocks(wide)
            totals("30 degrees", wide)
        all_rows.extend(rows)
    with args.rows.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)


if __name__ == "__main__":
    main()

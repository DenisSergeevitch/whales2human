import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def table(name, device=None):
    if device:
        with gzip.open(DATA / name / (device + ".csv.gz"), "rt") as f:
            yield from csv.DictReader(f)
    else:
        with (DATA / (name + ".csv")).open() as f:
            yield from csv.DictReader(f)


def sign(x):
    return (x > 0) - (x < 0)


def wrap(x):
    return (x + 1800) % 3600 - 1800


def change(x, y, i, j):
    return wrap(y[i] - y[j] - x[i] + x[j])


def axis(angle):
    theta = math.radians(angle / 10)
    return -math.sin(theta), math.cos(theta)


def forecast(minutes, first, m):
    x, y = minutes[m], minutes[m + 1]
    ids = sorted(i for i in x.keys() & y.keys() if first[i] + 150 <= 60 * (m + 3))
    if len(ids) < 4:
        return
    q = {i: axis(y[i]) for i in ids}
    options = defaultdict(list)
    for four in combinations(ids, 4):
        pairs = list(combinations(four, 2))
        if any(abs(wrap(t[i] - t[j])) < 150 for t in (x, y) for i, j in pairs):
            continue
        for b, c in pairs:
            a, d = (i for i in four if i != b and i != c)
            g = round(sum((q[b][j] - q[c][j]) * (q[a][j] - q[d][j]) for j in (0, 1)), 10)
            options[b, c].append((-abs(g), a, d, g))
    for (b, c), choices in sorted(options.items()):
        _, a, d, g = min(choices)
        target = change(x, y, b, c)
        cue = change(x, y, a, d)
        p = .5 + .1 * sign(target)
        v = sign(g) * sign(cue)
        yield dict(B=b, C=c, A=a, D=d, choices=len(choices), g=g, early=target,
                   cue=cue, vote=v, own=p, full=p + .05 * v, flipped=p - .05 * v)


def outcome(minutes, m, row):
    b, c = row["B"], row["C"]
    x, y = minutes[m + 3:m + 5]
    if b in x and c in x and b in y and c in y:
        return change(x, y, b, c)
    return None


def collect():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = line.split()
        if hashlib.sha256((HERE.parents[1] / path).read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in table("days")}
    result = []
    counts = Counter()
    for device in table("recorders"):
        rec = device["recorder"]
        first = defaultdict(dict)
        for r in table("whales", rec):
            first[r["recording"]][int(r["whale"])] = int(r["first"])
        files = {}
        for r in table("recordings", rec):
            file = r["recording"]
            if file not in first:
                continue
            counts["files with tracks"] += 1
            if kinds[rec, file[:8]] == "other":
                counts["other"] += 1
            elif int(r["fit"] or 0) < 70:
                counts["fit"] += 1
            elif int(r["seconds"]) < 300:
                counts["short"] += 1
            else:
                files[file] = [{} for _ in range(int(r["seconds"]) // 60)]
        for r in table("minutes", rec):
            file, m = r["recording"], int(r["minute"])
            if file in files and m < len(files[file]) and int(r["clicks"]) >= 15:
                i = int(r["whale"])
                assert i not in files[file][m]
                files[file][m][i] = round(10 * float(r["bearing"]))
        for file, minutes in sorted(files.items()):
            rotated = [{i: wrap(v + 137 * k * k + 803 * k + 251) for i, v in t.items()}
                       for k, t in enumerate(minutes)]
            for m in range(len(minutes) - 4):
                counts["starts"] += 1
                history = minutes[:m + 2]
                frozen = list(forecast(history, first[file], m))
                assert frozen == list(forecast(minutes, first[file], m))
                fake = {i: 0 for i in first[file]}
                assert frozen == list(forecast(history + [{}, fake, fake], first[file], m))
                assert frozen == list(forecast(rotated, first[file], m))
                for r in frozen:
                    later = outcome(minutes, m, r)
                    counts[rec, later is not None] += 1
                    if not rec.startswith("BLE"):
                        continue
                    assert later == outcome(rotated, m, r)
                    row = dict(rec=rec, file=file, date=file[:8], kind=kinds[rec, file[:8]],
                               m=m, **r, later=later, y=None, gain=None, other_time=None, block=None)
                    if later is not None:
                        y = (1 + sign(later)) / 2
                        row.update(y=y, gain=(y - r["own"])**2 - (y - r["full"])**2)
                    result.append(row)
    print("screen", counts)
    return result


def group_dates(rows):
    prev = -1
    groups = {}
    for date in sorted({r["date"] for r in rows}):
        day = datetime.strptime(date, "%Y%m%d").toordinal()
        if day > prev + 1:
            start = date
        groups[date] = start
        prev = day
    return groups


def blocks(rows, field="gain", times=False, groups=None):
    cells, days, runs = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        key = (r["rec"], r["file"], r["m"]) if times else None
        cells[r["date"], key].append(r[field])
    for (date, _), v in cells.items():
        days[date].append(fmean(v))
    index = groups if groups is not None else {r["date"]: r["block"] for r in rows}
    for date in sorted(days):
        runs[index[date]].append(fmean(days[date]))
    return {start: fmean(v) for start, v in runs.items()}


def numbers(*values):
    return " ".join(f"{x:.8f}" for x in values)


def show(label, rows):
    files = {(r["rec"], r["file"]) for r in rows}
    times = {(r["rec"], r["file"], r["m"]) for r in rows}
    groups = blocks(rows)
    print(label, len(rows), len(times), len(files), len({r["date"] for r in rows}),
          len(groups), sum(x > 1e-12 for x in groups.values()), numbers(fmean(groups.values())))


def shifted(rows):
    by_ids = defaultdict(list)
    for r in rows:
        by_ids[tuple(r[k] for k in ("rec", "file", "A", "D", "B", "C"))].append(r)
    for group in by_ids.values():
        if len(group) < 2:
            continue
        for r in group:
            y, p = r["y"], r["own"]
            wrong = [(y - p - .05 * sign(r["g"]) * sign(s["cue"]))**2
                     for s in group if s["m"] != r["m"]]
            r["other_time"] = (y - p)**2 - fmean(wrong)
    matched = [r for r in rows if r["other_time"] is not None]
    show("matched", matched)
    print("other time gain", numbers(fmean(blocks(matched, "other_time").values())))


def tail(n, k, p=.5):
    return sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))


def report(issued):
    rows = [r for r in issued if r["later"] is not None]
    dates = group_dates(rows)
    for r in rows:
        r["block"] = dates[r["date"]]
    print("agreement, covered", sorted(Counter((sign(r["early"]) * r["vote"], r["later"] is not None)
                                              for r in issued).items()))
    print("issued", len(issued), len({(r["rec"], r["file"], r["m"]) for r in issued}),
          len({(r["rec"], r["file"]) for r in issued}), len({r["date"] for r in issued}))
    print("rows file-times files dates blocks wins gain")
    show("BLE", rows)
    for rec in sorted({r["rec"] for r in rows}):
        show(rec, [r for r in rows if r["rec"] == rec])
    show("sperm days", [r for r in rows if r["kind"] == "sperm"])
    show("one degree", [r for r in rows if abs(r["cue"]) >= 10])
    show("opposed", [r for r in rows if r["early"] * r["vote"] < 0])
    show("no overlap block", [r for r in rows if r["block"] != "20191030"])
    show("disjoint in file", [r for r in rows if r["m"] % 5 == 0])
    shifted(rows)
    losses = []
    for key in ("own", "full", "flipped"):
        scored = [dict(r, loss=(r["y"] - r[key])**2) for r in rows]
        losses.append(fmean(blocks(scored, "loss").values()))
    print("own full flipped", numbers(*losses))
    gains = blocks(rows)
    counts = Counter(r["block"] for r in rows)
    for k, v in gains.items():
        print(k, counts[k], numbers(v))
    values = list(gains.values())
    n, wins = len(values), sum(x > 1e-12 for x in values)
    print("wins losses ties", Counter(0 if abs(r["gain"]) <= 1e-12 else sign(r["gain"]) for r in rows))
    for fn in (min, max):
        print(fn(rows, key=lambda x: x["gain"]))
    all_dates = group_dates(issued)
    for fn in (min, max):
        bound = [dict(r, value=r["gain"] if r["y"] is not None else
                      fn((y - r["own"])**2 - (y - r["full"])**2 for y in (0, 1))) for r in issued]
        print("all issued", fn.__name__, numbers(fmean(blocks(bound, "value", groups=all_dates).values())))
    slopes = [dict(r, slope=-.10 * r["vote"] * sign(r["early"])) for r in rows]
    slope = fmean(blocks(slopes, "slope").values())
    avg = fmean(values)
    print("intercept slope", numbers(avg - .10 * slope, slope))
    print("equal rows and file times", numbers(fmean(r["gain"] for r in rows), fmean(blocks(rows, times=True).values())))
    rng = random.Random(3245)
    draws = sorted(fmean(rng.choices(values, k=n)) for _ in range(20000))
    drops = [(sum(values) - v) / (n - 1) for v in values]
    print("interval and drop one", numbers(draws[499], draws[19499], min(drops), max(drops)))
    for size in (n, n - 1):
        need = next(k for k in range(size + 2) if tail(size, k) <= .05)
        print("power", size, need, numbers(*(tail(size, need, p) for p in (.5, .6, .75, .8))))
    p = tail(n, wins)
    print("tail", p, "retire" if avg <= 0 else "candidate" if p <= .05 and draws[499] > 0
          and min(drops) > 0 else "inconclusive")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    rows = collect()
    report(rows)
    with args.rows.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()

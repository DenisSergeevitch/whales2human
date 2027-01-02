import argparse
import csv
import gzip
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def table(folder, name):
    with gzip.open(DATA / folder / (name + ".csv.gz"), "rt") as source:
        yield from csv.DictReader(source)


def direction(row):
    h, b = map(math.radians, (float(row["height"]), float(row["bearing"])))
    return math.cos(h)*math.cos(b), math.cos(h)*math.sin(b), math.sin(h)


def rebuild(rec, excluded):
    ends = {r["recording"]: int(r["seconds"]) for r in table("recordings", rec)
            if r["fit"] and float(r["fit"]) >= 70 and r["recording"][:8] not in excluded}
    ready = {(r["recording"], int(r["whale"])): int(r["first"]) + 150
             for r in table("whales", rec) if int(r["steady"]) >= 60 and
             r["uneven"] and .5 <= float(r["uneven"]) < 10}
    tracks = defaultdict(dict)
    nearby = defaultdict(dict)
    depths = {}
    for r in table("minutes", rec):
        f, b, m = r["recording"], int(r["whale"]), int(r["minute"])
        if f not in ends or (f, b) not in ready:
            continue
        if r["depth"]:
            depths[f, b, m] = int(r["depth"])
        if int(r["clicks"]) < 15 or "" in (r["interval"], r["loud"], r["bearing"], r["height"]):
            continue
        tracks[f, b][m] = r
        if ready[f, b] <= 60*(m+1) and r["depth"]:
            nearby[f, m][b] = direction(r)
    for (f, b), minutes in tracks.items():
        start = datetime.strptime(f, "%Y%m%dT%H%M%SZ")
        for m, now in minutes.items():
            t = (m+1)*60
            if m < 1 or m-1 not in minutes or ready[f, b] > t or t+60 > ends[f]:
                continue
            u = direction(now)
            ids = sorted(j for j, v in nearby[f, m].items()
                         if math.dist(u, v) >= 2*math.sin(math.pi/24))
            if not ids:
                continue
            a = sum(depths[f, j, m] for j in ids) / len(ids)
            pair = minutes[m-1], now
            angle = math.pi * ((start + timedelta(seconds=t)) - start.replace(
                hour=0, minute=0, second=0)).seconds / 43200
            h = [1., len(ids), math.cos(angle), math.sin(angle)]
            h.extend(float(r[k]) for r in pair for k in ("interval", "clicks", "loud"))
            e = h + [int(r["height"]) for r in pair]
            last = next((depths[f, b, i] for i in range(m-1, -1, -1) if (f, b, i) in depths), None)
            yield dict(key=(rec, f, b, m), file=(rec, f), day=start.toordinal(), ids=ids,
                       y=depths.get((f, b, m+1)), current=depths.get((f, b, m)), last=last,
                       A=a, H=h, P=h+[a], E=e, Q=e+[a])


def fit(rows, model, penalty):
    counts = Counter(r["file"] for r in rows)
    n = len(rows[0][model])
    gram = [[0.]*(n+1) for _ in range(n)]
    for r in rows:
        x = r[model] + [r["y"]]
        for j, line in enumerate(gram):
            weight = x[j]/counts[r["file"]]
            for k, val in enumerate(x):
                line[k] += weight*val
    for j in range(1, n):
        gram[j][j] += penalty*(gram[j][j]-gram[0][j]**2/gram[0][0])
    for j in range(n):
        best = max(range(j, n), key=lambda i: abs(gram[i][j]))
        gram[j], gram[best] = gram[best], gram[j]
        pivot = [x/gram[j][j] for x in gram[j]]
        for k, row in enumerate(gram):
            gram[k] = pivot if k == j else [x-row[j]*v for x, v in zip(row, pivot)]
    return [row[-1] for row in gram]


def compare(rows, *columns):
    files = defaultdict(list)
    for r in rows:
        files[r["file"]].append([r[k] for k in columns])
    means = [list(map(fmean, zip(*group))) for group in files.values()]
    values = list(map(fmean, zip(*means)))
    print(len(rows), len(files), *[round(math.sqrt(v), 4) for v in values])
    return values


def shifted(rows, donors, beta, earlier):
    matched = []
    blocks = defaultdict(lambda: defaultdict(list))
    for r in rows:
        rec, f, b, m = r["key"]
        losses = [(r["p"]-r["y"]+beta*(a-r["A"]))**2
                  for i, a in donors[rec, f, b, tuple(r["ids"])]
                  if m-i >= 2 or (not earlier and i-m >= 2)]
        if losses:
            r["shift"] = fmean(losses)
            matched.append(r)
            blocks[r["block"]][r["file"]].append((r["lossP"], r["shift"]))
    _, p, alt = compare(matched, "lossH", "lossP", "shift")
    pairs = []
    for block, files in sorted(blocks.items()):
        means = [tuple(map(fmean, zip(*group))) for group in files.values()]
        pairs.append(tuple(map(sum, zip(*means))))
    rng = random.Random(2331)
    draws = []
    for _ in range(20000):
        real, fake = map(sum, zip(*rng.choices(pairs, k=len(pairs))))
        draws.append(1-real/fake)
    draws.sort()
    print("earlier only", earlier, "blocks", len(blocks), "saving", 1-p/alt, draws[499], draws[19499])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if sha256((HERE.parents[1] / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with (DATA / "days.csv").open() as source:
        omit = [(r["recorder"], r["day"]) for r in csv.DictReader(source) if r["kind"] == "other"]
    with args.rows.open() as source:
        saved = list(csv.DictReader(source))
    index = {(r["rec"], r["file"], int(r["B"]), int(r["m"])): r for r in saved}
    assert len(index) == len(saved) == 3583
    train, test = [], []
    for rec in ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705"):
        for r in rebuild(rec, {d for k, d in omit if k == rec}):
            (train if r["file"][1] < "2019" else test).append(r)
    assert len(train) == 2034 and len(test) == len(index) and set(index) == {r["key"] for r in test}
    train = [r for r in train if r["y"] is not None]
    seen = [r for r in test if r["y"] is not None]
    assert len(train) == 1115 and len(seen) == 2085
    days = {r["day"] for r in test}
    companions = defaultdict(list)
    for r in test:
        s = index[r["key"]]
        day = r["day"]
        while day-1 in days:
            day -= 1
        r["block"] = datetime.fromordinal(day).strftime("%Y%m%d")
        assert r["block"] == s["block"] and list(map(int, s["peers"].split())) == r["ids"]
        assert float(s["A"]) == r["A"] and s["cold"] == str(r["current"] is None and r["last"] is None)
        for k in ("current", "y"):
            assert s[k] == ("" if r[k] is None else str(r[k]))
        rec, f, b, m = r["key"]
        companions[rec, f, b, tuple(r["ids"])].append((m, r["A"]))
    print("issued", len(test), "train", len(train), "H P E Q")
    for penalty in (.01, .1, 1):
        for model in "HPEQ":
            coef = fit(train, model, penalty)
            if model == "P":
                beta = coef[-1]
            for r in test:
                v = sum(a*b for a, b in zip(coef, r[model]))
                r[model.lower()] = v
                if penalty == 1:
                    assert abs(v-float(index[r["key"]][model])) < 1e-6
                if r["y"] is not None:
                    r["loss"+model] = (v-r["y"])**2
        h, p, e, q = compare(seen, "lossH", "lossP", "lossE", "lossQ")
        print("penalty", penalty, "S", 1-p/h, "T", (h-p-e+q)/h, "slope", beta)
    for r in seen:
        r["other"] = fmean((r["p"]-r["y"]+beta*(d["A"]-r["A"]))**2 for d in test
                           if r["file"][0] == d["file"][0] and abs(d["day"]-r["day"]) >= 7)
        assert abs(r["other"]-float(index[r["key"]]["other_day_mse"])) < 1e-5
    print("P and other day")
    compare(seen, "lossP", "other")
    print("H P shifted P")
    for earlier in (False, True):
        shifted(seen, companions, beta, earlier)
    past = [r for r in seen if r["current"] is None and r["last"] is not None]
    for r in past:
        r["repeat"] = (r["last"]-r["y"])**2
    print("missing now, H P E Q repeat")
    compare(past, "lossH", "lossP", "lossE", "lossQ", "repeat")
    bounds = defaultdict(list)
    for r in test:
        possible = [0, 1500] if r["y"] is None else [r["y"]]
        diff = [(r["h"]-y)**2-(r["p"]-y)**2 for y in possible]
        bounds[r["file"]].append((min(diff), max(diff)))
    print("bounds in square metres", len(bounds),
          [fmean(fmean(v[i] for v in group) for group in bounds.values()) for i in range(2)])


if __name__ == "__main__":
    main()

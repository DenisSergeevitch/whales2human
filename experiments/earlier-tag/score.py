"""Co-recorded timing excursions and paired vibration energy, T-4014."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from itertools import chain
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat

BASE = Path(__file__).resolve().parents[2]
MANIFEST = BASE / "experiments/heard-call.sha256"
LINKS = BASE / "tools/coda-pairs.csv"
AGE = BASE / "experiments/behaviour-labels/deployments.csv"
TAGS = {f"sw{tag}": year for year, tags in (
    ("14", ["119a", "119b"]), ("15", ["078a", "078b", "078c", "090a", "090b", "091a", "091b"])
) for tag in tags}
JUMPS = {"sw078c": 16346, "sw091a": 6432}
SECONDS = (-3, 0, 3)


def check(path, expected):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected.lower():
            raise ValueError(f"{path.name} checksum mismatch")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def prepare(root):
    check(MANIFEST, "04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3")
    check(LINKS, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    check(AGE, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    hashes = {p: h for h, p in (s.split() for s in MANIFEST.read_text().splitlines())}
    path = "S19A/retag.csv"
    check(root/path, hashes[path])
    rows = dict(enumerate(read(root/path), 2))
    wear = {r["tag"]: (F(r["on_whale_s"])+30, F(r["off_whale_s"])-30) for r in read(AGE)}
    sensors = {}
    for tag, year in TAGS.items():
        name = f"sw{year}_{tag[2:]}"
        p = f"S06/{name}prh10.mat"
        check(root/p, hashes[p])
        raw = loadmat(root/p, squeeze_me=True, variable_names=("fs", "A", "M"))
        assert raw["fs"] == 10 and raw["A"].shape == raw["M"].shape
        span = (max(0, wear[name][0]), min(F(len(raw["A"])-1, 10), wear[name][1]))
        sensors[tag] = span, np.stack([raw["A"], raw["M"]]).astype(float)
    return rows, sensors


def parse(row):
    n = F(row["nClicks"])
    if n.denominator != 1 or not 3 <= n <= 41:
        return None
    try:
        gaps = [F(row[f"ICI{j}"]) for j in range(1, int(n))]
    except (ValueError, ZeroDivisionError, TypeError):
        return None
    if min(gaps) < F(15, 1000):
        return None
    first = F(row["TsTo"])
    return first, first+gaps[0], n


def panels(rows):
    links, use = [], defaultdict(set)
    for r in read(LINKS):
        if r["table"] != "S19A":
            continue
        pair = r["tag"], r["other_tag"]
        edge = int(r["line"]), int(r["other_line"])
        assert tuple(rows[i]["Tag"] for i in edge) == pair
        for i in edge:
            use[i].add(pair)
        links.append((pair, edge, F(r["part"])))
    count = Counter((p, i) for p, e, _ in links for i in e)
    drops, groups = Counter(), defaultdict(list)
    for pair, edge, part in links:
        if any(t not in TAGS for t in pair):
            drops["no panel"] += 1
        elif any(count[pair, i] > 1 for i in edge):
            drops["repeated endpoint"] += 1
        elif part:
            drops["part"] += 1
        else:
            x, y = [parse(rows[i]) for i in edge]
            if x is None or y is None:
                drops["invalid row"] += 1
                continue
            key = (pair, *((rows[i]["REC"], rows[i]["Bout"]) for i in edge))
            groups[key].append((x[0], edge, x, y))
    print("links", len(links), dict(drops), "kept", sum(map(len, groups.values())), "lists", len(groups))
    return groups, {i for i in use if len(use[i]) > 1}


def coordinate(times):
    a, b, c = times
    return (b-a)/(c-a)


def timing(x, y):
    u, v = coordinate(x), coordinate(y)
    sign = int(u > v)-int(u < v)
    cross = (x[1]-x[0])*(y[2]-y[0]) - (y[1]-y[0])*(x[2]-x[0])
    assert sign == (cross > 0)-(cross < 0)
    return sign, (u+v)/2, float(1000*(u-v)*(y[2]-y[0]))


def energy(data, times, q):
    extra = times[0]+q*(times[2]-times[0])
    centers = [int(t*10+F(1, 2)) for t in [*times, extra]]
    sample = np.array(centers)[None, :, None] + np.arange(-1, 10)
    sample = sample + 10*np.array(SECONDS)[:, None, None]
    # Sensors x shifts x events x samples x axes.
    delta = np.diff(data[:, sample], n=2, axis=-2)
    square = np.mean(np.sum(delta**2, axis=-1), axis=-1)
    needed = np.r_[square[:, :, :3].ravel(), square[:, 1, 3]]
    if not np.isfinite(needed).all() or needed.min() <= 0:
        return None
    q = float(q)
    normal = np.log(square[:, :, :3])
    ref = (1-q)*normal[:, :, 0] + q*normal[:, :, 2]
    return np.column_stack((normal[:, :, 1]-ref, np.log(square[:, 1, 3])-ref[:, 1]))


def score(x, sign):
    return np.where((np.abs(x) <= 1e-12) | (sign == 0), .5, (x*sign > 0)*1.)


def calculate(root):
    rows, sensors = prepare(root)
    groups, multi = panels(rows)
    fail, eligible = defaultdict(Counter), []
    for (pair, _, _), items in sorted(groups.items()):
        date = pair[0][2:5]
        block = sorted(items)
        for i in range(len(block)-2):
            section = block[i:i+3]
            edges = list(chain.from_iterable(v[1] for v in section))
            x, y = [[r[k][0] for r in section] for k in (2, 3)]
            if not all(1 <= b-a <= 15 for t in (x, y) for a, b in zip(t, t[1:])):
                fail[date]["spacing"] += 1
                continue
            valid = True
            for tag, ts in zip(pair, [x, y]):
                (lo, hi), _ = sensors[tag]
                a, b = ts[0]-5, ts[2]+5
                if a < lo or b > hi or a < JUMPS.get(tag, -1) <= b:
                    valid = False
            if not valid:
                fail[date]["wear or jump"] += 1
                continue
            sign, q, ms = timing(x, y)
            a, b = [energy(sensors[t][1], z, q) for t, z in zip(pair, [x, y])]
            if a is None or b is None:
                fail[date]["energy"] += 1
                continue
            residual = b-a
            X, Y = [[r[k][1] for r in section] for k in (2, 3)]
            later = None
            if all(b > a for t in (X, Y) for a, b in zip(t, t[1:])):
                later = timing(X, Y)[0]
            equal = all(r[2][2] == r[3][2] for r in section)
            eligible.append(dict(date=date, sign=sign, later=later, ms=ms, X=residual,
                                 section=section,
                                 scores=score(residual, sign), equal=equal, first=i%3 == 0,
                                 unique=not multi.intersection(edges)))
            fail[date]["kept"] += 1
    for date in sorted(fail):
        print(date, dict(fail[date]))
    return eligible


def show(arr):
    return " ".join(f"{a:.5f}" for a in arr)


def report(rows):
    days = sorted({r["date"] for r in rows})
    main = {}
    print("date n, Y ties, X ties, median abs ms, A (-3, 0, 3, projected), M (-3, 0, 3)")
    for day in days:
        panel = [r for r in rows if r["date"] == day]
        mean = np.mean([r["scores"] for r in panel], 0)
        print(day, len(panel), sum(r["sign"] == 0 for r in panel),
              sum(abs(r["X"][0, 1]) <= 1e-12 for r in panel),
              f"{np.median([abs(r['ms']) for r in panel]):.4f}",
              show(mean[0]), show(mean[1, :3]))
        if len(panel) >= 5:
            main[day] = mean
    if not main:
        print("No scoring dates")
        return
    success = len(main) >= 3
    for omit in [None, *main]:
        if len(main) == 1 and omit:
            break
        avg = np.mean([v for d, v in main.items() if d != omit], axis=0)
        ref = avg[:, [0, 2]].mean(axis=1)
        print("omit", omit, "A and M, actual, mean shifted, gain",
              show(np.stack([avg[:, 1], ref, avg[:, 1]-ref], 1).ravel()))
        success &= avg[0, 1] >= .60 and avg[0, 1]-ref[0] >= .05
    print("Gate", success)
    linked = defaultdict(list)
    for day, v in main.items():
        linked["090" if day == "091" else day].append(v)
    print("grouped", len(linked), show(np.mean([np.mean(v, 0) for v in linked.values()], 0)[0]))
    for label in ("first", "unique", "equal", "second", "equal-second"):
        avg = []
        for day in main:
            panel = [r for r in rows if r["date"] == day
                     and ("second" not in label or r["later"] is not None)
                     and (label == "second" or r[label.split("-")[0]])]
            if not panel:
                print(label, day, 0)
                continue
            z = np.mean([r["scores"][0] for r in panel], axis=0)
            if "second" in label:
                changes = sum(r["sign"] != r["later"] for r in panel)
                flips = sum(r["sign"]*r["later"] == -1 for r in panel)
                zero = sum(r["later"] == 0 for r in panel)
                other = np.mean([score(r["X"][0, 1], r["later"]) for r in panel])
                z = np.r_[z, other]
                print("changed, flipped, second zero", changes, flips, zero)
            print(label, day, len(panel), show(z))
            avg.append(z)
        if avg:
            print(label, "equal dates", show(np.mean(avg, 0)))


if __name__ == "__main__":
    report(calculate(Path(sys.argv[1])))

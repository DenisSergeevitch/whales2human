import argparse
import csv
import hashlib
import math
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parents[1] / "depth-elsewhere"
HASHES = {
    "escarpment": "09245e3fe5261b0522f40bdab958be90d65d6e349f07af59cf7126f0feb06f79",
    "elsewhere": "28069a7afca6ce093ce3efd198075082ffa1100992ba7df7fdc33930c87343e3",
}


def numbers(*values):
    return " ".join(f"{float(x):.6f}" for x in values)


def read(path, names):
    result = {}
    with path.open(newline="") as stream:
        for record in csv.DictReader(stream):
            key = tuple(record[k] for k in names)
            assert key not in result
            result[key] = record
    return result


def apart(a, b):
    delta = abs(a[3]-b[3]) % 3600
    return 150 <= delta <= 3450


def distance(b, a):
    x, y = b[2], a[2]
    angle = math.radians((b[3]-a[3])/10)
    return round(math.sqrt(x*x+y*y-2*x*y*math.cos(angle)), 3)


def recount(panel, saved, audit):
    path = BASE / (panel + "-halves.csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[panel]:
        raise ValueError(panel)
    past, future = defaultdict(dict), {}
    with path.open(newline="") as f:
        next(f)
        for i, (dep, stamp, w, half, depth, radius, angle) in enumerate(csv.reader(f), 2):
            r = i, int(depth), int(radius), int(Decimal(angle)*10)
            if half == "0":
                past[dep, stamp][w] = r
            else:
                future[dep, stamp, w] = r
    dates, shifts = defaultdict(list), []
    for key, late in future.items():
        dep, stamp, w = key
        peers = past[dep, stamp]
        b = peers.get(w)
        check = audit.pop(key)
        for label, ref in (("late", late), ("early", b)):
            ids = {j for j, r in peers.items() if j != w and ref and apart(ref, r)}
            assert ids == set(check[label+"_ids"].split())
        if check["late_fit"] and check["early_fit"]:
            after, before, y = map(float, (check["late_fit"], check["early_fit"], check["y"]))
            shifts.append((abs(after-before), (after-y)**2-(before-y)**2, late[0]))
        if len(ids) < 2:
            continue
        rank = sorted(ids, key=lambda a: (distance(b, peers[a]), int(a)))
        d, y = b[1], late[1]
        forecast = [Q(9*d+peers[a][1], 10) for a in rank]
        group, near = mean(forecast), forecast[0]
        gain = (near-group)*(2*y-group-near)
        expected = dict(n=len(ids), early=b[0], late=late[0], y=y, O=d, N=near, F=forecast[-1],
                        G=group, gain=gain, R=mean((y-x)**2 for x in forecast))
        actual = saved.pop(key)
        assert [actual["near"], actual["far"]] == [rank[0], rank[-1]]
        assert abs(float(actual["metres"])-distance(b, peers[rank[0]])) < 1e-8
        assert abs(float(actual["margin"])+float(actual["metres"])-distance(b, peers[rank[1]])) < 1e-8
        for field, value in expected.items():
            assert abs(float(actual[field])-float(value)) < 1e-8, (key, field)
        n, g = 10*(near-d), 10*(group-d)
        assert actual["day"] == stamp[:8]
        dates[stamp[:8]].append((gain, 2*(y-d)*(n-g), n*n-g*g, actual["block"]))
    print(panel, "audit common, changed losses, largest change and line", len(shifts),
          sum(abs(x[1]) > 1e-12 for x in shifts), max(shifts))
    return dates


def average(values):
    return tuple(map(mean, zip(*values)))


def curve(label, values):
    gain, a, b = average(values)
    assert a/10-b/100 == gain
    print(label, "gain linear quadratic nonzero root", numbers(gain, a, b), float(a/b) if b else "none")


def blocks(dates):
    grouped = defaultdict(list)
    counts = defaultdict(int)
    previous = None
    for date, rows in sorted(dates.items()):
        today = datetime.strptime(date, "%Y%m%d")
        if previous is None or (today-previous).days > 1:
            block = date
        previous = today
        assert all(r[3] == block for r in rows)
        grouped[block].append(average([r[:3] for r in rows]))
        counts[block] += len(rows)
    scores = {block: average(v) for block, v in grouped.items()}
    for block, score in scores.items():
        print(block, counts[block], numbers(score[0]))
    wins = sum(r[0] > Q(1, 10**9) for r in scores.values())
    probabilities = [1]
    for _ in scores:
        probabilities = [a+b for a, b in zip([0]+probabilities, probabilities+[0])]
    print("wins, blocks, tail", wins, len(scores), Q(sum(probabilities[wins:]), sum(probabilities)))
    return scores, counts


def challenge(scores, counts, dates):
    for single in (True, False):
        group = [k for k in counts if (counts[k] == 1) == single]
        print("single" if single else "multiple", len(group), sum(counts[k] for k in group),
              sum(scores[k][0] > Q(1, 10**9) for k in group), numbers(mean(scores[k][0] for k in group)))
    top = sorted(scores, key=lambda k: scores[k][0], reverse=True)[:2]
    print("largest", top, "contributions", numbers(*(scores[k][0]/len(scores) for k in top)))
    curve("all", scores.values())
    curve("without top two", [s for k, s in scores.items() if k not in top])
    curve("equal tracks", [r[:3] for day in dates.values() for r in day])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    saved = read(args.rows, ("deployment", "file", "B"))
    audit = read(args.audit, ("dep", "file", "B"))
    print("forecasts / audit", len(saved), len(audit))
    for name in HASHES:
        dates = recount(name, saved, audit)
        scores, counts = blocks(dates)
        if name == "escarpment":
            challenge(scores, counts, dates)
    assert not saved and not audit


if __name__ == "__main__":
    main()

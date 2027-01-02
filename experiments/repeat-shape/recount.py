"""Second reading of the timing table. Standard library, no score.py imports."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def read(path, sha):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"input has changed: {path}")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def rebuild(path):
    rows = read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    covers = read(ROOT/"experiments/behaviour-labels/deployments.csv",
                  "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    links = read(ROOT/"tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    graph = defaultdict(list)
    for r in links:
        if r["table"] == "S19A":
            i, j = int(r["line"]), int(r["other_line"])
            graph[i].append(j)
            graph[j].append(i)

    def disputed(i):
        seen = set()
        visit = [i]
        while visit:
            j = visit.pop()
            if j != i and rows[j-2]["Focal"] == "1.0":
                return True
            seen.add(j)
            visit.extend(k for k in graph[j] if k not in seen)
        return False

    calls = defaultdict(list)
    busy = defaultdict(list)
    x, clean, usable, times, dates = {}, {}, set(), {}, {}
    for i, r in enumerate(rows, 2):
        tag = r["Tag"]
        day, month, year = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
        dates[i] = "-".join((year, month, day))
        [bound] = [b for b in covers if b["tag"] == f"sw{year[2:]}_{tag[2:]}"]
        gaps = [round(float(r[f"ICI{k}"] or 0), 9) for k in range(1, 41)]
        start = round(float(r["TsTo"]), 9)
        stop = round(start + max(round(float(r["Duration"]), 9), math.fsum(gaps)), 9)
        if r["Focal"] == "0.0":
            busy[tag].append((start, stop))
            continue
        if r["Focal"] != "1.0":
            continue
        calls[tag].append(i)
        times[i] = start, stop
        if not (r["guy_coda_type"] == "1+1+3" and int(float(r["nClicks"])) == 5
                and min(gaps[:4]) >= .015 and all(g == 0 for g in gaps[4:])
                and float(bound["on_whale_s"]) <= start <= stop <= float(bound["off_whale_s"])
                and stop < {"sw078c": 16346, "sw091a": 6432}.get(tag, math.inf)
                and not disputed(i)):
            continue
        usable.add(i)
        x[i] = list(map(math.log, gaps[:4]))

    def linked(i, j):
        return i in usable and j in usable and 0 < round(times[j][0]-times[i][1], 9) <= 30

    for tag, lines in calls.items():
        lines.sort(key=lambda i: (times[i][0], i))
        for i in lines:
            clean[i] = all(s > times[i][1] or e < times[i][0] for s, e in busy[tag])
        used = set()
        for pos in range(1, len(lines)):
            a, b = lines[pos-1:pos+1]
            if not linked(a, b):
                continue
            if pos+1 == len(lines) or not linked(b, lines[pos+1]):
                yield None
                continue
            c = lines[pos+1]
            ids = a, b, c
            distinct = not used.intersection(ids)
            if distinct:
                used.update(ids)
            yield dates[b], ids, [x[i] for i in ids], all(clean[i] for i in ids), distinct


def error(logs, w, pace=False):
    residual = [c - ((1-w)*a + w*b) for a, b, c in zip(*logs)]
    offset = mean(residual)
    if pace:
        return offset**2
    index = [-1.5, -.5, .5, 1.5]
    slope = sum(x*y for x, y in zip(index, residual))/5
    return sum((y-offset-slope*x)**2 for x, y in zip(index, residual))


def summarize(records, pace=False):
    groups = defaultdict(list)
    for day, _, z, *_ in records:
        groups[day].append(z)

    def loss(w):
        return mean(mean(error(z, w, pace) for z in rows) for rows in groups.values())

    # Recover the fitted quadratic from errors at both extremes and the middle.
    left, mid, right = (loss(w) for w in (0, .5, 1))
    best = min(1, max(.5, .5 + (left-right)/(4*(right+left-2*mid))))
    print("triples", len(records), "dates", len(groups),
          "L %.10f L75 %.10f L100 %.10f optimum %.7f saved %.5f%%" %
          (mid, loss(.75), right, best, 100*(1-loss(best)/mid)))
    return len(records), mid, loss(.75), best


if __name__ == "__main__":
    pairs = list(rebuild(sys.argv[1]))
    triples = [t for t in pairs if t]
    print("pairs", len(pairs), sorted(Counter(t[0] for t in triples).items()))
    primary = summarize(triples)
    disjoint = summarize([t for t in triples if t[4]])
    clean = summarize([t for t in triples if t[3]])
    pace = summarize(triples, True)
    for got, expected in zip([primary, disjoint, clean, pace], [
            (539, .0070176150, .0073344273, .5589194),
            (213, .0071238219, .0077033758, .5217890),
            (107, .0057989470, .0060684263, .5767892),
            (539, .0023354002, .0021063938, .8123811)]):
        assert all(abs(a-b) < tol for a, b, tol in zip(got, expected, (1, 1e-9, 1e-9, 1e-7)))
    assert len(pairs) == 635

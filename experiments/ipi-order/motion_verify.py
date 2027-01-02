"""Support only. Maximum cardinality without costs, balance or matched outcomes."""
from bisect import bisect_right
from collections import defaultdict
import csv
from hashlib import file_digest
from math import degrees, isfinite
from pathlib import Path
import sys

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path("tools").resolve())]
import roster
import score
import s06


def samples(path, rows, bounds):
    tag = s06.tag_of(path)
    start, stop = bounds[tag]
    if tag == "sw15_091a":
        stop = min(6431, stop)
    m = s06.loadmat(path, repair=s06.ALL + ("posture",), blame="acc")
    p, pitch = m["p"].ravel(), m["pitch"].ravel()
    changes = s06.jumps(tag)
    points = {}
    for i, row in enumerate(rows):
        k = round(10*row.time)
        if start <= row.time <= stop and 0 <= k < min(len(p), len(pitch)):
            if isfinite(p[k]) and isfinite(pitch[k]):
                points[i] = (bisect_right(changes, k/10), float(p[k]), degrees(pitch[k]))
    return points


def support(rows, edges, primary, points):
    # A run ID increments at every missing consecutive edge.
    starts = set(i for i, j in edges)
    run = [0]
    for i in range(len(rows)-1):
        run.append(run[-1] + (i not in starts))
    adjacent, controls = [], []
    for i in sorted(points):
        for j in range(i+1, len(rows)):
            if run[i] != run[j] or rows[j].time//60 != rows[i].time//60:
                break
            if j not in points or points[i][0] != points[j][0]:
                continue
            if j > i+1:
                controls.append((i, j))
            elif (rows[i].line, rows[j].line) in primary:
                adjacent.append((i, j))

    def feasible(i, j, u, v):
        if len({i, j, u, v}) != 4 or rows[i].time//60 != rows[u].time//60:
            return False
        if points[i][0] != points[u][0]:
            return False
        a, b = rows[j].time-rows[i].time, rows[v].time-rows[u].time
        if min(a, b) <= 0 or abs(a-b) > 1 or max(a, b)/min(a, b) > 1.25:
            return False
        return all(rows[x].n == rows[y].n and abs(points[x][1]-points[y][1]) <= 5
                   and abs(points[x][2]-points[y][2]) <= 10 for x, y in ((i, u), (j, v)))

    links = [(a, b) for a, pair in enumerate(adjacent) for b, other in enumerate(controls)
             if feasible(*pair, *other)]
    maximum = 0
    if links:
        graph = csr_matrix(([1]*len(links), tuple(zip(*links))), shape=(len(adjacent), len(controls)))
        maximum = int((maximum_bipartite_matching(graph, perm_type="column") >= 0).sum())
    return len(primary), len(adjacent), len(controls), len(links), len({a for a, b in links}), maximum


def main(retag, dates, folder):
    panel = roster.build(retag, dates)
    primary = defaultdict(set)
    for day, tag, _, a, b, *_ in score.eligible(panel, set()):
        primary[day, tag].add((a.line, b.line))
    assert sum(map(len, primary.values())) == 980
    with open("experiments/behaviour-labels/deployments.csv") as f:
        bounds = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
    manifest = Path("experiments/ship-noise-classifier/s06.sha256")
    pins = {name: pin for pin, name in map(str.split, manifest.read_text().splitlines())}
    selected = "14_106a 14_114b 14_119a 14_119b 15_061b 15_078a 15_085a 15_090a 15_090b 15_091a 15_091b"
    paths = {"sw"+s[-4:]: Path(folder)/f"sw{s}prh10.mat" for s in selected.split()}
    for path in paths.values():
        with path.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == pins[path.name]
    daily = defaultdict(list)
    print("date tag primary usable controls links with_candidate maximum")
    for key, (rows, edges) in panel.items():
        day, tag = key
        if tag in paths:
            values = support(rows, edges, primary[key], samples(paths[tag], rows, bounds))
            print(day, tag, *values)
            daily[day].append((tag, values))
    assert sum(map(len, daily.values())) == 11
    for label, omit in [("all", set()), ("without_mirrors", {"sw114b", "sw119b"})]:
        totals = []
        print(label, "date primary usable controls links with_candidate maximum")
        for day, records in sorted(daily.items()):
            counts = [v for tag, v in records if tag not in omit]
            if counts:
                totals.append(list(map(sum, zip(*counts))))
                print(day, *totals[-1])
        print("total", *map(sum, zip(*totals)), "matched_dates", sum(v[-1] > 0 for v in totals))


if __name__ == "__main__":
    main(*sys.argv[1:])

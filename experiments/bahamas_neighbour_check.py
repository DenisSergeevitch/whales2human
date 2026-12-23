"""T-2414. Recount after localization with scalar distances and exhaustive joins."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import dist, fsum, isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bahamas_neighbour as source


def unique(a, b, radius):
    pairs = [(i, j) for i in a for j in b if dist(a[i], b[j]) <= radius]
    left = Counter(i for i, j in pairs)
    right = Counter(j for i, j in pairs)
    return {i: j for i, j in pairs if left[i] == right[j] == 1}


def check_paths(parts, labels):
    options = []
    frames = defaultdict(dict)
    for i, p in enumerate(parts):
        for t, x, y, *_ in p:
            frames[int(t)][i] = x, y
        cost = {None: 3.0}
        for j, q in enumerate(parts):
            gap = q[0, 0] - p[-1, 0]
            if gap > 0 and (speed := dist(q[0, 1:3], p[-1, 1:3]) / gap) <= 2.5:
                cost[j] = speed
        options.append(cost)
    possible = [(fsum(d[k] for d, k in zip(options, path)), path) for path in product(*options)
                if len(set(path) - {None}) == len(path) - path.count(None)]
    _, best = min(possible, key=lambda item: item[0])
    long = []
    for i in range(len(parts)):
        if i in best:
            continue
        group = [i]
        while best[group[-1]] is not None:
            group.append(best[group[-1]])
        if parts[group[-1]][-1, 0] - parts[i][0, 0] >= 600 and sum(len(parts[k]) for k in group) >= 6:
            long.extend(group)
    print("successors, long parts", best, long)
    totals = []
    for offset in range(0, 1200, 60):
        tally = Counter(pair for t, frame in frames.items()
                        for pair in unique(frame, labels[(t + offset) % 1200], 150).items())
        if offset == 0:
            print("matches by part and label", dict(tally))
        totals.append(sum(n for (i, j), n in tally.items() if i in long))
    print("matches across clock shifts", totals)


def check_moves(fixes, labels):
    frames = [dict(enumerate(row.tolist())) for row in fixes]
    steps = [unique(a, b, 300) for a, b in zip(frames, frames[1:])]
    marks = [unique(frame, labels[60*m + 30], 150) for m, frame in enumerate(frames)]
    errors = []
    issued = verified = 0
    for m in range(1, 19):
        prev = {j: i for i, j in steps[m-1].items()}
        for b in prev:
            if len(prev) < 3:
                continue
            distances = {k: dist(frames[m][b], frames[m][k]) for k in prev if k != b}
            a = min(distances, key=lambda k: (distances[k], k))
            del distances[a]
            c = min(distances, key=lambda k: (-distances[k], k))
            ids = b, a, c
            before = [frames[m-1][prev[k]] for k in ids]
            now = [frames[m][k] for k in ids]
            if min(dist(x, y) for frame in [before, now] for x, y in combinations(frame, 2)) < 600:
                continue
            issued += 1
            if b not in steps[m]:
                continue
            j = steps[m][b]
            ok = all(k in marks[m] and marks[m][k] == marks[m-1].get(prev[k]) for k in ids)
            verified += int(ok and marks[m][b] == marks[m+1].get(j))
            delta = [[v-u for u, v in zip(x, y)] for x, y in zip(before, now)]
            predictions = [[x+(y+z)/2 for x, y, z in zip(now[0], delta[0], step)] for step in delta]
            errors.append([dist(p, frames[m+1][j]) for p in predictions])
    print("issued, scored, verified", issued, len(errors), verified)
    print("mean errors", [round(fsum(e)/len(e), 3) for e in zip(*errors)])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    labels = [{i+1: (x, y) for i, (x, y, z) in enumerate(row) if isfinite(x)} for row in source.inputs(folder)]
    grid = source.array.grid()
    check_paths(source.paths(folder, grid), labels)
    check_moves(source.minutes(folder, grid), labels)

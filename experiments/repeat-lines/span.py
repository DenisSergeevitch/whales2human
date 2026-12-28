"""T-3989. Fixed line budget, unchanged starts, shorter spans."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import graph, cover_size, optimum
from score import blocks, screen


def threshold(rows, budget, gap):
    # Each edge carries the end shortening it has to exceed.
    need = [{} for _ in rows]
    points = {F(0)}
    for i, (t, end, n) in enumerate(rows):
        for j in range(i+1, len(rows)):
            start, _, other = rows[j]
            if start <= t + (n-1)*gap:
                continue
            if n == other and any(r[2] != n for r in rows[i+1:j]):
                continue
            need[i][j] = end - start
            if end >= start:
                points.add(end-start)

    def direct(delta):
        changed = [(s, max(s+(n-1)*gap, end-delta), n)
                   for s, end, n in rows]
        return cover_size(graph(changed), avoid=True)

    # Rebuild zero-fee successions by clipping the physical ends,
    # and verify failure at the exact point and success just above.
    points = sorted(points)
    for k, d in enumerate(points):
        edges = [{j: int(w >= 0) for j, w in links.items() if w <= d}
                 for links in need]
        if cover_size(edges, avoid=False) <= budget:
            right = (d+points[k+1])/2 if k+1 < len(points) else d+1
            assert direct(d) > budget >= direct(right)
            cost, paths = optimum(edges, budget)
            edits = {(i, j) for path in paths for i, j in zip(path, path[1:])
                     if need[i][j] >= 0}
            assert len(edits) == cost
            assert max(need[i][j] for i, j in edits) == d
            return f">{d*1000} ms, rows={cost}"
    assert direct(max(e-s for s, e, _ in rows)) > budget
    return "impossible"


def audit(path):
    for tag, block in screen(blocks("S19A", path)):
        if block[0][0] not in {326, 959, 1260, 3120}:
            continue
        rows = [(marks[0], marks[-1], len(marks)) for _, marks in block]
        budget = cover_size(graph(rows), avoid=False) + 1
        print(tag, block[0][0], budget, threshold(rows, budget, F(15, 1000)),
              "| no floor", threshold(rows, budget, F(0)))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

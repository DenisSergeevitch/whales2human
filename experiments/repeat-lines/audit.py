"""Post hoc count repairs and echo exclusions. Also print a small certificate."""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import blocks, screen, summarize
from paths import solve, cover_size, graph, optimum


def certificate(rows, lines, k):
    edges = graph(rows)
    n = len(lines)
    # For this small block find a set with fewer legal followers than needed.
    for size in range(k+1,n+1):
        for indices in combinations(range(n),size):
            neighbors = {j for i in indices for j,c in edges[i].items() if not c}
            if len(indices)-len(neighbors)>k:
                print("tails", [lines[i] for i in indices])
                print("possible next rows without a return", [lines[j] for j in sorted(neighbors)])
                cost, paths = optimum(edges,k)
                print("minimum and paths",cost,[[lines[j] for j in p] for p in paths])
                return
    raise AssertionError("missing shortage")


def audit(path):
    part = screen(blocks("S19A",path))
    for tag,block in part:
        rows = [(x[0],x[-1],len(x)) for _,x in block]
        k,j,a,b = solve(rows)
        if not b:
            continue
        lines = [i for i,x in block]
        changes = []
        for i,(t,u,c) in enumerate(rows):
            extra = rows[:i]+[(t,u,c+1)]+rows[i+1:]
            remove = rows[:i]+rows[i+1:]
            changes.append([cover_size(graph(test),True) <= k+1 for test in (extra,remove)])
        print("repairs",lines[0],len(lines),*map(sum,zip(*changes)))
        if tag == "sw103a":
            certificate(rows,lines,k+1)

    echoes = {i+2 for first in (899,901,3783,3785,3798) for i in (first,first+1)}
    part = blocks("S19A",path,echoes)
    summarize("echo-removed","main",part)
    summarize("echo-removed","screen",screen(part))
    summarize("echo-removed","relaxed",part)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

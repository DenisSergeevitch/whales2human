"""Tiny exact checks of the general bound, separate from the archive replay."""
import itertools
import runpy
from pathlib import Path

best_gain = runpy.run_path(str(Path(__file__).with_name("score.py")))["best_gain"]


def explicit(f, rows, y, k):
    """Try every sequence of rival actions, including the illegal ones to reject."""
    paths = itertools.product(range(len(rows[0])), repeat=len(rows))
    return min(sum(abs(r[j]-v) - abs(a-v) for r,j,a,v in zip(rows,path,f,y))
               for path in paths if sum(i!=j for i,j in zip(path,path[1:])) <= k)


def test():
    checked = 0
    for options in [((0,2), (0,2), (0,2)), ((2,0), (0,0), (0,2))]:
        rows = [(*r, min(r), max(r)) for r in options]
        for f in itertools.product(*options):
            other = [x+y-p for (x,y), p in zip(options,f)]
            for k in (0,1,2):
                scores = {}
                for y in itertools.product(range(3), repeat=3):
                    scores[y] = best_gain(f, rows, y, k)
                    assert scores[y] == explicit(f, rows, y, k)
                    checked += 1
                assert max(scores.values()) == best_gain(f, rows, switches=k)
                # Keep the middle target, withhold first and last.
                for mid in range(3):
                    values = [v for y,v in scores.items() if y[1]==mid]
                    assert min(values) == scores[other[0],mid,other[2]]
                    assert max(values) == scores[f[0],mid,f[2]]
    # A change of depth order can make a changing track exactly reproducible.
    assert best_gain([2,2], [[0,2,0,2], [2,0,0,2]]) == 0
    # Three changing preferences, identical depth order, one change is insufficient.
    assert best_gain([2,0,2], [[0,2]]*3, switches=1) == 2
    print(checked, "absolute-loss cases agree with path enumeration and extrema")


if __name__ == "__main__":
    test()

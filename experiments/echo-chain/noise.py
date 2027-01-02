"""One extraneous A mark after the original pass, repeat seeds only."""
from collections import Counter
import csv
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
sim = runpy.run_path(str(HERE.parent/'echo-dependence/simulate.py'))
LIMIT, SPACE = 2_000_000, 250_000


def calls(a, b):
    # Forbid open intervals around each difference. Inspect -LIMIT and
    # right endpoints, where constraints can disappear, before new starts.
    edges = sorted((x-y, i, ~j) for i, x in enumerate(a) for j, y in enumerate(b)
                   if abs(x-y) < LIMIT+SPACE)
    degree = Counter()
    left = right = 0
    deletion_call = True
    while True:
        t = -LIMIT if left == 0 else edges[left-1][0]+SPACE
        while right < len(edges) and edges[right][0] < t+SPACE:
            _, i, j = edges[right]
            degree[i] += 1
            degree[j] += 1
            right += 1
        while left < right and edges[left][0] <= t-SPACE:
            _, i, j = edges[left]
            degree[i] -= 1
            degree[j] -= 1
            left += 1
        if left == right:
            return False, False
        # A removable vertex must be one endpoint of the first conflict.
        _, i, j = edges[left]
        if max(degree[i], degree[j]) == right-left:
            deletion_call = False
        if edges[left][0]+SPACE > LIMIT:
            return True, deletion_call
        # Remove the next ending edge to advance to that boundary.
        degree[i] -= 1
        degree[j] -= 1
        left += 1


def trial(cell, start):
    passed = original = tested = robust = 0
    for seed in range(start, start+128):
        if not sim['run'](seed, cell)[3]:
            continue
        passed += 1
        labels, _ = sim['scene'](seed, *cell)
        groups = [list(labels[0][i]) for i in range(2)]
        base = calls(*groups)
        original += base[0]
        if cell[0] == 'exclusive':
            rng = Random(20000000+seed)
            groups[rng.randrange(2)].append(rng.randrange(60000000))
            result = calls(*groups)
            assert result[0] >= base[0] >= result[1]
        else:
            result = base
        tested += result[0]
        robust += result[1]

    def worst(n):
        k = min(n, 127) if cell[0] == 'exclusive' else max(n-1, 0)
        return f'{k/127:.6f}'

    return [*cell, 128, passed, original, tested, robust,
            f'{tested/passed:.6f}', f'{tested/128:.6f}', worst(tested), worst(robust)]


if __name__ == '__main__':
    rows = [trial(c, 102000) for c in sim['CELLS'] if c[0] in ('exclusive', 'two')]
    assert [sum(r[4] for r in rows if r[0] == k) for k in ('exclusive','two')] == [358,511]
    rows = [[102000,*r] for r in rows] + [[102128,*trial(c,102128)] for c in sim["CELLS"] if c[0] in ("exclusive","two")]
    with (HERE/'noise.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('start regime miss speed minutes passes original tested deletion tested_per_pass tested_per_minute worst_tested worst_deletion'.split())
        out.writerows(rows)

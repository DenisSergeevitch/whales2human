"""Post-score T-823. Compare candidate coverage at exactly matched list density."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import sys

import numpy as np


def pick(signal):
    # Reconstruct the same candidates by integer-scaled deviation.
    proposals = []
    for i in range(0, len(signal), 240):
        v = signal[i:i+240]
        amplitude = abs(len(v)*v-v.sum())
        j = int(amplitude.argmax())
        proposals.append((-amplitude[j]/len(v), i+j))
    chosen = []
    forbidden = np.zeros(len(signal), dtype=bool)
    for _, j in sorted(proposals):
        if not forbidden[j]:
            chosen.append(j)
            forbidden[max(0, j-120):j+121] = True
    return np.array(sorted(chosen))


def shifted(points, y, length):
    """Every nonzero circular displacement, actual distance measured without wrap."""
    left, right = max(y-120, 0), min(y+120, length-1)
    width = right-left+1
    hit = int(np.any(abs(points-y) <= 120))
    # Under shifts, each point sweeps an interval of 'width' acceptable positions.
    # Their union covers exactly the sum of the capped circular spacings.
    spaces = np.diff(np.r_[points, points[0]+length])
    total = int(np.minimum(spaces, width).sum())
    # Alternative direct count: mark every displacement yielding a hit.
    coverage = np.zeros(length, dtype=bool)
    for z in points:
        lo, hi = (left-z)%length, (right-z)%length
        if lo <= hi:
            coverage[lo:hi+1] = True
        else:
            coverage[:hi+1] = coverage[lo:] = True
    assert int(coverage.sum()) == total and coverage[0] == bool(hit)
    return hit, (total-hit)/(length-1)


def main(root, directory):
    here = Path(__file__).resolve()
    source = here.with_name("coda_823.py" if here.name.startswith("coda") else "main.py")
    base = run_path(str(source))
    days, counts = defaultdict(list), defaultdict(Counter)
    for day, name, x, rows in base["files"](root, directory):
        results = []
        for r, marks in rows.items():
            if len(marks) < 5:
                continue
            result = base["predict"](x, marks, Counter())
            if result is None:
                continue
            begin, end, gap, best, votes = result
            points = pick(x[begin:end+1])
            actual, matched = shifted(points, marks[2]-begin, end-begin+1)
            assert len(points) >= 2 and actual == votes[0]
            results.append((actual, matched, votes[1], len(points)))
        if len(results) >= 4:
            days[day].append(np.mean(results, axis=0))
            counts[day].update(files=1, rows=len(results), candidates=sum(v[-1] for v in results))
    for day, records in sorted(days.items()):
        scores = np.array(records)
        diff = scores[:, 0]-scores[:, 1]
        omit = [(diff.sum()-x)/(len(diff)-1) for x in diff]
        print(day, dict(counts[day]), "observed, same count, grid, mean count", *scores.mean(axis=0))
        print("gain over shifts", diff.mean(), "omit file", min(omit), max(omit),
              "passes extra .05", bool(diff.mean() >= .05))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)

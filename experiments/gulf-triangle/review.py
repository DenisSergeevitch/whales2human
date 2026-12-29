"""Local reference distributions after review. See README.md for scope and choices."""
import argparse
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

STEPS = (6, 5, 7)
WIDTH = 10_000


def grid(proposed, step, x, y, portion):
    """Centres in seconds that cover all original eligible blocks on X."""
    # The extreme blocks suffice because the Y extent is a single interval.
    first = (x[0] // run.BLOCK) * run.BLOCK
    end = (x[-1] // run.BLOCK + 1) * run.BLOCK
    start_y = max(y[0], portion[0] * run.US)
    end_y = min(y[-1], portion[1] * run.US)
    radius = 300 // step
    centres = {c + k * step for c in proposed for k in range(-radius, radius + 1)}
    low = end + run.BAND - end_y
    high = first - run.BAND - start_y
    return {c for c in centres if low <= c * run.US <= high}


def rates(hist, m, n):
    """Higher maximum and unique qualifying leader for m draws against n others."""
    # At each score choose the other n strictly below it. Of the remaining
    # centres choose m at or below it, excluding sets entirely below it.
    total = hist.total()
    ways = comb(total, n) * comb(total - n, m)
    lower = higher = unique = 0
    for score, count in sorted(hist.items()):
        if lower >= n:
            other = comb(lower, n)
            higher += other * (comb(lower + count - n, m) - comb(lower - n, m))
            if score >= 3:
                unique += other * count * comb(lower - n, m - 1)
        lower += count
    return higher / ways, unique / ways


def cluster(matches):
    """Count interval medians inside the densest closed 50 ms window."""
    by_bin = defaultdict(list)
    for block, lag in matches:
        by_bin[block // 30].append(lag)
    # Twice taking a median of integer microseconds gives quarter-microsecond units.
    values = sorted(round(median(v) * 4 * run.US) for v in by_bin.values())
    peak = max(bisect_right(values, v + 4 * 50_000) - i for i, v in enumerate(values))
    return len(values), peak, (values[-1] - values[0]) / (4 * run.US)


def local(x, y, proposed, centres, portion):
    steps = {step: grid(proposed, step, x, y, portion) for step in STEPS}
    pool = set.union(*steps.values())
    counts = {c: run.summarize(run.hits(x, y, c, WIDTH)).bins for c in sorted(pool)}
    p, s = len(proposed), len(centres - proposed)
    print("group sizes proposed/shifted", p, s)
    for step, candidates in steps.items():
        hist = Counter(counts[c] for c in candidates)
        far = [counts[c] for c in candidates if min(abs(c - d) for d in proposed) >= 100]
        print("step, N, at least 3, distant N/max", step, hist.total(),
              sum(n for v, n in hist.items() if v >= 3), len(far), max(far))
        print("  score:frequency", dict(sorted(hist.items())))
        print("  higher maximum / unique leader >=3, shifted then proposed (%)",
              *(f"{100*v:.3f}" for v in (*rates(hist, s, p), *rates(hist, p, s))))


def check(streams):
    for portion in (run.EARLY, run.LATE):
        print("portion", portion)
        for pair, (i, j) in zip(run.PAIRS, combinations(range(3), 2), strict=True):
            a, b = streams[i], streams[j]
            proposed = {o[j] - o[i] for o in run.ORIGINS.values()}
            centres = {c + shift for c in proposed for shift in run.SHIFTS}
            x, _ = run.eligible(a, b, portion, centres)
            lo, hi = (t * run.US for t in portion)
            left, right = [v[(v >= lo) & (v < hi)] for v in (a, b)]
            alternative, coverage = run.eligible(left, right, portion, centres)
            scores = {c: run.summarize(run.hits(alternative, right, c, WIDTH))
                      for c in sorted(centres)}
            print(pair, "portion endpoints: eligible, best proposal, best shift, leader",
                  coverage[2], max(scores[c].bins for c in proposed),
                  max(scores[c].bins for c in centres - proposed), run.winner(scores))
            if portion == run.EARLY:
                results = {c: run.hits(x, b, c, WIDTH) for c in sorted(centres)}
                top = run.winner({c: run.summarize(v) for c, v in results.items()})
                for c in sorted(proposed | ({top} if top is not None else set())):
                    print("  centre, intervals, within 50 ms, span s", c, *cluster(results[c]))
            local(x, b, proposed, centres, portion)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    check(run.read(parser.parse_args().table))

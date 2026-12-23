"""T-563. Sign of the next change in a three-gap span, in figure columns."""
import argparse
from bisect import bisect_right
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sparring_tempo import PLOTS, read


def change(x, j):
    return int(x[j] - 2*x[j-3] + x[j-6])


def classify(a, b, j, ms):
    def valid(x, left, right):
        gaps = np.diff(x[left:right+1]) * ms
        return left >= 0 and np.all((50 <= gaps) & (gaps <= 600))

    i = bisect_right(a, b[j] - 1 - 100/ms) - 1
    if not valid(b, j-6, j):
        return "B_history", ()
    if i < 0 or (b[j] - a[i] + 1)*ms > 600:
        return "A_age", ()
    if not valid(a, i-6, i):
        return "A_history", ()
    cue, own = change(a, i), change(b, j)
    history = (i+1, cue, own)
    if abs(own) <= 2:
        return "B_unclear", history
    if abs(cue) <= 2:
        return "A_unclear", history
    if j+3 >= len(b):
        return "no_third", history
    if not valid(b, j, j+3):
        return "target_gap", history
    target = change(b, j+3)
    return ("score" if abs(target) > 2 else "ambiguous"), (*history, target)


def summarize(rows):
    # Return counts. Each other cue position occurs once under nonzero rotations.
    n = len(rows)
    hits = reverse = disagree = 0
    for j, i, cue, own, y in rows:
        hits += cue*y > 0
        reverse += own*y < 0
        disagree += cue*own > 0
    rotated = float("nan") if n else 0
    if n > 1:
        rotated = (sum(c*y > 0 for _, _, c, _, _ in rows for *_, y in rows)
                   - hits) / (n-1)
    return np.array([n, hits, reverse, n-reverse, disagree, rotated])


def ordering(tracks, ms):
    """Post-score selection diagnostic. No partner requirements."""
    total = forced = reversed_count = 0
    expected = 0
    for b in tracks.values():
        for j in range(6, len(b)-3):
            gaps = np.diff(b[j-6:j+4])
            if min(gaps)*ms < 50 or max(gaps)*ms > 600:
                continue
            spans = gaps.reshape(3, 3).sum(axis=1)
            x, y, z = spans
            if min(abs(x-y), abs(y-z)) <= 2:
                continue
            choices = [(p-q)*(r-q) > 0 for p, q, r in permutations(spans)
                       if min(abs(p-q), abs(q-r)) > 2]
            total += 1
            reversed_count += int((x-y)*(z-y) > 0)
            expected += sum(choices)/len(choices)
            forced += all(choices)
    print("B only: N reversals expected forced", total, reversed_count, expected, forced,
          "all distinct beyond resolution", total-forced, reversed_count-forced, expected-forced)


def run(path, details):
    plots = read(path)
    for scene, tracks in plots.items():
        _, _, (x0, t0), (x1, t1), _ = PLOTS[scene]
        ms = 1000*(t1-t0)/(x1-x0)
        total = np.zeros(6)
        sparse = np.zeros(6)
        counts = Counter()
        uncertain_disagreements = 0
        forced = 0
        for name, other in (("Ali", "Daren"), ("Daren", "Ali")):
            rows, disjoint = [], []
            for j in range(len(tracks[name])):
                status, fields = classify(tracks[other], tracks[name], j, ms)
                if details:
                    print("stem", scene, name, j+1, status, *fields)
                counts[status] += 1
                if status == "ambiguous" and fields[1]*fields[2] > 0:
                    uncertain_disagreements += 1
                if status == "score":
                    # Outer spans too close to serve as an adjacent pair.
                    forced += abs(fields[2] + fields[3]) <= 2
                    row = (j+1, *fields)
                    rows.append(row)
                    if not disjoint or j+1 >= disjoint[-1][0]+3:
                        disjoint.append(row)
            print(scene, name, len(tracks[name]), "N hits reverse continue disagree rotation",
                  *summarize(rows), "A endpoints", len({r[1] for r in rows}))
            total += summarize(rows)
            sparse += summarize(disjoint)
        print(scene, dict(counts))
        print(scene, "total", *total, "disjoint", *sparse)
        print(scene, "forced among scored", forced)
        n, hits = total[:2]
        unknown = counts["ambiguous"]
        if n:
            print(scene, "accuracy", total[[1, 2, 3, 5]]/n,
                  "bounds", hits/(n+unknown), (hits+unknown)/(n+unknown))
            margin = hits - total[2]
            print("possible hit margin over reversal", margin-uncertain_disagreements,
                  margin+uncertain_disagreements, "of", n+unknown)
        ordering(tracks, ms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.paper, args.rows)

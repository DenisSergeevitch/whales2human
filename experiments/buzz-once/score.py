"""Audit repeated recipient minutes in T-2061. See plan.md."""
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from hashlib import file_digest, sha256
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "buzz-hunt-control/score.py"
if sha256(SOURCE.read_bytes()).hexdigest() != "43008733b3b99befd4067833e0da8c1ed7281e329635d772ff7fcdc6dbb68bf7":
    raise ValueError("Use #3156 score.py from 779d95d315")
audit = runpy.run_path(str(SOURCE))  # checks the parent


def read(path, groups):
    """Same input as #3156, now also keeping the Azores pair for forecasts."""
    rows = {tag: [] for tags in groups.values() for tag in tags}
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != audit["parent"]["SHA"]["clall.txt"]:
            raise ValueError("Check clall.txt against S429C")
        f.seek(0)
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name[1:-1].decode("ascii")
            if tag in rows:
                rows[tag].append((float(t), float(z)))
    return {tag: np.array(sorted(values)).T for tag, values in rows.items()}


@dataclass(frozen=True, order=True)
class Case:
    time: float
    sender: str
    number: int
    hunt: int
    value: float
    ambiguous: bool


def cases(data, date, a, b, delta=0, show=True):
    x, y, p = audit["build"](data, date, a, b, delta)
    t = p.g
    groups = audit["strata"](x, y, t)[2]
    starts = y.buzz[:, 0]
    recent = np.searchsorted(starts, t) > np.searchsorted(starts, t - 60)
    keys = [(*key, (g-key[1]) // 300, flag)
            for key, g, flag in zip(groups, t, recent, strict=True)]
    residual = audit["center"](p.s, keys)
    ids = np.searchsorted(y.start, y.hunt(t)) + 1
    # Recover the sender onset attached to each retained case, including ties.
    at = np.searchsorted(t, x.buzz[:, 1]+5).clip(max=len(t)-1)
    age = t[at] - (x.buzz[:, 1]+5)
    hit = (age >= 0) & (age < 5)
    np.testing.assert_array_equal(at[hit], p.at)
    if show:
        print(a, "->", b, "ticks", len(t), "A runs", len(x.buzz))
        audit["exclusions"](x, y, t[p.at])
    return [Case(t[i], a[-1], j, int(ids[i]), residual[i], np.any(abs(starts-u) <= 3))
            for j, (i, u) in enumerate(zip(p.at, x.buzz[hit, 0], strict=True), 1)]


def optimum(rows, sign):
    """First maximize count, then signed total. Backtrack one witness."""
    times = [r.time for r in rows]
    best = [(0, 0.)]
    previous = []
    for i, row in enumerate(rows):
        j = bisect_right(times, row.time - 60, 0, i)
        n, total = best[j]
        take = n+1, total+sign*row.value
        previous.append(j if take > best[-1] else None)
        best.append(max(take, best[-1]))
    chosen = []
    i = len(rows)
    while i:
        j = previous[i-1]
        if j is None:
            i -= 1
        else:
            chosen.append(rows[i-1])
            i = j
    return chosen[::-1]


def mean(rows):
    return sum(r.value for r in rows) / len(rows)


def labels(rows):
    return " ".join(f"{r.sender}{r.number}" for r in rows) or "-"


def summarize(name, rows, details=False):
    rows = sorted(rows)
    early = []
    for r in rows:
        if not early or r.time >= early[-1].time + 60:
            early.append(r)
    lo, hi = (optimum(rows, s) for s in (-1, 1))
    if not len(lo) == len(hi) == len(early):
        raise ValueError("Inconsistent schedule sizes")
    print(f"{name} n={len(rows)} all={mean(rows):+.5f} max_n={len(lo)} "
          f"range=[{mean(lo):+.5f},{mean(hi):+.5f}] early={mean(early):+.5f} "
          f"near_starts={sum(r.ambiguous for r in rows)}")
    if details:
        print("  early misses", labels([r for r in early if r.value <= 0]))
        if name == "140b>a":
            for key, schedule in [("min", lo), ("max", hi)]:
                print(" ", key, labels(schedule))
            print("  contrast by case in metres", " ".join(f"{r.value:+.3f}" for r in rows))
        counts = Counter(r.hunt for r in rows)
        print("  omitted hunt:n:remaining max_n:min:max", end="")
        for h in sorted(counts):
            keep = [r for r in rows if r.hunt != h]
            if keep:
                lower, upper = (optimum(keep, s) for s in (-1, 1))
                print(f" {h}:{counts[h]}:{len(lower)}:{mean(lower):+.5f}:{mean(upper):+.5f}", end="")
        print()


def main(path):
    dates = [*audit["DATES"], "2021-08-03 Azores"]
    groups = {d: audit["parent"]["NEAR"][d] for d in dates}
    data = read(path, groups)
    print("S429C marks", *(f"{tag}={len(t)}" for tag, (t, _) in data.items()))
    runs = {a[-4:]+">"+b[-1]: cases(data, d, a, b)
            for d in audit["DATES"] for a, b in permutations(groups[d], 2)}
    if list(map(len, runs.values())) != audit["EXPECTED"]:
        raise ValueError("Reconcile counts with #3156 before proceeding")
    for name, rows in runs.items():
        summarize(name, rows, True)
    summarize("253bc>a", runs["253b>a"] + runs["253c>a"], True)
    primary = runs["140b>a"]
    print(f"Primary half threshold {mean(primary)/2:+.5f}")
    summarize("140b>a excluding near starts", [r for r in primary if not r.ambiguous])
    for delta in (-20, 20):
        rows = cases(data, audit["DATES"][1], "sw18_140b", "sw18_140a", delta, False)
        summarize(f"140b>a A{delta:+d}s", rows)
    runpy.run_path(str(HERE / "forecast.py"))["forecast"](data, groups)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

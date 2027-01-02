"""T-1362 sensitivity to the physical time mask and reuse of B starts."""
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-together"))
from hunt_together import NEAR, cs  # T-1351 clocks, T-1229 matching

GULF = "sw02_254"


def read(path):
    tags = {t: {} for groups in NEAR.values() for g in groups for t in g}
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != cs.SHA256:
            raise ValueError("expected pinned S429C clall.txt")
    with open(path) as f:
        next(f)
        for line in f:
            _, s, tag, z = line.split()
            tag = tag.strip('"')
            if tag in tags:
                tags[tag].setdefault(float(s), float(z) if z != "NA" else np.nan)
    return {t: np.array(sorted(rows.items())).T for t, rows in tags.items()}


def view(data, day, group, offsets, original):
    lists, starts = {}, {}
    for tag, shift in offsets.items():
        s, z = data[tag]
        lo, hi = cs.SPAN.get((day, group, tag), (0, np.inf))
        keep = (s >= lo) & (s <= hi)
        if day == GULF:
            keep &= s + original[tag] >= cs.QUIET[day]
        t = s[keep] + shift
        lists[tag] = t
        idx = np.flatnonzero(np.diff(t, prepend=-np.inf) > 300)
        idx = idx[np.searchsorted(t, t[idx] + 60) - idx >= 10]
        starts[tag] = list(zip(t[idx], [tag] * len(idx), s[keep][idx], z[keep][idx]))
    return lists, starts


def flagged(lists, starts):
    flags = set()
    for tag, rows in starts.items():
        for other in lists.keys() - {tag}:
            marks = cs.shared(lists[tag], lists[other])
            for t, _, s, _ in rows:
                if np.any(abs(marks - t) < 60):
                    flags.add((tag, s))
    return flags


def links(lists, starts, show=False):
    possible = []
    for a, b in combinations(lists, 2):
        first = max(lists[a][0], lists[b][0])
        events = sorted(starts[a] + starts[b])
        used = set()
        early = missing = hits = 0
        excluded = [0] * 5
        for (t, x, u, _), (r, y, v, depth) in zip(events, events[1:]):
            checks = (x == y, r - t > 600, (x, u) in used, t - 300 < first)
            if any(checks):
                excluded[checks.index(True)] += 1
                continue
            i, j = np.searchsorted(lists[y], [t - 300, t - 3])
            if i != j:
                excluded[4] += 1
                continue
            used.update([(x, u), (y, v)])
            if not np.isfinite(depth):
                missing += 1
            elif r - t < depth / 2:
                early += 1
            else:
                hits += 1
                possible.append((y, v))
        if show:
            print(a + "/" + b[-1], len(events), *excluded, early, hits, missing)
    return possible


def summary(x):
    real, null = x[0], x[1:]
    lo, hi = np.quantile(null, [.025, .975])
    tail = np.count_nonzero(null >= real)
    return f"{real:2} {null.mean():6.3f} [{lo:g},{hi:g}] {tail:3} {(tail + 1)/1000:.3f}"


def main(path):
    data = read(path)
    rng = np.random.default_rng(20261222)
    results = np.zeros((1000, len(NEAR), 5), dtype=int)
    physical = {}
    print("pair train_starts same_tag too_far used edge prior_B early possible missing")
    admitted = np.zeros(2, dtype=int)
    for rep, counts in enumerate(results):
        for d, (day, groups) in enumerate(NEAR.items()):
            for n, g in enumerate(groups):
                moved = {t: o + (rng.choice([-1, 1]) * rng.uniform(1200, 5400)
                                 if rep and k else 0) for k, (t, o) in enumerate(g.items())}
                fixed = view(data, day, n, moved, g)
                if not rep:
                    physical[day, n] = flagged(*fixed)
                hits = links(*fixed, show=not rep)
                old = hits
                if day == GULF:
                    old = links(*view(data, day, n, moved, moved))
                    for k, boundary in enumerate([55200, 51600]):
                        admitted[k] += any(np.any((data[t][0] + moved[t] >= 55200)
                                                  & (data[t][0] + g[t] < boundary)) for t in g)
                # The two spans of 078c are disjoint, so group counts add.
                counts[d] += [len(old), len(set(old)), len(hits), len(set(hits)),
                              len(set(hits) - physical[day, n])]
    print("draws admitting marks before 15:20 and 14:20", *admitted)
    labels = ["old links", "old distinct", "fixed links", "fixed distinct", "fixed screened"]
    print("observed/shift mean by date:", ", ".join(labels))
    total = results.sum(axis=1)
    for day, rows in zip(NEAR, results.transpose(1, 0, 2)):
        print(day, *(f"{x[0]}/{x[1:].mean():.3f}" for x in rows.T))
    print("observed mean [central 95%] >=observed upper_rank")
    for name, x in zip(labels, total.T):
        print(name, summary(x))
    print("draws changing link count and distinct count with fixed cutoff",
          *np.count_nonzero(total[1:, :2] != total[1:, 2:4], axis=0))
    print("fixed distinct without date")
    for day, rows in zip(NEAR, results.transpose(1, 0, 2)):
        print(day, summary(total[:, 3] - rows[:, 3]))


if __name__ == "__main__":
    main(sys.argv[1])

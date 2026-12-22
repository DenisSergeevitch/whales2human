"""T-248 follow-ups. See hidden-turns-checks.md for what was already known."""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hidden_turns import bets, bounds, losses, occupancy, parent, verify


def gain(rows, hidden):
    a, b = losses(rows, hidden)
    return a-b


def choices(chain):
    # A path with odd edge count has one perfect matching. Otherwise
    # exactly one even-indexed vertex must remain unused (zero based).
    n = len(chain)
    if n % 2:
        return [chain[::2]]
    return [chain[:j:2]+chain[j+1::2] for j in range(0, n+1, 2)]


def disjoint(rows, hidden):
    chains = []
    for r in rows:
        if not chains or chains[-1][-1].i+1 != r.i:
            chains.append([])
        chains[-1].append(r)
    single = {c[0].i for c in chains if len(c) == 1}
    print("chains, even length, singletons", len(chains),
          sum(len(c) % 2 == 0 for c in chains), len(single))
    options = [choices(c) for c in chains]
    print("maximum selections", math.prod(map(len, options)))
    for target, changes in [("pooled", set()), ("local", hidden)]:
        # Each chain belongs to one date and contributes a fixed number
        # of pairs, so optimizing that chain separately is exact.
        def value(part):
            return gain(part, changes)

        for label, pick in [("first", lambda v: v[-1]), ("last", lambda v: v[0]),
                            ("min", lambda v: min(v, key=value)),
                            ("max", lambda v: max(v, key=value))]:
            selected = [r for v in options for r in pick(v)]
            assert len({i for r in selected for i in (r.i, r.i+1)}) == 2*len(selected)
            rest = [r for r in selected if r.i not in single]
            days = sorted({r.day for r in selected})
            omit = [value([r for r in selected if r.day != d]) for d in days]
            print(target, label, len(selected), "gain", f"{float(value(selected)):+.9f}",
                  "omit singletons", len(rest), f"{float(value(rest)):+.9f}",
                  "omit date range", *(f"{float(x):+.9f}" for x in (min(omit), max(omit))))


def overlaps(indices, calls):
    for j, i in enumerate(indices):
        for k in indices[j+1:]:
            if calls[k].t > calls[i].end:
                break
            yield i, k


def swaps(rows, calls, groups, peaks, role, hidden, weights):
    # Evaluate changes on the few incident A-to-A edges only.
    best, counts = [], Counter()
    for indices in groups:
        ids = [i for i in indices if i in role and not calls[i].b]
        if not ids or calls[ids[0]].rec == "sw119b001_1020":
            continue
        neighbors = defaultdict(set)
        for i, j in overlaps(ids, calls):
            assert role[i] != role[j]
            neighbors[i].add(j)
            neighbors[j].add(i)
        record = []
        for i, j in combinations(ids, 2):
            if role[i] == role[j]:
                continue
            counts["different"] += 1
            if any(role[k] == role[j] for k in neighbors[i]-{j}) or any(
                    role[k] == role[i] for k in neighbors[j]-{i}):
                continue
            counts["allowed"] += 1
            edges = {k for k in (i-1, i, j-1, j) if k in weights}
            role[i], role[j] = role[j], role[i]
            after = {k for k in edges if role[k] != role[k+1]}
            role[i], role[j] = role[j], role[i]
            before = edges & hidden
            if len(before) == len(after):
                counts["fixed count"] += 1
                delta = sum(weights[k] for k in after) - sum(weights[k] for k in before)
                if delta > 0:
                    record.append((delta, i, j))
        if record:
            best.append(max(record, key=lambda v: v[0]))
    print("swap candidates", dict(counts), "improvable records", len(best))
    current = gain(rows, hidden)
    for step, (delta, i, j) in enumerate(sorted(best, reverse=True), 1):
        role[i], role[j] = role[j], role[i]
        changed = {r.i for r in rows if r.pooled and role[r.i] != role[r.i+1]}
        assert Counter(calls[k].rec for k in changed) == Counter(calls[k].rec for k in hidden)
        assert gain(rows, changed) == current + delta
        current += delta
        print("swap", step, calls[i].rec, calls[i].row, calls[j].row, f"{float(current):+.10f}")
        if current > 0:
            verify("reconstructed switches", rows, calls, groups, peaks, changed)
            break


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    calls, cases, groups = parent.windows(parent.tagged(root))
    rows = list(bets(calls, cases))
    peaks, conflicts = occupancy(calls, groups)
    print("B overlap and first triple of A per recording")
    for group in groups:
        a = [i for i in group if not calls[i].b]
        for i, j in overlaps([i for i in group if calls[i].b], calls):
            print("B", calls[i].rec, calls[i].row, calls[j].row)
        for i in a:
            live = [calls[j].row for j in a if calls[j].t <= calls[i].t <= calls[j].end]
            if len(live) >= 3:
                print("A", calls[i].rec, live)
                break
    for cap in (None, 2):
        omit = conflicts | {key for key, n in peaks.items() if cap and n > cap}
        kept = [r for r in rows if (r.day, r.rec) not in omit]
        clean = [g for g in groups if g and (calls[g[0]].day, calls[g[0]].rec) not in omit]
        for endpoint in [set(), {r.i for r in kept if r.pooled}]:
            verify(f"B-clean two={bool(cap)}", kept, calls, clean, peaks, endpoint, bool(cap))

    s01 = [r for r in rows if r.day in parent.DEV.values()]
    with parent.checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        raw = dict(enumerate(csv.DictReader(f), 2))
    with parent.checked(root, parent.EXTRA).open(newline="") as f:
        check = next(r for i, r in enumerate(csv.DictReader(f), 2) if i == 3608)
    for r in (raw[3514], check):
        print("span check", *(r[k] for k in ("REC", "TsTo", "nClicks", "Duration",
                                             "ICI1", "ICI2", "ICI3", "ICI4", "ICI5")))
    role = {i: int(raw[c.row]["Whale"]) for i, c in enumerate(calls)
            if c.day in parent.DEV.values() and not c.blocked}
    for g in groups:
        for i, j in overlaps([k for k in g if k in role], calls):
            if role[i] == role[j]:
                print("same local number overlaps", calls[i].rec, calls[i].row, calls[j].row)
    print("recordings with more local A numbers than K+1",
          sum(len({role[i] for i in g if not calls[i].b}) >
              peaks.get((calls[g[0]].day, calls[g[0]].rec), 0)+1
              for g in groups if g and g[0] in role))
    hidden = {r.i for r in s01 if r.pooled and role[r.i] != role[r.i+1]}
    for d in sorted({r.day for r in s01}):
        daily = [r for r in s01 if r.day == d]
        print(d, "local changes in AA", sum(r.i in hidden for r in daily),
              "gain and omit-day gain", f"{float(gain(daily, hidden)):+.9f}",
              f"{float(gain([r for r in s01 if r.day != d], hidden)):+.9f}")
    omit = [r for r in s01 if r.rec != "sw119b001_1020"]
    print("omit 3514 recording", len(omit), f"{float(gain(omit, hidden)):+.9f}")
    disjoint(s01, hidden)
    swaps(s01, calls, groups, peaks, role, hidden, bounds("S01", s01)[0])


if __name__ == "__main__":
    main()

"""T-742. Two devices on each wearer, with an unknown number of starts."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
STEP = 600  # tenths of a second


def series(m, tag):
    sub = m[m.ind == "sw19_"+tag].sort_values("datetime")
    raw = sub.datetime.to_numpy(float)*10
    starts = np.rint(raw).astype(np.int64)
    marks = sub.BUZZ_pres.to_numpy(float, na_value=np.nan)
    if not (np.all(abs(raw-starts)<.001) and np.all(np.diff(starts)==STEP)
            and np.isin(marks[np.isfinite(marks)], [0, 1]).all()):
        raise ValueError("Unexpected time or mark")
    return starts, marks


def intervals(m, pair):
    grids = [series(m, pair+k) for k in "ab"]
    first = max(t[0] for t, _ in grids)
    stop = min(t[-1] for t, _ in grids)+STEP
    bins = []
    for tag, (times, marks) in zip("ab", grids):
        for j, (t, y) in enumerate(zip(times, marks)):
            if first <= t and t+STEP <= stop:
                bins.append((int(t), int(t+STEP), tag, j, int(y) if np.isfinite(y) else None))
    return bins


def solve(bins, repair):
    """Occupy elementary intervals with zero or one event.

    Every retained bin consists of at most two intervals. When a bin
    closes, its count depends only on the latest two occupancies.
    Minimise cost, then event count. Store predecessors for a witness.
    """
    times = sorted({t for left, right, *_ in bins for t in (left, right)})
    ends = defaultdict(list)
    for left, right, tag, row, y in bins:
        if y is not None:
            ends[right].append((left, y))
    costs = {0: (0, 0)}
    path = []
    for i, right in enumerate(times[1:], 1):
        next_cost, parent = {}, {}
        for last, (cost, number) in costs.items():
            for bit in (0, 1):
                new = cost
                for left, y in ends[right]:
                    n = bit
                    if times[i-1] != left:
                        assert i >= 2 and times[i-2] == left
                        n += last
                    if repair:
                        if n > 1:
                            break
                        new += n != y
                    else:
                        if bool(n) != bool(y):
                            break
                        new += n > 1
                else:
                    option = (new, number+bit)
                    if bit not in next_cost or option < next_cost[bit]:
                        next_cost[bit] = option
                        parent[bit] = last
        costs = next_cost
        path.append(parent)
    if not costs:
        return None
    end = min(costs, key=costs.get)
    value, total = costs[end]
    bits = []
    for parent in reversed(path):
        bits.append(end)
        end = parent[end]
    cumulative = dict(zip(times, np.cumsum([0]+bits[::-1])))
    changes = []
    for l, r, tag, j, y in bins:
        if y is None:
            continue
        n = int(cumulative[r]-cumulative[l])
        if repair:
            assert n in (0, 1)
        else:
            assert bool(n) == bool(y)
        if n != y:
            changes.append((tag, j+1, y, n))
    assert len(changes) == value and sum(bits) == total
    return value, total, changes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rdata", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    if sha256(args.rdata.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W")
    m = rdata.read_rda(args.rdata)["mtab"]
    for pair in ("248", "250"):
        bins = intervals(m, pair)
        print(pair, "per tag: bins, known, positives")
        for tag in "ab":
            labels = [y for _, _, k, _, y in bins if k == tag]
            print(tag, len(labels), sum(v is not None for v in labels), labels.count(1))
        for repair in (False, True):
            result = solve(bins, repair)
            if result is None:
                print("infeasible even without a cap, unresolved")
                break
            value, total, changes = result
            print("flips" if repair else "overloaded", value, "events in witness", total,
                  "directions", dict(Counter((y, n) for _, _, y, n in changes)))
            if repair:
                edits = {(k, j): n for k, j, _, n in changes}
                edited = [(l, r, k, j, edits.get((k, j+1), y)) for l, r, k, j, y in bins]
                assert solve(edited, False)[0] == 0
            if args.details:
                print("tag, one-based bin from deployment start, flag, constructed count")
                for record in changes:
                    print(*record)


if __name__ == "__main__":
    main()

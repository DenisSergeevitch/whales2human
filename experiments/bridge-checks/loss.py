"""T-5016. Shortest first and a check of @vivogf's one-gap argument."""
from itertools import combinations, pairwise, product, accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from proof import ALL, DAY, intervals, panels, fmt, optimum


def local(data, K, attack):
    """If two close checks are lost, move the allowance to rank 2 instead."""
    import roster, solve
    units = solve.Panel(data, "rejoin").unit
    chains = {}
    left = 1
    for pieces in roster.chains(data[DAY]):
        if len(pieces) > 1:
            idx = tuple(range(left, left+len(pieces)-1))
            chains[idx] = pieces
            left += len(idx)
    assert left == 33 and (2,) in chains
    count = 0
    for pair in attack:
        relevant, = [r for r in chains if pair <= set(r)]
        other = sorted(set(relevant) - pair - {20})

        def curve(available):
            row = [0]
            for ranks in ((2,), relevant):
                groups = [chains[ranks][0]]
                for j, block in zip(ranks, chains[ranks][1:]):
                    if j in available:
                        groups.append(block)
                    else:
                        part = solve.Chain(groups, "rejoin", 0, K, units)
                        row = solve.cross(row, part.row, K)
                        groups = [block]
                part = solve.Chain(groups, "rejoin", 0, K, units)
                row = solve.cross(row, part.row, K)
            row.extend([row[-1]]*(K+1-len(row)))
            return list(accumulate(row, min))

        for flags in product([0, 1], repeat=len(other)):
            keep = {i for i, b in zip(other, flags) if b}
            # Both 2 and 20 are checked, by the first witness in proof.py.
            solo, joint = curve(keep | {2}), curve(keep | pair)
            assert len(solo) == len(joint) == K+1
            assert all(a <= b for a, b in zip(solo, joint))
            count += K+1
    return count


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tables = list(panels(*sys.argv[1:]))
    W = intervals(tables[0])
    assert all(intervals(data) == W for data in tables)
    width = {i: right-left for i, (left, right) in W.items()}
    order = sorted(ALL, key=lambda i: (width[i], i))
    print("shortest first", *order)
    for loss, need in [(0, 23), (1, 29)]:
        for n in (need-1, need):
            chosen = set(order[:n])
            print("losses", loss, "number", n, "s", f"{float(sum(width[i] for i in chosen)):.4f}")
            for d, k in zip(tables, (306, 303, 303)):
                h, removed = min((optimum(d, k, chosen-set(r), W), r)
                                 for r in combinations(sorted(chosen), loss))
                print(k, "minimum H", fmt(h), "lost", removed)
                assert (h > 0) == (n == need)

    spans = sorted((W[j][0]-W[i][1], i, j) for i, j in combinations(range(1, 33), 2))
    assert spans[0][0] > 0
    small = [{i, j} for t, i, j in spans if t <= 10]
    assert all(abs(i-j) == 1 for i, j in small)  # no triple
    for t, i, j in spans:
        if t <= 10:
            print("within ten seconds", i, j, f"{float(t):.4f}")
    print("local comparisons", *(local(d, k, small) for d, k in zip(tables, (306,303,303))))
    for checks in [{2,5,8,9,11,13,18,20,21,24}, {2,8,9,11,13,16,18,20,21,24,30}]:
        t, i, j = min(x for x in spans if set(x[1:]) <= checks)
        assert (i, j) == (8, 9)
        print("closest in", len(checks), "checks", i, j, "span", f"{float(t):.4f}")
    for d, k in zip(tables, (306, 303, 303)):
        h, used = optimum(d, k, ALL-{8, 9}, W, True)
        assert used == {8, 9} and h < 0
        print("all except 8 and 9", k, fmt(h))


if __name__ == "__main__":
    main()

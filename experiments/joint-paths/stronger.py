"""Extra valid inequalities for cells that share an endpoint."""


def alternatives(cells, cons, a, b, radius, paths=3):
    # Cells are in increasing u order. With one endpoint fixed, both
    # transformed coordinates are nondecreasing in this order.
    n = len(cells)
    tree = [[] for _ in cells]
    for rhs, add, sub in cons:
        if rhs == 0:
            tree[add[0]].append(sub[0])
    grouping = [[] for _ in range(len(a)+len(b))]
    for k, (i,j) in enumerate(cells):
        grouping[i].append(k)
        grouping[j+len(a)].append(k)
    extra = []
    for group in grouping:
        for lo, hi in zip(group, group[1:]):
            i, j = cells[lo]
            p, q = cells[hi]
            if abs(a[i]-a[p])+abs(b[j]-b[q]) <= radius:
                # Every strict predecessor of lo also precedes hi.
                # Every strict successor of hi also succeeds lo.
                # At most one of lo and hi can be selected.
                idx = [lo, hi, n+lo]
                extra.append((paths, idx, []))
                extra.extend((0, idx, [k]) for k in tree[hi])
    return extra

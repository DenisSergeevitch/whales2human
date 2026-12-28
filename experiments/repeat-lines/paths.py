"""Minimum interrupted returns on non-overlapping paths. Integer costs."""
from itertools import product


def graph(rows, allowance=None):
    """Each row is (start, end, count). None requires strict separation."""
    arcs = []
    for i, (_, end, count) in enumerate(rows):
        edges = {}
        different = False
        for j in range(i+1, len(rows)):
            start, _, other = rows[j]
            assert rows[j-1][0] < start
            fits = end < start if allowance is None else end <= start + allowance
            if fits:
                edges[j] = int(other == count and different)
            different |= other != count
        arcs.append(edges)
    return arcs


def cover_size(edges, avoid):
    """Maximum cardinality by alternating paths. Verify by a vertex cover."""
    n = len(edges)
    mate = {}
    def augment(i):
        for j, fee in edges[i].items():
            if j in seen or (avoid and fee):
                continue
            seen.add(j)
            if j not in mate or augment(mate[j]):
                mate[j] = i
                return True
        return False
    for start in range(n):
        seen = set()
        augment(start)

    # Unvisited left and reachable right form a cover as large as the matching.
    left, right = set(range(n))-set(mate.values()), set()
    stack = list(left)
    while stack:
        i = stack.pop()
        for j, fee in edges[i].items():
            if j in right or (avoid and fee):
                continue
            right.add(j)
            if mate[j] not in left:
                left.add(mate[j])
                stack.append(mate[j])
    assert n-len(left)+len(right) == len(mate)
    assert all(i not in left or j in right or (avoid and fee)
               for i,a in enumerate(edges) for j, fee in a.items())
    return n-len(mate)


def assignment(cost):
    """Square Hungarian algorithm with an exact optimality certificate."""
    n = len(cost)
    u, v = [0]*(n+1), [0]*(n+1)
    match = [0]*(n+1)
    for root in range(1,n+1):
        match[0] = root
        prev = [0]*(n+1)
        visited = set()
        slack = [n*n+n+1]*(n+1)
        j = 0
        while match[j]:
            visited.add(j)
            i = match[j]
            delta, next_col = n*n+n+1, None
            for h, c in enumerate(cost[i-1],1):
                if h in visited:
                    continue
                gap = c-u[i]-v[h]
                if gap < slack[h]:
                    prev[h] = j
                    slack[h] = gap
                if slack[h] < delta:
                    delta, next_col = slack[h], h
            assert delta >= 0
            for h in range(n+1):
                if h in visited:
                    u[match[h]] += delta
                    v[h] -= delta
                else:
                    slack[h] -= delta
            j = next_col
        while j:
            match[j] = match[prev[j]]
            j = prev[j]

    # A verifier needs only these inequalities and the returned pairs.
    pairs = [(i-1,j) for j,i in enumerate(match[1:])]
    assert sorted(match[1:]) == list(range(1,n+1))
    assert all(u[i+1]+v[j+1] <= c for i,row in enumerate(cost) for j,c in enumerate(row))
    assert sum(cost[i][j] for i,j in pairs) == sum(u[1:])+sum(v[1:])
    return pairs


def optimum(edges, k):
    """Find the cost and a witness with exactly k nonempty paths."""
    n = len(edges)
    bad = n+1
    matrix = [[row.get(j,bad) for j in range(n)]+[0]*k for row in edges]
    matrix += [[0]*n+[bad]*k for _ in range(k)]
    pairs = assignment(matrix)
    assert all(matrix[i][j] < bad for i,j in pairs)
    follow = {i:j for i,j in pairs if i < n and j < n}
    paths = []
    for first in sorted(set(range(n))-set(follow.values())):
        line = [first]
        while line[-1] in follow:
            line.append(follow[line[-1]])
        paths.append(line)
    assert len(paths) == k and sorted(sum(paths, [])) == list(range(n))
    return sum(edges[i][j] for i,j in follow.items()), paths


def solve(rows, allowance=None):
    g = graph(rows, allowance)
    k = cover_size(g, avoid=False)
    j = cover_size(g, avoid=True)
    # The greedy count agrees with maximum simultaneous occupancy.
    peak = max(sum(end >= t if allowance is None else end > t + allowance
                   for _,end,_ in rows[:i+1]) for i,(t,_,_) in enumerate(rows))
    assert k == peak
    out = [k,j]
    for budget in (k, min(k+1, len(rows))):
        if j <= budget:
            out.append(0)
        else:
            cost, paths = optimum(g,budget)
            assert cost >= j-budget
            out.append(cost)
    return tuple(out)


def brute(rows):
    """Enumerate unlabeled assignments directly, without building a graph."""
    best = {}
    def visit(i, tails, cost):
        if i == len(rows):
            best[len(tails)] = min(best.get(len(tails), len(rows)), cost)
            return
        visit(i+1, tails+[i], cost)
        for slot, last in enumerate(tails):
            if rows[last][1] < rows[i][0]:
                counts = [r[2] for r in rows[last:i+1]]
                charge = counts[0] == counts[-1] and len(set(counts)) > 1
                visit(i+1, tails[:slot]+[i]+tails[slot+1:], cost+charge)
    visit(0,[],0)
    k = min(best)
    return k, min(j for j in best if best[j] == 0), best[k], best.get(k+1,0)


def tests():
    cases = 0
    for n in range(1,7):
        for symbols in product(range(4), repeat=n):
            rows = [(2*i, 2*i+1+2*(s//2), s%2) for i,s in enumerate(symbols)]
            assert solve(rows) == brute(rows)
            cases += 1
    print(cases, "synthetic blocks matched direct enumeration")
    for r in range(1,13):
        rows = []
        for i in range(r):
            t = 10*i
            rows.extend([(t,t+3,5),(t+1,t+4,5)])
            if i+1 < r:
                rows.append((t+6,t+7,6))
        assert solve(rows) == (2,r+1,r-1,max(0,r-2))
    print("overlapping pairs: K=2 J=r+1 R(K)=r-1 for r=1..12")
    for n in range(3,27):
        rows = [(2*i,2*i+3,i%2) for i in range(n)]
        assert solve(rows) == (2,3,n-2,0)
    print("alternating chain: K=2 J=3 R(K)=n-2 for n=3..26")


if __name__ == "__main__":
    tests()

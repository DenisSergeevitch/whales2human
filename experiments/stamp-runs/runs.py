"""Sharp count of changes between ordered starts on anonymous lines."""
from collections import Counter, defaultdict
from itertools import combinations
from math import inf
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import read, thin, replay, UNIT


def blocks(rows, width, shrink):
    # All releases shifted equally, so we can use the recorded seconds.
    current, bound = [], -1
    for x in rows:
        r, p = x.sec*UNIT, x.span(shrink)
        if r >= bound and current:
            yield current
            current = []
        current.append((r, p))
        bound = max(bound, r + width + p)
    if current:
        yield current


def add(states, key, path):
    if any(all(a <= b for a,b in zip(k,key)) for k in states):
        return
    for k in list(states):
        if all(a <= b for a,b in zip(key,k)):
            del states[k]
    states[key] = path


def witness(jobs, width, path, state):
    d, c, start, end = state
    assert d == len(jobs)-len(path) and c == sum(z for _,_,z in path)
    assert len(set(i for i,_,_ in path)) == len(path)
    last = close = -1
    for i, t, change in path:
        r, p = jobs[i]
        assert r <= t < r+width and t >= last
        if change:
            assert last >= 0
        else:
            assert t >= close
        last, close = t, t+p
    assert last == start and close == end


def frontier(jobs, width):
    n = len(jobs)
    if n == 1:
        return [0]
    todo = {(1 << n)-1: {(0,0,-1,-1): ()}}
    for _ in range(n):
        layer = defaultdict(dict)
        for mask, states in todo.items():
            first = mask & -mask
            limit = jobs[first.bit_length()-1][0] + width
            bits = mask
            while bits:
                bit = bits & -bits
                bits ^= bit
                i = bit.bit_length()-1
                r, p = jobs[i]
                if r >= limit:
                    break
                dest = layer[mask ^ bit]
                for (d,c,s,e), path in states.items():
                    if bit == first:
                        add(dest, (d+1,c,s,e), path)
                    a, b = max(s,r), max(e,r)
                    if b < r+width:
                        add(dest, (d,c,b,b+p), path+((i,b,0),))
                    if a < min(b,r+width):
                        add(dest, (d,c+1,a,a+p), path+((i,a,1),))
        todo = layer
    costs = [inf]*(n+1)
    for state, path in todo[0].items():
        witness(jobs, width, path, state)
        d,c,_,_ = state
        costs[d] = min(costs[d], c)
    ans = []
    for c in costs:
        ans.append(min(c, ans[-1] if ans else inf))
        if ans[-1] == 0:
            return ans
    raise AssertionError("Empty schedule always feasible")


def independent_pairs(jobs, width):
    # A pair fits on one line if either order can put its second start in time.
    return all(a+p < b+width or b+q < a+width
               for (a,p),(b,q) in combinations(jobs, 2))


def menus(dates,complete,parent):
    for name, table, restrict, decimal, both, adverse in [
        ('main', dates, False, False, False, False),
        ('complete', dates, True, False, False, False),
        ('decimal', dates, False, True, False, False),
        ('remove both', dates, False, False, True, False),
        ('joint', dates, True, False, True, True),
        ('parent', parent, False, False, False, False),
    ]:
        groups = {d: thin(v,decimal,both) for d,v in table.items()
                  if not restrict or d in complete}
        yield (name, groups, UNIT+100_000_000 if adverse else UNIT,
               12_500_000 if adverse else 0)


def combine(costs, extra):
    ans = [inf]*(len(costs)+len(extra)-1)
    for i,u in enumerate(costs):
        for j,v in enumerate(extra):
            ans[i+j] = min(ans[i+j],u+v)
    return ans


def panel(name, groups, width, shrink):
    n = sum(len(v) for v in groups.values())
    sizes, hard, totals, examples = Counter(), Counter(), Counter(), Counter()
    curves = Counter()
    for day, rows in groups.items():
        for jobs in blocks(rows,width,shrink):
            curve = frontier(jobs,width)
            sizes[len(jobs)] += 1
            totals[day] += curve[0]
            if len(curve) > 1:
                curves[tuple(curve)] += 1
                if independent_pairs(jobs, width):
                    hard[len(jobs)] += 1
                    examples[day] += curve[0]
    bound = [0]
    for curve, k in curves.items():
        for _ in range(k):
            bound = combine(bound,curve)
    assert bound[0] == sum(totals.values()) and bound[-1] == 0
    omitted = [bound[0]-totals[d] for d in groups]
    print("\n"+name, "dates, marks, blocks", len(groups),n,sizes.total())
    print("budgets", [(r,bound[min(r,len(bound)-1)]) for r in (0,1,n//100,n//20)])
    print("deletions to zero", len(bound)-1, "omit one date", min(omitted),max(omitted))
    print("per-date minimum: number of dates", sorted(Counter(totals.values()).items()))
    print("pair-compatible extras: dates, blocks, changes", len(examples),hard.total(),examples.total())
    print("extra block size: count", sorted(hard.items()))
    print("extra changes per supported date: frequency", sorted(Counter(examples.values()).items()))
    return bound, hard


if __name__ == '__main__':
    data = read(*sys.argv[1:])
    print("#4493 selection")
    replay(data[2])
    print("Require matching counts")
    replay(data[0], False)
    for tests in menus(*data):
        panel(*tests)

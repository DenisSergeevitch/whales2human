"""Post hoc. How many concurrent lines do the whole-second marks require?"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import blocks, menus, read


def place(jobs, w, lines):
    # Scan a possible start order. Within a line, start as early as possible.
    todo = {(1<<len(jobs))-1: {(0, *((-1,)*lines)): ()}}
    for _ in jobs:
        next_ = defaultdict(dict)
        for mask, fronts in todo.items():
            first = (mask & -mask).bit_length()-1
            for j in range(first, len(jobs)):
                if jobs[j][0] >= jobs[first][0]+w:
                    break
                if not (mask >> j) & 1:
                    continue
                after = next_[mask ^ (1<<j)]
                r, p = jobs[j]
                for (d,*ends), plan in fronts.items():
                    def retain(key, path):
                        for k in after:
                            if all(x <= y for x,y in zip(k,key)):
                                return
                        for k in list(after):
                            if all(x <= y for x,y in zip(key,k)):
                                del after[k]
                        after[key] = path
                    if j == first:
                        retain((d+1,*ends),plan)
                    for k,f in enumerate(ends):
                        if k and ends[k-1] == f:
                            continue
                        s = max(f,r)
                        if s >= r+w:
                            break
                        updated = ends[:k]+ends[k+1:]+[s+p]
                        retain((d,*sorted(updated)),plan+((j,k,s),))
        todo = next_
    best = min(todo[0])
    path = todo[0][best]
    ends = [-1]*lines
    for i,k,t in path:
        r,p = jobs[i]
        assert r <= t < r+w and t >= ends[k]
        ends[k] = t+p
        ends.sort()
    assert len({i for i,k,t in path}) == len(jobs)-best[0] == len(path)
    assert tuple(ends) == best[1:]
    return best[0]


def forced_triple(jobs,w):
    def forced(a,b):
        return a[0]+a[1] >= b[0]+w and b[0]+b[1] >= a[0]+w
    return any(forced(a,b) and forced(a,c) and forced(b,c)
               for a,b,c in combinations(jobs,3))


def capacity(name, groups, width, shrink):
    minimum, drops = Counter(), defaultdict(Counter)
    hard, sizes = Counter(), Counter()
    for day, marks in groups.items():
        for jobs in blocks(marks, width, shrink):
            k = 1
            while cost := place(jobs,width,k):
                drops[k][day] += cost
                k += 1
            minimum[k] += 1
            if k>2 and not forced_triple(jobs,width):
                hard[day] += 1
                sizes[len(jobs)] += 1
    print(name, "block minima", sorted(minimum.items()))
    for k in range(1,max(minimum)+1):
        omitted = [drops[k].total()-drops[k][d] for d in groups]
        print("lines, deletions, dates affected, omitted range",
              k,drops[k].total(),len(drops[k]),min(omitted),max(omitted))
    print("no forced triple, still >2: dates, blocks, sizes",len(hard),hard.total(),sorted(sizes.items()))


if __name__ == '__main__':
    for data in menus(*read(*sys.argv[1:])):
        capacity(*data)

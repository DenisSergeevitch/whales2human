"""Second route for T-3788. Direct compatibility graph, no frontier states."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def valid(x, y, speed, error):
    for (a, b), (d, f) in combinations(zip(x,y), 2):
        u, w = d-a, f-b
        if 1469*abs(w-u) > speed*(w+u) + 4*1469*error:
            return False
    return True


def brute(x, y, speed, error):
    for k in range(min(len(x),len(y)), 0, -1):
        for a, b in product(combinations(x,k), combinations(y,k)):
            if valid(a, b, speed, error):
                return k
    return 0


def clique(x, y, speed, error):
    """A vertex matches two arrivals. Edges require an admissible elapsed ratio."""
    n, m = len(x), len(y)
    if n > m:
        return clique(y, x, speed, error)
    # Greedy lower bound from matching the same ranks.
    xs, ys = [], []
    for i, j in zip(x, y):
        if all(1469*abs((j-b)-(i-a)) <= speed*((j-b)+(i-a)) + 4*1469*error
               for a,b in zip(xs,ys)):
            xs.append(i)
            ys.append(j)
    best = len(xs)
    if best == n:
        return best
    # Keep vertices that could participate in a longer solution.
    points = [(i,j) for i in range(n)
              for j in range(max(0,i-(n-best-1)), min(m,i+(m-best)))]
    index = {p: k for k,p in enumerate(points)}
    p, q = 1469+speed, 1469-speed
    e = 4*1469*error
    pred, levels = [], []
    # Colour by longest directed path ending at this vertex.
    # Each colour is independent, so no clique takes two from it.
    first = [max(0,i-(n-best-1)) for i in range(n)]
    last = [min(m,i+(m-best)) for i in range(n)]
    for v, (i,j) in enumerate(points):
        mask = 0
        for h in range(i):
            dx = x[i]-x[h]
            lo = y[j] - (p*dx+e)//q
            hi = y[j] + (e-q*dx)//p
            stop = min(j, last[h])
            if first[h] >= stop:
                continue
            a = bisect_left(y, lo, first[h], stop)
            b = bisect_right(y, hi, a, stop)
            if b > a:
                mask |= ((1<<(b-a))-1) << index[h,a]
        pred.append(mask)
        c = len(levels)
        while c and not mask & levels[c-1]:
            c -= 1
        if c == len(levels):
            levels.append(0)
        levels[c] |= 1 << v

    def visit(depth, vertices, ceil):
        nonlocal best
        best = max(best, depth)
        while depth+ceil > best:
            candidates = vertices & levels[ceil-1]
            while candidates and depth+ceil > best:
                v = candidates.bit_length()-1
                visit(depth+1, vertices & pred[v], ceil-1)
                candidates ^= 1 << v
            ceil -= 1
    visit(0, (1<<len(points))-1, len(levels))
    return best


def batch(exe, queries):
    data = ''.join(' '.join(map(str, (len(a),len(b),v,e,*a,*b)))+'\n'
                   for a,b,v,e in queries)
    ans = subprocess.check_output([exe], input=data, text=True)
    return list(map(int,ans.split()))


def synthetic(exe):
    rng = Random(3788)
    cases = []
    for _ in range(500):
        a, b = (sorted(rng.sample(range(-120,180), rng.randint(1,7))) for _ in range(2))
        cases.append((a, b, rng.choice([0,10,20,400]), rng.choice([0,1,10,30])))
    # Each adjacent constraint can hold while the first and last conflict.
    cases.append(([0,1000,2000],[0,1040,2080],10,10))
    # Include a boundary and one tick beyond it.
    cases.extend([([0,1000],[0,1000+d],0,10) for d in (40,41)])
    for r,z in zip(cases,batch(exe,cases),strict=True):
        assert z == brute(*r) == clique(*r), (r,z)
    print('exhaustive and graph agree with frontier', len(cases))
    plants = []
    for _ in range(200):
        x, y = [], []
        t, d = 0, 0
        for _ in range(rng.randint(10,50)):
            t += 1469
            d += rng.randint(-10,10)
            x.append(t+d+rng.randint(-10,10))
            y.append(t-d+rng.randint(-10,10))
        # Extra unmatched clutter on the longer list.
        b = sorted(set(y + rng.sample(range(1,t+100),5)))
        plants.append((x,b,10,10))
    for r,z in zip(plants,batch(exe,plants),strict=True):
        assert z == len(r[0]) == clique(*r), (r,z)
    print('planted moving source fully recovered', len(plants))


def observed(exe):
    # Rebuild the flags through the earlier T-3339 module.
    sys.path.insert(0, str(HERE.parent/'split-timing'))
    import anchor
    import phase
    root = HERE.parent/'who-clicks'
    trains = anchor.sample(root)
    rows = {anchor.key(r):i for i,r in enumerate(anchor.content(root,'voices'),2)}
    marks = defaultdict(dict)
    for site in 'AB':
        for r in anchor.content(root,'decisive-'+site):
            name = r['hydrophone']
            if name[0] == site:
                i = rows[anchor.key(r)]
                assert name[1] not in marks[i]
                marks[i][name[1]] = tuple(anchor.number(z,10) for z in r['clicks'].split())

    jobs = {}
    for a,b in anchor.paired(trains):
        k = anchor.label(a,b)
        if k not in ('+', '-') or abs(a.voice-b.voice) >= 100:
            continue
        if a.clicks is None or b.clicks is None or not anchor.exposed(a.clicks,b.clicks):
            continue
        s = phase.rank(phase.counts(a.clicks,b.clicks)[0])
        if s*10 < 9:
            continue
        for h in (10,20):
            groups = {j:tuple(sorted(set(marks[a.line][j]) | set(marks[b.line][j]))) for j in '123'}
            jobs[k,h,a.line,b.line] = [(groups[u],groups[v],h,h*2-10)
                                       for u,v in combinations('123',2)]
    queries = [r for group in jobs.values() for r in group]
    answer = batch(exe,queries)
    count = Counter()
    for k, ((label,v,i,j), cases) in enumerate(jobs.items()):
        focus = answer[3*k:3*k+3]
        graph = [clique(*r) for r in cases]
        assert graph == focus, (i,j,v,focus,graph)
        count[label,v,'cases'] += 1
        count[label,v,'rejections'] += all(10*z < 9*min(len(r[0]),len(r[1]))
                                             for z,r in zip(graph,cases))
    print('empirical maxima checked',len(queries))
    print('cases and rejections',sorted(count.items()))


if __name__ == '__main__':
    program = Path(sys.argv[1]).resolve()
    synthetic(program)
    observed(program)

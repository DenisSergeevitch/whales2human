"""Recheck #3366 repair witnesses and their lower bounds without the dynamic program.
For each connected component needing d>0 deletions, exhaust all ways
to delete d-1 marks, then all remaining assignments with early rejection.
"""
from pathlib import Path
from itertools import combinations,product
from csv import DictReader
from collections import defaultdict
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import samples, read_depth, z, BASE, LOOSE, S, GAPS, optimize




def direct(marks,z,cfg,g,control):
    """No rounded thresholds. Test signed expressions with exact integer squares."""
    d = S*10**6
    target = (cfg.C-cfg.U)*g*S
    edges = {}
    for i,(t,r,_) in enumerate(marks):
        for j in range(i+1,len(marks)):
            s,w,_ = marks[j]
            if (s-t)*10**6>=g*S:
                break
            if control=='between' and r==w or control=='within' and r!=w:
                continue
            a = (s-t)*(10**6-cfg.ppm)-cfg.mu*2000*S
            b = (s-t)*(10**6+cfg.ppm)+cfg.mu*2000*S
            if a<=0 or target<=(cfg.C+cfg.V)*b:
                continue
            pair = set()
            dr = cfg.C**2*a**2<=cfg.V**2*a**2+4*z[i]*z[j]*d*d
            rd = max(0,target-cfg.C*b)**2<=cfg.V**2*b**2+4*z[i]*z[j]*d*d
            if control=='nocap' or dr:
                pair.add((0,1))
            if control=='nocap' or rd:
                pair.add((1,0))
            edges[i,j] = pair
    return edges


def fits(x,y,routes):
    return x<0 or y<0 or x//2!=y//2 or (x%2,y%2) in routes


def components(edges):
    blocks = []
    for a,b in edges:
        old = [g for g in blocks if a in g or b in g]
        blocks = [g for g in blocks if a not in g and b not in g]
        blocks.append({a,b}.union(*old))
    return blocks


def feasible(nodes,edges,k):
    if k==1 and any(a in nodes and b in nodes and not r for (a,b),r in edges.items()):
        return False
    prior = {i:[] for i in nodes}
    for (i,j),r in edges.items():
        if i in prior and j in prior:
            prior[j].append((i,r))
    painted = {}
    order = sorted(nodes)
    def test(idx):
        if idx==len(order):
            return True
        j = order[idx]
        for value in range(2*k):
            if all(fits(painted[i],value,r) for i,r in prior[j]):
                painted[j] = value
                if test(idx+1):
                    return True
        return False
    return test(0)


def verify(root):
    groups = defaultdict(list)
    for row in DictReader(sys.stdin):
        groups[row['sample']].append(row)
    total = lower = checked = score = 0
    p = read_depth(root)
    for name, tag, marks in samples(root):
        records = groups[name]
        assert len(records) == 60
        assert {(r['mode'],int(r['k']),int(r['g_ns'])) for r in records} == set(product(
            ['all','between','within','nocap','stress'], range(1,4), GAPS))
        for row in records:
            g,k = int(row['g_ns']),int(row['k'])
            mode = row['mode']
            d = int(row['drops'])
            x = [int(v) if v!='6' else -1 for v in row['assignment']]
            assert len(x)==len(marks) and max(x)<2*k and x.count(-1)==d
            cfg = LOOSE if mode=='stress' else BASE
            caps = [z(p[tag], t, (36851,32423)[tag], cfg) for t,_,_ in marks]
            edges = direct(marks,caps,cfg,g,mode)
            assert all(fits(x[i],x[j],r) for (i,j),r in edges.items())
            total += 1
            if not d:
                continue
            score += 1
            used = 0
            for comp in components(edges):
                lost = sum(x[i]<0 for i in comp)
                if not lost:
                    continue
                used += lost
                lower += 1
                for omitted in combinations(sorted(comp),lost-1):
                    assert not feasible(comp-set(omitted),edges,k)
                    checked += 1
            assert used==d
    print(total,'valid assignments,',score,'positive optima,',lower,'positive components,',
          checked,'candidate repairs one below those component optima rejected')


def brute():
    from random import Random
    rng = Random(3366)
    for _ in range(900):
        n = rng.randrange(1, 7)
        k = rng.randrange(1, 4)
        graph = [{} for i in range(n)]
        edges = {}
        for i, j in combinations(range(n), 2):
            if rng.random() < .6:
                switches = [rng.randrange(2) for _ in range(2)]
                edges[i,j] = {(a,1-a) for a in (0,1) if switches[a]}
                graph[j][i] = switches
        # Enumerate subsets in decreasing size until any coloring exists.
        d = next(d for d in range(n+1) if any(feasible(set(keep),edges,k)
                 for keep in combinations(range(n), n-d)))
        assert optimize(graph,k)[0] == d
        assert (optimize(graph,k,False) is not None) == (d==0)
    print('900 arbitrary small graphs agree with deletion and label enumeration')


if __name__=='__main__':
    brute()
    verify(Path(sys.argv[1]))

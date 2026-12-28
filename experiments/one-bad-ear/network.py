"""T-3788 follow-up. Necessary pairwise conditions with incomplete sensors."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import batch
from score import sample, rows, key, SETTINGS, B3_CHANGE, merge

NAMES = ('A1','A2','A3','C','B1','B2','B3')
EDGES = tuple(combinations(NAMES, 2))


def load():
    trials, marks = sample()
    trials = [t for t in trials if t.flagged and t.label in '+-']
    selected = {i for t in trials for i in (t.a, t.b)}
    loc = {key(r):i for i,r in enumerate(rows('voices'),2) if i in selected}
    records = defaultdict(dict)
    for site in 'AB':
        for r in rows('decisive-'+site):
            if key(r) in loc:
                d = records[loc[key(r)]]
                name = r['hydrophone']
                assert name in NAMES and name not in d and r['site'] == site
                d[name] = tuple(int(z.replace('.','')) for z in r['clicks'].split())
    pooled = {}
    for t in trials:
        data = {s:tuple(sorted(set(records[t.a].get(s,())+records[t.b].get(s,()))))
                for s in NAMES}
        assert tuple(data[t.site+i] for i in '123') == merge(marks[t.a], marks[t.b])
        pooled[t] = data
    return pooled


def budget(needed, names, n):
    """Extra budget above n for zero or one ignored receiver; minimum cover."""
    edges = {(i,j):c for (i,j),c in needed.items() if i in names and j in names}
    def extra(skip):
        return max([0]+[c-n for (i,j),c in edges.items() if i not in skip and j not in skip])
    for k in range(len(names)):
        least = min(extra(d) for d in combinations(names,k))
        if k == 0:
            full = least
        if k == 1:
            one = least
        if least <= n//10 and k >= 1:
            return full, one, (k if full > n//10 else 0)
    raise AssertionError('unreachable')


def audit(program, verify):
    pooled = load()
    tasks = {}
    for t,d in pooled.items():
        for mode,(speed,error) in enumerate(SETTINGS):
            for i,j in EDGES:
                if d[i] and d[j]:
                    tasks[t,mode,i,j] = (d[i],d[j],speed,error)
    vals = dict(zip(tasks,batch(Path(program).resolve(),tasks.values()),strict=True))
    answer = {}
    if verify:
        from check import clique
        for k,r in tasks.items():
            assert clique(*r) == vals[k], k
    for t,d in pooled.items():
        n = len(d[t.site+'1'])
        assert max(map(len,d.values())) == n
        for mode in range(2):
            b = {(i,j):len(d[i])+len(d[j])-vals.get((t,mode,i,j),0) for i,j in EDGES}
            if (t.a,t.b) == (9757,9759):
                print('example setting',mode,'sensors i j counts maximum_matches emissions_needed')
                for i,j in [('A1','A2'), ('A1','B1'), ('A2','B2'), ('A3','B3')]:
                    print(i,j,len(d[i]),len(d[j]),vals[t,mode,i,j],b[i,j])
            local = tuple(t.site+s for s in '123')
            a, z = budget(b,local,n), budget(b,NAMES,n)
            answer[t,mode] = n,a,z
            if verify:
                for sensors,expect in [(local,a),(NAMES,z)]:
                    # Largest set with all pair costs below the limit.
                    def cost(g):
                        return max([0]+[b[x,y]-n for x,y in combinations(g,2)])
                    best = [min(map(cost,combinations(sensors,k)))
                            for k in range(len(sensors),0,-1)]
                    assert (*best[:2],next(k for k,v in enumerate(best) if v <= n//10)) == expect
    if verify:
        print('verified pair maxima',len(vals),'and local/network cover profiles',2*len(answer))
    return pooled, answer


def main(program, verify):
    groups, ans = audit(program, verify)
    missing = Counter(sum(not d[h] for h in NAMES) for d in groups.values())
    print('empty lists per pair', sorted(missing.items()))
    print('class setting subset n | local cover 0 1 2+ | all cover 0 1 2 3+ | new')
    for k in '+-':
        cases = [t for t in groups if t.label == k]
        for mode in range(2):
            for name, subset in [('pool',cases),
                    ('omit_early_B',[t for t in cases if t.site == 'A' or t.t >= B3_CHANGE]),
                    *(('omit_'+d,[t for t in cases if t.night != d]) for d in sorted({t.night for t in cases}))]:
                loc = Counter(ans[t,mode][1][2] for t in subset)
                net = Counter(min(3,ans[t,mode][2][2]) for t in subset)
                print(k, mode, name,len(subset),'|',*(loc[i] for i in range(3)),
                      '|',*(net[i] for i in range(4)),'|',net[2]+net[3]-loc[2])
    print('night site label lines N | local extra0 extra1 cover | network extra0 extra1 cover | stress same')
    for t in groups:
        print(t.night,t.site,t.label,t.a,t.b,ans[t,0][0],
              *(' '.join(map(str,p)) for m in range(2) for p in ans[t,m][1:]),sep=' ')


if __name__ == '__main__':
    main(sys.argv[1],'--verify' in sys.argv[2:])

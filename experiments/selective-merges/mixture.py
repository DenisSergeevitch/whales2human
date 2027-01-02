"""What fraction of a selected sample can consist of constructed mergers?"""
from collections import Counter
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations
from pathlib import Path
import sys


spec = spec_from_file_location('catalog',Path(__file__).with_name('catalog.py'))
c = module_from_spec(spec)
spec.loader.exec_module(c)
GROUPS = [lambda x:0,lambda x:x.day,lambda x:(x.day,len(x.gaps)==6),
          lambda x:(x.day,len(x.gaps))]


def members(mask):
    while mask:
        q = mask & -mask
        yield q.bit_length()-1
        mask ^= q


def optimize(target,mergers,group):
    # Number each original first, and use an integer mask for any set.
    n = len(target)
    w = c.score(c.distance(target,False),range(n))
    cap = Counter(map(group,target))
    rows = target+[x for x in mergers if cap[group(x)] and len(set(x.keys))==2]
    items = range(len(rows))
    original = (1<<n)-1
    quotas = [(sum(1<<j for j in items if group(rows[j])==key),v) for key,v in cap.items()]
    d = c.distance(rows,False,True)
    conflicts = [(1<<i,1<<j) for i,j in combinations(items,2)
                 if set(rows[i].keys)&set(rows[j].keys)]
    edges = [(d[i][j],(1<<i)|(1<<j)) for i,j in combinations(items,2)
             if d[i][j]!=c.inf]
    low = sorted({u for u,e in edges if u*u<=w},reverse=True)
    if n%2:
        low = low[:1]
    best = n+1
    witness = None

    def valid(mask):
        return not any(mask&a and mask&b for a,b in conflicts)

    def complete(must,ban=0):
        """Cheapest quota fill ignoring conflicts, then exact branching."""
        nonlocal best,witness
        if not valid(must):
            return
        trial = must
        for g,quota in quotas:
            need = quota-(must&g).bit_count()
            if need<0:
                return
            pool = g & ~(ban|must)
            if pool.bit_count()<need:
                return
            for _ in range(need):
                # Originals have lower indices.
                choice = 1<<(pool.bit_length()-1)
                trial |= choice
                pool ^= choice
        cost = (trial&original).bit_count()
        if cost>=best:
            return
        for a,b in conflicts:
            if trial&a and trial&b:
                for t in (a,b):
                    if not t&must:
                        complete(must,ban|t)
                return
        chosen = list(members(trial))
        assert len(chosen)==n and c.score(d,chosen)<=w
        assert Counter(group(rows[i]) for i in chosen)==cap
        assert sum(len(rows[i].keys) for i in chosen)==len(set(k for i in chosen for k in rows[i].keys))
        best,witness = cost,chosen

    def bound(must):
        lower = 0
        for g,quota in quotas:
            if (g&must).bit_count()>quota:
                return n+1
            lower += max((original&g&must).bit_count(),quota-(g&~original).bit_count())
        return lower

    base = bound(0)
    need = (n+1)//2
    for limit in low:
        if best==base:
            break
        pairs = sorted((e for u,e in edges if u<=limit),
                       key=lambda e:((e&original).bit_count(),e))
        high = sorted((e for u,e in edges if u*limit<=w),
                      key=lambda e:((e&original).bit_count(),e))
        suffix = [0]*(len(pairs)+1)
        for i in reversed(range(len(pairs))):
            suffix[i] = suffix[i+1]|pairs[i]

        def search(i,must):
            if (must|suffix[i]).bit_count()<need or (original&must).bit_count()>=best:
                return
            if bound(must)>=best or not valid(must):
                return
            if must.bit_count()>=need:
                if must.bit_count()>n//2:
                    complete(must)
                else:
                    # For an even sample with exactly n/2 covered,
                    # one further vertex must have a neighbour.
                    for e in high:
                        if e&~must:
                            complete(must|e)
                return
            if pairs[i]&~must:
                search(i+1,must|pairs[i])
            search(i+1,must)
        search(0,0)
    if witness is None:
        return 'no feasible subset'
    return f'{best} of {n}, S={c.fmt(c.score(d,witness))}'


def copies(target,retained,all_rows):
    additions = [r for r in all_rows if r not in retained]
    count = Counter()
    for r in additions:
        x = next(s for s in retained if r.day==s.day and c.near(r.gaps,s.gaps))
        count[len(set(x.keys)&set(r.keys))]+=1
    print('shared resources 0/1/2',*[count[k] for k in range(3)])
    z = c.score(c.distance(target,False),range(len(target)))
    for k in range(len(additions)+1):
        q = [c.free_opt(c.distance(retained+list(extra),True),len(target))
             for extra in combinations(additions,k)]
        print('restored',k,'matching sets of additions',sum(v<=z for v in q),'of',len(q),
              'range',c.fmt(min(q)),c.fmt(max(q)))


def main():
    for key,rows,base,p,q in c.inputs(sys.argv[1:]):
        z=[r for r in base if r.sharp() and len(r.gaps)>=6]
        print(key,flush=True)
        for omit in (None,c.AFFECTED):
            t=[r for r in z if r.day!=omit]
            for pool in (p,q):
                selected = [r for r in pool if r.day!=omit]
                deficits = [sum((Counter(map(g,t))-Counter(map(g,selected))).values())
                            for g in GROUPS]
                print('minimum original rows from supply alone',*deficits)
                print('targets',len(t),'pool',len(selected),'originals needed:',
                      ' | '.join(optimize(t,selected,g) for g in GROUPS),flush=True)
        copies(z,p,q)


if __name__=='__main__':
    main()

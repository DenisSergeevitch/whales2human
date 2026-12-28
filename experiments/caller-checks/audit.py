"""Rebuild answer sets directly and solve the list problem by row expansion."""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
import runpy
import sys


def mappings(a,b):
    x,y=sorted(set(a)),sorted(set(b))
    assert min(x+y)>0
    for k in range(1+min(len(x),len(y))):
        for left in combinations(x,k):
            for right in permutations(y,k):
                match=dict(zip(left,right))
                yield [(match.get(u,-u),v) for u,v in zip(a,b)]


def possible(rows,heads,E):
    # Enumerate only positions entering at least one question.
    take=sorted({i+j for i in heads for j in range(3)})
    slots={t:j for j,t in enumerate(take)}
    wanted=sorted({(i+j,i+k) for i in heads for j,k in ((0,1),(0,2),(1,2))})
    ij=[(slots[u],slots[v]) for u,v in wanted]
    best={}
    alphabet=sorted({n for i in take for n in rows[i]})
    fresh=max(alphabet)+1
    alphabet+=list(range(fresh,fresh+3))
    penalties=[{t:int(t!=rows[i][0])+int(t!=rows[i][1])-int(rows[i][0]!=rows[i][1])
                for t in alphabet} for i in take]

    def visit(path,spent,next_name):
        if len(path)==len(take):
            bits=frozenset(w for w,(i,j) in zip(wanted,ij) if path[i]==path[j])
            if spent<best.get(bits,E+1):
                best[bits]=spent
            return
        for t,c in penalties[len(path)].items():
            if spent+c<=E and t<=next_name:
                visit(path+(t,),spent+c,next_name+int(t==next_name))
    visit((),0,fresh)
    return best


def components(a,b,heads):
    # Treat a separated batch as independent only when all
    # affordable mappings agree on the relevant observations.
    support=sorted({i+j for i in heads for j in range(3)})
    cheapest=min(sum(x!=y for x,y in row) for row in mappings(a,b))
    viable={}
    for seq in mappings(a,b):
        cost=sum(x!=y for x,y in seq)-cheapest
        if cost>3:
            continue
        key=tuple(seq[t] for t in support)
        if key not in viable or viable[key][0]>cost:
            viable[key]=(cost,seq)
    groups=[]
    for i in heads:
        if not groups or i>groups[-1][-1]+2:
            groups.append([])
        groups[-1].append(i)
    tabs=[]
    for group in groups:
        variants={}
        for cost,seq in viable.values():
            key=tuple(seq[group[0]:group[-1]+3])
            if key not in variants:
                variants[key]=possible(seq,group,3)
        tabs.append(variants)
    for E in range(4):
        choices=[v for v in viable.values() if v[0]<=E]
        if len(choices)==1:
            _,seq=choices[0]
            for group,variants in zip(groups,tabs):
                t=variants[tuple(seq[group[0]:group[-1]+3])]
                yield E,group,[p for p,c in t.items() if c<=E]
        else:
            complete=set()
            for cost,seq in choices:
                parts=[t[tuple(seq[g[0]:g[-1]+3])].items() for g,t in zip(groups,tabs)]
                for z in product(*parts):
                    if cost+sum(c for p,c in z)<=E:
                        complete.add(frozenset().union(*(p for p,c in z)))
            yield E,heads,sorted(complete,key=lambda h:sorted(h))


def minimum(rows,dist):
    filtered=[]
    for s in sorted(rows,key=lambda t:(len(t),sorted(t))):
        if not any(t<=s for t in filtered):
            filtered.append(s)
    @cache
    def solve(residual):
        if not residual:
            return 0
        need,row=residual[0]
        # A smallest solution must include at least this many copies
        # of members of the selected row. Try all allocations of them.
        best=10**6
        for pick in combinations_with_replacement(sorted(row),need):
            rest=[]
            for n,r in residual[1:]:
                left=n-sum(q in r for q in pick)
                if left>0:
                    rest.append((left,r))
            best=min(best,need+solve(tuple(rest)))
        return best
    return solve(tuple((dist,r) for r in filtered))


def verify(heads,patterns):
    def score(ones):
        return tuple(int((h,h+2) in ones)-int((h+1,h+2) in ones) for h in heads)
    scores={p:score(p) for p in patterns}
    full={p^q for p,q in combinations(patterns,2) if scores[p]!=scores[q]}
    direct={(i+j,i+2) for i in heads for j in (0,1)}
    cut={r&direct for r in full}
    assert all(cut)
    return [minimum(family,d) for d in (1,3) for family in (cut,full)]


def main(folder,path):
    if sha256(Path(path).read_bytes()).hexdigest()!='ba437d222ee2f6cb4e7a15ae01d0c85217cec94b51955f099138a12bb8a509cf':
        raise ValueError('Use the #3445 audit reader')
    api=runpy.run_path(path)
    chosen,blocks,labels,data=api['inputs'](Path(folder))
    dates=Counter()
    totals={e:[0]*4 for e in range(4)}
    for key,(x,y) in blocks.items():
        tags=key[0]
        date=tags[0][:-1]
        if chosen[date]!=tags:
            continue
        win,_=api['screen']((x,y),data)
        if not win:
            continue
        heads=[i for i,v in win]
        dates[date]+=len(heads)
        a,b=([labels[t] for t in pos] for pos in (x,y))
        for e,g,patterns in components(a,b,heads):
            for j,v in enumerate(verify(g,patterns)):
                totals[e][j]+=v
    assert dates==dict(sw078=1,sw090=55,sw091=30,sw119=29,sw133=1)
    print('extra direct all direct3 all3')
    for e,t in totals.items():
        print(e,*t)
    assert list(totals.values())==[[26,26,77,72],[35,35,105,105],[188,188,558,549],[188,188,558,549]]


if __name__=='__main__':
    main(*sys.argv[1:])

"""T-3803. Exact alternating reconstruction under a shared correction budget."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import sys
import numpy as np

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = ['106ab', '114ab', '119ab', '061b', '078abc', '085a', '090ab',
        '091ab', '097a', '100ab', '103a', '115b', '133a', '134a']


def inputs(path):
    if sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Use the S19A version in plan.md')
    tags = defaultdict(list)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            tags[r['Tag'][2:]].append(r)
    names = defaultdict(set)
    groups = {}
    for key in TAGS:
        day = key[:3]
        groups[day] = day
        for suffix in key[3:]:
            votes = Counter(r['Name'] for r in tags[day+suffix] if r['Focal']=='1.0')
            if votes and (name:=votes.most_common(1)[0][0]):
                names[name].add(day)
    for _ in range(len(groups)):
        for days in names.values():
            links={groups[d] for d in days}
            groups={d:min(links) if v in links else v for d,v in groups.items()}
    print('listed',sum(len(v) for v in tags.values()),'groups',sorted(groups.items()))
    return tags,groups


def parse(tags, seconds=10, last=False, swaps=False, verbose=False):
    panels = {}
    counts = Counter()
    for spec in TAGS:
        name=spec[:3]+(spec[-1] if last else spec[3])
        raw=sorted(tags[name],key=lambda r:Decimal(r['TsTo']))
        blocks=[]
        current=[]
        tie=other=near=0
        for t,it in groupby(raw,lambda r:Decimal(r['TsTo'])):
            section=list(it)
            ambiguous=len(section)>1
            r=section[0]
            invalid=r['Focal'] not in ('0.0','1.0')
            if current and (ambiguous or invalid or t-prev>seconds or rec!=r['REC']):
                blocks.append(current)
                current=[]
            if ambiguous:
                tie+=len(section)
            elif invalid:
                other+=1
            else:
                move=bool(current) and t-prev<=Decimal('0.020')
                near+=int(move)
                current.append((int(r['Focal']=='1.0'),swaps and move))
                prev,rec=t,r['REC']
        if current:
            blocks.append(current)
        n=sum(map(len,blocks))
        assert len(raw)==tie+other+n
        counts.update(dict(raw=len(raw),tie=tie,other=other,near=near,kept=n,
                           blocks=len(blocks),single=sum(len(x)==1 for x in blocks)))
        panels[name[:3]]=blocks
        if verbose:
            print('tag',name,'raw',len(raw),'tie',tie,'other',other,'near',near)
    print('filter',seconds,'last',last,'swaps',swaps,sorted(counts.items()))
    return panels


def frontier(blocks,drop=True,limit=None):
    """At each exact edit count minimize (3M+D, D) lexicographically."""
    n=sum(map(len,blocks))
    if limit is None:
        # Relabel to the cheaper parity in each block, giving M=D=0.
        limit=sum(len(b)//2 for b in blocks)
    width=n+1
    repeat=3*width
    infinity=np.int64(10**15)
    start=np.full(limit+1,infinity,dtype=np.int64)
    start[0]=0

    def advance(before,bit):
        # State 2 means no accepted mark in this block yet.
        out=before+width+1 if drop else np.full_like(before,infinity)
        if drop:
            out[:,1:]=out[:,:-1]
            out[:,0]=infinity
        for new in (bit,1-bit):
            cost=np.minimum(np.minimum(before[new]+repeat,before[1-new]),before[2])
            edit=int(new!=bit)
            out[new,edit:]=np.minimum(out[new,edit:],cost[:len(cost)-edit])
        return out

    for block in blocks:
        current=np.full((3,limit+1),infinity,dtype=np.int64)
        current[2]=start
        for i,(bit,can_swap) in enumerate(block):
            after=advance(current,bit)
            if can_swap:
                # Arrive here from before the previous mark. No shared endpoint.
                inter=advance(advance(older,bit),block[i-1][0])
                after=np.minimum(after,inter)
            older,current=current,after
        start=current.min(axis=0)
    return [divmod(int(value),width) for value in start]


def brute(bits,drop):
    n=len(bits)
    best=[(10**9,10**9)]*(n//2+1)
    def views(x):
        if not x:
            yield ()
        else:
            for tail in views(x[1:]):
                yield (x[0][0],)+tail
            if len(x)>1 and x[1][1]:
                for tail in views(x[2:]):
                    yield (x[1][0],x[0][0])+tail
    for obs in set(views(bits)):
        for new in product(range(3 if drop else 2),repeat=n):
            e=sum(a!=b for a,b in zip(obs,new))
            if e>=len(best):
                continue
            kept=[v for v in new if v!=2]
            d=n-len(kept)
            m=sum(a==b for a,b in zip(kept,kept[1:]))
            best[e]=min(best[e],(3*m+d,d))
    return best


def check():
    cases=0
    for n in range(1,7):
        for order in product([0,1],repeat=n):
            for swap in (False,True):
                bits=tuple((v,swap and i>0) for i,v in enumerate(order))
                for drop in (False,True):
                    assert frontier([bits],drop)==brute(bits,drop)
                    cases+=1
    print('brute strings including flags',cases)


def solve(blocks,drop=True):
    n=sum(map(len,blocks))
    if n==0:
        return (0,)*10
    edges=n-len(blocks)
    costs=frontier(blocks,drop)
    cap=min(n//20,len(costs)-1)
    k,d,e=min((k,d,e) for e,(k,d) in enumerate(costs[:cap+1]))
    lower=next(i for i,(cost,_) in enumerate(costs) if cost<=n)
    assert (k-d)%3==0
    m=(k-d)//3
    assert (k<=n)==(lower<=cap)
    return n,len(blocks),edges,costs[0][0]//3,n//20,e,d,m,k,lower


def test(panels,label,omit=(),drop=True):
    pool=[x for day,blocks in panels.items() if day not in omit for x in blocks]
    stats=solve(pool,drop)
    enough=stats[0]>=200 and sum(sum(len(x)-1 for x in b)>=20 for d,b in panels.items()
                                if d not in omit)>=5
    print(label,*stats,'inadequate' if not enough else
          'excluded' if stats[8]>stats[0] else 'possible')
    return stats


def main(file):
    check()
    tags,g=inputs(file)
    panels=parse(tags,verbose=True)
    print('N blocks edges M0 cap used discarded M cost min_edits')
    for d,v in panels.items():
        print('day',d,*solve(v))
    test(panels,'main')
    for day in sorted(panels):
        test(panels,'omit_'+day,[day])
    for k in sorted(set(g.values())):
        test(panels,'without_group_'+k,[d for d in g if g[d]==k])
    test(panels,'flips_only',drop=False)
    test(parse(tags,seconds=2),'two')
    test(parse(tags,seconds=30),'thirty')
    test(parse(tags,last=True,verbose=True),'other_view')
    test(parse(tags,swaps=True),'near_swaps')


if __name__=='__main__':
    main(Path(sys.argv[1]))

"""T-3803. Post-score reset boundary and a denominator excluding first marks."""
from decimal import Decimal
from itertools import product, groupby
from pathlib import Path
import runpy
import sys
import numpy as np

source=runpy.run_path(str(Path(__file__).with_name('order.py')))


def read(rows):
    chunks=[]
    prev=None
    for t,items in groupby(sorted(rows,key=lambda r:Decimal(r['TsTo'])),
                           key=lambda r:Decimal(r['TsTo'])):
        segment=list(items)
        row=segment[0]
        if len(segment)!=1 or row['Focal'] not in ('0.0','1.0'):
            prev=None
            continue
        if prev is None or rec!=row['REC']:
            chunks.append([])
            gap=None
        else:
            gap=t-prev
        chunks[-1].append((int(row['Focal']=='1.0'),gap))
        prev,rec=t,row['REC']
    return chunks


def blocks_at(chunks,h):
    found=[]
    for part in chunks:
        for x,gap in part:
            if gap is None or gap>h:
                found.append([])
            found[-1].append((x,False))
    return found


def bands(table):
    for d,chunks in table.items():
        counts=[[0,0] for j in range(3)]
        for part in chunks:
            for (x,_),(y,gap) in zip(part,part[1:]):
                if gap<=30:
                    row=counts[int(gap>2)+int(gap>10)]
                    row[0]+=x==y
                    row[1]+=1
        print('equal/edges',d,*[f'{i}/{j}' for i,j in counts])


def boundary(table,skip,label,zero=False):
    chunks=[c for day,items in table.items() if day not in skip for c in items]
    gaps=[Decimal(0)]+sorted({gap for c in chunks for _,gap in c if gap is not None})
    n=sum(map(len,chunks))
    cap=0 if zero else n//20
    def score(i):
        blocks=blocks_at(chunks,gaps[i])
        equal=sum(x==y for b in blocks for x,y in zip(b,b[1:]))
        # One correction can remove at most two equal adjacent links.
        # Flipping alternating interior positions in each constant run
        # attains that saving if enough such sites exist.
        usable=sum((sum(1 for _ in part)-1)//2
                   for b in blocks for _,part in groupby(b))
        if cap<=usable:
            return 3*(equal-2*cap)
        return min(source['frontier'](blocks,limit=cap))[0]
    lo=0
    hi=len(gaps)
    while lo+1<hi:
        j=(lo+hi)//2
        if score(j)>n:
            hi=j
        else:
            lo=j
    print('bound',label,n,cap,gaps[lo],score(lo),
          *([gaps[hi],score(hi)] if hi<len(gaps) else ['never']))


def edge_score(blocks,cap):
    # Extra first mark earns no free coverage. Maximize E - 3M.
    start=np.full(cap+1,-10**8,dtype=np.int64)
    start[0]=0
    for b in blocks:
        z=np.full((3,cap+1),-10**8,dtype=np.int64)
        z[2]=start
        for x,_ in b:
            nxt=np.full_like(z,-10**8)
            nxt[:,1:]=z[:,:-1]  # drop
            for j in (0,1):
                add=np.maximum(np.maximum(z[j]-2,z[1-j]+1),z[2])
                k=int(x!=j)
                nxt[j,k:]=np.maximum(nxt[j,k:],add[:len(add)-k])
            z=nxt
        start=z.max(0)
    return int(start.max())


def validate():
    count=0
    for n in range(1,7):
        for word in product((0,1),repeat=n):
            for cut in range(1,n+1):
                costs=[-10**6]*(n+1)
                for x in product((0,1,2),repeat=n):
                    score=0
                    for b in (x[:cut],x[cut:]):
                        bits=[v for v in b if v!=2]
                        score+=sum(1 if u!=v else -2 for u,v in zip(bits,bits[1:]))
                    k=sum(u!=v for u,v in zip(word,x))
                    costs[k]=max(score,costs[k])
                blocks=[[(v,False) for v in b] for b in (word[:cut],word[cut:]) if b]
                for k in range(n+1):
                    assert edge_score(blocks,k)==max(costs[:k+1])
                    count+=1
    print('brute internal',count)


def panel(table,groups,main):
    bands(table)
    chunks=sum(table.values(),[])
    n=sum(map(len,chunks))
    for h in (2,10,30):
        blocks=blocks_at(chunks,Decimal(h))
        edges=n-len(blocks)
        for cap in (0,n//20):
            cost=min(source['frontier'](blocks,limit=cap))[0]
            ans=edge_score(blocks,cap) if edges>2*cap else 'inadequate'
            print('test h,N,edges,cap,cost,edge_score',h,n,edges,cap,cost,ans)
    boundary(table,[],'zero',True)
    boundary(table,[],'five')
    if main:
        for d in sorted(groups):
            boundary(table,[d],'omit_'+d)
        for k in sorted(set(groups.values())):
            boundary(table,[d for d in groups if groups[d]==k],'without_group_'+k)


if __name__=='__main__':
    validate()
    tags,g=source['inputs'](Path(sys.argv[1]))
    for ix in (3,-1):
        print('view',ix)
        panel({key[:3]:read(tags[key[:3]+key[ix]]) for key in source['TAGS']},g,ix==3)

"""Independent capacity-one calculation using only endpoint extrema."""
from itertools import product
from pathlib import Path
from fractions import Fraction as F
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent import read, changes, fold, boundary, SCALE, score

BIG=10**5


def extrema(word,sign):
    """Minimize three times changes plus/minus number of one endpoints."""
    n=len(word)
    shape=n-sum(word)+1,sum(word)+1
    v=np.full(shape,BIG,dtype=np.int32)
    w=v.copy()
    v[0,0]=sign*word[0]
    w[1-word[0],word[0]]=sign*(1-word[0])
    for a,b in zip(word,word[1:]):
        z=3 if a==b else -3
        v,other=np.minimum(v,w+z),np.minimum(w,v+z)
        w.fill(BIG)
        if b:
            w[:,1:]=other[:,:-1]
        else:
            w[1:]=other[:-1]
    return 3*changes(word)+np.minimum(v+sign*word[-1],w+sign*(1-word[-1]))


def schedule(word,E,M):
    n=len(word)
    plus=extrema(word,1)
    minus=extrema(word,-1)
    J=plus//3
    assert np.array_equal(J,(minus+2)//3)
    smin=plus-3*J
    smax=3*J-minus
    assert np.all((smin>=0)&(smin<=smax)&(smax<=2))
    tile=np.full((min(n,E)+1,min(M,n+1)+1),-2**55,dtype=np.int64)
    m=np.arange(tile.shape[1],dtype=np.int64)
    total=n+m
    for (f0,f1),j in np.ndenumerate(J):
        e=f0+f1
        if e>E:
            continue
        j=int(j)
        k=sum(word)+f0-f1
        for s in {int(smin[f0,f1]),int(smax[f0,f1])}:
            assert (j+s)%2==0
            one_slots=k+(j+s)//2
            zero_slots=n-k+(j+2-s)//2
            lo=np.maximum(0,m-zero_slots)
            hi=np.minimum(m,one_slots)
            assert np.all(lo<=hi)
            target=np.clip(total//2-k,lo,hi)
            for offset in (-2,-1,0,1,2):
                u=np.clip(target+offset,0,m)
                final=k+u
                j1=np.maximum.reduce((np.full_like(m,j),u-k+(j-s)//2,2*(u-k)-2))
                j0=np.maximum(m-u-(n-k)+(j+s-2)//2,2*(m-u-(n-k))-2)
                edges=np.maximum(j1,j0)
                reward=(2*SCALE*final*(total-final))//total-SCALE*edges
                np.maximum(tile[e],reward,out=tile[e])
    return np.maximum.accumulate(np.maximum.accumulate(tile,axis=0),axis=1)


def brute(word):
    # Repair, delete or keep each listed bit. Each slot contains nothing, 0 or 1.
    n=len(word)
    table=[[-2**55]*(n+2) for _ in range(n+1)]
    slots=[(v,sum(x!=2 for x in v)) for v in product((0,1,2),repeat=n+1)]
    for row in product((0,1,2),repeat=n):
        e=sum(x!=y for x,y in zip(word,row))
        for extra,m in slots:
            changes=ones=size=0
            prev=2
            for i,y in enumerate(extra):
                if y!=2:
                    changes+=int(prev!=2 and prev!=y)
                    ones+=y
                    size+=1
                    prev=y
                if i<n and row[i]!=2:
                    x=row[i]
                    changes+=int(prev!=2 and prev!=x)
                    ones+=x
                    size+=1
                    prev=x
            gain=(2*SCALE*ones*(size-ones))//max(size,1)-changes*SCALE
            if gain>table[e][m]:
                table[e][m]=gain
    return np.maximum.accumulate(np.maximum.accumulate(np.array(table),axis=0),axis=1)


def main(source,register):
    count=0
    for n in range(1,6):
        for word in product((0,1),repeat=n):
            assert np.array_equal(schedule(word,n,n+1),brute(word))
            count+=1
    print(count,'synthetic words match all capacities and budgets',flush=True)
    words,_=read(source,register)
    E,M=104,220
    data=[schedule(word,E,M) for word in words]
    result=fold(data,E,M)
    pairs=[]
    for e,r in enumerate(result):
        if r[-1]+len(words)<=0:
            continue
        m=boundary(r,len(words))
        pairs.append((e,m))
    print('boundary M by E',*(dict(pairs).get(e,'?') for e in range(E+1)))
    for d,x,y in [(4,29,19),(2,29,29)]:
        worst,e,m=max((score(x,y,e,m,d,1),e,m) for e,m in pairs)
        more=score(x,y,0,M+1,d,1)
        assert score(x,y,E+1,0,d,1)<F(1,20) and more<F(1,20)
        print(d,x,y,'maximum',float(worst),e,m,'exceeds .05',20*worst>1,'tail',float(more))
        print('scores before and at', (int(-result[e,m-1])/SCALE if m else '-'),int(-result[e,m])/SCALE)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))

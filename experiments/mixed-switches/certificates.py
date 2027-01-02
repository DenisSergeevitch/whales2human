"""Rebuild explicit witnesses locally. Only aggregate counts and risks are printed."""
from fractions import Fraction as Q
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent import read, changes, SCALE, boundary
from overflow import BAD, profiles, update, benefit, DESIGNS


def extend(word,prev,E,unit):
    simple=profiles(word,E,0,False)
    packet=profiles(word,E,unit,True)
    result=np.full_like(prev,BAD)
    cache=np.empty_like(prev)
    update(result,prev,simple,None,cache)
    update(result[1:],prev[:-1],packet,None,cache)
    return result


def probability(design,e,m,packs,unit):
    d,x,y=design
    f=lambda i: 1-Q(y,1000)+Q(y,1000*d**i)
    assert m>=packs*(1+unit)
    return (1-Q(x,1000))**e*f(1+unit)**packs*f(1)**(m-packs*(1+unit))


def double(words):
    E,M=104,322
    prev=np.zeros((3,E+1,M+1),dtype=np.int64)
    prev[1:]=BAD
    for v in words:
        prev=extend(v,prev,E,1)
    loose=benefit(words,E,M,2)[2]
    design=DESIGNS[0]
    for label,table in (('two-double upper',loose),('two-double witness',prev[2])):
        worst=[]
        for i,row in enumerate(table):
            if row[-1]+len(words)<=0:
                continue
            j=max(4,boundary(row,len(words)))
            worst.append((probability(design,i,j,2,1),i,j))
        risk,e,m=max(worst)
        assert risk>probability(design,0,M+1,2,1)
        assert risk>probability(design,E+1,4,2,1)
        print(label, float(risk),e,m,flush=True)
    return risk,e,m


def allocate(words,E,M,packs,unit):
    # Store aggregate optima for prefixes; recover one split backwards.
    init=np.zeros((packs+1,E+1,M+1),dtype=np.int64)
    init[1:]=BAD
    previous=[init]
    for word in words:
        previous.append(extend(word,previous[-1],E,unit))
    target=int(previous[-1][-1,E,M])
    assert target>=0
    chosen=[]
    k,x,y=packs,E,M
    for w in reversed(words):
        previous.pop()
        found=False
        for bit in range(min(k,1)+1):
            tile=profiles(w,x,unit if bit else 0,bool(bit))
            local=tile[:x+1,:y+1]
            r,c=local.shape
            right=previous[-1][k-bit,x::-1,y::-1][:r,:c]
            idx=np.argwhere(local+right==target)
            if len(idx):
                i,j=map(int,idx[0])
                # Keep the real contribution even if its integer value is negative.
                chosen.append((i,j,unit if bit else 0,int(local[i,j])))
                k,x,y=k-bit,x-i,y-j
                target=int(right[i,j])
                found=True
                break
        if not found:
            raise ValueError('No valid prefix split')
    assert (k,x,y,target)==(0,0,0,0)
    return chosen[::-1]


def corrected(word,e):
    # Keep one shortest-change prefix for each composition and endpoints.
    seen={(0,0,None,None):(0,())}
    n=len(word)
    for i,old in enumerate(word):
        next_step={}
        for (used,k,first,last),(edges,prefix) in seen.items():
            for bit in (0,1):
                u=used+(old!=bit)
                if u>e or u+n-i-1<e:
                    continue
                key=u,k+bit,bit if first is None else first,bit
                val=edges+int(last is not None and last!=bit)
                if key not in next_step or next_step[key][0]>val:
                    next_step[key]=val,(*prefix,bit)
        seen=next_step
    return seen.values()


def fill(word,m,unit,ones):
    # Changes are computed by traversing the slots. No endpoint formula.
    # The state is number of additions, inserted ones, and packet flag.
    states={(0,0,False):(0,())}
    for i in range(len(word)+1):
        next_step={}
        actions=[()]
        if m:
            actions += [(0,),(1,)]
        if unit:
            actions += [(0,)*(1+unit),(1,)*(1+unit)]
        near=word[max(0,i-1):i+1]
        for (a,o,p),(cost,slots) in states.items():
            for extra in actions:
                size=a+len(extra)
                new=o+sum(extra)
                if new>ones or size-new>m-ones or p and len(extra)>1:
                    continue
                key=size,new,p or len(extra)>1
                local=word[max(0,i-1):i]+extra+word[i:i+1]
                val=cost+changes(local)-changes(near)
                if key not in next_step or next_step[key][0]>val:
                    next_step[key]=val,slots+(extra,)
        states=next_step
    return states.get((m,ones,bool(unit)))


def local(word,e,m,unit,value):
    n=len(word)+m
    for edges,correct in corrected(word,e):
        for insert in range(m+1):
            a=sum(correct)+insert
            target=2*SCALE*a*(n-a)//n-value
            if target<SCALE*edges or target%SCALE:
                continue
            solution=fill(correct,m,unit,insert)
            if solution is not None and (edges+solution[0])*SCALE==target:
                return correct,solution[1]
    raise ValueError('Local construction failed')


def verify(words,design,E,M,packs,unit):
    split=allocate(words,E,M,packs,unit)
    d,x,y=design
    total=Q(0)
    escape=Q(1)
    edits=missed=multi=0
    for word,(e,m,u,val) in zip(words,split,strict=True):
        altered,slots=local(word,e,m,u,val)
        assert len(slots)==len(word)+1 and len(altered)==len(word)
        full=[]
        for i,extra in enumerate(slots):
            if len(extra)>1:
                assert len(extra)==unit+1 and len(set(extra))==1
                multi+=1
            missed+=len(extra)
            escape*=1-Q(y,1000)+Q(y,1000*d**len(extra))
            full.extend(extra)
            if i<len(word):
                if altered[i]!=word[i]:
                    edits+=1
                    escape*=1-Q(x,1000)
                full.append(altered[i])
        score=changes(full)-Q(2*sum(full)*(len(full)-sum(full)),len(full))
        assert (-score*SCALE)//1==val
        total+=score
    assert (edits,missed,multi)==(E,M,packs)
    assert total<=0 and escape==probability(design,E,M,packs,unit)
    print('verified q=1/'+str(d),'extra per packet',unit,'packets',packs,
          'edits',edits,'misses',missed,'score',float(total),
          'escape probability',float(escape),'above .05',20*escape>1,flush=True)
    return escape


def main(source,register):
    words,_=read(source,register)
    assert 20*verify(words,DESIGNS[1],67,87,1,1)>1
    assert 20*verify(words,DESIGNS[0],48,148,1,2)>1
    risk,e,m=double(words)
    assert risk==verify(words,DESIGNS[0],e,m,2,1)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))

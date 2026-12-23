"""Sharp finite-sample counts under coherent joint unknown-label assignments.
Reads only the private TSV materialized by audit.py. Does NOT reconstruct a whale's category.
"""
from collections import Counter
import itertools,json,sys
from pathlib import Path

def unpack(path):
    rows=[]; tags=[]; known={}
    for line in Path(path).read_text().splitlines():
        a,p,b,av,pv,bv,ta,tb,busy=line.split();ids=tuple(map(int,(a,p,b)))
        for k,v in zip(ids,(av,pv,bv)):
            assert known.get(k,v)==v
            known[k]=v
        rows.append(ids);tags.append(ta[:5])
    return rows,tags,known

def metrics(rows,lab):
    own=sum(lab[b]==lab[p] for a,p,b in rows)
    caller=sum(lab[b]==lab[a] for a,p,b in rows)
    return own,caller,own-caller

def partitions(ids,lab,binary):
    """Restricted-growth strings with pinned names 0 and 1 (unknowns can use 2,3,...)."""
    def walk(pos,next_new):
        if pos==len(ids):
            yield lab
            return
        i=ids[pos]
        for v in range(2 if binary else next_new+1):
            lab[i]=v
            yield from walk(pos+1,max(next_new,v+1))
        del lab[i]
    yield from walk(0,2)

def solve(rows,known,binary):
    known={i:known[i] for row in rows for i in row};missing={i for i,v in known.items() if v=='?'}
    fixed={i:'ai'.index(v) for i,v in known.items() if i not in missing}
    base=[r for r in rows if not set(r)&missing]
    lo=list(metrics(base,fixed));hi=lo.copy();components=[]
    # If no unknown occurs in two subsets, each can attain its own extrema separately.
    left=missing.copy()
    while left:
        cur={min(left)}
        while True:
            new=cur|{i for row in rows if set(row)&cur for i in row if i in missing}
            if new==cur:break
            cur=new
        left-=cur
        subset=[r for r in rows if set(r)&cur]; k=list(sorted(cur));components.append(len(k))
        vs=[metrics(subset,l) for l in partitions(k,fixed.copy(),binary)]
        for i in range(3):
            lo[i]+=min(v[i] for v in vs);hi[i]+=max(v[i] for v in vs)
    return {'n':len(rows),'missing_ids':len(missing),'component_sizes':components,
            'own': [lo[0],hi[0]],'caller':[lo[1],hi[1]],'own_minus_caller':[lo[2],hi[2]]}

def selftest():
    # Including a third class cannot improve the winner when A=p, nor create agreement.
    rows=[(1,2,3),(3,2,4),(2,3,1)]
    for known in [{1:'a',2:'i',3:'?',4:'?'},{1:'a',2:'a',3:'?',4:'i'}]:
        missing=[i for i,v in known.items() if v=='?']
        for binary in [True,False]:
            brute=[metrics(rows,{**known,**dict(zip(missing,s))}) for s in itertools.product(
                   ('a','i') if binary else ('a','i',*(str(i) for i in missing)),repeat=len(missing))]
            res=solve(rows,known,binary)
            for i,k in enumerate(('own','caller','own_minus_caller')):
                assert res[k]==[min(x[i] for x in brute),max(x[i] for x in brute)]
if __name__=='__main__':
    selftest();rows,tags,known=unpack(sys.argv[1])
    by={'all':rows,'without_spent_091':[r for r,t in zip(rows,tags) if t!='sw091'],
        **{t:[r for r,dt in zip(rows,tags) if dt==t] for t in sorted(set(tags))}}
    print(json.dumps({name:{'binary':solve(rs,known,True),'arbitrary':solve(rs,known,False)}
                      for name,rs in by.items()},sort_keys=True,indent=2))

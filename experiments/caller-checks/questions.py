"""Write an E=2 decision tree per component to a private directory."""
import json
from pathlib import Path
import runpy
import sys
from functools import cache

lib=runpy.run_path(str(Path(__file__).with_name('carry.py')))
s=lib['seq']


def construct(data,edges,cap,tail,depth):
    rows=[(m,p,t) for m,(p,t) in sorted(data.items()) if p<=cap]
    questions=[]
    for j in range(len(edges)):
        questions.append(sum(1<<i for i,(m,p,t) in enumerate(rows) if m&(1<<j)))
    counts=[0]*(cap+1)
    outcomes={}
    for i,(m,p,t) in enumerate(rows):
        counts[p]|=1<<i
        outcomes[t]=outcomes.get(t,0)|(1<<i)
    flag=[outcomes[t] for m,p,t in rows]
    visits=0

    @cache
    def find(S,limit):
        nonlocal visits
        visits+=1
        if visits>2_000_000:
            raise OverflowError('tree cap')
        used=next(j for j,v in enumerate(counts) if S&v)
        remaining=limit-tail[cap-used]
        if remaining<0:
            return None
        index=(S&-S).bit_length()-1
        if S&~flag[index]==0:
            return dict(debit=used,d=rows[index][2])
        if not remaining:
            return None
        if remaining<9 and sum(bool(S&counts[used]&v) for v in outcomes.values())>2**remaining:
            return None
        ranked=[]
        for j,test in enumerate(questions):
            yes=S&test
            no=S^yes
            if yes and no:
                ranked.append((max(yes.bit_count(),no.bit_count()),j,no,yes))
        for _,j,no,yes in sorted(ranked):
            left=find(no,limit-1)
            if left is not None:
                right=find(yes,limit-1)
                if right is not None:
                    return dict(ask=edges[j],different=left,same=right)
        return None

    tree=find((1<<len(rows))-1,depth)
    assert tree is not None
    find.cache_clear()
    hi=0
    for bits,cost,wanted in rows:
        node=tree
        asked=set()
        while 'ask' in node:
            j=edges.index(node['ask'])
            assert j not in asked
            asked.add(j)
            node=node['same' if bits&(1<<j) else 'different']
        assert node['debit']<=cost and node['d']==wanted
        hi=max(hi,len(asked)+tail[cap-node['debit']])
    assert hi<=depth
    return tree


def run(folder,reader,destination):
    items=[]
    for date,line,a,b,ends in lib['blocks'](folder,reader):
        if not ends:
            continue
        _,opts=lib['costs'](a,b,ends,2)
        for g,patterns in lib['panels'](ends,opts,2):
            items.append(((line,g[0],date),g,s['table'](g,patterns)))
    tasks=[]
    tail=[0,0,0]
    for key,g,data in sorted(items,key=lambda x:(x[0][0] in (2163,3537),x[0])):
        next_cost=lib['extend'](data,tail)
        pairs=s['edges'](g)[2]
        roots=[construct(data,pairs,c,tail,next_cost[c]) for c in range(3)]
        tasks.append(dict(date=key[2],first_left_line=key[0],ends=g,roots=roots))
        tail=next_cost
    assert tail==[26,33,122]
    text=json.dumps(tasks[::-1],sort_keys=True,separators=(',',':'))+'\n'
    with Path(destination).open('x',encoding='utf-8',newline='\n') as out:
        out.write(text)
    print('components',len(tasks),'trees',3*len(tasks),'upper limits',*tail)


if __name__=='__main__':
    run(*sys.argv[1:])

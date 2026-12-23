"""Independent proof of extrema: enumerate equality *edges*, not class assignments."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

def extremes(rows,binary):
    known={k:v for r in rows for k,v in zip(r[:3],r[3:]) if v!='?'}
    def group(k):return known.get(k,k)
    def eq(x,y):
        x,y=group(x),group(y)
        if x==y:return 1
        if x in ('a','i') and y in ('a','i'):return 0
        return tuple(sorted((x,y),key=str))
    features=[(eq(p,b),eq(a,b)) for a,p,b,*_ in rows]
    edges=sorted({e for pair in features for e in pair if isinstance(e,tuple)},key=str)
    low=[len(rows)]*3;high=[-len(rows)]*3
    for bits in product((0,1),repeat=len(edges)):
        pars={v:v for e in edges+[('a','i')] for v in e}
        def top(i):
            while pars[i]!=i:i=pars[i]
            return i
        for (i,j),bit in zip(edges,bits):
            if bit:pars[top(i)]=top(j)
        neq=[(top(i),top(j)) for i,j in [('a','i')]+[e for e,b in zip(edges,bits) if not b]]
        if any(i==j for i,j in neq):continue
        if binary:
            # Unequal edges must be two-colourable; anchors a and i have an unequal edge.
            G={k:set() for e in neq for k in e}
            for i,j in neq:G[i].add(j);G[j].add(i)
            colors={};ok=True
            for root in G:
                if root in colors:continue
                colors[root]=0;stack=[root]
                while stack:
                    i=stack.pop()
                    for j in G[i]:
                        if j not in colors:colors[j]=1-colors[i];stack.append(j)
                        elif colors[j]==colors[i]:ok=False
            if not ok:continue
        h=dict(zip(edges,bits)); x=sum(h.get(a,a) for a,b in features); y=sum(h.get(b,b) for a,b in features)
        for j,val in enumerate((x,y,x-y)):
            low[j]=min(val,low[j]);high[j]=max(val,high[j])
    return list(zip(low,high))
if __name__=='__main__':
    import json
    # Parse own independent SQL output; no primary audit nor dynamic-program import.
    import runpy
    f=runpy.run_path(str(Path(__file__).with_name('verify.py')))
    r,ignore=f['independently'](Path(sys.argv[1]))
    # Dates are deliberately not inferred from spectrum.
    import csv
    with open(Path(sys.argv[1])/'dswp-2014-2016-retagged-maor-2025.csv',newline='') as s:
        tag={i:v['Tag'][:5] for i,v in enumerate(csv.DictReader(s),2)}
    reference=json.loads(Path(sys.argv[2]).read_text())
    for name,subset in [('all',r),('without_spent_091',[x for x in r if tag[x[0]]!='sw091'])]+[
          (t,[x for x in r if tag[x[0]]==t]) for t in sorted({tag[x[0]] for x in r})]:
        for typ in ['binary','arbitrary']:
            est=extremes(subset,typ=='binary');expect=reference[name][typ]
            assert [list(pair) for pair in est]==[expect[k] for k in ['own','caller','own_minus_caller']]
    print('Both label spaces, all dates and date deletions: exact equality-edge checks agree.')

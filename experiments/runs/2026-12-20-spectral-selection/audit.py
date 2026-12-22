"""Selection sensitivity for T-168. No network, dependencies or data redistribution."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import csv, hashlib, json, statistics, sys

T = 10**9  # integer ns; times are far coarser in the source
TIM = 'dswp-2014-2016-retagged-maor-2025.csv'
HASH = {TIM:'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'codamd.csv':'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
        'codasp.csv':'770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b'}
PAIRS = [('sw'+x, 'sw'+x[:3]+y) for x,y in
         [('106a','b'),('119a','b'),('078a','b'),('078a','c'),('078b','c'),
          ('090a','b'),('091a','b'),('100a','b')]]
def inp(root,name):
    f = root/name
    if hashlib.sha256(f.read_bytes()).hexdigest() != HASH[name]: raise ValueError(name)
    with f.open(newline='') as s: return list(csv.DictReader(s))
def idx(xs,k):
    out = {x[k]:x for x in xs}
    if len(out)!=len(xs): raise ValueError('nonunique '+k)
    return out
def ns(s): return round(float(s)*T)
@dataclass(frozen=True)
class C:
    i:int; tag:str; rec:str; start:int; stop:int; n:int; gaps:tuple; focal:bool
    v:str; why:str; auto:str; name:str; sname:str; valid:bool; specf:bool
def read(root):
    m=idx(inp(root,'codamd.csv'),'codanum'); a=idx(inp(root,'codasp.csv'),'codanum')
    s=inp(root,TIM); idx(s,'codaNUM2018'); out=defaultdict(list)
    for i,r in enumerate(s,2):
        if not r['TagOnTime'] or not any(r['Tag'] in pair for pair in PAIRS): continue
        h,mm,ss=map(int,r['TagOnTime'].split(':'))
        start=(h*3600+mm*60+ss)*T+ns(r['TsTo']); n=int(r['nClicks'])
        gaps=tuple(ns(r['ICI'+str(j)]) for j in range(1,min(n,41)))
        k=r['codaNUM2018']; meta=m.get(k,{}); mv=meta.get('handv','')
        why=('no-source-row' if not meta else 'duration-mismatch' if
             abs(ns(meta['Duration'])-ns(r['Duration']))>T//1000 else
             'not-binary' if mv not in ('a','i') else 'labelled')
        av=a.get(k,{}).get('autovbycoda','')
        out[r['Tag']].append(C(i,r['Tag'],r['REC'],start,start+sum(gaps),n,gaps,
            r['Focal']=='1.0',mv if why=='labelled' else '?',why,
            av if av in ('a','i') and why!='duration-mismatch' else '?',
            meta.get('whale',''),r['Name'],2<=n<=41 and all(x>0 for x in gaps)
            and ((r['Whale']=='1')==(r['Focal']=='1.0')),
            meta.get('focal')=='True'))
    for c in out.values(): c.sort(key=lambda v:v.start)
    return out
def clock(x,y):
    # Same equal-length gap fingerprint and densest one-second bin as parent;
    # all comparisons before looking at spectral labels.
    y_by=defaultdict(list)
    for j in y:
        if j.n>=3: y_by[j.n].append(j)
    h=[]
    for i in x:
        for j in y_by[i.n]:
            dt=j.start-i.start
            if abs(dt)<4000*T and all(abs(g-l)<=T//500 for g,l in zip(i.gaps,j.gaps)):
                h.append((dt,i,j))
    if not h:return None,0,set()
    mode=Counter(dt//T for dt,_,_ in h).most_common(1)[0][0]
    near=[x for x,_,_ in h if (mode-1)*T<=x<=(mode+2)*T]
    if len(near)<5:return None,len(near),set()
    off=statistics.median(near)
    disputed={k.i for dt,i,j in h if abs(dt-off)<=T and i.focal and j.focal for k in (i,j)}
    return off,len(near),disputed
def collect(calls):
    audit=Counter(); clocks={}; out=[]
    for x,y in PAIRS:
        off,n,conflict=clock(calls[x],calls[y]); key=x+'-'+y
        clocks[key]=[round(off/T,6) if off is not None else None,n]
        for u,v,shift in ((x,y,off),(y,x,None if off is None else -off)):
            A=[c for c in calls[u] if c.focal]; B=[c for c in calls[v] if c.focal]
            for b in B:
                if off is None: audit['no clock']+=1; continue
                # All times in B's clock: add shift to A.
                before=[c for c in A if c.stop+shift<b.start]
                a=max(before,key=lambda c:c.stop,default=None)
                if not a or b.start-a.stop-shift>10*T: audit['no recent A']+=1; continue
                a0=a.start+shift
                busy=any(c.i!=b.i and (a0<=c.start<b.start or c.start<a0<c.stop) for c in B)
                if busy: audit['B active']+=1; continue
                history=[c for c in B if c.stop<=a0]
                p=max(history,key=lambda c:c.stop,default=None)
                if not p or a0-p.stop>60*T: audit['no prior B']+=1; continue
                if {a.i,p.i,b.i}&conflict: audit['dual focal conflict']+=1; continue
                newer=any(a.stop<c.start<b.start-shift for c in A)
                out.append((a,p,b,b.start-a.stop-shift,newer))
    return clocks,audit,out
def num(rows):
    return dict(sorted(Counter(rows).items()))
def score(rows):
    # Only A and earlier B require manual a/i; b may be missing.
    z=[(a,p,b) for a,p,b,*_ in rows if a.v!='?' and p.v!='?']
    r=sum(p.v==b.v for a,p,b in z); u=sum(b.v=='?' for a,p,b in z)
    dis=[(a,p,b) for a,p,b in z if a.v!=p.v]
    m=sum(a.v==b.v for a,p,b in dis); w=sum(b.v=='?' for a,p,b in dis)
    return {'eligible':len(rows),'known_context':len(z),'own_repeat':[r,r+u,len(z)],
            'caller_copy_if_disagree':[m,m+w,len(dis)],
            'known_context_target_missing':num(b.why for a,p,b in z if b.v=='?'),
            'machine_among_missing':num(b.auto for a,p,b in z if b.v=='?')}
def graph_bounds(rows,endpoint):
    # For the secondary identification question, assume every missing label is actually
    # binary and select ONE value per unique coda across all motifs. Compute minimum
    # and maximum total agreements, not rowwise loose extrema.
    G=defaultdict(Counter); observed={}
    for a,p,b,*_ in rows:
        c={'own':p,'caller':a}[endpoint]
        assert c.i!=b.i
        for x in (c,b):
            if x.v!='?': observed[x.i]=x.v
        G[c.i][b.i]+=1; G[b.i][c.i]+=1
    # Exact tree dynamic program. Raise on nonforests (do NOT report an approximation).
    seen=set(); total=[0,0]; comps=0
    def walk(i,parent):
        if i in seen: raise ValueError('nonforest; no tree bound')
        seen.add(i); ans={l:[0,0] for l in 'ai' if i not in observed or observed[i]==l}
        for j,w in G[i].items():
            if j==parent:continue
            child=walk(j,i)
            for l,vals in ans.items():
                for ix,op in enumerate((min,max)):
                    vals[ix]+=op(v[ix]+w*(l==k) for k,v in child.items())
        return ans
    for i in list(G):
        if i not in seen:
            comps+=1; states=walk(i,None)
            total[0]+=min(v[0] for v in states.values());total[1]+=max(v[1] for v in states.values())
    return [*total,len(rows),len(seen),comps]
def analyze(root):
    clocks,drop,rows=collect(read(root))
    dates=sorted({a.tag[:5] for a,*_ in rows}); by={}
    for d in dates:
        by[d]=score([x for x in rows if x[0].tag[:5]==d])
    words='A,p,b; 1=manual binary'
    outs={'clocks':[clocks], 'all_wearer_candidates_by_pair_direction':len(rows)+sum(drop.values()),
          'prior_exclusions':dict(sorted(drop.items())), 'availability_'+words:num(
              ''.join('0' if c.v=='?' else '1' for c in (a,p,b)) for a,p,b,*_ in rows),
          'primary':score(rows),'date':by,'direction':{},'sensitivity':{},
          'primary_unique_b':len({b.i for a,p,b,*_ in rows if a.v!='?' and p.v!='?'})}
    for pair in sorted({(a.tag,b.tag) for a,p,b,*_ in rows}):
        outs['direction']['>'.join(pair)]=score([t for t in rows if (t[0].tag,t[2].tag)==pair])
    known_names=lambda a,p,b: (all(c.specf and c.name and c.name==c.sname for c in (a,p,b))
                                and p.name==b.name and p.name!=a.name)
    for name,sub in {
        'no-spent-091':[t for t in rows if t[0].tag[:5]!='sw091'],
        'gap-at-least-1s':[t for t in rows if t[3]>=T],
        'no-new-A':[t for t in rows if not t[4]],
        'name-confirmed':[t for t in rows if known_names(*t[:3])],
        'same-recording-B-history-and-target':[t for t in rows if t[1].rec==t[2].rec],
        'valid-anchors':[t for t in rows if all(c.valid for c in t[:3])],
    }.items(): outs['sensitivity'][name]=score(sub)
    outs['binary_forest_agreements']={}
    for name in ('own','caller'):
        try: outs['binary_forest_agreements'][name]=graph_bounds(rows,name)
        except ValueError: outs['binary_forest_agreements'][name]='not a forest; no bound computed'
    return outs,rows
if __name__=='__main__':
    out,rows=analyze(Path(sys.argv[1]));print(json.dumps(out,sort_keys=True,indent=2))
    if len(sys.argv)>2:
        # Local audit keys. Do not commit target labels or input rows.
        with open(sys.argv[2],'w') as f:
            for a,p,b,lag,busy in rows:
                print(a.i,p.i,b.i,a.v,p.v,b.v,a.tag,b.tag,int(busy),sep='\t',file=f)

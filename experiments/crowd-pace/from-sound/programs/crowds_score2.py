"""crowds_score2.py : score of crowds.py. Differs from crowds_score.py in one line: each arm takes its own lone rows, so a whale alone weighs 12, not 24. Slope of the page over all tracks found in crowds of whales recorded alone, minus the slope of the known intervals on the true number; one value for each fold (whales of whole days), mean and 98.33% t-interval over the ten folds"""
import csv,glob,pickle,sys
import numpy as np
from scipy import stats
G=('0','1','2-3','4-7'); ROUNDS=12; pct=lambda s:100*np.expm1(s); D=[]
for r in ('384','705'):
    R=pickle.load(open(f'{r}-all.pkl','rb'))['rec']; J={int(j['crowd']):j for j in csv.DictReader(open(f'crowds-{r}.csv'))}; got=[o for f in sorted(glob.glob(f'crowds-{r}.*.pkl')) for o in pickle.load(open(f,'rb'))]; assert sorted(o['crowd'] for o in got)==sorted(J)
    for o in got:
        j=J[o['crowd']]; D.append(dict(fold=(r,int(j['fold'])),arm=j['arm'],g=j['group'],known=np.log([R[n]['whales'][0]['interval'] for n in j['members'].split()]),tracks=o['tracks']))
def slope(v):
    x,y,w=(np.array(q,float) for q in zip(*v)); x=x-np.average(x,weights=w); return (w*x*(y-np.average(y,weights=w))).sum()/(w*x*x).sum()
def fold(C,even):
    T=[];O=[];K=[];P=[];X=[]
    for c in C:
        t=[q for q in c['tracks'] if not even or q['uneven']<.10]; w=ROUNDS if c['g']=='0' else 1; k=len(c['known']); P+=[(np.log2(k),y,w) for y in c['known']]
        for q in t:
            z=(np.log2(len(t)),np.log(q['interval']),w); T.append(z); X.append((np.log2(k),z[1],w))
            if q['member']>=0: O.append(z); K.append((z[0],c['known'][q['member']],w))
    p,t,o,k=map(slope,(P,T,O,K)); return [t-p,o-k,k-p,t-o,slope(X)-p,p]
NAMES=('bias for each doubling, whales as the finder counts them','a) intervals of whales that are found, against their own','b) which whales are found, their known intervals','b) tracks of no whale','bias, by the true number of whales','(slope of the known intervals on the true number)')
def ci(v): v=pct(np.array(v)); h=stats.t.ppf(.5+.9833/2,len(v)-1)*v.std(ddof=1)/np.sqrt(len(v)); return v.mean(),v.mean()-h,v.mean()+h
def verdict(m,lo,hi,pub,lim):
    z=2.394; sd=np.hypot((hi-lo)/2/z,(pub[2]-pub[1])/2/z); rest=pub[0]-m-z*sd,pub[0]-m+z*sd
    return ('it does not' if lo>-lim else 'the crowd explains the effect' if hi<0 and m<=pub[0]/2 and rest[1]>=0 else 'a part of it' if hi<0 else 'undecided')+f'; the page minus the bias {pub[0]-m:+.2f}% ({rest[0]:+.2f} to {rest[1]:+.2f})'
for arm,title in (('lot','COMPANIONS BY LOT'),('close','COMPANIONS FROM CLOSE DIRECTIONS')):
    C=[d for d in D if d['arm']==arm]; folds=sorted({d['fold'] for d in C}); print(f"\n{title}: {len(C)} crowds, {sum(len(d['tracks']) for d in C)} tracks")
    for even in (False,True):
        V=np.array([fold([d for d in C if d['fold']==f],even) for f in folds]); print(' Even tracks only' if even else ' All tracks')
        for k,n in enumerate(NAMES):
            m,lo,hi=ci(V[:,k]); print(f'  {n:58s} {m:+.2f}% ({lo:+.2f} to {hi:+.2f})'+(f'  folds {np.round(pct(V[:,k]),1).tolist()}' if k in (0,3) else ''))
            if k==0: print('  VERDICT by the rule of the plan:',verdict(m,lo,hi,*(((-2.3,-3.6,-1.2),.6) if not even else ((-2.6,-4.0,-1.3),.65))))
        for r in ('384','705'): print(f'   AMAR{r} alone: %+.2f%%'%pct(np.mean([v[0] for v,f in zip(V,folds) if f[0]==r])))
    med=np.median([d['known'][0] for d in C if d['g']=='0'])
    for g in G:
        c=[d for d in C if d['g']==g]; kn=np.concatenate([d['known'] for d in c]); hit=np.concatenate([[k in {q['member'] for q in d['tracks']} for k in range(len(d['known']))] for d in c]); own=[(np.log(q['interval'])-d['known'][q['member']],q['uneven']) for d in c for q in d['tracks'] if q['member']>=0]; no=[np.log(q['interval']) for d in c for q in d['tracks'] if q['member']<0]; e=np.array([q[0] for q in own]); n=len(own)+len(no)
        print(f'  others {g:3s}: {len(c)} crowds, {len(kn)} whales, found {hit.mean():.1%} (faster half {hit[kn<=med].mean():.1%}, slower half {hit[kn>med].mean():.1%}); interval against their own: median {pct(np.median(e)):+.2f}%, mean {pct(e.mean()):+.2f}%, off by over 10% {np.mean(abs(e)>.1):.1%} ({(e<-.1).sum()} shorter, {(e>.1).sum()} longer); uneven {np.mean([not q[1]<.1 for q in own]):.1%}, of all tracks {np.mean([not q["uneven"]<.1 for d in c for q in d["tracks"]]):.1%}; tracks of no whale {len(no)} = {len(no)/n:.1%} of all, geometric mean {np.exp(np.mean(no)) if no else np.nan:.3f} s; all tracks {np.exp(np.mean([np.log(q["interval"]) for d in c for q in d["tracks"]])):.4f} s, whales as known {np.exp(kn.mean()):.4f} s')

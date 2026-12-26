"""score3.py : the score of the plan with its repair and the note of 06:19 UTC. Reads mixes2-RECORDER.pkl and RECORDER-all.pkl of both recorders in the current folder; prints everything the plan names.
Interval that carries the verdict: 2.394 spreads (98.33%), spread = root of (lone whales by whole days drawn anew)^2 + (hosts by whole days drawn anew)^2 - (mixes drawn one by one)^2, never less than the largest single spread."""
import os,pickle,sys
import numpy as np
RECS=sys.argv[1:] or ['384','705']; LEVEL,Z,REPS,G=98.33,2.394,2000,('0','1','2-3','4-8'); M=[]; U={}
for r in RECS:
    for m in sorted(pickle.load(open(f'mixes2-{r}.pkl','rb')),key=lambda m:int(m['mix'])): m['rec']=r; M.append(m)
    U[r]=pickle.load(open(f'{r}-all.pkl','rb'))['rec']
N=len(M); lone=sorted({(m['rec'],m['lone']) for m in M}); host=sorted({(m['rec'],m['group'],m['host']) for m in M}); iL={k:i for i,k in enumerate(lone)}; iH={k:i for i,k in enumerate(host)}
a=np.array([iL[m['rec'],m['lone']] for m in M]); b=np.array([iH[m['rec'],m['group'],m['host']] for m in M]); R=np.array([RECS.index(m['rec']) for m in M]); g=np.array([G.index(m['group']) for m in M]); cell=a*4+g
day=lambda n:n.split('.')[1][:8]
def draw(rng,strata,unit):
    """REPS draws of whole units with replacement within each stratum; how often each element comes"""
    unit=np.array([f'{s} {u}' for s,u in zip(strata,unit)]); names,ix=np.unique(unit,return_inverse=True); st=np.array([n.split(' ')[0] for n in names]); c=np.zeros((REPS,len(names)))
    for s in np.unique(st): k=np.flatnonzero(st==s); c[:,k]=rng.multinomial(len(k),np.full(len(k),1/len(k)),REPS)
    return c[:,ix]
rng=np.random.default_rng(0); sL=[k[0] for k in lone]; sH=[k[0]+'/'+k[1] for k in host]; dL=[day(k[1]) for k in lone]; dH=[day(k[2]) for k in host]
def weights(wl,wh,wm=1):
    """every whale counts the same in each of the four groups; a whale without a host in one of them sits this draw out"""
    q=wh[:,b]*wm; D=np.stack([np.bincount(cell,x,4*len(lone)) for x in q]); ok=(D.reshape(len(D),-1,4)>0).all(2); return (wl*ok)[:,a]*q/np.where(D>0,D,1)[:,cell]
one=lambda n,k:np.ones((n,k)); nL,nH=len(lone),len(host)
B=dict(asis=weights(one(1,nL),one(1,nH)),whales=weights(draw(rng,sL,range(nL)),one(REPS,nH)),hosts=weights(one(REPS,nL),draw(rng,sH,range(nH))),both=weights(draw(rng,sL,range(nL)),draw(rng,sH,range(nH))),
    whaledays=weights(draw(rng,sL,dL),one(REPS,nH)),hostdays=weights(one(REPS,nL),draw(rng,[k[0] for k in host],dH)),mixes=weights(one(REPS,nL),one(REPS,nH),draw(rng,[m['rec'] for m in M],range(N))))
W=np.vstack(list(B.values())); at=np.cumsum([0]+[len(x) for x in B.values()]); part={k:slice(at[i],at[i+1]) for i,k in enumerate(B)}; w0=W[0].copy(); del B
known=np.log([U[m['rec']][m['lone']]['whales'][0]['interval'] for m in M]); allm=np.arange(N)
def cov(mix,x,y,w=None):
    """for every draw the author's slope (crowd.slope): log interval y on x, centred within the recorder"""
    mix,x,y=np.asarray(mix),np.asarray(x,float),np.asarray(y,float); w=np.ones(len(x)) if w is None else np.asarray(w,float); num=den=0
    for r in range(len(RECS)):
        k=R[mix]==r
        if not k.any(): continue
        n,sx,sy,sxy,sxx=(W@np.bincount(mix[k],w[k]*v[k],N) for v in (np.ones(len(x)),x,y,x*y,x*x)); num=num+sxy-sx*sy/n; den=den+sxx-sx*sx/n
    return num/den
pct=lambda s:100*np.expm1(s)
def ci(v,name,show=True):
    s={k:np.nanstd(v[p]) for k,p in part.items() if k!='asis'}; old=max(s['whales'],s['hosts']); se=max(np.sqrt(max(s['whaledays']**2+s['hostdays']**2-s['mixes']**2,0)),old,s['whaledays'],s['hostdays'])
    r=dict(value=v[0],vote=(v[0]-Z*se,v[0]+Z*se),larger=(v[0]-Z*old,v[0]+Z*old),both=tuple(np.nanpercentile(v[part['both']],[50-LEVEL/2,50+LEVEL/2])))
    if show: print(f"  {name:72s} {v[0]:+.2f}% ({r['vote'][0]:+.2f} to {r['vote'][1]:+.2f}) | larger of two spreads ({r['larger'][0]:+.2f} to {r['larger'][1]:+.2f}) | both at once ({r['both'][0]:+.2f} to {r['both'][1]:+.2f})")
    return r
def verdict(r,pub,lim):
    for how in ('vote','larger','both'):
        lo,hi=r[how]; sd=np.hypot((hi-lo)/2/Z,(pub[2]-pub[1])/2/Z); rest=pub[0]-r['value']-Z*sd,pub[0]-r['value']+Z*sd
        v='it does not' if lo>-lim else 'the crowd explains the effect' if hi<0 and r['value']<=pub[0]/2 and rest[1]>=0 else 'a part of it' if hi<0 else 'undecided'
        print(f"  {'VERDICT' if how=='vote' else '   by '+dict(larger='the larger of two spreads',both='both at once')[how]}: {v}; the page minus the bias {pub[0]-r['value']:+.2f}% ({rest[0]:+.2f} to {rest[1]:+.2f})")
PUB={False:((-2.3,-3.6,-1.2),.6),True:((-2.6,-4.0,-1.3),.65)}
def rows(even=False):
    """tracks of the planted whale or of no whale: mix, log interval, log2(1 + others) as the finder counts them, the same as counted in the host before mixing, planted?"""
    out=[]
    for i,m in enumerate(M):
        T=[t for t in m['tracks'] if not even or t['uneven']<.10]; H=[w for w in U[m['rec']][m['host']]['whales'] if not even or w['uneven']<.10]
        out+=[(i,np.log(t['interval']),np.log2(len(T)),np.log2(1+len(H)),t['which']=='planted') for t in T if t['which'][:4]!='host']
    i,y,xf,xh,p=map(np.array,zip(*out)); return i,y,xf,xh,p.astype(bool)
def others(even=False):
    f=[sum((not even or t['uneven']<.10) and t['which']!='planted' for t in m['tracks']) for m in M]; h=[sum(not even or w['uneven']<.10 for w in U[m['rec']][m['host']]['whales']) for m in M]; return np.log2(1+np.array(f)),np.log2(1+np.array(h))
def renorm(keep):
    """weights that leave mixes out and let the others of the same whale and group take their place"""
    s=np.bincount(cell,w0*keep,4*nL)/np.maximum(np.bincount(cell,w0,4*nL),1e-9); ok=(s.reshape(-1,4)>0).all(1)[a]; return keep*ok/np.where(s>0,s,1)[cell]
if __name__=='__main__':
    print(N,'mixes,',nL,'lone whales of',len(set(zip(sL,dL))),'days,',nH,'host recordings of',len(set(zip([k[0] for k in host],dH))),'days;',{x:int((g==i).sum()) for i,x in enumerate(G)})
    print('Noise of the mix over that of the lone recording, dB, mean by group',[round(float(np.average([m['noise']-U[m['rec']][m['lone']]['noise'] for i,m in enumerate(M) if g[i]==k],weights=w0[g==k])),2) for k in range(4)])
    for even in (False,True):
        i,y,xf,xh,pl=rows(even); of,oh=others(even); pub,lim=PUB[even]
        print(f"\n{'EVEN TRACKS ONLY' if even else 'ALL TRACKS'}: {pl.sum()} tracks of planted whales in {len(set(i[pl]))} of {N} mixes, {(~pl).sum()} tracks of no whale. The page: {pub[0]}% ({pub[1]} to {pub[2]})")
        verdict(ci(pct(cov(i,xf,y)-cov(allm,of,known)),'MAIN: bias for each doubling, others as the finder counts them'),pub,lim)
        ci(pct(cov(i,xf,y)),'   slope of the tracks found'); ci(pct(cov(allm,of,known)),'   slope of a perfect finder on the same mixes'); kn=known[i]
        ci(pct(cov(i[pl],xf[pl],y[pl])-cov(i[pl],xf[pl],kn[pl])),'a) intervals of planted whales that are found, against their own')
        ci(pct(cov(i[pl],xf[pl],kn[pl])-cov(allm,of,known)),'b) which planted whales are found, their known intervals'); ci(pct(cov(i,xf,y)-cov(i[pl],xf[pl],y[pl])),'b) tracks of no whale')
        verdict(ci(pct(cov(i,xh,y)-cov(allm,oh,known)),'others as counted in the host before mixing'),pub,lim)
        ci(pct(cov(i,xf,y)-cov(allm,oh,known)),'tracks on the finder\'s count, known intervals on the count before mixing')
        ci(pct(cov(i,xf,y,np.where(pl,1,1/2**xh))-cov(allm,of,known)),'tracks of no whale weigh 1/(1 + whales of the host)')
    i,y,xf,xh,pl=rows(); of,oh=others(); own=np.exp(known); med=np.median([U[r][n]['whales'][0]['interval'] for r,n in lone]); hit=np.zeros(N,bool); hit[i[pl]]=True
    print('\nBy whales of the host (all tracks; median interval of the lone whales %.3f s)'%med)
    for k,name in enumerate(G):
        m=g==k; j=pl&(g[i]==k); d=y[j]-known[i[j]]; v=w0[i[j]]; q=lambda c:f'{np.average(hit[m&c],weights=w0[m&c]):.1%} of {int((m&c).sum())}'; t=~pl&(g[i]==k)
        print(f"  {name:4s} finder counts {np.average(2**of[m]-1,weights=w0[m]):.2f} others; planted found {q(np.ones(N,bool))}: faster half {q(own<=med)}, slower half {q(own>med)}, 0.8 s and over {q(own>=.8)}; interval against alone: median {pct(np.median(d)):+.2f}%, mean {pct(np.average(d,weights=v)):+.2f}%, off by over 2%: {np.average(abs(d)>.02,weights=v):.1%}, over 10%: {np.average(abs(d)>.1,weights=v):.1%} ({(d<-.1).sum()} shorter, {(d>.1).sum()} longer); uneven {np.average([not t['uneven']<.1 for ii in np.flatnonzero(m) for t in M[ii]['tracks'] if t['which']=='planted'],weights=v):.1%}; tracks of no whale {t.sum()} in {m.sum()} mixes, median interval {np.exp(np.median(y[t])) if t.any() else np.nan:.3f} s; geometric mean, planted found and no whale {np.exp(np.average(y[g[i]==k],weights=w0[i[g[i]==k]])):.4f} s, of all planted whales as known {np.exp(np.average(known[m],weights=w0[m])):.4f} s")
    print('\nOther readings named in the plan and its notes (all tracks)'); wa=(np.array([2442,1808,2260,1650])/np.bincount(g,w0,minlength=4))[g]
    ci(pct(cov(i,xf,y,wa[i])-cov(allm,of,known,wa)),"main, groups weighted as in the page's table")
    for r in range(len(RECS)): k=R[i]==r; kk=R==r; ci(pct(cov(i[k],xf[k],y[k])-cov(allm[kk],of[kk],known[kk])),f'main, AMAR{RECS[r]} alone')
    far=np.array([day(m['lone'])!=day(m['host']) for m in M]); f=renorm(far); ci(pct(cov(i,xf,y,f[i])-cov(allm,of,known,f)),f'main without the {(~far).sum()} mixes of two recordings of one day')
    T=[(n,np.log2(len(m['tracks'])),np.log(t['interval'])) for n,m in enumerate(M) for t in m['tracks']]; H=[(n,np.log2(1+len(U[m['rec']][m['host']]['whales'])),np.log(w['interval'])) for n,m in enumerate(M) for w in U[m['rec']][m['host']]['whales']+U[m['rec']][m['lone']]['whales']]
    s,p=cov(*zip(*T)),cov(*zip(*H)); ci(pct(s),"every track of the mixes, the hosts' own whales too"); ci(pct(p),'   the same whales as measured before mixing'); ci(pct(s-p),'   difference')
    def without(ix):
        global W; keep=W; o=[]
        for k in np.unique(ix): W=(w0*renorm((ix!=k).astype(float)))[None]; o.append(pct(cov(i,xf,y)-cov(allm,of,known))[0])
        W=keep; return min(o),max(o)
    print('  main with one lone whale left out: %.2f to %.2f%%; with one host left out: %.2f to %.2f%%'%(*without(a),*without(b)))

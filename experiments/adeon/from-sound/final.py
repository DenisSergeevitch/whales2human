"""the score of plan.md, part 4. usage: final.py stem out.json   (stem-0.pkl .. from tracks705.py). Prints every row of the plan."""
import sys,glob,pickle,json,copy; import numpy as np,score,widen
def load(stem):
    """tracks of all shards; 'day' = dates joined over midnight, 'date' = the date as on the pages"""
    import os,tables
    if os.path.isdir(stem): return tables.load(stem)              # the published tables of from-sound/
    import pipeline,pandas as pd
    D=[d for f in sorted(glob.glob(stem+'-?.pkl')) for d in pickle.load(open(f,'rb'))]; return pipeline.join(sorted(D,key=lambda d:d['name']),[f.split('/')[-1] for f in pd.read_csv('../data/blake-files.csv').file])
OUT={}
def say(name,o,day,w,note=''):
    lo,hi,f=widen.wide(o,day,w); OUT[name]=dict(value=o['value'],lo=o['lo'],hi=o['hi'],wlo=lo,whi=hi,factor=f,days=o['days'],eff=o['eff'],below=o['below'],heavy=o['heavy'],top=o['top'],rows=int(len(day)))
    print(f"{name:66s} {o['value']:+.3f} ({o['lo']:+.3f}, {o['hi']:+.3f}) widened x{f:.2f} ({lo:+.3f}, {hi:+.3f}) | {len(day)} on {o['days']} days, worth {o['eff']:.1f}, {o['below']} below 0, largest {o['heavy']} {o['top']:.0%} {note}",flush=True)
def rank(D,label='',hows=score.HOW,mask=None,R=None,parts=('real','turned','beyond','strangers','less')):
    R=score.rows(D) if R is None else R; got={}
    for how in hows:
        o=score.rank(D,how,R,mask=mask,strangers='less' in parts); got[how]=o
        if o is None: print(label,how,'nothing'); continue
        for m in parts: say(f'{label}{how}: {m}',o[m],o['day'],o['w'],f"{o['recs']} recordings" if m=='real' else '')
    return R,got
def random_courses(D,R,how,value,N=2000,group=.6,own=.6,jitter=.4):
    """one random course a station-day, places and windows kept; the pages' recipe. All draws at once: a whale's part in the course is linear in its velocity"""
    rng=np.random.default_rng(11); days=sorted({d['day'] for d in D}); th=rng.uniform(0,2*np.pi,(N,len(days))); a=np.array([r[4]-r[5] for r in R]); M=[];Y=[];C=[]
    for d in D:
        m=[];y=[]; G=group*np.stack([np.cos(th[:,days.index(d['day'])]),np.sin(th[:,days.index(d['day'])])],1)
        for v in d['W']:
            g=np.isfinite(v[:,0])
            if g.sum()<2: m.append(None); y.append(None); continue
            w=1/(v[g,1]**2+.49); q=np.c_[-np.sin(v[g,2]),np.cos(v[g,2])]; L=w[:,None]*q/g.sum(); A=L.T@q; K=np.linalg.cholesky(jitter**2*(L.T@L)+1e-15*np.eye(2)); m.append(A); y.append((G+rng.normal(0,own,(N,2)))@A+rng.normal(size=(N,2))@K.T)
        M.append(m); Y.append(y)
    hr=np.array([d['hour'] for d in D]); K={}
    for i,r in enumerate(R): K.setdefault((r[0],)+(tuple(r[1:3]) if how==score.HOW[1] else ()),[]).append(i)
    S=np.zeros(N); W=np.zeros(N)
    for k,idx in K.items():
        n=k[0]; use=[(n,j) for j in range(len(M[n])) if j not in k[1:]] if how!=score.HOW[2] else [(z,j) for z in np.flatnonzero(np.abs(hr-hr[n])<=1.5) if z!=n for j in range(len(M[z]))]; use=[(z,j) for z,j in use if M[z][j] is not None]
        if len(use)<(2 if how==score.HOW[2] else 1): continue
        u=sum(Y[z][j] for z,j in use)@np.linalg.inv(np.eye(2)+sum(M[z][j] for z,j in use)); w=(u**2).sum(1); x=a[idx][None,:]*(u[:,:1]-1j*u[:,1:]); S+=w*score.c2(x).sum(1); W+=w*len(idx)
    null=S/W; p=(1+(null<=value).sum())/(N+1); OUT[f'random courses, {how}']=dict(mean=null.mean(),sd=null.std(),p=p); print(f'random courses, {how}: mean {null.mean():+.3f} sd {null.std():.3f}, as low as the real value: p = {p:.4f} ({N} draws)',flush=True)
def shared(D,label=''):
    o=score.shared(D); g=np.isfinite(o['met']); one=np.ones(o['n'])
    say(f'{label}depth, same minute',o['real'],o['day'],one); say(f'{label}depth, range removed',o['free'],o['day'],one)
    for m in ('matched','strangers','less'): say(f'{label}depth, {m}',o[m],o['day'][g],one[g])
    return o
def vote(day,s,w,name):
    """every day one vote"""
    u,k=np.unique(day,return_inverse=True); a=np.bincount(k,s)/np.bincount(k,w); rng=np.random.default_rng(0); q=rng.integers(len(a),size=(4000,len(a))); lo,hi=np.percentile(a[q].mean(1),[2.5,97.5]); OUT[name]=dict(value=a.mean(),lo=lo,hi=hi,days=len(a),below=int((a<0).sum())); print(f'{name:66s} {a.mean():+.3f} ({lo:+.3f}, {hi:+.3f}) | {len(a)} days, {(a<0).sum()} below 0')
def level(D,rmax=3500.):
    """depths with what the days' mean echo misfit foretells taken out: a common error of one day's heights would show in both"""
    M=score.minutes(D); d=[];m=[];z=[]
    for f,w in zip(D,M):
        for i,v in enumerate(w): v=v[np.isfinite(v)]; d+=[f['day']]*len(v); m+=[f['info'][i]['misfit']]*len(v); z+=v.tolist()
    u,k=np.unique(d,return_inverse=True); n=np.bincount(k); a,b=np.bincount(k,m)/n,np.bincount(k,z)/n; X=np.c_[np.ones(len(a)),a]; co=np.linalg.lstsq(X*np.sqrt(n)[:,None],b*np.sqrt(n),rcond=None)[0]; am,bm=(np.average(x,weights=n) for x in (a,b)); r=np.average((a-am)*(b-bm),weights=n)/np.sqrt(np.average((a-am)**2,weights=n)*np.average((b-bm)**2,weights=n)); f=dict(zip(u,co[1]*(a-am)))
    print(f'days: mean echo misfit and mean depth, {len(u)} days weighted by minutes: r {r:+.2f}, {co[1]:+.0f} m a degree'); OUT['day misfit and day depth']=dict(r=r,slope=co[1],days=len(u)); E=[]
    for q in D: W=[v.copy() for v in q['W']]; [v.__setitem__((slice(None),4),v[:,4]-f.get(q['day'],0.)) for v in W]; E.append({**q,'W':W})
    return E
if __name__=='__main__':
    D=load(sys.argv[1]); print(len(D),'recordings with whales,',sum(len(d['W']) for d in D),'whales'); R,G=rank(D)
    for h in score.HOW: random_courses(D,R,h,G[h]['real']['value'])
    U=[{**d,'day':d['date']} for d in D]; rank(U,'dates as on the pages, ',(score.HOW[0],score.HOW[2]),None,R,('real','strangers','less'))
    e,o=score.HOW[0],score.HOW[2]
    for h in (e,o):
        x=G[h]; top=x['real']['heavy']; m=np.array([D[r[0]]['day']!=top for r in R]); rank(D,f'without {top}, ',(h,),m,R,('real','beyond','less')); vote(x['day'],x['w']*x['cos'],x['w'],f'one vote a day, {h}: real'); vote(x['day'],x['w']*(x['cos']-x['turn']),x['w'],f'one vote a day, {h}: beyond'); vote(x['day'],x['w']*(x['cos']-x['met']),x['w'],f'one vote a day, {h}: less')
    s=np.array([abs(r[4]-r[5]) for r in R]); b=np.array([abs(np.degrees(np.angle(r[4]*np.conj(r[5])))) for r in R]); heard=np.array([not any(q in D[r[0]]['name'] for q in ('20200126T121956','20200612T223956','20200615T185958','20200626T085956','20200703T233958')) for r in R])
    for n,m in (('closer than 600 m, ',s<600),('600 to 1,500 m, ',(s>=600)&(s<1500)),('beyond 1,500 m, ',s>=1500),('15 degrees apart or more, ',b>=15),('without the five recordings heard before, ',heard)): rank(D,n,(e,o),m,R,('real','beyond'))
    o=shared(D); g=np.isfinite(o['met'])
    q=score.shared(U); h_=np.isfinite(q['met']); say('dates as on the pages, depth, same minute',q['real'],q['day'],np.ones(q['n'])); say('dates as on the pages, depth, less',q['less'],q['day'][h_],np.ones(h_.sum())); shared(level(D),'day misfit taken out, ')
    for top in sorted({o['real']['heavy'],'ble20200615'}):
        k=o['day']!=top; say(f'without {top}, depth, same minute',score.boot(o['day'][k],o['x'][k],np.ones(k.sum())),o['day'][k],np.ones(k.sum())); q=k&g; say(f'without {top}, depth, less',score.boot(o['day'][q],(o['x']-o['met'])[q],np.ones(q.sum())),o['day'][q],np.ones(q.sum()))
    vote(o['day'],o['x'],np.ones(o['n']),'one vote a day, depth, same minute'); vote(o['day'][g],(o['x']-o['met'])[g],np.ones(g.sum()),'one vote a day, depth, less'); print('depth mean and spread',{k:np.round(v,1) for k,v in o['scale'].items()})
    json.dump(OUT,open(sys.argv[2],'w'),indent=1)

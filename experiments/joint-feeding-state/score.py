"""Joint four-state prediction; only aggregate output. See frozen plan.md."""
import argparse, itertools, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from loader import GROUPS, load, locate, mask, flags


def features(d,f):
    return [np.log1p(d[-1]),(d[-1]-d[-2])/100,(d[-1]-d[0])/100,
            np.mean(np.abs(np.diff(d)))/100,f[-1],np.mean(f),
            float(not np.any(f)),float(np.all(f))]


def extract(tables,variant='primary',limit=15,nonoverlap=False):
    rows=[]; excluded=Counter(); paircounts=defaultdict(Counter)
    for g,(_,prefix,tags) in enumerate(GROUPS):
      for aa,bb in itertools.combinations(sorted(tags),2):
        pair=prefix+aa+'|'+bb; A=tables[prefix+aa]; B=tables[prefix+bb]; last=None
        for k,t in enumerate(A['t']):
          def fail(reason): excluded[reason]+=1;paircounts[pair][reason]+=1
          if not A['unique'][k]: fail('A nonunique');continue
          lo=np.searchsorted(B['t'],t-limit*1000); hi=np.searchsorted(B['t'],t+limit*1000,side='right')
          if hi-lo!=1 or not B['unique'][lo]: fail('B alignment');continue
          s=B['t'][lo]
          ai=[locate(A,t+h*60000) for h in range(-5,1)]; bi=[locate(B,s+h*60000) for h in range(-5,1)]
          if min(ai+bi)<0 or ai[-1]!=k or bi[-1]!=lo: fail('history coverage');continue
          if not mask(A,ai,variant) or not mask(B,bi,variant): fail('mask/depth');continue
          af=flags(A,[ai[j] for j in [0,1,2,3,5]],variant); bf=flags(B,[bi[j] for j in [0,1,2,3,5]],variant)
          if not np.all(np.isfinite(np.r_[af,bf])): fail('flag coverage');continue
          if variant=='chart' and not (np.all(A['chart'][ai]) and np.all(B['chart'][bi])): fail('chart coverage');continue
          ad=A['d'][ai[:-1]]; bd=B['d'][bi[:-1]]
          if min(ad[-1],bd[-1])<100: fail('shallow');continue
          if nonoverlap and last is not None and t-last<120000: fail('greedy spacing');continue
          last=t
          a=features(ad,af[:-1]); b=features(bd,bf[:-1]); dd=(ad[-1]-bd[-1])/100
          vals=[abs(dd),(ad[-1]+bd[-1])/200,abs(a[1]-b[1]),a[4]*b[4]]
          ca=[dd,*vals[:3],a[5]-b[5],vals[3],(s-t)/60000]
          cb=[-dd,*vals[:3],b[5]-a[5],vals[3],(t-s)/60000]
          rows.append((g,pair,int(t),int(s),[a+b+ca,b+a+cb],[int(af[-1]),int(bf[-1])]))
          fail('eligible')
    if not rows:return None,dict(excluded),dict(paircounts)
    names=['g','pair','t','s','X','Y']; return {n:np.array([r[i] for r in rows]) for i,n in enumerate(names)},dict(excluded),dict(paircounts)


def weights(d,sel):
    groups=d['g'][sel]; pairs=d['pair'][sel]; w=np.zeros(len(sel))
    for g in np.unique(groups):
        uu=groups==g; pp=np.unique(pairs[uu]);
        for p in pp:
            ii=uu&(pairs==p);w[ii]=1/(len(np.unique(groups))*len(pp)*ii.sum())
    assert np.isclose(w.sum(),1);return w


def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-40,40)))


def newton(X,y,w,lam,center=None):
    center=np.zeros(X.shape[1]) if center is None else center
    reg=np.r_[0.,np.full(X.shape[1]-1,lam)]
    b=center.copy()
    def obj(b):
        z=np.einsum("ij,j->i",X,b);return float(np.sum(w*(np.logaddexp(0,z)-y*z))+.5*np.sum(reg*(b-center)**2))
    for i in range(100):
        p=sigmoid(np.einsum("ij,j->i",X,b));grad=np.einsum("ij,i->j",X,w*(p-y))+reg*(b-center)
        if np.max(np.abs(grad))<1e-8:return b,i+1,float(np.max(np.abs(grad)))
        h=np.einsum("ij,ik,i->jk",X,X,w*p*(1-p),optimize=False)+np.diag(reg)
        step=np.linalg.solve(h,grad);old=obj(b);scale=1.
        for _ in range(60):
            cand=b-scale*step
            if obj(cand)<=old+1e-14:break
            scale*=.5
        else:raise RuntimeError('line search failed')
        b=cand
    raise RuntimeError('fit failed to converge')


def fit(d,tr,te,cols,lam):
    w=np.repeat(weights(d,tr)/2,2); x=d['X'][tr,:,:cols].reshape(-1,cols); z=d['X'][te,:,:cols].reshape(-1,cols)
    y=d['Y'][tr].reshape(-1);mu=np.sum(w[:,None]*x,axis=0);sd=np.sqrt(np.sum(w[:,None]*(x-mu)**2,axis=0));sd=np.where(sd<1e-12,1,sd)
    def make(v):
        v=(v-mu)/sd;return np.column_stack([np.ones(len(v)),v,v*v])
    b,it,grad=newton(make(x),y,w,lam)
    return np.clip(sigmoid(np.einsum("ij,j->i",make(z),b)),.02,.98).reshape(-1,2),it,grad


def probs(m,theta):
    p,q=m.T; base=p*q
    h=base+theta*(np.minimum(p,q)-base) if theta>=0 else base+theta*(base-np.maximum(0,p+q-1))
    out=np.column_stack([1-p-q+h,p-h,q-h,h]);assert np.min(out)>0
    assert np.allclose(out[:,1]+out[:,3],p) and np.allclose(out[:,2]+out[:,3],q)
    return out


def losses(pred,y):return -np.log(pred[np.arange(len(y)),y[:,0]+2*y[:,1]])


def choose(m,y,w):
    grid=np.arange(-16,17)/20; vals=np.array([np.sum(w*losses(probs(m,t),y)) for t in grid]);
    i=min(np.flatnonzero(vals<=vals.min()+1e-12),key=lambda j:(abs(grid[j]),grid[j]));return float(grid[i])


def recalibrate(m,train,held,y,w):
    # fit with nested OOF predictions, common pooled marginal calibration
    p=m.reshape(-1); z=np.log(p/(1-p)); b,_,_=newton(np.column_stack([np.ones(len(z)),z]),y.reshape(-1),np.repeat(w/2,2),.1,np.array([0.,1.]))
    def cal(x):return np.clip(sigmoid(b[0]+b[1]*np.log(x/(1-x))),.02,.98)
    return cal(m),cal(held),b.tolist()


def nested(d,lam):
    gs=np.unique(d['g']); outer={}; maxgrad=0.; its=[]; ii=np.arange(len(d['g'])); allm={k:np.full((len(ii),2),np.nan) for k in ['R','J','K']}; theta=np.zeros(len(ii)); kt=theta.copy(); fits=0
    assert len(gs)>=3
    for g in gs:
        tr=ii[d['g']!=g];te=ii[d['g']==g];m=np.empty((len(tr),2));
        for h in gs[gs!=g]:
            inner=tr[d['g'][tr]!=h]; vv=np.flatnonzero(d['g'][tr]==h)
            assert not ({g,h}&set(d['g'][inner]));m[vv],it,grad=fit(d,inner,tr[vv],23,lam);maxgrad=max(maxgrad,grad);its.append(it);fits+=1
        w=weights(d,tr);t=choose(m,d['Y'][tr],w)
        outer[str(int(g))]={'theta':t,'train_dates':[int(v) for v in gs[gs!=g]]}
        for name,c in [('R',8),('J',23)]:
            allm[name][te],it,grad=fit(d,tr,te,c,lam);maxgrad=max(maxgrad,grad);its.append(it);fits+=1
        mc,mh,beta=recalibrate(m,tr,allm['J'][te],d['Y'][tr],w);allm['K'][te]=mh;tk=choose(mc,d['Y'][tr],w);theta[te]=t;kt[te]=tk
        outer[str(int(g))].update(cal_theta=tk,cal_beta=beta)
    return allm,theta,kt,outer,{'fits':fits,'max_gradient':maxgrad,'max_iterations':max(its)}


def joint_rows(m,t):
    a=np.empty((len(t),4))
    for h in np.unique(t):
        sel=t==h;a[sel]=probs(m[sel],h)
    return a


def aggregate(d,m,t,kt,outer,diag):
    y=d['Y']; ii=np.arange(len(y));p={'R':probs(m['R'],0),'J':probs(m['J'],0),'D':joint_rows(m['J'],t),'K':probs(m['K'],0),'KD':joint_rows(m['K'],kt)};ll={k:losses(v,y) for k,v in p.items()}; by=[]
    for g in np.unique(d['g']):
        a=ii[d['g']==g];w=weights(d,a);c=np.bincount(y[a,0]+2*y[a,1],minlength=4)
        row={'group':GROUPS[g][0],'n':len(a),'counts':c.tolist(),'pairs':{k:int(np.sum(d['pair'][a]==k)) for k in np.unique(d['pair'][a])},'offset_abs_median_s':float(np.median(np.abs(d['s'][a]-d['t'][a]))/1000),'supported':bool(len(a)>=100 and c.min()>=5),'theta':outer[str(int(g))]['theta'],'cal_theta':outer[str(int(g))]['cal_theta'],'nll':{k:float(w@v[a]) for k,v in ll.items()},'both_brier':{k:float(w@((v[a,3]- (y[a].sum(axis=1)==2))**2)) for k,v in p.items()},'marginal_brier':{k:float(w@np.mean((v[a]-y[a])**2,axis=1)) for k,v in m.items()},'observed':(w@np.eye(4)[y[a,0]+2*y[a,1]]).tolist(),'predicted':{k:(w@v[a]).tolist() for k,v in p.items()}};by.append(row)
    def mean(k):return {name:float(np.mean([r[k][name] for r in by])) for name in by[0][k]}
    gain=np.array([r['nll']['J']-r['nll']['D'] for r in by]); mg=mean('nll');rng=np.random.default_rng(20261228); ci=np.quantile(gain[rng.integers(len(gain),size=(10000,len(gain)))].mean(axis=1),[.025,.975]);drop=[float(np.mean(np.delete(gain,i))) for i in range(len(by))];big=int(np.argmax([r['n'] for r in by]));
    return {'n':len(y),'groups':len(by),'supported':sum(r['supported'] for r in by),'counts':np.sum([r['counts'] for r in by],axis=0).tolist(),'nll':mg,'gain':float(gain.mean()),'relative_gain':float(gain.mean()/mg['J']),'gain_ci':ci.tolist(),'positive_dates':int(sum(gain>0)),'positive_thetas':sum(r['theta']>0 for r in by),'delete_one':drop,'omit_largest':drop[big],'both_brier':mean('both_brier'),'marginal_brier':mean('marginal_brier'),'by_date':by,'fit_diagnostics':diag,'outer_folds':outer},p,ll


def decoys(d,m,t,observed):
    ii=np.arange(len(d['g'])); w=weights(d,ii);cells=defaultdict(list);p,q=m['J'].T;y=d['Y'];rng=np.random.default_rng(20261229)
    for i in ii:cells[(int(d['g'][i]),str(d['pair'][i]),int(3*p[i]),int(3*q[i]))].append(i)
    blocks=[np.array(sorted(v,key=lambda i:d['t'][i])) for v in cells.values() if len(v)>1];gains=[];changed=[]
    for _ in range(199):
        ix=ii.copy()
        for v in blocks:ix[v]=np.roll(v,int(rng.integers(1,len(v))))
        md=np.column_stack([p,q[ix]]); yd=np.column_stack([y[:,0],y[ix,1]])
        assert np.allclose(np.sort(q),np.sort(md[:,1]))
        # Pair/date weights equal within each rotation cell, so marginal losses stay identical.
        gains.append(float(w@(losses(probs(md,0),yd)-losses(joint_rows(md,t),yd))));changed.append(float(np.mean(y[:,1]!=yd[:,1])))
    return {'cells':len(cells),'rotatable':len(blocks),'mean_changed_B_flags':float(np.mean(changed)),'mean_gain':float(np.mean(gains)),'quantiles':np.quantile(gains,[.025,.5,.95,.975]).tolist(),'ge_observed':sum(x>=observed-1e-12 for x in gains)}


def run(root,output):
    tables=load(root); report={}
    specs=[('primary','primary',15,False,.1),('original','original',15,False,.1),('omit','omit',15,False,.1),('pre','pre',15,False,.1),('chart','chart',15,False,.1),('offset5','primary',5,False,.1),('nonoverlap','primary',15,True,.1),('lambda03','primary',15,False,.03),('lambda3','primary',15,False,.3)]
    for name,variant,lim,non,lam in specs:
        d,exc,pc=extract(tables,variant,lim,non)
        if d is None or len(np.unique(d['g']))<3:
            report[name]={'exclusions':exc,'status':'under-supported (fewer than three dates)','n':0 if d is None else len(d['g'])};continue
        m,t,kt,o,diag=nested(d,lam);r,p,ll=aggregate(d,m,t,kt,o,diag);r['exclusions']=exc;r['pair_exclusions']=pc
        if name=='primary':
            r['decoys']=decoys(d,m,t,r['gain']);s=r['decoys'];floor=math.ceil(.75*r['groups']);r['gate']={'support':r['supported']>=5,'relative_gain':r['relative_gain']>=.01,'beats_R':r['nll']['D']<r['nll']['R'],'positive_dates':r['positive_dates']>=floor,'positive_theta':r['positive_thetas']>=floor,'positive_interval':r['gain_ci'][0]>0,'decoy':r['gain']>s['quantiles'][2] and s['mean_changed_B_flags']>=.10};r['status']='exploratory support' if all(r['gate'].values()) else ('under-supported' if not r['gate']['support'] else 'not supported')
        report[name]=r;print(name,r['n'],r['groups'],r['nll'],r['relative_gain'],flush=True)
    Path(output).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',required=True);a=p.parse_args();run(a.input,a.output)

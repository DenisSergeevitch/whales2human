"""Idea 9. Codas written as text on a time grid: can type, and 'the caller is sinking', still be told?
grid.py base | power | score      (score: once, needs lock.txt)"""
import sys,hashlib;from pathlib import Path;H=Path(__file__).resolve().parent;R=H.parents[2];sys.path.insert(0,str(R/'ideas/answer'))
import numpy as np,pandas as pd;from sklearn.ensemble import RandomForestClassifier;from sklearn.model_selection import GroupKFold,LeaveOneGroupOut;from sklearn.metrics import roc_auc_score;from scipy.stats import t as st
STEPS=[31.25,10,5,2];CONTROL=400.;SEEDS=3
DATE={'sw061b':'2015-03-02','sw078a':'2015-03-19','sw078b':'2015-03-19','sw078c':'2015-03-19','sw085a':'2015-03-26','sw090a':'2015-03-31','sw090b':'2015-03-31','sw091a':'2015-04-01','sw091b':'2015-04-01','sw097a':'2015-04-07','sw100a':'2015-04-10','sw100b':'2015-04-10','sw106a':'2014-04-16','sw106b':'2014-04-16','sw114a':'2014-04-24','sw114b':'2014-04-24','sw115b':'2016-04-24','sw119a':'2014-04-29','sw119b':'2014-04-29','sw133a':'2016-05-12','sw134a':'2016-05-13'}
def types():
    d=pd.read_csv(R/'one-detector-high/dl/indexes/ref_tables/DominicaCodas.csv',encoding='utf-8-sig');d=d[~d.CodaType.str.contains('NOISE')&d.nClicks.between(3,10)].reset_index(drop=True)
    G=[r[:n-1]*1000 for r,n in zip(d[[f'ICI{i}' for i in range(1,10)]].to_numpy(float),d.nClicks)];ok=np.array([(g>0).all() for g in G]);k=d.groupby('CodaType').Date.agg(['size','nunique']);k=k.index[(k['size']>=50)&(k['nunique']>=5)];ok&=d.CodaType.isin(k).to_numpy()
    return [g for g,o in zip(G,ok) if o],d.CodaType[ok].to_numpy(),pd.to_datetime(d.Date[ok],dayfirst=True,format='mixed').dt.strftime('%Y-%m-%d').to_numpy()
def sinking():
    a=pd.read_csv(R/'coda-language/dive-labels/all_calls.csv',low_memory=False,keep_default_na=False);a=a[(a.how=='tag')&(a.clicks<=10)]
    x=pd.read_csv(R/'one-detector-high/dl/indexes/ref_tables/dswp-2014-2016-retagged-maor-2025.csv',encoding='utf-8-sig',low_memory=False);x['id']=[f'tag_{t}_{s:.2f}' for t,s in zip(x.Tag,x.TsTo.astype(float))];a=a.merge(x.drop_duplicates('id'),on='id')
    G=[r[:n-1]*1000 for r,n in zip(a[[f'ICI{i}' for i in range(1,10)]].to_numpy(float),a.nClicks.astype(int))]
    return G,(a.label=='diving').to_numpy(),a.file.map(DATE).to_numpy()
def text(g,step,phase):
    """one sign per cell of the grid: x = a click in it, . = none. Two clicks in one cell become one x."""
    c=np.floor((np.r_[0,np.cumsum(g)]+phase*step)/step).astype(int);z=np.zeros(c.max()-c.min()+1,int);z[c-c.min()]=1;return ''.join('.x'[v] for v in z)
def read(s,step):c=np.flatnonzero(np.array(list(s))=='x');return np.diff(c)*step
def table(G):
    X=np.zeros((len(G),11))
    for k,g in enumerate(G):X[k,:len(g)]=g;X[k,9]=len(g)+1;X[k,10]=np.sum(g)
    return X
def forecast(X,y,day,folds,seed):
    P=np.zeros((len(y),len(np.unique(y))))
    for a,b in folds:
        m=RandomForestClassifier(300,min_samples_leaf=2,class_weight='balanced',random_state=seed,n_jobs=3).fit(X[a],y[a]);P[np.ix_(b,np.searchsorted(np.unique(y),m.classes_))]=m.predict_proba(X[b])
    return P
def version(G,name,seed):
    r=np.random.default_rng(100+seed)
    if name=='exact':return table(G)
    if name=='count only':X=table(G);X[:,:9]=0;X[:,10]=0;return X
    if str(name).startswith('gaps'):s=float(name.split()[1]);return table([np.round(g/s)*s for g in G])
    return table([read(text(g,name,r.random()),name) for g in G])
def recall(hit,y,w=None):
    """mean over the types of the share told rightly"""
    return np.mean([hit[y==c].mean() for c in np.unique(y)])
def runs(names):
    out={}
    for what,(G,y,day) in(('type',types()),('sinking',sinking())):
        F=list((GroupKFold(10) if what=='type' else LeaveOneGroupOut()).split(y,y,day))
        for n in names:
            P=[forecast(version(G,n,s),y,day,F,s) for s in range(SEEDS)];U=np.unique(y);out[what,n]=np.mean([U[p.argmax(1)]==y for p in P],0) if what=='type' else np.mean([p[:,1] for p in P],0)
        out[what,'y'],out[what,'day']=y,day
    return out
def left_out(f,day):
    G=np.unique(day);n=len(G);J=np.array([f(day!=g) for g in G]);v=f(np.ones(len(day),bool));se=np.sqrt((n-1)/n*((J-J.mean())**2).sum());c=st.ppf(.975,n-1);return v,v-c*se,v+c*se,J.min(),J.max()
def verdict(v,lo,hi):return 'loses' if v>=.05 and lo>0 else 'keeps' if v<=.02 and hi<.05 else 'undecided'
def measure(o,what,n):
    y,day=o[what,'y'],o[what,'day'];v=o[what,n];return (lambda k:recall(v[k],y[k])) if what=='type' else (lambda k:roc_auc_score(y[k],v[k]))
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd in('base','power'):
        o=runs(['exact','count only']);
        for w in('type','sinking'):
            y,day=o[w,'y'],o[w,'day'];print(w,len(y),'codas',len(np.unique(day)),'days, largest day %.2f'%(pd.Series(day).value_counts().max()/len(y)),dict(pd.Series(y).value_counts()))
            for n in('exact','count only'):print('   %-10s %.3f (%.3f to %.3f)'%(n,*left_out(measure(o,w,n),day)[:3]),'plain share right %.3f'%o[w,n].mean() if w=='type' else '')
            print('   drop from exact to count only:',verdict(*left_out(lambda k:measure(o,w,'exact')(k)-measure(o,w,'count only')(k),day)[:3]))
        rng=np.random.default_rng(3)
        for w in('type','sinking'):   # planted losses on the exact answers, each day its own size
            y,day=o[w,'y'],o[w,'day'];D=np.unique(day,return_inverse=True)[1];base=measure(o,w,'exact')
            for loss in(0,.01,.05,.08,.12,.2):
                c=[];S=[]
                for _ in range(150):
                    r=np.clip(loss*(1+.5*rng.normal(size=D.max()+1)),0,1)[D]
                    if w=='type':b=np.where(rng.random(len(y))<r/.9,0,o[w,'exact'])
                    else:v=o[w,'exact'];b=np.where(rng.random(len(y))<2.4*r,rng.permutation(v),v)
                    z=dict(o);z[w,'t']=b;q=left_out(lambda k:base(k)-measure(z,w,'t')(k),day);S.append(q[0]);c.append(verdict(*q[:3]))
                print('  ',w,'planted loss %.2f: drop %.3f'%(loss,np.mean(S)),{k:round(c.count(k)/len(c),2) for k in('keeps','undecided','loses')},flush=True)
    if cmd=='score':
        L=(H/'lock.txt').read_text()
        for f in('PLAN.md','grid.py'):assert hashlib.sha256((H/f).read_bytes()).hexdigest() in L,f
        G,y,_=types();print('examples on 31.25 ms:');[print('  ',c,text(G[np.flatnonzero(y==c)[0]],31.25,.5)) for c in('5R1','1+1+3','5R3')]
        names=['exact','count only',CONTROL]+STEPS+['gaps 31.25','gaps 10'];o=runs(names);T=[]
        for w in('type','sinking'):
            day=o[w,'day']
            for n in names:
                a=left_out(measure(o,w,n),day);d=left_out(lambda k:measure(o,w,'exact')(k)-measure(o,w,n)(k),day);T.append((w,n,*np.round(a[:3],4),*np.round(d,4),verdict(*d[:3])));print('%-8s %-11s %.3f (%.3f to %.3f) | drop %+.3f (%+.3f to %+.3f), days left out %+.3f to %+.3f | %s'%(w,n,*a[:3],*d,verdict(*d[:3])),flush=True)
        pd.DataFrame(T,columns='task grid value low high drop drop_low drop_high drop_min_day_out drop_max_day_out verdict'.split()).to_csv(H/'grid.csv',index=False)
        y=o['type','y'];pd.DataFrame({n:pd.Series(o['type',n]).groupby(y).mean() for n in names}).assign(codas=pd.Series(y).value_counts()).round(3).to_csv(H/'grid_types.csv',index_label='type')
        w='sinking';pd.DataFrame({'day':o[w,'day'],'sinking':o[w,'y'].astype(int),**{str(n):o[w,n].round(4) for n in names}}).to_csv(H/'grid_sinking.csv',index=False)

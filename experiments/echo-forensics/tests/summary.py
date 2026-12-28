"""summary.py: results of `call` on every call -> one table, one line per collection, depth where the recorder allows it"""
import pandas as pd,numpy as np,pickle,subprocess,os,re,json
from concurrent.futures import ThreadPoolExecutor
EXE=os.environ['EF'];A=pd.read_pickle('../cache/count/all_codas.pkl');R=pickle.load(open('../cache/count/apply_decoy.pkl','rb'))
def g(i,s,k):
    r=R.get(i);return r[s][k] if isinstance(r,dict) and s in r else np.nan
for n,s,k in(('p',0,0),('delay',0,1),('over',0,2),('limit',0,3),('click',0,4),('c1',-4,0),('c2',4,0),*[(f'{a}{b}',s,k) for b,s in(('m4',-4),('p4',4),('m5',-5),('p5',5)) for a,k in(('o',2),('l',3))]):A[n]=[g(i,s,k) for i in A.id]
A['col']=A.kind.str.replace('mined DCLDE2022_6ch_Hawaii|finder 170[56]|search matches hawaii array','Hawaii towed array',regex=True).str.replace('.*SANCTSOUND_PM05.*|.*SanctSound_PM05','Hawaii reef recorder PM05',regex=True).str.replace('finder DOMINICA_DTAG|Dominica tags 2018','Dominica tags 2018',regex=True).str.replace('finder DOMINICA_HYDROPHONE|Dominica boats','Dominica boats',regex=True).str.replace('search matches gulf judged','search matches gulf')
A['clicks']=A.t.map(len);A['start']=[t[0] for t in A.t];A['echo']=False;A['use']=False;A['echo2']=False;T=[]
for c,q in A.groupby('col'):
    h=q[q.hold];q=q[~q.hold];quiet=(np.isfinite(q.p)&(q.click<6)).sum();v=q[np.isfinite(q.p)&(q.click>=6)];k=np.r_[v.c1,v.c2];k=k[np.isfinite(k)];bad=np.mean(k<.01) if len(k) else np.nan;use=len(k)>=50 and bad<=.02
    s=v.sort_values('p');ok=s.p.values<=.05*np.arange(1,len(s)+1)/max(len(s),1);n=ok.nonzero()[0].max()+1 if ok.any() else 0
    A.loc[v.index,'use']=use;A.loc[s.index[:n],'echo']=use
    D=lambda a:(v['o'+a]-v['l'+a]).values;S=(v.over-v.limit).values;X=np.r_[D('m4'),D('p4')];Y=np.r_[D('m5'),D('p5')];X=X[np.isfinite(X)];Y=Y[np.isfinite(Y)];cut=np.nan
    for c0 in np.sort(S[np.isfinite(S)]):
        if (X>=c0).sum()*len(S)/max(len(X),1)<=.05*(S>=c0).sum() and (S>=c0).sum()>=10:cut=c0;break
    n2=int((S>=cut).sum()) if cut==cut else 0;f2=(Y>=cut).sum()*len(S)/max(len(Y),1)/max(n2,1) if n2 else np.nan;ok2=n2>0 and f2<=.05
    if ok2:A.loc[v.index[S>=cut],'echo2']=True
    T.append(dict(rule2=n2 if ok2 else 0,rule2_raw=n2,fresh_false=f2,collection=c,calls=len(q),tested=len(v),held=len(h),not_audible=quiet,p01=(v.p<.01).sum(),share=np.mean(v.p<.01),controls=len(k),control_share=bad,counts=use,with_echo=n if use else 0,median_delay=np.median(s.delay[:n]) if n else np.nan))
T=pd.DataFrame(T);print(T.round(3).to_string())
A.to_pickle('../cache/count/all_echo.pkl');T.to_pickle('../cache/count/all_echo_sum.pkl')
e=A[A.echo];print('calls',len(A),'tested',np.isfinite(A.p).sum(),'usable collections',int(T.counts.sum()),'with an echo',len(e),'by the second rule',int(A.echo2.sum()),'either',int((A.echo|A.echo2).sum()))

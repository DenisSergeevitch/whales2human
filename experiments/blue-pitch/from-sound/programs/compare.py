"""My calls against the author's calls in the same hours. Written before calls.parquet was opened; column names filled in afterwards.
usage: compare.py [my cutoff] [author's cutoff]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd
from line_fit import ols,s
mc=float(sys.argv[1]) if len(sys.argv)>1 else 12.;ac=float(sys.argv[2]) if len(sys.argv)>2 else 2.
def author(cut):
    A=pd.read_parquet('data/calls.parquet');A=A[A['species'].astype(str).str.contains('blue',case=False)&(A['match_score']>=cut)].copy()
    A['date']=A.source_file.str.extract(r'(\d{8})T')[0].str.replace(r'(\d{4})(\d\d)(\d\d)',r'\1-\2-\3',regex=True);A['day_s']=A.start_s.astype(float);A['hour']=(A.day_s//3600).astype(int);A['year']=A.date.str[:4].astype(int);return A
if __name__=='__main__':
    A=author(ac);SO=A[A.date.str[5:7].isin(['09','10'])];Y=sorted(SO.year.unique())
    print('author, all September and October: calls',len(SO),'days',SO.date.nunique());p=SO.groupby('year').start_pitch_hz.mean();d=SO.groupby(['year','date']).start_pitch_hz.mean().groupby('year').mean()
    print(' pooled mean',p.round(3).to_dict(),'slope',s(ols(p.index,p)));print(' mean of day means slope',s(ols(d.index,d)))
    H=pd.read_csv('data/my_hours.csv');H=H[H.used==1];K=set(zip(H.date,H.hour));C=pd.read_csv('data/my_calls.csv');C['year']=C.date.str[:4].astype(int);C9=C.copy();C=C[C.score>=mc].reset_index(drop=True)
    A=SO[[k in K for k in zip(SO.date,SO.hour)]].reset_index(drop=True);print('author in my hours:',len(A),'calls; mine:',len(C))
    q=A.groupby('year').start_pitch_hz.mean();print('author in my hours, pooled slope',s(ols(q.index,q)))
    hm=lambda D,m:D.groupby(['year','date','hour'])[m].agg(['mean','size']).query('size>=3')['mean']
    a=hm(A,'start_pitch_hz');ay=a.groupby('year').mean();print('author in my hours, mean of hour means',ay.round(3).to_dict(),'slope',s(ols(ay.index,ay)))
    for m in('chirp_hz','mid_hz'):
        b=hm(C,m);z=pd.concat([b,a],axis=1,keys=['mine','theirs']).dropna();z['diff']=z.mine-z.theirs;y=z.groupby('year')['diff'].agg(['mean','size','sem']);r=y['mean']-y['mean'].mean()
        print(m,'PAIRED slope mine minus author',s(ols(y.index,y['mean'])),'hours',y['size'].to_dict(),'\n   yearly difference',y['mean'].round(3).to_dict(),'\n   rms after one constant %.3f'%np.sqrt((r**2).mean()),'correlation of hour means %.3f'%np.corrcoef(z.mine,z.theirs)[0,1],'and inside years %.3f'%np.corrcoef(z.mine-z.groupby('year').mine.transform('mean'),z.theirs-z.groupby('year').theirs.transform('mean'))[0,1])
    # one offset in time: peak of all differences within 15 s
    D=[];ga={k:g for k,g in A.groupby(['date','hour'])};gc={k:g for k,g in C.groupby(['date','hour'])}
    for k,g in gc.items():
        if k in ga:D.append((g.day_s.values[:,None]-ga[k].day_s.values[None]).ravel())
    D=np.concatenate(D);D=D[np.abs(D)<15];h,e=np.histogram(D,np.arange(-15,15.01,.5));i=h.argmax();off=float(np.median(D[np.abs(D-(e[i]+.25))<1]));print('time offset mine minus author %.2f s; pairs in the peak bin %d, typical bin %d'%(off,h[i],np.median(h)))
    def match(X,ya):
        out=[]
        for k,g in X.groupby(['date','hour']):
            if k not in ya:continue
            u=ya[k];T=np.abs(g.day_s.values[:,None]-off-u.day_s.values[None]);I=np.dstack(np.unravel_index(np.argsort(T,axis=None),T.shape))[0];us,vs=set(),set()
            for i,j in I:
                if T[i,j]>4:break
                if i in us or j in vs:continue
                us.add(i);vs.add(j);out.append((g.index[i],u.index[j]))
        return out
    M=match(C,ga);m=pd.DataFrame(M,columns=['i','j']);m=m.join(C[['year','date','hour','day_s','score','chirp_hz','mid_hz','level_db','noise_db']],on='i').join(A[['start_pitch_hz','match_score']],on='j')
    m.to_csv(f'data/matched_{int(mc)}_{int(ac)}.csv',index=False)
    t=pd.DataFrame({'mine':C.groupby('year').size(),'author':A.groupby('year').size(),'matched':m.groupby('year').size()});t['of_mine']=t.matched/t.mine;t['of_author']=t.matched/t.author;print(t.round(2).to_string());print('matched',len(m),'= %.0f%% of mine, %.0f%% of the author\'s'%(100*len(m)/len(C),100*len(m)/len(A)))
    g=np.random.default_rng(0)
    for k in('chirp_hz','mid_hz'):
        x=m[k]-m.start_pitch_hz;c=x.median();x=x-c;sh=[]
        for _ in range(20):
            w=m.groupby(['date','hour']).start_pitch_hz.transform(lambda v:g.permutation(v.values));y=m[k]-w-c;n=m.groupby(['date','hour']).i.transform('size')>1;sh.append((y[n].abs()<=.5).mean())
        w=m.groupby(['date','hour']).start_pitch_hz.transform(lambda v:np.roll(v.values,1));n=m.groupby(['date','hour']).i.transform('size')>1;ro=((m[k]-w-c)[n].abs()<=.5).mean();o=m.sort_values(['date','hour','day_s']);w=o.groupby(['date','hour']).start_pitch_hz.transform(lambda v:np.roll(v.values,1)).reindex(m.index);rt=((m[k]-w-c)[n].abs()<=.5).mean()
        n=m.groupby(['date','hour']).i.transform('size')>1;i1=m[k]-m.groupby(['date','hour'])[k].transform('mean');i2=m.start_pitch_hz-m.groupby(['date','hour']).start_pitch_hz.transform('mean')
        yy=(m[k]-m.start_pitch_hz).groupby(m.year).mean();print(k,'constant %.3f Hz; within 0.5 Hz after it %.1f%% (pairs shuffled inside the hour, a call may keep its own: %.1f%%; every call with another of its hour, the row before it in the table: %.1f%%, the call before it in time: %.1f%%; %d calls alone in their hour left out); sd %.2f; correlation inside hours %.2f; matched only: slope of difference'%(c,100*(x.abs()<=.5).mean(),100*np.mean(sh),100*ro,100*rt,(~n).sum(),x.std(),np.corrcoef(i1[n],i2[n])[0,1]),s(ols(yy.index,yy)))
    un=C[~C.index.isin(m.i)];z=pd.DataFrame({'missed':un.groupby('year').mid_hz.mean(),'matched':m.groupby('year').mid_hz.mean()});print('middle pitch of my calls the author does not have, minus those shared, by year',(z.missed-z.matched).round(2).to_dict(),'change a year',s(ols(z.index.values,(z.missed-z.matched).values)))
    al=C9[C9.score>=9];M9=match(al,ga);print('author calls with a partner in my looser list: %.0f%%'%(100*len(M9)/len(A)))

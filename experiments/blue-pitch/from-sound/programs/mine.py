"""Slopes from my own table. usage: mine.py [cut]   (12 = plan v2, 9 = looser list)"""
import sys,json,numpy as np,pandas as pd
from scipy.stats import t as tt
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from line_fit import ols,s
cut=float(sys.argv[1]) if len(sys.argv)>1 else 12.
C=pd.read_csv('data/my_calls.csv');C=C[C.score>=cut].copy();C['year']=C.date.str[:4].astype(int);C['doy']=pd.to_datetime(C.date).dt.dayofyear
def hours(C,m,k=3):
    g=C.groupby(['date','year','doy'])[m].agg(['mean','size']).reset_index();return g[g['size']>=k]
def yearly(C,m,k=3):return hours(C,m,k).groupby('year')['mean'].mean()
def blockse(C,m,B=1000,seed=0):
    h=hours(C,m);g=np.random.default_rng(seed);o={}
    for y,q in h.groupby('year'):
        q=q.assign(b=(q.doy-244)//7);L=[z['mean'].values for _,z in q.groupby('b')];o[y]=np.std([np.concatenate([L[i] for i in g.integers(0,len(L),len(L))]).mean() for _ in range(B)])
    return pd.Series(o)
if __name__=='__main__':
    H=pd.read_csv('data/my_hours.csv');H['year']=H.date.str[:4].astype(int);print('cutoff',cut,'calls',len(C),'hours used',H.used.sum(),'of',len(H),'hours with 3 or more calls',len(hours(C,'mid_hz')))
    T=pd.DataFrame({'hours':H[H.used==1].groupby('year').size(),'hours3':hours(C,'mid_hz').groupby('year').size(),'calls':C.groupby('year').size(),'start':yearly(C,'chirp_hz'),'start_se':blockse(C,'chirp_hz'),'middle':yearly(C,'mid_hz'),'middle_se':blockse(C,'mid_hz'),'start_pooled':C.groupby('year').chirp_hz.mean(),'middle_pooled':C.groupby('year').mid_hz.mean(),'start_median':C.groupby('year').chirp_hz.median(),'middle_median':C.groupby('year').mid_hz.median(),'level':C.groupby('year').level_db.median(),'noise':C.groupby('year').noise_db.median(),'fall':C.groupby('year').fall_hz.median(),'backwards':H.groupby('year').backwards12.sum()})
    print(T.round(3).to_string());print('share of calls that fall by 1.5 to 1.8 Hz, just above the limit',C.assign(k=C.fall_hz<1.8).groupby('year').k.mean().round(3).to_dict());Y=T.index.values;R={}
    for k in('start','middle','start_pooled','middle_pooled','start_median','middle_median','fall'):R[k]=ols(Y,T[k]);print('slope',k,s(R[k]))
    for m,k in(('chirp_hz','start'),('mid_hz','middle')):
        v=C.groupby(['year','date'])[m].mean().groupby('year').mean();print('slope',k+'_day_means',s(ols(v.index.values,v.values)))
        q=pd.qcut(C.level_db,4,labels=False);L=pd.DataFrame({i:C[q==i].groupby('year')[m].mean() for i in range(4)})
        print(k,'(a) by level class',[s(ols(L[i].dropna().index,L[i].dropna())) for i in L],'equal weight',s(ols(Y,L.mean(axis=1).loc[Y])))
        v=T[k].loc[2017:2023];print(k,'(b) 2017 to 2023, one hydrophone',s(ols(v.index,v)))
        X=np.stack([Y-Y.mean(),np.ones(len(Y)),Y>=2018-0.5,Y>=2025],1).astype(float);X[:,2]=(Y>=2017);b=np.linalg.lstsq(X,T[k].values,rcond=None)[0];r=T[k].values-X@b;se=np.sqrt((r**2).sum()/(len(Y)-4)*np.linalg.inv(X.T@X)[0,0]);h=tt.ppf(.975,len(Y)-4)*se;print(k,'    with a step allowed at each change of hydrophone',s((b[0],b[0]-h,b[0]+h)),'steps',np.round(b[2:],2))
        h=hours(C,m);D=pd.get_dummies(h.year).astype(float);u=(h.doy.values-274)/30;M=np.c_[D.values,u,u**2];b=np.linalg.lstsq(M,h['mean'].values,rcond=None)[0];print(k,'(d) day of year held constant',s(ols(D.columns.values,b[:len(D.columns)])),'per 30 days %+.2f'%b[-2])
        l=[ols(np.delete(Y,i),np.delete(T[k].values,i))[0] for i in range(len(Y))];print(k,'leave one year out %+.3f to %+.3f'%(min(l),max(l)))
    T.round(4).to_csv(f'data/my_years_{int(cut)}.csv')
    h=C.groupby(['date','hour','year']).mid_hz.agg(['mean','size']).reset_index();h=h[h['size']>=3];h['usual']=h.year.map(h.groupby('year')['mean'].median())
    for _,r in h[(h['mean']-h.usual).abs()>3].iterrows():
        v=C[(C.date==r.date)&(C.hour==r.hour)].mid_hz;print('hour more than 3 Hz from the median hour of its year (%.1f Hz):'%r.usual,r.date,'%02d h,'%r.hour,len(v),'calls,',int(((v-r.usual).abs()<=1.2).sum()),'within 1.2 Hz of it; middle pitches',' '.join('%.1f'%x for x in sorted(v)[:8]),'...' if len(v)>8 else '')

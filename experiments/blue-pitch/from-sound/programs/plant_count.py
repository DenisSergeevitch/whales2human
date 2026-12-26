"""How many calls plant.py put in: the same seeded draws again, without the finder. usage: plant_count.py planted.csv"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,plant as Q
g=np.random.default_rng(1578);B=Q.bank('work/bank.csv');fl=sorted(f for f in glob.glob('data/sample/*.npz') if 'tmp' not in f);pick=[]
for y in sorted({os.path.basename(f)[:4] for f in fl}):c=[f for f in fl if os.path.basename(f)[:4]==y];pick+=sorted(g.choice(c,min(2,len(c)),replace=False).tolist())
P=pd.read_csv(sys.argv[1]);R=[]
for k,f in enumerate(pick):
    r=np.random.default_rng([1578,k]);z=np.load(f);x=z['x'];n=os.path.basename(f)[:-4];q=P[P.hour==n];t=70+r.uniform(0,20);I=[]
    while t<3600:
        s=r.uniform(38,50);lv=r.uniform(8,26)
        if r.random()<.5:m,ff,A,tau=Q.made(r,s);t1=float(ff[Q.fs])
        else:m,kk,t1,tm=Q.moved(B[r.integers(len(B))],s,r)
        j=int(t*Q.fs);I.append((round(t1,3),round(lv,3),float((x[j:j+8*Q.fs]==0).mean()),bool((x[j:j+25]==0).all())));t+=r.uniform(32,55)
    s={(round(a,3),round(b,3)) for a,b in zip(q.true_start,q.level_in)};hit=[i for i in I if (i[0],i[1]) in s];R.append((n,len(I),len(hit),len(q),sum(i[2]==1 for i in hit),sum(i[3] for i in hit),float((x==0).mean())))
T=pd.DataFrame(R,columns=['hour','put_in','scored_again','scored','all_8s_zero','start_in_zero','zero_share']);print(T.to_string());print(T[['put_in','scored_again','scored','all_8s_zero','start_in_zero']].sum().to_dict());T['y']=T.hour.str[:4];print('put in a year',T.groupby('y').put_in.sum().to_dict(),'scored a year',T.groupby('y').scored.sum().to_dict())

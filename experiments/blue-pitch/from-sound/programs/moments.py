"""Choose and draw the moments for the blind readers. Rules fixed in plan v2; seed 1579. usage: moments.py OFFSET   (seconds, mine minus the author's, from compare.py)
Writes data/moments.csv (the key, never shown to readers) and pictures/sheet_NN.png"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,plant,finder as F
from compare import author
from draw import sheet
off=float(sys.argv[1]);g=np.random.default_rng(1579);H=pd.read_csv('data/my_hours.csv');H=H[H.used==1];K=set(zip(H.date,H.hour))
A=author(2.);A=A[[k in K for k in zip(A.date,A.hour)]];A['t']=A.day_s+off;C=pd.read_csv('data/my_calls.csv');C['year']=C.date.str[:4].astype(int);C['t']=C.day_s;R=[]
add=lambda src,d,h,t,**k:R.append(dict(source=src,date=d,hour=int(h),t=float(t),**k))
for y in sorted(A.year.unique()):
    a=A[A.year==y]
    for nm,q in(('author_2_3',a[a.match_score<3]),('author_3up',a[a.match_score>=3])):
        for r in q.sample(min(10,len(q)),random_state=g.integers(1<<31)).itertuples():add(nm,r.date,r.hour,r.t,score=r.match_score,own=r.start_pitch_hz)
    for nm,q in(('mine_9_12',C[(C.year==y)&(C.score<12)]),('mine_12up',C[(C.year==y)&(C.score>=12)])):
        for r in q.sample(10,random_state=g.integers(1<<31)).itertuples():add(nm,r.date,r.hour,r.t,score=r.score,own=r.chirp_hz)
    n=0;hy=H[H.date.str[:4]==str(y)]
    while n<4:                                             # 2 empty, 2 planted, each at a moment with nothing on either list from 40 s before to 40 s after
        h=hy.iloc[g.integers(len(hy))];t=h.hour*3600+g.uniform(60,3540);e=lambda D:((D.date==h.date)&(D.t>t-40)&(D.t<t+40)).any()
        if e(A) or e(C):continue
        add('planted' if n>1 else 'empty',h.date,h.hour,t);n+=1
M=pd.DataFrame(R).sample(frac=1,random_state=1579).reset_index(drop=True);M['id']=M.index+1;M['shift']=g.uniform(-2.5,2.5,len(M)).round(2);B=plant.bank('work/bank.csv');os.makedirs('pictures',exist_ok=True);it=[];M['true_1s']=np.nan;M['level_in']=np.nan
for r in M.itertuples():
    z=np.load(f'data/sample/{r.date}_{r.hour:02d}.npz');x=z['x'].astype(float);t=r.t-int(z['t0'])
    if r.source=='planted':
        P,Fq,T=F.spec(x);_,N=F.whiten(P);b=(Fq>38)&(Fq<50);nz=10**(N[np.searchsorted(T,t)][b].mean()/10);s=g.uniform(40,48);lv=g.uniform(12,26);W=np.hanning(F.NW+1)[:-1].sum()
        if g.random()<.5:m,ff,_,_=plant.made(g,s);t1,o=float(ff[250]),0
        else:m,_,t1,_=plant.moved(B[g.integers(len(B))],s,g);o=1
        m=m*np.sqrt(nz*10**(lv/10))/(W/2);j=int((t-o)*250);x[j:j+len(m)]+=m;M.loc[r.Index,['true_1s','level_in']]=t1,lv
    it.append((r.id,x[max(0,int((t-60)*250)):int((t+60)*250)].copy(),t-max(0,int((t-60)*250))/250,r.shift))
M.to_csv('data/moments.csv',index=False)
for k in range(0,len(it),6):sheet(it[k:k+6],f'pictures/sheet_{k//6+1:02d}.png')
print(M.source.value_counts().to_dict(),len(M),'moments',(len(it)+5)//6,'sheets')

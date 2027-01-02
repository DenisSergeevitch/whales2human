"""train.py ADEON_DIR: does the same direction go on clicking before and after each of the 37 groups? Rule in README.md."""
import sys;exec(open('direction.py').read().split("R=[]\nfor r in E")[0]);O=[]
for r in E.itertuples():
    d,u,up=DET[r.file];T=d[:,0];t=np.array(r.t);i=[np.argmin(abs(T-v)) for v in t] if len(T) else [];i=[k for k,v in zip(i,t) if abs(T[k]-v)<=.004]
    if len(i)<3:O.append((r.file,r.start,None,None,None,None));continue
    m=np.median(u[i],0);m/=np.linalg.norm(m);w=2*(m@up)*up-m;q=[]
    for v in(m,w):
        k=np.flatnonzero(u@v>np.cos(np.radians(6)));x=T[k];g=np.array([not (abs(a-r.delay/1e3-T)<=.010).any() for a in x],bool);x=x[g];q+=[((x>=t[0]-10)&(x<t[0]-.05)).sum(),((x>t[-1]+.05)&(x<=t[-1]+10)).sum()]
    O.append((r.file,r.start,*q))
O=pd.DataFrame(O,columns='file start before after m_before m_after'.split());print(O.round(1).to_string());k=O.dropna();print('measured',len(k),'inside steady clicking',((k.before>=6)&(k.after>=6)).sum(),'mirrored',((k.m_before>=6)&(k.m_after>=6)).sum())
O.to_csv('blake_train.csv',index=False)

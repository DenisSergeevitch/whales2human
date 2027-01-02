import numpy as np,json,pickle,soundfile as sf,real1 as q,ray_check as R,sys
from multiprocessing import get_context
from echo_rule import *
F,_=pickle.load(open('../cache/count/real1.pkl','rb'));T=q.times;PL=q.PL
def one(m):
    x=np.concatenate([sf.read(f'../cache/echo5/autec/{q.CH[m]}_{p}.wav',dtype='float32')[0] for p in('35-40','40-45','45-50','50-55')]);fs=48000
    d,pk,_=level(x,fs,3000,15000);t=pk/1e3-q.LATE[m];dirw=[set() for _ in t];W={}
    for w in range(7):
        K=F[F[:,0]==w];K=K[np.argsort(K[:,1])];v=np.array([[np.interp(s,K[:,1],K[:,c]) for c in(2,3,4)] for s in np.arange(K[0,1],K[-1,1],5)]);g=np.arange(K[0,1],K[-1,1],5)
        tt=np.array([[R.tt(np.hypot(*(PL[j,:2]-a[:2])),np.clip(a[2],5,1550),PL[j,2],0,'bent') for j in range(5)] for a in v]);ec=np.array([(R.tt(np.hypot(*(PL[m,:2]-a[:2])),np.clip(a[2],5,1550),PL[m,2],1,'bent')) for a in v])-tt[:,m]
        ok=(t>=g[0])&(t<=g[-1]);n=sum((q.near(T[j],t+np.interp(t,g,tt[:,j]-tt[:,m]))<.012).astype(int) for j in range(5) if j!=m);D=ok&(n>=2);W[w]=(t[D],np.interp(t[D],g,ec))
        for i in np.flatnonzero(D):dirw[i].add(w)
    tr=np.array(['direct' if s else '?' for s in dirw],object)
    for c,e in W.values():
        k=q.near(np.sort(c+e),t)<.015
        tr[(tr=='?')&k]='echo'
    out=[]
    for i in range(0,len(pk)-3,4):
        g=pk[i:i+4]
        if np.diff(g).max()>700:continue
        a,b=max(0,g[0]-3000),min(len(d),g[-1]+3000);f=flags(d[a:b],pk[(pk>=a)&(pk<b)]-a,g-a)
        near=[any(46<=g[y]-g[x]<=700 for x in range(y)) for y in range(4)]
        out.append((m,[tr[i+y] for y in range(4)],{s:sorted({B for B,_ in f[s]}) for s in f},near))
    return out
if __name__=='__main__':
    with get_context('fork').Pool(3) as p:O=[z for o in p.map(one,range(5)) for z in o]
    pickle.dump(O,open('../cache/count/echo_bahamas.pkl','wb'));A=[a for o in O for a in o[1]];print('groups',len(O),{k:A.count(k) for k in('direct','echo','?')})
    for s in MOVES:
        c=[o[1][B] for o in O for B in o[2][s]];e,di=c.count('echo'),c.count('direct');print('moved',s,'flagged',len(c),'echo',e,'direct',di,'unknown',c.count('?'),'right among known',round(e/max(1,e+di),3))
    E=[(y in o[2][0]) for o in O for y in range(4) if o[1][y]=='echo' and y>0 and o[3][y]];print('true echoes with an earlier click of the group 46-700 ms before:',len(E),'found',round(np.mean(E),3))
    base=[o[1][y] for o in O for y in range(1,4) if o[3][y]];print('without the rule: echoes among known',round(base.count('echo')/(base.count('echo')+base.count('direct')),3))
    for m in range(5):
        c=[o[1][B] for o in O if o[0]==m for B in o[2][0]];print('hydrophone',m,'echo',c.count('echo'),'direct',c.count('direct'))

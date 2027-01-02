"""echo_all.py: every call: does it hold an echo counted as a click? -> echo_clicks_all.csv. Held Blake calls are never opened."""
import pandas as pd,numpy as np,soundfile as sf
from multiprocessing import get_context
from echo_rule import *
A=pd.read_pickle('../cache/count/all_calls_echo_full.pkl');A=A[~A.hold.astype(bool)&(A.t.map(len)>=3)]
def one(r):
    t=np.sort(np.array(r[2]))
    try:
        i=sf.info(r[1]);fs=i.samplerate;a=max(0,t[0]-3);x,_=sf.read(r[1],start=int(a*fs),stop=int(min(i.duration,t[-1]+3)*fs),dtype='float32',always_2d=True)
        if len(x)<fs//10 or fs<9000:return (r[0],)+(None,)*5
        d,pk,_=level(x[:,0],fs);k=fs//1000*1000/fs;u=((t-a)*1e3).astype(int)
        if fs%1000:u=((t-a)*fs/(fs//1000)).astype(int)
        u=u[u<len(d)];f=flags(d,pk,u);b=sorted({B for B,_ in f[0]});return r[0],len(f[0])>0,np.mean([len(f[s])>0 for s in MOVES[1:]]),' '.join(map(str,b)),len(u),fs
    except Exception as e:return r[0],None,None,repr(e)[:80],None,None
if __name__=='__main__':
    with get_context('fork').Pool(3) as p:O=pd.DataFrame(p.map(one,list(zip(range(len(A)),A.path,A.t)),chunksize=20),columns='k flag ctrl echo_clicks n fs'.split())
    B=A.reset_index(drop=True)[['id','col','label','kind','file']].join(O.set_index('k'));B.to_csv('echo_clicks_all.csv',index=False);print('calls',len(B),'not measured',B.flag.isna().sum(),B[B.flag.isna()].echo_clicks.value_counts().head(3).to_dict())
    B=B[B.flag.notna()];B.flag=B.flag.astype(float);B.ctrl=B.ctrl.astype(float);g=B.groupby('col').agg(n=('flag','size'),flag=('flag','sum'),chance=('ctrl','sum'));g['excess']=g.flag-g.chance;g['share']=(g.flag/g.n).round(3);print(g.round(1).to_string());print(g[['n','flag','chance','excess']].sum().round(1).to_dict())
    B['name']=B.label.fillna('').astype(str);h=B.groupby(['col','name']).agg(n=('flag','size'),flag=('flag','sum'),chance=('ctrl','sum'));h=h[(h.n>=8)&(h.flag/h.n>1/3)&(h.flag>2*h.chance)];print('patterns losing their standing:',h.to_string() if len(h) else 'none');h=B.groupby(['col','name']).agg(n=('flag','size'),flag=('flag','sum'),chance=('ctrl','sum')).assign(s=lambda x:x.flag/x.n).query('n>=8').sort_values('s').tail(12);print(h.round(2).to_string())

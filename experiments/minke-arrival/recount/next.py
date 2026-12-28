import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# Missed or postponed? Take cases where B's last call was 280-380 s before the dip centre, so its next call is due in the dip.
# Where does the next call land, against control times? Missed calls -> about one whole interval later. Postponed -> soon after the dip.
from sim import *
E=np.array([-12,12,40,80,130,200,450,2400])
def nx(C,boot=0):
    T=C['t'];TR=C['tr'];key=TR*1e10+(T-T.min())
    def f(u):
        i=np.searchsorted(key,C['B']*1e10+u-12-T.min());i=np.clip(i,1,len(T)-1);ok=(TR[i]==C['B'])&(TR[i-1]==C['B'])
        age=u-T[i-1];ok&=(age>=280)&(age<=380);w=T[i]-u;return ok,np.digitize(w,E)-1
    u=C['tA']+26+C['D']*.52;ud,di=np.unique(C['day'],return_inverse=True);nd=len(ud)
    def tab(s):
        ok,k=f(u+s);ok&=(k>=0)&(k<7);return np.bincount(di[ok]*7+k[ok],minlength=nd*7).reshape(nd,7).astype(float)
    d=tab(0);c=sum(tab(s) for s in(-250,-200,-150,-100,100,150,200,250))
    g=lambda w:100*((w@d)/(w@d).sum()-(w@c)/(w@c).sum())
    e=g(np.ones(nd))
    if not boot:return e
    r=np.random.default_rng(0);b=[g(np.bincount(r.integers(0,nd,nd),minlength=nd)) for _ in range(1000)];return e,np.percentile(b,[2.5,97.5],0),100*c.sum(0)/c.sum(),d.sum()
def two(a):
    seed,postpone=a;t,x,y,tr=load();r=np.random.default_rng(seed);t=shift(t,tr,r);C=cases(t,x,y,tr)
    p=.42*np.exp(-.5*((C['lag']-(26+.52*C['D'][C['c']]))/9)**2);kill=np.zeros(len(t),bool);kill[C['j'][r.random(len(p))<p]]=True
    t2,x2,y2,tr2=C['t'].copy(),C['x'],C['y'],C['tr']
    if postpone: t2[kill]+=np.rint(r.uniform(20,80,kill.sum())); k=np.ones(len(t2),bool)
    else:k=~kill
    _,q=np.unique(tr2[k],return_inverse=True);return nx(cases(t2[k],x2[k],y2[k],q))
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True)
    t,x,y,tr=load();e,b,c,n=nx(cases(t,x,y,tr),1);print('next call, s after dip centre',E,'\ncontrol %',c,'n',n,'\nREAL change, points',e,'\n',b)
    with Pool(8) as p:
        for q in(0,1):
            R=np.array(p.map(two,[(i,q) for i in range(24)]));print('SIM','postponed 20-80 s' if q else 'missed',R.mean(0),'sd',R.std(0))

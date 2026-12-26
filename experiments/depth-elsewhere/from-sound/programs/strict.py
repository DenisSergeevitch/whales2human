"""after the critic: how many table whales do I find with FULL whales only (the plan's word), and how many when bearing and echo delay must both agree?
one to one in every recording. bearing: after the turn of the recorder. echo delay from place: (sqrt(r^2+(H+z)^2)-sqrt(r^2+(H-z)^2))/1500"""
import numpy as np,pandas as pd
from scipy.optimize import linear_sum_assignment as lsa
M=pd.read_csv('whales-2-match.csv'); W=pd.read_csv('extras-2.csv').drop(columns='b',errors='ignore'); A=pd.read_csv('whales-2-all.csv'); D=lambda a,b:np.abs((a-b+180)%360-180); H=lambda d:790. if d.startswith('sav') else 460.; lag=lambda r,z,h:(np.hypot(r,h+z)-np.hypot(r,h-z))/1500
# turned bearing of all my tracks: from extras (full) the turn per recorder is known
E=pd.read_csv('extras-2.csv'); T={}
for d,g in E.groupby('deployment'):
    best=min(((s,np.degrees(np.angle(np.mean(np.exp(1j*np.radians(g.b-s*g.bearing)))))) for s in (1,-1)),key=lambda q:D(g.b,q[0]*g.bearing+q[1]).max()); T[d]=best
A['b']=[ (T[d][0]*b+T[d][1])%360 for d,b in zip(A.deployment,A.bearing)]
def run(rule,full,shift=0):
    R=[]; F={d:sorted(g.file.unique()) for d,g in M.groupby('deployment')}
    for (d,f),h in M.groupby(['deployment','file']):
        f2=F[d][(F[d].index(f)+shift)%len(F[d])]; w=A[(A.deployment==d)&(A.file==f2)]; w=w[w.enter] if full else w
        if not len(w): continue
        x=D(h.bearing.values[:,None],w.b.values); r=np.abs(np.log(w.range.values/h.range.values[:,None])); t=np.abs(np.log(w.tau.values/lag(h.range,h.depth,H(d)).values[:,None])); c=np.where((x<6)&((t<np.log(1.2)) if rule=='delay' else True),t if rule=='delay' else r,99.); i,j=lsa(c)
        for a,b in zip(i,j):
            if c[a,b]<99: R.append((d,x[a,b],w.range.values[b]/h.range.values[a],w.depth.values[b]-h.depth.values[a],bool(w.enter.values[b])))
    R=pd.DataFrame(R,columns='dep x r z full'.split()); return R
for n,k in (("plan's rule (nearest in distance), all my tracks",dict(rule='plan',full=False)),("plan's rule, full whales only",dict(rule='plan',full=True)),('bearing and echo delay, all my tracks',dict(rule='delay',full=False)),('bearing and echo delay, full whales only',dict(rule='delay',full=True))):
    R=run(**k); C=run(**k,shift=1); print(f'{n}: found {len(R)} of {len(M)} ({len(R)/len(M):.0%}), by chance {len(C)/len(M):.0%}; bearing within 3 deg {np.mean(R.x<=3):.0%}, within 5 {np.mean(R.x<=5):.0%}; distance ratio {R.r.median():.2f}, within 20% {np.mean(abs(R.r-1)<=.2):.0%}; depth middle difference {R.z.abs().median():.0f} m, within 100 m {np.mean(R.z.abs()<=100):.0%}, 150 m {np.mean(R.z.abs()<=150):.0%}')
    if k['rule']=='plan' and k['full']: print('   by recorder',{d:f'{(R.dep==d).sum()}/{(M.deployment==d).sum()}' for d in sorted(set(M.deployment))})

"""the first run (vertical from the plane alone, from the text only) by the same strict matching and the same score as the second run: what did the changed vertical do?"""
import os,sys,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,score2 as S
from scipy.optimize import linear_sum_assignment as lsa
D=lambda a,b:np.abs((a-b+180)%360-180); M=pd.read_csv('whales-2-match.csv'); smp=pd.read_csv('sample.csv'); P=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); c=['deployment','file','depth','range','bearing']
for lab,wf,tf in (('first run','whales-1.csv','first-run.txt'),('second run','whales-2.csv','second-run.txt')):
    W=pd.read_csv(wf); W=W[W.enter].copy()
    for l in open(tf):
        a=re.match(r'(\w+) turn: mirror (-?1), ([+-]\d+) deg',l)
        if a: i=W.deployment==a[1]; W.loc[i,'b']=(int(a[2])*W.bearing[i]+int(a[3])+180)%360-180
    R=[]
    for (d,f),h in M.groupby(['deployment','file']):
        w=W[(W.deployment==d)&(W.file==f)]
        if not len(w): continue
        x=D(h.bearing.values[:,None],w.b.values); r=np.abs(np.log(w.range.values/h.range.values[:,None])); C=np.where(x<6,r,99.); i,j=lsa(C)
        R+=[(d,x[a,b],w.range.values[b]/h.range.values[a],w.depth.values[b]-h.depth.values[a]) for a,b in zip(i,j) if C[a,b]<99]
    R=pd.DataFrame(R,columns='dep x r z'.split()); n=len(R); print(f'{lab}: found {n} of {len(M)} ({n/len(M):.0%}); bearing within 3 deg {(R.x<=3).sum()}, missed by {(R.x>3).sum()} ({np.mean(R.x<=3):.0%}); distance ratio median {R.r.median():.2f}, within 20% {(abs(R.r-1)<=.2).sum()}, missed {(abs(R.r-1)>.2).sum()} ({np.mean(abs(R.r-1)<=.2):.0%}); depth median |difference| {R.z.abs().median():.0f} m, within 100 m {(R.z.abs()<=100).sum()}, missed {(R.z.abs()>100).sum()} ({np.mean(R.z.abs()<=100):.0%})')
    print('   by recorder',{d:f'{(R.dep==d).sum()}/{(M.deployment==d).sum()}' for d in sorted(set(M.deployment))}); W['bearing']=W.b; S.show(W[c].reset_index(drop=True),f'   {lab}, my whales',only=P)

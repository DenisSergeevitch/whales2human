"""jobs.py RECORDER : which lone whales go into which recordings. Uses the unmixed recordings only."""
import os,pickle,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,csv,chain
from collections import Counter
r=sys.argv[1][4:]; H=os.path.dirname(os.path.abspath(__file__)); u=pickle.load(open(f'{r}.pkl','rb')); cal,R=u['cal'],u['rec']; S=list(csv.DictReader(open(f'{H}/sample-{r}-all.csv'))); rng=np.random.default_rng([20261225,int(r),2])
box='jobs.box'; os.makedirs(box,exist_ok=True); why=Counter(); L=[]
for s in S:
    if s['group']!='lone': continue
    n=s['recording']
    if len(R[n]['whales'])!=1: why['my run does not find exactly one whale']+=1; continue
    if not R[n]['whales'][0]['uneven']<.10: why['uneven in my run']+=1; continue
    with np.load(f'c{r}/{n}.npz') as z: d,noise=z['d'].copy(),z['noise']
    d[:,1]-=3
    if len(chain.found(d,noise,cal,n,box))!=1: why['not found with every click 3 dB weaker']+=1; continue
    L.append(n)
os.rmdir(box); G={g:[s['recording'] for s in S if s['group']==g] for g in ('0','1','2-3','4-7')}
z=[n for n in G['0'] if R[n]['whales']]; G['0']=[n for n in G['0'] if n not in z]; used=Counter(); J=[]; few=Counter()
for n in sorted(L):
    near={g:[h for h in v if abs(R[h]['noise']-R[n]['noise'])<=3] for g,v in G.items()}; k=min(map(len,near.values())); few[k]+=1
    if k<3: continue
    for g,v in near.items():
        for h in v: used[h]+=1; J.append((len(J),n,h,g))
with open(f'jobs-{r}.csv','w') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(('mix','lone','host','group')); w.writerows(J)
print(r,'lone whales usable',len(L),'of',sum(s['group']=='lone' for s in S),', left out:',dict(why),'| whale-free recordings in which my run finds a whale, dropped:',len(z),'| fewest hosts in a group, by whale:',dict(sorted(few.items())),'|',len(J),'mixes,',len({j[1] for j in J}),'whales,',{g:len({j[2] for j in J if j[3]==g}) for g in G},'hosts used, at most',max(used.values()),'times')

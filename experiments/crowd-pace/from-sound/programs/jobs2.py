"""jobs2.py RECORDER : the repair of jobs.py. Same rule for a usable lone whale; the hosts in the groups of the plan, by their whales in the published table: 0, 1, 2 to 3, 4 to 7 (three hosts have 8 and stay in the last group)."""
import csv,os,pickle,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,chain
from collections import Counter
r=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); u=pickle.load(open(f'{r}.pkl','rb')); cal,R=u['cal'],dict(u['rec']); R.update(pickle.load(open(f'{r}-one.pkl','rb'))['rec']); S=list(csv.DictReader(open(f'{H}/sample-{r}-all.csv')))
W=Counter(x.split(',')[0] for x in open('whales-published.csv')); box=f'jobs2-{r}.box'; os.makedirs(box,exist_ok=True); L=[]
for s in S:
    n=s['recording']
    if s['group']!='lone' or len(R[n]['whales'])!=1 or not R[n]['whales'][0]['uneven']<.10: continue
    with np.load(f'c{r}/{n}.npz') as z: d,noise=z['d'].copy(),z['noise']
    d[:,1]-=3
    if len(chain.found(d,noise,cal,n,box))==1: L.append(n)
os.rmdir(box); G={g:[] for g in ('0','1','2-3','4-8')}
for s in S:
    if s['group']=='lone' or (s['group']=='0' and R[s['recording']]['whales']): continue
    k=W[s['recording']]; assert (k==0)==(s['group']=='0') and k!=1; G['0' if not k else '2-3' if k<4 else '4-8'].append(s['recording'])
G['1']=[s['recording'] for s in csv.DictReader(open(f'{H}/sample-{r}-one.csv'))]; assert all(W[n]==1 for n in G['1']); J=[]; few=Counter()
for n in sorted(L):
    near={g:[h for h in v if h!=n and abs(R[h]['noise']-R[n]['noise'])<=3] for g,v in G.items()}; k=min(map(len,near.values())); few[k]+=1
    if k>=3: J+=[(n,h,g) for g,v in near.items() for h in v]
old={(j['lone'],j['host']):j['mix'] for j in csv.DictReader(open(f'jobs-{r}.csv'))}
with open(f'jobs2-{r}.csv','w') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(('mix','lone','host','group','measured_as')); w.writerows((i,*j,old.get(j[:2],'')) for i,j in enumerate(J))
print(r,'lone whales usable',len(L),'| hosts',{g:len(v) for g,v in G.items()},'| fewest hosts in a group, by whale:',dict(sorted(few.items())),'|',len(J),'mixes,',len({j[0] for j in J}),'whales,',Counter(j[2] for j in J),'| measured already',sum(j[:2] in old for j in J),'| hosts used',{g:len({j[1] for j in J if j[2]==g}) for g in G})

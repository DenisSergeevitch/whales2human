"""crowds_fake.py BIAS LOSS NONE : crowds_score.py on made-up tracks: the real lists of crowds, every found whale's interval changed by BIAS for each doubling, slow whales lost more by LOSS, NONE tracks of no whale (0.45 s) for each further whale"""
import csv,pickle,sys,numpy as np
bias,loss,none=map(float,sys.argv[1:4]); rng=np.random.default_rng(1)
for r in ('384','705'):
    u=pickle.load(open(f'../box/{r}-all.pkl','rb')); pickle.dump(u,open(f'{r}-all.pkl','wb')); J=list(csv.DictReader(open(f'../box/crowds-{r}.csv'))); csv.DictWriter; open(f'crowds-{r}.csv','w').write(open(f'../box/crowds-{r}.csv').read()); out=[]
    for j in J:
        N=j['members'].split(); y=np.log([u['rec'][n]['whales'][0]['interval'] for n in N]); k=len(N); T=[dict(interval=float(np.exp(y[q]+bias*np.log2(k))),uneven=.03,member=q) for q in range(k) if rng.random()<.9-.0*k-loss*(y[q]+.5)*np.log2(k)]+[dict(interval=.45,uneven=.03,member=-1) for _ in range(rng.poisson(none*(k-1)))]
        out.append(dict(crowd=int(j['crowd']),tracks=T))
    pickle.dump(out,open(f'crowds-{r}.0.pkl','wb'))

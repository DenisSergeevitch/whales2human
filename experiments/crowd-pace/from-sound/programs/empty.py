"""empty.py make | run REC | read : exploratory, after the score. The hosts of the planned mixes with whale-free recordings added instead of a lone whale: do the tracks of no whale appear all the same? Fetching as in driver2.py, adding and measuring by mix.py"""
import csv,os,pickle,sys
from collections import defaultdict
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); W=3; G=('1','2-3','4-8')
if sys.argv[1]=='make':
    for r in ('384','705'):
        R=pickle.load(open(f'box/{r}-all.pkl','rb'))['rec']; rng=np.random.default_rng([20261225,int(r),7]); hosts=defaultdict(set)
        for j in csv.DictReader(open(f'box/jobs2-{r}.csv')): hosts[j['group']].add(j['host'])
        J=[]
        for g in G:
            for h in rng.permutation(sorted(hosts[g]))[:30]:
                e=[n for n in sorted(hosts['0']) if abs(R[n]['noise']-R[h]['noise'])<=3]; J+=[(n,h,g) for n in rng.permutation(e)[:4]]
        with open(f'box/empty-{r}.csv','w') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(('mix','lone','host','group')); w.writerows((i,*j) for i,j in enumerate(J))
        print(r,len(J),'mixes,',len({j[1] for j in J}),'hosts,',len({j[0] for j in J}),'whale-free recordings')
elif sys.argv[1]=='run':
    r=sys.argv[2]; src=open('driver2.py').read().split("os.makedirs(f'box/c{r}one'")[0].replace('sys.argv[1]','sys.argv[2]').replace("data/crowd/t{r}'","data/crowd/e{r}'").replace("sha-{r}-one.csv","sha-{r}-empty.csv"); exec(src)
    N={n:v['noise'] for n,v in pickle.load(open(f'box/{r}-all.pkl','rb'))['rec'].items()}; J=list(csv.DictReader(open(f'box/empty-{r}.csv'))); hosts=sorted({j['host'] for j in J},key=lambda h:(N[h],h)); O=f'empty{r}'; os.makedirs(f'box/{O}',exist_ok=True); out=[]
    for i in range(0,len(hosts),12):
        b=hosts[i:i+12]; js=[j for j in J if j['host'] in b]; o=f'{O}/{i//12:02d}'; hold(sorted(set(b)|{j['lone'] for j in js}))
        csv.writer(open(f'box/{O}/jobs.csv','w'),lineterminator='\n').writerows([('mix','lone','host','group')]+[tuple(j[k] for k in ('mix','lone','host','group')) for j in js])
        box(*[(H+'/mix.py',f'{H}/box/{O}/jobs.csv',D,f'{r}-all.pkl',o,k,W) for k in range(W)]); out+=[m for k in range(W) for m in pickle.load(open(f'box/{o}.{k}','rb'))]; say(len(out),'of',len(J),'GB fetched %.2f, most held %.2f'%(got[0],peak[0]))
    pickle.dump(out,open(f'box/empty-{r}.pkl','wb')); hold([]); say('done')
else:
    rng=np.random.default_rng(20261225); A=[]
    for r in ('384','705'):
        N={n:v['noise'] for n,v in pickle.load(open(f'box/{r}-all.pkl','rb'))['rec'].items()}
        for k,f in ((0,f'box/empty-{r}.pkl'),(1,f'box/mixes2-{r}.pkl')): A+=[(k,(r,m['host']),m['group'],[np.log(t['interval']) for t in m['tracks'] if t['which']=='none'],m['noise']-N[m['host']]) for m in pickle.load(open(f,'rb'))]
    use={a[1] for a in A if a[0]==0}; A=[a for a in A if a[1] in use]
    def row(name,g):
        hs=sorted({a[1] for a in A if a[2] in g}); v={(k,h):[] for k in (0,1) for h in hs}; [v[a[0],a[1]].append(len(a[3])) for a in A if a[2] in g]; m=np.array([[np.mean(v[k,h]) for h in hs] for k in (0,1)]); d=rng.integers(len(hs),size=(10000,len(hs))); q=m[0][d].mean(1)/m[1][d].mean(1); lo,hi=np.percentile(q,(2.5,97.5))
        y=[np.concatenate([a[3] for a in A if a[0]==k and a[2] in g and a[3]] or [[np.nan]]) for k in (0,1)]; z=[np.median([a[4] for a in A if a[0]==k and a[2] in g]) for k in (0,1)]
        print(f'{name:5s} {len(hs)} hosts; whale-free added: {sum(a[0]==0 and a[2] in g for a in A)} mixes, {len(y[0])} tracks of no whale, {m[0].mean():.3f} for each mix, geometric mean {np.exp(y[0].mean()):.3f} s, noise {z[0]:+.1f} dB | lone whale added: {sum(a[0]==1 and a[2] in g for a in A)} mixes, {len(y[1])}, {m[1].mean():.3f}, {np.exp(y[1].mean()):.3f} s, {z[1]:+.1f} dB | ratio {m[0].mean()/m[1].mean():.2f} (95%: {lo:.2f} to {hi:.2f})')
    row('all',G); [row(g,(g,)) for g in G]

import csv,gzip,sys,numpy as np
from pathlib import Path
from collections import defaultdict
W=sys.argv[1]+'/';O=str(Path(__file__).resolve().parent.parent/'slow-listeners')+'/'
rng=np.random.default_rng(1); out=[]
for s,n in (('2022',15),('2024',15)):
    R=[r['recording'] for r in csv.DictReader(open(O+s+'-recordings.csv'))]
    B=sorted({r['recording'] for r in csv.DictReader(open(O+s+'-bouts.csv'))})
    N=sorted(set(R)-set(B))
    out+=list(rng.choice(B,n,False))+list(rng.choice(N,n,False))
open(W+'g1.txt','w').write('\n'.join(out))
H=defaultdict(list);I=list(csv.DictReader(gzip.open(W+'inputs.csv.gz','rt')))
for r in I:
    if not r['recording'].startswith('AMAR700'): H[r['hour']].append(r)
read=sorted(h for h in H if any(int(r['read_by_T2038']) for r in H[h])); un=sorted(h for h in H if not any(int(r['read_by_T2038']) for r in H[h]))
rng=np.random.default_rng(2)
a=[min(r['recording'] for r in H[h]) for h in rng.choice(read,100,False)]
b=[min(r['recording'] for r in H[h]) for h in rng.choice(un,100,False)]
open(W+'g2read.txt','w').write('\n'.join(a));open(W+'g2un.txt','w').write('\n'.join(b))

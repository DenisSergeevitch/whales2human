import sys,csv,json,numpy as np
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/x) for x in ('slow-listeners','adeon')]
import slow
O=str(Path(__file__).resolve().parent.parent/'slow-listeners')+'/';W=Path(sys.argv[1])
A=json.loads(open(O+'array.json').read())
nb=mb=nl=ml=0;extra=0
for s,am in (('2022','AMAR511'),('2024','AMAR370')):
    cal={k:np.array(v) for k,v in A[s].items()}
    B={};L={}
    for r in csv.DictReader(open(O+s+'-bouts.csv')): B.setdefault(r['recording'],[]).append(r)
    for r in csv.DictReader(open(O+s+'-listeners.csv')): L.setdefault(r['recording'],[]).append(r)
    for p in sorted((W/'g1/clicks').glob(am+'*.npz')):
        n,sec,b,h,w,no=slow.recording((p,cal,None))
        mine=[f'{v[0]:.2f}' for v in b]
        for r in B.get(n,[]): nb+=1; mb+=any(abs(float(m)-float(r['begin']))<.5 for m in mine)
        extra+=len(b)-len(B.get(n,[]))
        H={x[2] for x in h}
        for r in L.get(n,[]): nl+=1; ml+=r['clicks_in_5s'] in H
print('G1 bouts',mb,'of',nb,'extra',extra,'listener rows identical',ml,'of',nl, 'passed' if mb>=.95*nb and ml>=.95*nl else 'failed')
for g in ('g2read','g2un'):
    k=[];e=0
    for p in sorted((W/g/'clicks').glob('*.npz')):
        d=np.load(p)['d']; q=d[d[:,0]<45]
        k.append(len(q)>=30 and np.median(q[:,8])<4.4)
    print('G2',g,len(k),'pass screen',sum(k))

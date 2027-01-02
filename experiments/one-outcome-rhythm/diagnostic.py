"""Post-score, nested sample sizes only. No refitting or replacement of locked tests."""
import csv, sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from decide import decisions

def nested(folder):
    rows=[]
    for stress in (0,1):
        for w in (2,4,10):
            data=np.load(Path(folder)/f'r{w}_{stress}.npy',mmap_mode='r')
            arm,f,_,y=np.moveaxis(data,-1,0)
            P=((arm==0)*y+(arm==3)*y-2*(arm==1)*y).sum(2)*.5
            Q=(((arm==0).astype('i1')-(arm==3))*f*(2*y-1)).sum(2)*.5
            for n in (16,32,64,128,256,512,1024):
                z=np.stack([P[:,:n].mean(1),P[:,:n].std(1,ddof=1)/np.sqrt(n),
                            Q[:,:n].mean(1),Q[:,:n].std(1,ddof=1)/np.sqrt(n)],axis=1)
                result,sign=decisions(z)
                rows.append([w,stress,n,(sign[:,1]==1).sum(),(sign[:,1]==-1).sum(),
                    (result=='assigned_effect').sum(),(result=='excludes_0.12').sum(),
                    (result=='insufficient').sum(),((z[:,1]==0)|(z[:,3]==0)).sum()])
    with (D/'nested.csv').open('w',newline='') as h:
        f=csv.writer(h,lineterminator='\n')
        f.writerow('world stress blocks Q_plus Q_minus any_effect excluded unresolved zero_se'.split())
        f.writerows(rows)
    with (D/'decisions.csv').open() as h:
        main={(int(r['world']),int(r['stress'])):r for r in csv.DictReader(h)}
    for w,s,n,a,b,c,d,e,_ in rows:
        if n==1024:
            assert [a,b,c,d,e]==[int(main[w,s][k]) for k in ('Q_plus','Q_minus','detects','excludes','inconclusive')]
    print("PASS 42 nested sizes, all full-size outcomes match")

if __name__=='__main__':nested(sys.argv[1])

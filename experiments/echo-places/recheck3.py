"""The three-microphone test again from excerpt_dec29.hdf5 or excerpt_jan11.hdf5 and pick_clicks.csv, without the recordings of 28 and 70 GB.
python3 recheck3.py dec29 | jan11   (numpy, scipy, h5py; about a minute). Writes nothing."""
import os,csv,sys
D=os.path.dirname(os.path.abspath(__file__));NM=sys.argv[1] if len(sys.argv)>1 else 'dec29';ST,MID={'dec29':('29dec','1050'),'jan11':('new','9750')}[NM];os.environ['NORWAY_FILE']=os.path.join(D,f'excerpt_{NM}.hdf5');os.environ['NORWAY_MID']=MID
from whale3 import *;import whale_fast,h5py;from strict3 import strict
def main():
    f=h5py.File(os.environ['NORWAY_FILE'],'r');b=f['seabed_depth_m'];i,j=[int(v) for v in ((b.attrs['corner_xy_m']+[10000,30000])/10).round()];A=np.zeros((i+b.shape[0],j+b.shape[1]),np.float32);A[i:,j:]=b[:];whale_fast.BATH[0]=A
    R=[r for r in csv.DictReader(open(os.path.join(D,'picks.csv'))) if r['stretch']==ST];K={}
    for c in csv.DictReader(open(os.path.join(D,'pick_clicks.csv'))):
        if c['stretch']==ST and c['heard_by']=='three':K.setdefault(c['pick'],[]).append([float(c[r] or 'nan') for r in RR])
    T={q:templates(DEP[q]) for q in range(4)};H={};O=[]
    for r in R:
        w=int(r['second_from']);s=tuple('ABCD'.index(c) for c in r['microphones']);B=buoys(w+15);xy=np.array([float(r['fix_x_m']),float(r['fix_y_m'])])-M0;t5=300*round((w+15)/300);L0=direct(np.array(K[r['pick']]),B,s)+prior();a=region(L0,xy);o=[int(r['track']),a[3]<200,a[3],strict(L0,xy)]
        for kind in('before','after'):
            L=L0.copy()
            for q in s:
                if (q,t5) not in H:H[q,t5]=geo((q,t5))[1]
                e=f[f"pick{int(r['pick']):02d}/{RR[q]}/{kind}"];m=e[:].astype(float);l=late_early(np.linspace(e.attrs['t0'],e.attrs['t1'],len(m)),m,T[q],B[q],q,H[q,t5]);L=L+.3*(B1*l[0]+B2*l[1])
            v=region(L,xy);o+=[v[3]<200,v[3],v[1],strict(L,xy)]
        O.append(o)
    O=np.array(O,float);t=np.unique(O[:,0]);m=lambda c:np.array([O[O[:,0]==k][:,c].mean() for k in t])
    print(NM,len(O),'picks',len(t),'tracks | within 200 m: alone %.2f, before the clicks %.2f, echoes %.2f'%tuple(m(c).mean() for c in(1,4,8)),'| 90%% area with echoes holds the exact square %.2f, it or a neighbour %.2f'%(m(11).mean(),m(10).mean()))
    a,c=m(8)-m(1),m(8)-m(4);lo=lambda v:(v.sum()-v.max())/(len(v)-1);print('gain over alone %.2f, over control %.2f, lowest without one track %.2f and %.2f'%(a.mean(),c.mean(),lo(a),lo(c)))
if __name__=='__main__':main()

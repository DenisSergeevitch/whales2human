"""excerpt3.py dec29|jan11b: small extract of 29 December 2023 or 11 January 2024 (seconds 9000 to 10500) with all that the echo score needs: buoy tracks, seabed map patch, and per pick and microphone the averaged sound after and before the clicks. excerpt_dec29.hdf5, excerpt_jan11.hdf5"""
import csv
from whale2 import *;import whale_fast,h5py,hashlib
if __name__=='__main__':
    nm=sys.argv[1];out,rec,t0,t1={'dec29':('excerpt_dec29.hdf5','2023-12-29--17-12-53--01-55-12.hdf5',0,1900),'jan11b':('excerpt_jan11.hdf5','2024-01-11--08-00-48--04-35-27.hdf5',0,10600)}[nm]
    L=pickle.load(open(CD+nm+'_three.pkl','rb'));J=[((l['w'],l['k'],r,dict(T=l['T'],q=l['q'])),k) for l in L for r in l['s'] for k in(True,False)];ij=[(i,r,k) for i,l in enumerate(L) for r in l['s'] for k in(True,False)]
    with ProcessPoolExecutor(8) as p:X=list(p.map(prep,J,chunksize=8))
    whale_fast.sb(0,0);b=whale_fast.BATH[0];i0=int(round((M0[0]-2300+10000)/10));j0=int(round((M0[1]-2200+30000)/10));P=b[i0:i0+520,j0:j0+500]
    with h5py.File(out,'w') as g,h5py.File(F) as f:
        g.attrs['source']='WhaleSonic, Rychen et al., ETH Zurich, doi 10.3929/ethz-b-000722140, CC BY 4.0; Recordings/'+rec+' and situation.hdf5; averaged and cut by us'
        for r in RR:
            for c in 'xy':g.create_dataset(f'recorders/{r}/track/{c}',data=f['recorders'][r]['track'][c][t0:t1],compression='gzip')
        d=g.create_dataset('seabed_depth_m',data=np.round(P,1).astype('f4'),compression='gzip',shuffle=True);d.attrs['corner_xy_m']=[i0*10-10000,j0*10-30000];d.attrs['step_m']=10
        for (i,r,k),x in zip(ij,X):
            q=f'pick{i:02d}/{RR[r]}/'+('after' if k else 'before');e=g.create_dataset(q,data=x['m'].astype('f2'),compression='gzip',shuffle=True);e.attrs['t0']=float(x['t'][0]);e.attrs['t1']=float(x['t'][-1])
            assert np.allclose(x['t'],np.linspace(x['t'][0],x['t'][-1],len(x['t'])),atol=1e-6)
    print(len(X),'stacks',len(X[0]['m']),X[0]['t'][[0,-1]],'depth',np.nanmin(P),np.nanmax(P),'nan',np.isnan(P).mean())
    if nm!='dec29':sys.exit()
    W=csv.writer(open('picks.csv','w',newline=''));V=csv.writer(open('pick_clicks.csv','w',newline=''));W.writerow('stretch recording pick second_from second_to microphones track shared_clicks fix_x_m fix_y_m fix_depth_m'.split());V.writerow('stretch pick heard_by Rec-A Rec-B Rec-C Rec-D'.split())
    from whale2_merge import groups
    for nm,st,rec in(('jan11b','new','2024-01-11--08-00-48--04-35-27.hdf5'),('dec29','29dec','2023-12-29--17-12-53--01-55-12.hdf5')):
        tr=pickle.load(open(CD+nm+'_truth.pkl','rb'));g=groups(tr['Tr']);O={w:o for w,_,o in tr['R']}
        for i,l in enumerate(pickle.load(open(CD+nm+'_three.pkl','rb'))):
            W.writerow([st,rec,i,l['w'],l['w']+31,''.join('ABCD'[k] for k in l['s']),int(g[l['tr']]),'%.3f'%l['share']]+['%.1f'%v for v in l['q']])
            for who,T in(('three',l['T']),('four',O[l['w']][l['k']]['T'])):
                for t in T:V.writerow([st,i,who]+['' if np.isnan(v) else '%.5f'%v for v in t])

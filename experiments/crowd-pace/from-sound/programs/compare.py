"""compare.py UNMIXED.pkl RECORDER : my run of the author's chain beside the published table, recording by recording"""
import pickle,sys,numpy as np,pandas as pd
u=pickle.load(open(sys.argv[1],'rb'))['rec']; T=pd.read_csv('../../repo/experiments/adeon/pace-development.csv')
A=pd.read_csv('../../repo/experiments/crowd-pace/atlantic.csv.gz',dtype=dict(day=str)); A['un']=pd.read_csv('../../repo/experiments/crowd-pace/atlantic-even.csv.gz').unevenness
A=A[A.recorder=='ble'+sys.argv[2]]; T=T[T.recording.isin(u)&T.station_day.str.startswith('ble')]; bad=0; D=[];E=[]; same=0; pub=0; mine=0
for n,r in sorted(u.items()):
    a=sorted(A[A.recording==n].interval); b=sorted(round(w['interval'],4) for w in r['whales']); pub+=len(a); mine+=len(b); q=T[T.recording==n]
    if a==b: same+=1
    ua=sorted(zip(A[A.recording==n].interval,A[A.recording==n].un)); ub=sorted((round(w['interval'],4),w['uneven']) for w in r['whales'])
    if len(a)==len(b): D+=[y/x-1 for x,y in zip(a,b)]; E+=[abs(x[1]-y[1]) for x,y in zip(ua,ub)]
    else: bad+=1
    if '-v' in sys.argv: print(n,len(r['whales']),'published',len(a),a,b,'noise',round(r['noise'],1),q.noise.unique()[:1])
print(len(u),'recordings, whales published',pub,'mine',mine,'| same number in',len(u)-bad,'| identical intervals in',same,'| median and largest difference of interval %.2f%% %.2f%%'%(100*np.median(np.abs(D)),100*max(np.abs(D))),'| over 1%:',int((np.abs(D)>.01).sum()),'of',len(D),'| unevenness off by over .005:',int((np.array(E)>.005).sum()))

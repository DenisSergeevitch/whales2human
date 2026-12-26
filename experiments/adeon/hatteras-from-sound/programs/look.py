"""after the first score: single whales by example. For a recording: every window, the page's bearing (turned into our frame) of whale a, ours of the matched track, and the raw clicks near them: number and median direction within 3 degrees of each. usage: look.py stem recording their_whale our_track"""
import sys,io,contextlib; sys.path.insert(0,'work'); import numpy as np,pandas as pd,json,chain,compare,track
s,rec=sys.argv[1:3]; J=json.load(open(s+'-array.json'))[rec[:7]]; T=pd.read_csv('data/theirs/far-first-test.csv.gz'); T=T[(T.tilt==0)&T.recording.str.startswith(rec[:7])]; M=pd.read_csv(s+'-tracks.csv.gz'); M=M[M.recording.str.startswith(rec[:7])]
F=compare.frames(M,T.assign(recording=T.recording)); F=F[F.recording==rec]; M=M[M.recording==rec]          # their bearings in our frame
z=dict(np.load(f'data/clk/{rec}.npz')); t,u,nn=chain.clicks_of(z,np.array(J['S']),15.); k=np.abs(nn-1)<.12; t,u=t[k],u[k]; az,_=track.angles(u,np.array(J['up'])); dl=lambda a,b:chain.turn(a-b)
for p in sys.argv[3:]:
    a,b=(int(x) for x in p.split(':')); A=F[F.whale==a].set_index('second').b; B=M[M.whale==b].set_index('second').bearing; print(rec,'their whale',a,'our track',b); 
    for c in sorted(set(A.index)&set(B.index)):
        x=az[(t>=c-30)&(t<c+30)]; h=np.array([(np.abs(dl(x,g))<1.5).sum() for g in np.arange(-180,180)]); lo=[g for g in np.arange(-180,180) if abs(dl(g,B[c]))<14 and h[g+180]==h[np.arange(int(g)+176,int(g)+185)%360].max() and h[g+180]>=8]
        print(f'  {c:>5.0f} s  theirs {A[c]:7.1f} ({(np.abs(dl(x,A[c]))<1.5).sum()} clicks within 1.5)  ours {B[c]:7.1f} ({(np.abs(dl(x,B[c]))<1.5).sum()})  peaks of the raw clicks',[(int(g),int(h[g+180])) for g in lo])

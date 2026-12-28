"""the upright of one recorder in one period, by upfit.py from our clicks, beside the lean of #2986 for the same period.
usage, in the folder with the click files (out/) and the programs: leans.py dep from to [dst.json]    dates as 20200406; writes the vertical to dst.json"""
import sys,json,csv,os; sys.path.insert(0,'.')
import numpy as np,calib,track,upfit
dep,a,b=sys.argv[1:4]; H=790. if dep[:3]=='sav' else 460.; Q=json.load(open('arrays.json'))[dep]; S,season=np.array(Q['S']),np.array(Q['up'])
an=lambda u,w:float(np.degrees(np.arccos(np.clip(u@w,-1,1)))); mast=np.array([1.,0,0]); lt=lambda w:'%.1f toward %.0f'%(an(w,mast),np.degrees(np.arctan2(w[2],w[1])))
L=[(f,z) for f,z in calib.load('out',dep) if a<=f[:8]<b]; Z=upfit.sets(L,S); tilt=lambda x,y:np.array([np.cos(np.radians(15)),x*np.sin(np.radians(15)),y*np.sin(np.radians(15))])
best=None; got=[]
for s in (mast,season,tilt(1,0),tilt(-1,0),tilt(0,1),tilt(0,-1)):
    up,k,h=upfit.run(Z,H,s)
    if up is not None: got.append(up); best=(up,k) if best is None or k>best[1] else best
if best is None: sys.exit(f'{dep} {a} {b}: {len(Z)} recordings with 100 clicks, too few echoes')
up,k=best; A=[]; day=[]
for f,z in L:                      # the pairs once more, one recording at a time, to know their days
    z=upfit.sets([(f,z)],S)
    if z:
        n,x=upfit.tracks(z,up,H,5.)
        if len(x): A.append(x); day+=[f[:8]]*len(x)
A=np.concatenate(A); day=np.array(day); ud=np.unique(day); r=np.random.default_rng(1); B=[]
for _ in range(400 if len(ud)>1 else 0): B.append(an(upfit.fit(A[np.concatenate([np.flatnonzero(day==d) for d in r.choice(ud,len(ud))])],up,H)[0],up))
new=next((q for q in csv.DictReader(open(sys.path[0]+'/leans-2986.csv')) if q['dep']==dep and q['from']==a),None)   # copied from #2986: lean and bearing against the arms, and the arms, cm
l,t=np.radians([float(new['lean']),float(new['toward'])]); th=np.array([np.cos(l),np.sin(l)*np.cos(t),np.sin(l)*np.sin(t)]); arm=np.array([float(new[c]) for c in ('up_cm','x_cm','y_cm')])/100
v=(-th*arm/1500.)[None]@track.root(S).T; v=-v[0]/np.linalg.norm(v)   # the same direction in the shape of our array
m=lambda w:' and '.join('%.2f'%np.median(np.abs(q)) for q in upfit.resid(A,w,H))
print(f"{dep} {a}-{b}: {len(Z)} recordings with 100 clicks, {len(ud)} days, {len(A)} pairs | ours {lt(up)}, from {len(got)} of 6 starts, farthest {max(an(g,up) for g in got):.1f}, days drawn again 95% within {np.percentile(B,95) if B else float('nan'):.1f} | #2986 {new['lean']} toward {new['toward']}, in our array {lt(v)} | apart {an(up,v):.2f} | our season vertical {lt(season)}, {an(up,season):.1f} away | middle miss across and in height: ours {m(up)}, #2986 {m(v)}")
if len(sys.argv)>4: json.dump(dict(S=S.tolist(),up=up.tolist(),tracks=int(k)),open(sys.argv[4],'w'))

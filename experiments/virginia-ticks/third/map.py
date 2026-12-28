"""Described beside the from-above test (no vote): the up beam as a curve, and the late sound over all directions"""
import sys; sys.argv=['x','real']
from above import *; from beams import MAP
from testd import running, scat
def pcs(v,lo,hi,ms=5): return np.stack([v[...,(at>=lo+i*ms)&(at<lo+(i+1)*ms)].mean(-1) for i in range(int((hi-lo)//ms))],-1)
out={}
for n,due in DUE.items():
    idx=[i for i,r in enumerate(R) if r['recorder']==n and f'{i}.real' in Z]; V=np.array([norm(Z[f'{i}.real'])[0] for i in idx]); w=weight(noise[idx]); days=len(idx); hts=np.array([R[i]['height'] for i in idx])
    for lab,b in (('plain',0),('up',1),('down',26),('toward the caller',27)):
        c=running(np.average(pcs(V[:,b],100,415),axis=0,weights=w)); mid=107.5+5*np.arange(len(c)); i=c.argmax(); J=np.random.default_rng(3).integers(len(w),size=(4000,len(w))); each=running(pcs(V[:,b],100,415)); p=mid[np.array([(each[j]*w[j][:,None]).sum(0).argmax() for j in J])]
        rest=[k for k in np.argsort(-c) if abs(k-i)>3][:2]; print(f"{n} {lab} beam: highest at {mid[i]:.1f} ms, {(c[i]-np.median(c))/scat(c):.1f} scatters, {1e5*(c[i]-np.median(c)):.1f}e-5 ; next "+", ".join(f"{mid[k]:.0f} ({(c[k]-np.median(c))/scat(c):.1f})" for k in rest)+f"; days drawn again: inside {np.mean((p>=due[0])&(p<=due[1])):.1%}, place {np.percentile(p,(2.5,50,97.5))}")
        out[n,lab]=c
    h=mid[running(np.average(pcs(V[:,1],100,415),axis=0,weights=w)).argmax()]
    # single trains: where does the up beam have its highest place?
    e=running(pcs(V[:,1],100,415)); p=mid[e.argmax(1)]; print('   single trains whose own up beam is highest inside the window',np.sum((p>=due[0])&(p<=due[1])),'of',len(p),'(by chance',round(len(p)*np.mean((mid>=due[0])&(mid<=due[1])),1),'), plain',np.sum((lambda q:(q>=due[0])&(q<=due[1]))(mid[running(pcs(V[:,0],100,415)).argmax(1)])))
    x=np.average(X(V,*due),axis=0,weights=w)*1e5; x2=np.average(X(V,h-7.5,h+7.5),axis=0,weights=w)*1e5
    print('   by height above the horizon (mean of 24 bearings), due window:', f"+90 {x[1]:+.1f},",', '.join(f"{el:+d} {np.mean([x[28+k] for k,(q,a) in enumerate(MAP) if q==el]) if el else x[2:26].mean():+.1f}" for el in range(75,-90,-15)),f"-90 {x[26]:+.1f}",'| 15 ms round the highest: +90 %.1f, 0 %.1f, -90 %.1f, plain %.1f'%(x2[1],x2[2:26].mean(),x2[26],x2[0]))
    allv=[(x[1],90,0)]+[(x[2+k],0,15*k) for k in range(24)]+[(x[26],-90,0)]+[(x[28+k],q,a) for k,(q,a) in enumerate(MAP)]; print('   five strongest directions (value, height, bearing):',[(round(float(a),1),b,c) for a,b,c in sorted(allv,reverse=True)[:5]])

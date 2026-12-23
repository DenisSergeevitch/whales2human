"""T-1150. Synthetic directions on idealized arrays. No archive audio."""
import numpy as np

# x5, x6-x2, x3, x6-x5, x6-x4 (metres) from DIST and REVERSE in pacific_arrival.py.
LINES = {
    "20170716":(39.26,39.28,1.98,1.,1.96),
    "20170811":(39.50,39.52,1.98,1.,1.96),
    "20170917":(43.82,43.84,1.98,1.,1.96),
    "20170918":(43.82,43.84,1.98,1.,1.96),
    "20171201":(30.11,30.12,1.98,.99,1.95),
}


from itertools import product


def cases(idx):
    trials=[]
    for i in range(240):
        r=np.random.default_rng(100000*idx+i)
        waveform=r.standard_normal(128)
        signs=r.choice([-1,1],6)
        disturbance=r.standard_normal((6,128))
        bearing=r.uniform(-30,30)
        bad=r.integers(6)
        levels=r.uniform(.8,1.2,6)
        jitter=r.standard_normal((2,6))
        interferer=r.uniform(-20,20)
        signals=np.exp(2j*np.pi*r.random((2,16)))
        noise=np.sqrt(.1)*(r.standard_normal((16,6))+1j*r.standard_normal((16,6)))
        start=r.integers(-20,21)
        trials.append((waveform,signs,disturbance,bearing,bad,levels,jitter,interferer,signals,noise,start))
    return list(map(np.asarray,zip(*trials)))


def allocation(wave,signs,noise):
    choices=np.array([[1,*v] for v in product((-1,1),repeat=5)])
    result=[]
    for scale in (6,1):
        y=wave[:,None,:]*signs[:,:,None]+noise*np.array([scale,1,1,1,1,1])[None,:,None]
        gram=y@y.transpose(0,2,1)
        reference=np.where(gram[:,0,:]>=0,1,-1)
        scores=((choices@gram)*choices).sum(axis=2)
        assigned=choices[scores.argmax(axis=1)]
        correct=signs*signs[:,:1]
        result.extend([(a==correct).all(axis=1) for a in (reference,assigned)])
    return np.array(result).T


def reflected(x,angles,bad,levels,jitter):
    def slope(y,z):
        delta=z-z.mean()
        return (y@delta)/(delta@delta)
    result=[]
    for case in range(3):
        row=np.arange(len(bad))
        t=np.round(np.outer(np.sin(np.radians(angles)),x)*500000/1500)
        z=t[:,None,:]+jitter
        powers=levels.copy()
        if case==0:
            z[row,:,bad]+=200
            powers[row,bad]=1.3
        elif case==1:
            z+=200
        else:
            z[row,:,bad]+=29*jitter[row,:,bad]
        fit=slope(z[:,0],x)
        splits=[]
        for i in range(6):
            keep=np.arange(6)!=i
            splits.append(slope(z[:,:,keep],x[keep]))
        splits=np.stack(splits,axis=2)
        influence=abs(splits[:,0,:]-fit[:,None]).argmax(axis=1)
        for k in (powers.argmin(axis=1),influence):
            est=splits[row,1,k]
            pred=np.degrees(np.arcsin(np.clip(est*1500/500000,-1,1)))
            result.extend([k==bad if case!=1 else np.zeros(len(k)),abs(pred-angles)])
    return np.stack(result,axis=1)


def manifold(x,angles,base=3):
    delay=np.outer(np.sin(np.radians(angles)),x)/1500
    freq=1000*np.arange(base,base+16)
    return np.exp(2j*np.pi*delay[:,None,:]*freq[None,:,None])


def cutoff(a,b):
    k=np.argsort(-a,kind="stable")[11]
    def good(z):
        return (z>a[k])|((z==a[k])&(np.arange(len(a))<=k))
    assert good(a).sum()==12
    return good(b)


def beam(x,angles,signals,noise,choose):
    v=manifold(x,angles)
    empty=v*signals[:,0,:,None]+noise
    hits=[]
    for offset in (.01,10.):
        target=manifold(x,angles+offset)
        full=empty+.35*target*signals[:,1,:,None]
        for cancel in (False,True):
            def power(y):
                if cancel:
                    y=y-v*np.mean(y*v.conj(),axis=-1,keepdims=True)
                return np.mean(abs((target.conj()*y).mean(axis=-1))**2,axis=1)
            hits.append(choose(power(empty),power(full)))
    return np.stack(hits,axis=1)


def resolve(power,directions):
    mask=(power[:,1:-1]>power[:,2:])&(power[:,1:-1]>power[:,:-2])
    peaks=power[:,1:-1]*mask
    k=np.argsort(-peaks,axis=1,kind="stable")[:,:2]
    a,b=np.take_along_axis(peaks,k,axis=1).T
    return b/np.maximum(a,1e-30),directions[np.sort(k,axis=1)+1]


def spacing(x,angles,signals,noise,choose,steps=1):
    directions=np.arange(-30*steps,30*steps+1)/steps
    result=[]
    audit=[]
    for base in (3,4):
        for grid in ((0,1/3,2/3,1),(0,.17,.58,1)):
            pos=x[-1]*np.array(grid)
            weights=manifold(pos,directions,base).conj()
            blank=manifold(pos,angles,base)*signals[:,0,:,None]+noise[:,:,:4]
            def infer(y):
                bank=np.einsum("lfc,nfc->nlf",weights,y)/4
                return resolve((abs(bank)**2).mean(axis=-1),directions)
            threshold,_=infer(blank)
            for delta in (2,4,8):
                signal=manifold(pos,angles+delta,base)*signals[:,1,:,None]
                ratios,pred=infer(blank+signal)
                truth=np.column_stack([angles,angles+delta])
                accepted=choose(threshold,ratios)
                aligned=(abs(pred-truth)<=1).all(axis=1)
                result.append(accepted&aligned)
                audit.append((int(accepted.sum()),int(aligned.sum())))
    if steps==1 and angles[0]%1:
        print("off-grid passed, located",audit)
    return np.stack(result,axis=1)


def run(fns):
    allocation,reflected,beam,spacing,choose=fns
    stats=[]
    off_grid=[]
    # Added after scoring. One offset per trial for its single and both sources,
    # common to all layouts, bands and separations. Preserve the original draws.
    offsets=np.random.default_rng(1150).uniform(-.5,.5,(len(LINES),240))
    fine={"fixed":[],"random":[]}
    for idx,(date,(a,b,c,d,e)) in enumerate(LINES.items(),1):
        x=np.array([0,a+d-b,c,a+d-e,a,a+d])
        rows=cases(idx)
        pol=allocation(*rows[:3])
        jack=reflected(x,*rows[3:7])
        proj=beam(x,*rows[7:10],choose)
        layout=spacing(x,rows[-1],rows[8],rows[9],choose)
        print("date",date,"sign",pol.sum(axis=0),"beam",proj.sum(axis=0))
        print("jack",np.round(jack.mean(axis=0),6))
        print("spacing",layout.sum(axis=0))
        print("examples","sign gain",np.flatnonzero(pol[:,1]&~pol[:,0])[:2],
              "jack wrong",np.flatnonzero(jack[:,2]==0)[:2],
              "near loss",np.flatnonzero(proj[:,0]&~proj[:,1])[:2])
        rates=layout.mean(axis=0).reshape(4,3)
        first=np.where(rates>=.6,[2,4,8],16).min(axis=1)
        print("resolution",first)
        # Post-score stress test of a perfect on-grid result. No primary change.
        perturbed=spacing(x,rows[-1]+.4,rows[8],rows[9],choose)
        off_grid.append(perturbed.sum(axis=0))
        print("off-grid",off_grid[-1])
        for label,shift in (("fixed",.4),("random",offsets[idx-1])):
            hits=spacing(x,rows[-1]+shift,rows[8],rows[9],choose,steps=20)
            fine[label].append(hits.sum(axis=0))
            print("post-score 0.05 deg",label,date,fine[label][-1])
        stats.append(np.r_[pol.mean(axis=0),jack.mean(axis=0),proj.mean(axis=0),first])
    stats=np.array(stats)
    np.set_printoptions(precision=7,linewidth=256)
    print("off-grid overall",np.sum(off_grid,axis=0))
    for label,counts in fine.items():
        print("post-score 0.05 deg",label,"overall",np.sum(counts,axis=0))
    print("mean",stats.mean(axis=0))
    print("geometry",np.average(stats,axis=0,weights=[1,1,.5,.5,1]))
    pos=stats[:,[1,6,5,16,20,22]]-stats[:,[0,4,7,17,21,23]]
    gains=np.insert(pos,4,pos[:,3]-stats[:,18]+stats[:,19],axis=1)
    omitted=(gains.sum(axis=0)-gains)/4
    print("gains",gains.mean(axis=0))
    print("omit",omitted.min(axis=0),omitted.max(axis=0))


if __name__=="__main__":
    run((allocation,reflected,beam,spacing,cutoff))

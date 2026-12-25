"""Does B return to an intermediate heading at greater depth after a gap on A?
Uses T-1219 input checks and adapts the T-1431 vote and rotation design.
"""
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def passages(h,z,target):
    # Column 19 ends at decision. The comparison starts ten steps before it.
    path = np.unwrap(h[:,:35],period=360,axis=1)
    delta = path-path[:,9:10]
    turn = (abs(delta[:,10:19])<15).all(1) & (abs(delta[:,19])>=15)
    oriented = delta*np.sign(delta[:,19:20])
    out = np.argmax(oriented[:,10:20]>=target,axis=1)+10
    back = oriented[:,20:]<=target
    arrival = np.argmax(back,axis=1)+20
    i = np.arange(len(z))

    def level(j):
        x = oriented[i,j-1]
        divisor = oriented[i,j]-x
        fraction = (target-x)/np.where(divisor==0,1,divisor)
        return z[i,j-1]+fraction*(z[i,j]-z[i,j-1])

    before = level(out)
    change = level(arrival)-before
    label = np.select([~back.any(1),change>1,change< -1],[3,0,1],default=2)
    return turn,delta[:,19]>0,np.ptp(path[:,9:20],axis=1),np.ptp(path[:,:10],axis=1),before,label


def build(api,data,day,b,shift,target):
    l,r,offset = api['PAIRS'][day]
    delay = {day+l:0,day+r:offset*10**7+shift*S}
    a, = delay.keys()-{b}
    x,y = [data[k][0]+delay[k] for k in (a,b)]
    grid = np.arange((max(x[0],y[0])+S-1)//S+60,min(x[-1],y[-1])//S-14)
    t = grid[api['signals'](x,grid-1)[0]]
    q = t[[not api['copies'](x,y,s) for s in t]]
    A,B = [api['bins'](data[k][1],delay[k],q) for k in (a,b)]
    extra,va = api['history'](A)
    own,vb = api['history'](B)
    valid = va & vb & (abs(A[1][:,:20])<=60).all(1) & (abs(B[1][:,:20])<=60).all(1)
    z,p,h,_ = B
    turn,positive,width,prior,before,label = passages(h,z,target)
    eligible = valid & turn
    future = np.isfinite([v[:,20:35] for v in B]).all((0,2)) & (abs(p[:,20:35])<=60).all(1)
    cue = api['signals'](x,q-1)[2]
    keep = eligible & future
    print('flow',b,len(grid),len(t),len(q),valid.sum(),eligible.sum(),
          *[int((s&c).sum()) for s in (eligible&~future,keep) for c in (cue,~cue)])
    trend = z[:,19]-z[:,9]
    meta = np.column_stack((q,cue,positive,np.sign(trend),label))
    count = y.searchsorted(q*S,'right')-y.searchsorted((q-10)*S,'right')
    own += [trend/10,width/90,prior/90,(z[:,19]-before)/10,count/10]
    end = x.searchsorted((q-1)*S,'right')
    intervals = np.diff(x[end[:,None]+np.arange(-5,0)])
    extra += [np.median(intervals,axis=1)/S,
              (x.searchsorted((q-8)*S,'right')-x.searchsorted((q-20)*S,'right'))/12]
    return meta[keep].astype(int),np.column_stack(own+extra)[keep]


def predict(test,train):
    counts = np.ones((len(test),4),int)
    for x,y in train:
        distances = cdist(test,x,'cityblock')
        j = np.argsort(distances,kind='stable')[:,:12]
        counts += np.eye(4,dtype=int)[y[j]].sum(1)
    return counts


def controls(meta):
    rotated = np.zeros(len(meta),bool)
    kind = 3*meta[:,2]+meta[:,3]
    for k in np.unique(kind):
        i = np.flatnonzero(kind==k)
        rotated[i] = np.roll(meta[i,1],1)
    spaced = np.zeros(len(meta),bool)
    threshold = -1
    for i in np.flatnonzero(meta[:,1]):
        if meta[i,0]>=threshold:
            spaced[i] = True
            threshold = meta[i,0]+15
    return rotated,spaced


def errors(meta,shared,own):
    s,b = shared/28,own/28
    u = .95*s+.05*np.array([1,0,0,0])
    opposite = .95*s+.05*np.array([0,1,0,0])
    truth = np.eye(4)[meta[:,4]]
    def loss(v):
        return ((v-truth)**2).sum(1)
    def binary(v):
        return 2*(v[:,0]/v[:,:2].sum(1)-truth[:,0])**2
    return np.column_stack([loss(u),loss(s),loss(b),loss(opposite),binary(s)-binary(u)])


def run(api,data,extract,vote,masks,score):
    for mode,shift,target in [('base',0,7.5),('early',-1,7.5),('late',1,7.5),('cross',0,12.5)]:
        bank = {b:extract(api,data,d,b,shift,target) for d,(l,r,_) in api['PAIRS'].items()
                for b in (d+l,d+r)}
        results = []
        for d in api['PAIRS']:
            training = []
            for day in sorted(set(api['PAIRS'])-{d}):
                pairs = [bank[b] for b in sorted(bank) if b.startswith(day)]
                X = np.vstack([f for m,f in pairs])
                assert len(X)>=12
                training.append((X,np.concatenate([m[:,4] for m,f in pairs])))
            rows = []
            for b in sorted(k for k in bank if k.startswith(d)):
                m,x = bank[b]
                shared = vote(x,training)
                own = vote(x[:,:11],[(f[:,:11],y) for f,y in training])
                rotated,spaced = masks(m)
                e = score(m,shared,own)
                for i in range(len(m)):
                    print('case',mode,b,*m[i],int(rotated[i]),int(spaced[i]),*shared[i],*own[i],
                          *(f'{v:.9f}' for v in e[i]))
                print('direction',mode,b,*np.bincount(m[m[:,1]==1,4],minlength=4))
                rows.append((m,e,rotated,spaced))
            m,e,rotated,spaced = map(np.concatenate,zip(*rows))
            cue = m[:,1]>0
            clear = cue & (m[:,4]<2)
            gain = e[:,1]-e[:,0]
            values = [*e[cue,:4].mean(0),gain[cue].mean()-gain[rotated].mean(),
                      e[clear,4].mean() if clear.any() else np.nan,gain[spaced].mean()]
            results.append(values)
            print('day',mode,d,len(m),cue.sum(),*np.bincount(m[cue,4],minlength=4),spaced.sum(),
                  *(f'{v:.8f}' for v in values))
        print('mean',mode,*(f'{v:.8f}' for v in np.nanmean(results,axis=0)))


if __name__=='__main__':
    api = runpy.run_path(sys.argv[1])
    run(api,api['load'](*map(Path,sys.argv[2:])),build,predict,controls,errors)

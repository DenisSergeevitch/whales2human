"""Vertical travel at fixed angles of heading change on historical paired tags."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def traverse(z, h, net):
    steps = (np.diff(h)+180)%360-180
    angle = steps.cumsum(1) if net else abs(steps).cumsum(1)
    crossed = abs(angle)>=30
    i = np.arange(len(h))
    j = crossed.argmax(1)
    prior = np.where(j, angle[i,j-1], 0)
    goal = np.where(angle[i,j]<0,-30,30)
    fraction = (goal-prior)/np.where(crossed.any(1), angle[i,j]-prior, 1)
    travel = abs(np.diff(z))
    path = travel.cumsum(1)[i,j]-(1-fraction)*travel[i,j]
    return crossed.any(1), j+fraction, path


def build(api, data, day, b, shift, net):
    l,r,cs = api['PAIRS'][day]
    offset = {day+l:0,day+r:(cs+shift*100)*10**7}
    a, = offset.keys()-{b}
    x,y = [data[k][0]+offset[k] for k in (a,b)]
    grid = np.arange((max(x[0],y[0])+S-1)//S+60, min(x[-1],y[-1])//S-14)
    t = grid[api['signals'](x,grid-1)[0]]
    q = t[[not api['copies'](x,y,s) for s in t]]
    A,B = [api['bins'](data[k][1],offset[k],q) for k in (a,b)]
    extra,va = api['history'](A)
    own,vb = api['history'](B)
    valid = va & vb
    for track in (A,B):
        valid &= (abs(track[1][:,:20])<=60).all(1)
    z,p,h,roll = B
    step = (np.diff(h[:,17:20])+180)%360-180
    turn = (step.prod(1)>0) & (abs(step.sum(1))>=2)
    hit, duration, before = traverse(z[:,19:3:-1],h[:,19:3:-1],net)
    history = valid & turn & hit
    future = np.isfinite([v[:,20:35] for v in B]).all((0,2)) & (abs(p[:,20:35])<=60).all(1)
    use = history & future
    cue = api['signals'](x,q-1)[1]
    print('flow',b,len(grid),len(t),len(q),valid.sum(),(valid&turn).sum(),
          *[int((s&c).sum()) for s in (history&~future,use) for c in (cue,~cue)])
    done,_,after = traverse(z[:,19:35],h[:,19:35],net)
    result = np.where(done,(after>=before).astype(int),2)
    meta = np.stack([q,cue,step[:,-1]>0,(duration>5).astype(int)+(duration>10),result],axis=1)
    recent = y.searchsorted(q*S,'right')-y.searchsorted((q-10)*S,'right')
    own += [duration/15,before/10,recent/10,abs(roll[:,19])/90]
    last = x.searchsorted((q-1)*S,'right')-1
    gaps = np.diff(x[last[:,None]+np.arange(-4,1)])
    extra += [np.median(gaps,axis=1)/S,
              (x.searchsorted((q-8)*S,'right')-x.searchsorted((q-20)*S,'right'))/12]
    return meta[use],np.column_stack(own+extra)[use]


def predict(test,train):
    counts = np.ones((len(test),3),int)
    for x,y in train:
        d,j = cKDTree(x).query(test,k=13,p=1)
        for i in np.flatnonzero(d[:,11]==d[:,12]):
            j[i] = np.argsort(abs(test[i]-x).sum(1),kind='stable')[:13]
        counts += np.eye(3,dtype=int)[y[j[:,:12]]].sum(1)
    return counts


def controls(meta):
    rotated = np.zeros(len(meta),bool)
    for k in np.unique(3*meta[:,2]+meta[:,3]):
        i = np.flatnonzero(3*meta[:,2]+meta[:,3]==k)
        rotated[i] = np.roll(meta[i,1],1)
    spaced = np.zeros(len(meta),bool)
    threshold = -1
    for i in np.flatnonzero(meta[:,1]):
        if meta[i,0]>=threshold:
            spaced[i] = True
            threshold = meta[i,0]+15
    return rotated,spaced


def errors(meta,shared,own):
    s,b = shared/27,own/27
    u = .95*s+.05*np.array([1,0,0])
    opposite = .95*s+.05*np.array([0,1,0])
    truth = np.eye(3)[meta[:,4]]
    def loss(v):
        return ((v-truth)**2).sum(1)
    def binary(v):
        return 2*(v[:,0]/v[:,:2].sum(1)-truth[:,0])**2
    return np.stack([loss(u),loss(s),loss(b),loss(opposite),binary(s)-binary(u)],axis=1)


def run(api,data,extract,vote,masks,score):
    for mode,shift,net in [('base',0,False),('early',-1,False),('late',1,False),('net',0,True)]:
        bank = {b:extract(api,data,d,b,shift,net) for d,(l,r,_) in api['PAIRS'].items()
                for b in (d+l,d+r)}
        results = []
        for d in api['PAIRS']:
            training = []
            for day in sorted(set(api['PAIRS'])-{d}):
                pairs = [bank[b] for b in sorted(bank) if b.startswith(day)]
                X = np.vstack([f for m,f in pairs])
                assert len(X)>=13
                training.append((X,np.concatenate([m[:,4] for m,f in pairs])))
            rows = []
            for b in sorted(k for k in bank if k.startswith(d)):
                m,x = bank[b]
                shared = vote(x,training)
                own = vote(x[:,:10],[(f[:,:10],y) for f,y in training])
                rotated,spaced = masks(m)
                e = score(m,shared,own)
                for i in range(len(m)):
                    print('case',mode,b,*m[i],int(rotated[i]),int(spaced[i]),*shared[i],*own[i],
                          *(f'{v:.9f}' for v in e[i]))
                print('direction',mode,b,*np.bincount(m[m[:,1]==1,4],minlength=3))
                rows.append((m,e,rotated,spaced))
            m,e,rotated,spaced = map(np.concatenate,zip(*rows))
            cue = m[:,1]>0
            complete = cue & (m[:,4]<2)
            gain = e[:,1]-e[:,0]
            values = [*e[cue,:4].mean(0),gain[cue].mean()-gain[rotated].mean(),
                      e[complete,4].mean(),gain[spaced].mean()]
            results.append(values)
            print('day',mode,d,len(m),cue.sum(),*np.bincount(m[cue,4],minlength=3),spaced.sum(),
                  *(f'{v:.8f}' for v in values))
        print('mean',mode,*(f'{v:.8f}' for v in np.mean(results,axis=0)))


if __name__=='__main__':
    api = runpy.run_path(sys.argv[1])
    run(api,api['load'](*map(Path,sys.argv[2:])),build,predict,controls,errors)

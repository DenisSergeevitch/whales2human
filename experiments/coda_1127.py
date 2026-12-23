"""T-1127. Synthetic directions on idealized arrays. No archive audio."""
from itertools import combinations
import numpy as np

# x5, x6-x2, x3, x6-x5, x6-x4 (metres) from DIST and REVERSE in pacific_arrival.py.
LINES = {
    "20170716":(39.26,39.28,1.98,1.,1.96),
    "20170811":(39.50,39.52,1.98,1.,1.96),
    "20170917":(43.82,43.84,1.98,1.,1.96),
    "20170918":(43.82,43.84,1.98,1.,1.96),
    "20171201":(30.11,30.12,1.98,.99,1.95),
}


def centered(z):
    return z-z.mean(axis=-1,keepdims=True)


def rays(angle,elevation=0):
    a,b = np.deg2rad(angle),np.deg2rad(elevation)
    return np.column_stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)+a*0])


def coordinates(side):
    triangle = rays(np.arange(3)*120)*side/np.sqrt(3)
    v = np.vstack((triangle,[0.,0.,side*np.sqrt(2/3)]))
    return v-v.mean(axis=0)


def wiring(name,xyz,fs,known):
    n = len(xyz)
    time = xyz*fs/1500
    options = [np.arange(n)]
    for a,b in combinations(range(n),2):
        v = np.arange(n)
        v[a],v[b] = b,a
        options.append(v)
    stats = np.zeros(6,dtype=int)
    changes = []
    for i, errors in enumerate(options):
        sets = []
        for held in (False,True):
            angles = np.arange(12)*30+15*held
            h = (-1.)**np.arange(12)*(-35 if held else 20)
            truth = rays(angles,h)@time.T
            observed = centered(np.rint(truth))[:,errors]
            sets.append(np.array([residual(observed[:,p],time,known,truth) for p in options]))
        train,test = sets
        ok = np.flatnonzero(train<=train.min()+1e-8)
        if len(ok)!=1:
            stats[2 if i else 5]+=1
        elif i==0:
            stats[4]+=int(ok[0]!=0)
        elif ok[0]==i:
            stats[0]+=1
            stats[3]+=int(test[i]<test[0])
            changes.append(test[0]-test[i])
        else:
            stats[1]+=1
        if i==1:
            print("swap 1,2",name,known,"tied",len(ok),"test original, repaired",np.round(test[:2],6))
    print("wire",name,known,stats, "min gain",round(min(changes),5) if changes else "-")
    return stats


def phase(xyz,side,offset,origin):
    grid = np.arange(360)
    angles = grid+offset
    reference = rays(grid)@xyz.T*(100000/1500)
    true = rays(angles)@xyz.T*(100000/1500)
    if origin:
        true -= true[:,:1]
    scores = [cost(np.rint(true),reference,hz/100000) for hz in (10000,10500,17000)]
    misses = []
    for mode,s in enumerate((scores[0],(scores[0]+scores[2])/2,(scores[0]+scores[1])/2)):
        ties = s<=s.min(axis=1)[:,None]+1e-10
        pred = ties.argmax(axis=1)
        err = abs((pred-angles+180)%360-180)>10
        print("phase",side,offset,origin,mode,"wrong",err.sum(),err.reshape(4,90).sum(axis=1),
              "tied",(ties.sum(axis=1)>1).sum())
        misses.append(err)
    wrong = np.all(misses,axis=0)
    print("all wrong",wrong.sum(),"first",angles[wrong][:1])


def run():
    for known in (False,True):
        lines = []
        for name,(a,b,c,d,e) in LINES.items():
            x = np.array([0,a+d-b,c,a+d-e,a,a+d])
            assert (np.diff(x)>0).all()
            lines.append(wiring(name,np.outer(x,[1.,0.,0.]),500000,known))
        print("line",known,np.sum(lines,axis=0))
        print("omit",np.sum(lines,axis=0)-lines)
        for side in (.50,.40):
            wiring(str(side),coordinates(side),100000,known)
    for side in (.50,.40):
        for offset,origin in ((.25,False),(.35,False),(.35,True)):
            phase(coordinates(side),side,offset,origin)

def residual(obs,xyz,known,truth):
    if known:
        return np.mean((obs-centered(truth))**2)
    if len(xyz)==6:
        axis = centered(xyz[:,0])
        scale = (obs@axis)/(axis@axis)
        return np.mean((obs-np.outer(scale,axis))**2)
    norm = np.linalg.norm(xyz[0]-xyz[1])/np.sqrt(2)
    return np.mean((np.linalg.norm(obs,axis=1)-norm)**2)


def cost(observed,model,fraction):
    a,b = np.array(list(combinations(range(4),2))).T
    def shift(times):
        return np.exp(2j*np.pi*fraction*(times[:,a]-times[:,b]))
    p,q = shift(observed),shift(model)
    return np.mean(abs(p[:,None,:]-q[None,:,:])**2,axis=2)


if __name__=="__main__":
    run()

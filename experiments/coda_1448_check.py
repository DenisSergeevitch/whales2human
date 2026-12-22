"""Independent event extraction and ridge reconstruction for T-1448."""
import csv
from hashlib import file_digest
import sys
import numpy as np

ORIGIN = {'182a':60953, '182b':62236, '186a':61431, '186b':83338}
SPAN = {'182':(62236,108052),'186':(83338,128792)}
S = 10**9


def read(path1,path2):
    for f,digest in [(path1,'6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'),
                     (path2,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')]:
        with open(f,'rb') as stream:
            assert file_digest(stream,'sha256').hexdigest()==digest
    lookup = {'sw17_'+k:k for k in ORIGIN}
    rec = {k:{} for k in ORIGIN}
    samples = {k:{} for k in ORIGIN}
    with open(path1,newline='') as f:
        for row in csv.DictReader(f):
            if row['ind'] in lookup and row['label']=='RC':
                tag = lookup[row['ind']]
                t = ORIGIN[tag]*S+round(float(row['sfromtot'])*1000)*10**6
                length = round(float(row['duration'])*1000)*10**6
                if length:
                    rec[tag][t] = t+length
    with open(path2) as f:
        next(f)
        for line in f:
            _,when,animal,z = line.split()
            key = animal.strip('"')
            if key in lookup:
                k = lookup[key]
                t = ORIGIN[k]*S+round(float(when)*1e9)
                value = float('nan') if z=='NA' else float(z)
                samples[k][t] = value if samples[k].get(t,value)==value else float('nan')
    for k in ORIGIN:
        rec[k] = np.asarray(sorted(rec[k].items()))
        samples[k] = np.array(sorted(samples[k])),np.array([samples[k][i] for i in sorted(samples[k])])
    return rec,samples


def assemble(k,delta,artificial):
    partner = k[:3]+('b' if k[-1]=='a' else 'a')
    start,stop = (s*S for s in SPAN[k[:3]])
    a,b = trains[k],trains[partner]+delta*S
    ta,_ = detections[k]
    tb,z = detections[partner]
    tb = tb+delta*S
    valid = (np.diff(ta)>=200000000)&(np.diff(ta)<=1500000000)
    breaks = np.r_[0,np.nonzero(~valid)[0]+1,len(ta)]
    for first,after in zip(breaks,breaks[1:]):
        if artificial:
            if after-first<14:
                continue
            before,first = first,first+9
        else:
            if first<1 or after-first<5 or ta[first]-ta[first-1]<=1500000000:
                continue
            before = first-1
        u,t = ta[first],ta[first+4]
        if ta[before]<start or t>stop-30*S:
            continue
        aa = np.nonzero((a[:,0]<=u+100000000)&(a[:,1]>t))[0]
        bb = np.nonzero((b[:,0]<=u)&(b[:,1]>t))[0]
        if not len(aa) or not len(bb) or aa[0]<2 or not bb[0]:
            continue
        i,j = aa[0],bb[0]
        l,h = np.searchsorted(tb,[b[j,0],t+1])
        if h-l<5 or not np.isfinite(z[h-5:h]).all():
            continue
        feat = [(t-start)/(stop-start),(t-b[j,0])/S,z[h-1],
                (z[h-1]-z[h-5])/((tb[h-1]-tb[h-5])/S),
                np.median(np.diff(tb[h-5:h])/S),(b[j,0]-b[j-1,1])/S,
                (t-a[i,0])/S,np.median(np.diff(ta[first:first+5])/S),
                (a[i-1,0]-a[i-2,1])/S,(t-u)/S,np.log((u-ta[before])/S)]
        r,s = b[j,1]-t,a[i,1]-t
        y = 0 if r<s and r<=30*S else 1 if s<r and s<=30*S else 2
        yield (k,t),feat,y,int(r<=30*S),int(s<=30*S)


def project(scores):
    # Find the simplex threshold by bisection.
    lo,hi = scores.min(1)-1,scores.max(1)
    for _ in range(55):
        t = (lo+hi)/2
        high = np.clip(scores-t[:,None],0,None).sum(1)>1
        lo,hi = np.where(high,t,lo),np.where(high,hi,t)
    return np.clip(scores-hi[:,None],0,None)


def predict(train,test,width,endpoint):
    def get(data):
        return (np.array([v[1] for v in data])[:,:width],
                np.eye(3 if endpoint==2 else 2)[[v[endpoint] for v in data]])
    x,y = get(train)
    z,w = get(test)
    if not width:
        p = y.mean(0)
    else:
        scale = np.where(x.std(0)==0,1,x.std(0))
        design = np.vstack([(x-x.mean(0))/scale,np.sqrt(10)*np.eye(width)])
        target = np.vstack([y-y.mean(0),np.zeros((width,y.shape[1]))])
        weights = np.linalg.lstsq(design,target,rcond=None)[0]
        p = project((z-x.mean(0))/scale@weights+y.mean(0))
    return np.sum(np.square(w-p),axis=1)


trains,detections = read(*sys.argv[1:])
for deletion in range(2):
    for shift in (0,-1,1):
        groups = {day:[r for ab in 'ab' for r in assemble(day+ab,shift,deletion)] for day in SPAN}
        for day,other in [('182','186'),('186','182')]:
            fit,evaluate = groups[other],groups[day]
            for endpoint in ([2,3,4] if shift==0 else [2]):
                err = [predict(fit,evaluate,w,endpoint) for w in (0,6,10,11)]
                print('secondary',deletion,shift,day,endpoint,len(evaluate),
                      *[f'{loss.mean():.8f}' for loss in err])
                if endpoint==2:
                    for item,loss in zip(evaluate,zip(*err[1:])):
                        print('case',deletion,shift,*item[0],item[2],*[f'{v:.8f}' for v in loss])

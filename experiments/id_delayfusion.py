"""Combine frozen SAV logits with two receiver flags on matched trials."""
import csv
from pathlib import Path
import sys
import numpy as np


def examples(root,ble,lag,measure=None,single=False):
    seen = set()
    for part,table,folder,sub in [
            ('transfer',ble/'id-twoarrays.csv','twoarrays','dual-audio'),
            ('interior',lag/'id-lagtag-interior.csv','twoarrays-interior','dual-interior')]:
        gate.audio_dir = sub
        with table.open() as f:
            for r in csv.DictReader(f):
                name = r['first']
                day = name.split('.')[1][:8]
                if part == 'transfer' and day not in seen:
                    seen.add(day)
                    continue
                with np.load(root/folder/(Path(name).stem+'.npz')) as z:
                    times,labels = z['times'],z['labels']
                offset = int(r['offset'])-51
                peaks = None
                for i in range(9):
                    t = times-20*i
                    seeds = {}
                    for k in np.unique(labels):
                        idx = np.flatnonzero((labels==k)&(t>=2)&(t<7))
                        if len(idx)>=5:
                            seeds[k] = t[idx]
                    if (len(seeds)!=1 if single else len(seeds)<2):
                        continue
                    if peaks is None:
                        peaks = (one.receiver(r,root,offset) if part == 'interior'
                                 else tag.pools(root,r['second'],offset)[1])
                    p = peaks-20*i
                    lags = one.delays(seeds,p[(p>=0)&(p<10)])
                    if measure is not None:
                        for j in np.flatnonzero((t>=12.02)&(t<16)):
                            v = measure(root/sub,r,p,seeds,lags,t[j],20*i+offset)
                            y = list(seeds).index(labels[j]) if labels[j] in seeds else -1
                            yield part,name,False,y,v
                            if y>=0 and not single:
                                yield part,name,True,-1,np.delete(v,y,axis=0)
                        continue
                    def get(u):
                        return gate.describe(name,r['first_sha256'],u+20*i)
                    vectors = [np.stack([get(u) for u in v]) for v in seeds.values()]
                    for j in np.flatnonzero((t>=12.02)&(t<16)):
                        q = get(t[j])
                        feats = []
                        for k,v in zip(seeds,vectors):
                            acoustic = model.features(v[:,:12],q[:12])+model.features(v[:,12:],q[12:])
                            indicators = [k in lags and np.any(abs(p-(t[j]+lags[k]+s))<=.0100000001)
                                          for s in (0,.5)]
                            feats.append(acoustic+[np.log(len(v)),k in lags]+indicators)
                        y = list(seeds).index(labels[j]) if labels[j] in seeds else -1
                        yield part,name,False,y,np.array(feats)
                        if y>=0:
                            yield part,name,True,-1,np.delete(feats,y,axis=0)


def build(root,ble,lag):
    split,names,masked,y,feats = map(list,zip(*examples(root,ble,lag)))
    x = np.zeros((len(y),max(map(len,feats)),16))
    ok = np.zeros(x.shape[:2],bool)
    for i,a in enumerate(feats):
        x[i,:len(a)] = a
        ok[i,:len(a)] = True
    with np.load(root/'longgap.npz') as z:
        old = (z['split']=='transfer')&z['multi']
        n = old.sum()
        assert np.array_equal(z['y'][old],y[:n])
        assert np.allclose(z['x'][old][z['ok'][old]],x[:n,:,:13][ok[:n]])
        sav = z['split']=='SAV'
        a,b = z['x'][sav],z['ok'][sav]
        width = max(x.shape[1],a.shape[1])
        def extend(data):
            widths = [(0,0)]*data.ndim
            widths[1] = (0,width-data.shape[1])
            return np.pad(data,widths)
        prob = model.fit(np.concatenate([extend(a),extend(x[:,:,:13])]),
                         np.vstack([extend(b),extend(ok)]),np.r_[z['y'][sav],y],
                         np.arange(len(a)+len(x)) < len(a))[len(a):,:ok.shape[1]]
    assert (prob.sum(1)<1).all()
    logit = np.log(np.where(ok,prob,1)/(1-prob.sum(1,keepdims=True)))
    return dict(local=prob,x=np.dstack([logit,x[:,:,13:]]),ok=ok,y=y,
                split=split,names=names,masked=masked)


if __name__ == '__main__':
    anchor,local,ble,lag,mono,folder,cache = map(Path,sys.argv[1:])
    sys.path[:0] = [str(d.resolve()) for d in (anchor,local,ble,lag,mono)]
    import id_longgap as model
    import id_lagtag_gate as gate
    import id_lagtag as tag
    import id_oneanchor as one
    import id_crossmono_repeat
    one.repeat = id_crossmono_repeat
    gate.folder = folder
    np.savez(cache,**build(folder,ble,lag))

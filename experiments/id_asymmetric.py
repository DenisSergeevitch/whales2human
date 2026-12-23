"""Frozen #1648 application to hourly disagreement, including abstentions."""
from collections import Counter
import csv
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
import soundfile as sf


@lru_cache(maxsize=1)
def audio(name,digest):
    # The reciprocal 705 blocks start beyond the earlier 181-second crop.
    path = root/'dual-asymmetric'/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    x,fs = sf.read(path,dtype='float32')
    assert x.shape[1]==4 and fs==16000
    return x[:,1].copy()


def examples(row):
    first,second = ('second','first') if reverse else ('first','second')
    offset = int(row['offset'])-51
    shift = offset if reverse else 0
    name = row[first]
    with np.load(root/('twoarrays-reverse' if reverse else 'twoarrays-asymmetric')/(Path(name).stem+'.npz')) as z:
        times,labels = z['times'],z['labels']
    receiver = root/'dual-asymmetric'/row[second]
    assert sha256(receiver.read_bytes()).hexdigest()==row[second+'_sha256']
    sparse = None
    for w in range(9):
        t = times-shift-w*20
        seeds = {k:t[(labels==k)&(t>=2)&(t<7)] for k in np.unique(labels)}
        seeds = {k:v for k,v in seeds.items() if len(v)>=5}
        group = ('none','single','multi')[min(len(seeds),2)]
        yield group,w,None,None,False
        if not seeds:
            continue
        if sparse is None:
            raw,fs = sf.read(receiver,dtype='float32')
            assert raw.shape[1]==4 and fs==16000
            sparse = peaks.extract(raw[:,1].copy(),listener)[1]-(offset-shift)
        p = sparse-20*w
        lags = one.delays(seeds,p[(p>=0)&(p<10)])
        def get(u):
            return gate.describe(name,row[first+'_sha256'],u+20*w+shift)
        templates = {k:np.stack([get(u) for u in v]) for k,v in seeds.items()}
        for j in np.flatnonzero((t>=12.02)&(t<16)):
            x = get(t[j])
            candidates = []
            for key,v in templates.items():
                values = model.features(v[:,:12],x[:12])+model.features(v[:,12:],x[12:])
                hit = False
                error = 0.
                if key in lags:
                    d = lags[key]
                    diff = p-(t[j]+d)
                    late = diff[np.argmin(abs(diff))]
                    if abs(late)<=.0100000001:
                        hit = True
                        r = p[:,None]-(seeds[key]+d)
                        early = r[np.argmin(abs(r),axis=0),np.arange(len(v))]
                        accepted = early[abs(early)<=.0025000001]
                        assert len(accepted)>=4
                        error = abs(late-np.median(accepted))*1000
                candidates.append(values+[np.log(len(v)),key in lags,hit,error])
            y = list(seeds).index(labels[j]) if labels[j] in seeds else -1
            yield group,w,candidates,y,False
            if len(seeds)>1 and y>=0:
                yield group,w,np.delete(candidates,y,axis=0),-1,True


def collect():
    windows,queries = [],[]
    for row in rows:
        day = row['first'].split('.')[1][:8]
        unit = '384' if row['auto3']=='1' else '705'
        for group,w,v,y,masked in examples(row):
            key = (day,unit,group,row['first'],w)
            if v is None:
                windows.append(key)
            else:
                queries.append((key,v,y,masked))
    assert len(set(windows))==270
    return windows,queries


def apply(a,b,c,ok,y,fit):
    # Combine two ragged candidate arrays without dropping a seed.
    n = len(a)
    k = max(a.shape[1],b.shape[1])
    def extend(x):
        widths = [(0,0)]*x.ndim
        widths[1] = (0,k-x.shape[1])
        return np.pad(x,widths)
    x = np.concatenate([extend(a),extend(b)])
    valid = np.vstack([extend(c),extend(ok)])
    result = model.fit(x,valid,np.r_[y,-np.ones(len(b),int)],np.arange(len(x))<n)
    cutoff = np.quantile(result[:n][fit].max(1),.70)
    return result[n:,:b.shape[1]],cutoff


def predict(q):
    v = np.zeros((len(q),max(len(r[1]) for r in q),16))
    ok = np.zeros(v.shape[:2],bool)
    for i,(_,a,_,_) in enumerate(q):
        v[i,:len(a)] = a
        ok[i,:len(a)] = True
    with np.load(root/'longgap.npz') as z:
        tr = z['split']=='SAV'
        prob,_ = apply(z['x'][tr],v[:,:,:13],z['ok'][tr],ok,z['y'][tr],~z['masked'][tr])
    logit = np.log(np.where(ok,prob,1)/(1-prob.sum(1,keepdims=True)))
    features = np.dstack([logit,v[:,:,13:]])
    with np.load(root/'fusion.npz') as z:
        tr = z['split']=='transfer'
        train = np.dstack([z['x'][:,:,:3],np.load(root/'receiver1648.npy')[:,:,0]])
        out = {}
        for method,k in [('local',1),('residual',4)]:
            p,cut = apply(train[tr,:,:k],features[:,:,:k],z['ok'][tr],ok,z['y'][tr],~z['masked'][tr])
            pick = p.argmax(1)
            call = p.max(1)>=cut
            out[method] = np.where(call,pick,-1)
            if method == 'residual':
                witness = features[np.arange(len(q)),pick,2]>0
                out['confirmed'] = np.where(call&witness,pick,-1)
    return out


def report(windows,q,pred):
    days = sorted({w[0] for w in windows})
    print('day positive group method files windows known outside calls correct outside_calls masked_calls')
    for day in ['all'] + days + ['-'+d for d in days]:
        for unit in ['all','384','705']:
            if day.startswith('-') and unit!='all':
                continue
            for group in ['none','single','multi']:
                chosen = {w for w in windows if w[2]==group and unit in ('all',w[1]) and
                          (day in ('all',w[0]) or (day.startswith('-') and day[1:]!=w[0]))}
                for method,choices in pred.items():
                    if group=='none' and method!='local':
                        continue
                    c = Counter()
                    for (key,_,y,mask),answer in zip(q,choices):
                        if key not in chosen:
                            continue
                        if mask:
                            c['masked'] += answer>=0
                            continue
                        c['known' if y>=0 else 'outside'] += 1
                        if answer>=0:
                            c['calls'] += 1
                            c['hits'] += answer==y
                            c['external'] += y<0
                    print(day,unit,group,method,len({w[3] for w in chosen}),len(chosen),
                          *(c[k] for k in ('known','outside','calls','hits','external','masked')))


if __name__ == '__main__':
    src,mono,lag,anchor,gap,root = map(Path,sys.argv[1:7])
    reverse = '--reverse' in sys.argv
    sys.path[:0] = [str(d.resolve()) for d in (src,mono,lag,anchor,gap)]
    import adeon_listener as listener
    import id_crossmono_peaks as peaks
    import id_crossmono_repeat
    import id_oneanchor as one
    import id_lagtag_gate as gate
    import id_longgap as model
    one.repeat = id_crossmono_repeat
    gate.audio = audio
    with Path(__file__).with_name('id-asymmetric.csv').open() as f:
        rows = list(csv.DictReader(f))
    windows,queries = collect()
    report(windows,queries,predict(queries) if queries else dict.fromkeys(['local','residual','confirmed'],[]))

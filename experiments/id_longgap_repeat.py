"""Replicate offline ranking on distinct BLE dates."""
import csv
from pathlib import Path
import sys
import numpy as np
import soundfile as sf


def extra():
    with (ble/'id-twoarrays.csv').open() as f:
        spent = {r['first'].split('.')[1][:8] for r in csv.DictReader(f)}
    for group,manifest,where,folder,audio in [
        ('holdout',ex.al.HOLDOUT_MANIFEST,sav/'adeon-listener.sha256','adeonline-data','ADEON'),
        ('repeat',ex.manifest(),ex.source/'audio.sha256','ble-rep','ADEON1152')]:
        hashes = ex.al.load_sha256_map(where)
        for sp in manifest:
            if sp.site != 'BLE' or sp.filename.split('.')[1][:8] in spent:
                continue
            n = sf.info(root/audio/sp.filename).frames//320000
            key = sp.date_utc if group == 'holdout' else Path(sp.filename).stem
            yield group,sp.filename,hashes[sp.filename],root/folder/(key+'.npz'),n


def report(x,ok,y,name,split,masked,multi):
    train = split == 'SAV'
    scores = {'full':model.fit(x,ok,y,train),
              'unmasked':model.fit(x,ok,y,train&~masked),
              'level':model.fit(x[:,:,6:],ok,y,train),
              'spec':model.fit(x[:,:,[0,1,2,3,4,5,12]],ok,y,train)}
    cand = {k:(v.argmax(1),v.max(1)) for k,v in scores.items()}
    pick = np.where(ok,x[:,:,0],np.inf).argmin(1)
    cand['radius'] = pick,-x[np.arange(len(y)),pick,2]
    if '--counts' in sys.argv:
        return diagnostics(cand['full'],scores['full'],ok,y,name,split,masked,multi)
    print('sample day method known outside calls hits outside_calls masked_calls')
    for sample in ['transfer','screen','holdout','repeat']:
        use = (split == sample)&multi
        dates = np.array([s.split('.')[1][:8] for s in name])
        for method,(choice,conf) in cand.items():
            call = np.zeros(len(y),bool)
            for f in np.unique(name[use]):
                loc = np.flatnonzero(use&(name==f)&~masked)
                n = 3*len(loc)//10
                if n:
                    keep = loc[np.argsort(-conf[loc],kind='stable')[:n]]
                    call[keep] = True
                    call[use&(name==f)&masked&(conf>=conf[keep].min())] = True
            for day in ['all'] + sorted(set(dates[use])):
                sel = use & ((dates == day) | (day == 'all'))
                real = sel & ~masked
                c = real & call
                print(sample,day,method,(real&(y>=0)).sum(),(real&(y<0)).sum(),
                      c.sum(),(c&(choice==y)).sum(),(c&(y<0)).sum(),(sel&masked&call).sum())


def diagnostics(fit,probabilities,ok,y,name,split,masked,multi):
    choice,confidence = fit
    print('sample original_seeds represented correct outside outside_calls masked_calls wrong_removed_calls')
    for sample in ['transfer','screen','holdout','repeat']:
        use = (split == sample)&multi
        # Compare removing the truth with removing the same number
        # of randomly chosen wrong seeds (exact expectation).
        groups = {}
        for f in np.unique(name[use]):
            loc = np.flatnonzero(use&(name==f)&~masked)
            n = 3*len(loc)//10
            limit = np.sort(confidence[loc])[-n] if n else np.inf
            for i in loc:
                count = int(ok[i].sum())
                key = str(count) if count < 4 else '4+'
                row = groups.setdefault(key,np.zeros(6))
                issued = confidence[i] >= limit
                if y[i] < 0:
                    row[2:4] += [1,issued]
                    continue
                assert masked[i+1] and name[i+1] == f and ok[i+1].sum() == count-1
                row[:2] += [1,issued and choice[i] == y[i]]
                row[4] += confidence[i+1] >= limit
                # Renormalize after removing each incorrect candidate.
                p = probabilities[i,:count]
                trials = [np.delete(p,j).max()/(1-p[j]) >= limit for j in range(count) if j != y[i]]
                row[5] += np.mean(trials)
        for key,row in sorted(groups.items()):
            print(sample,key,*map(int,row[:5]),round(row[5],3))


if __name__ == '__main__':
    cache,sav,ble,lag,root = map(Path,sys.argv[1:6])
    sys.path[:0] = [str(d.resolve()) for d in (Path(__file__).parent,sav,lag)]
    import id_longgap as model
    import id_adeonline_ble as ex
    import id_lagtag_gate as gate
    model.root,model.gate,model.sources = root,gate,extra
    model.sav_names = {s.filename for s in ex.al.HOLDOUT_MANIFEST}
    gate.audio = model.read
    data = model.pack()
    with np.load(cache) as ref:
        joined = {}
        for k,b in data.items():
            a = ref[k]
            if k in ('x','ok'):
                width = max(a.shape[1],b.shape[1])
                def pad(v):
                    shape = [(0,0)]*v.ndim
                    shape[1] = (0,width-v.shape[1])
                    return np.pad(v,shape)
                a,b = pad(a),pad(b)
            joined[k] = np.concatenate([a,b])
    report(**joined)

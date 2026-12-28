"""Rebuild paired decisions from each prior prefix, checking the first error."""
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

source,root = map(Path,sys.argv[1:])
for name,digest in [
    ('id_many.py','6ecd4cde6a62b619a800c081c4bb78571a2b5804fdfcd0bb48936020ada9d018'),
    ('id_seedmask_verify.py','879d787bed7d5243a393b7b496c2a2756e9dfa9653902e313215ff09e02ae96e')
]:
    assert sha256((source/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(source.resolve()))
from id_seedmask_verify import fit, starts, al, ble, base, OUT


def check_file(t,labels,blocks,raw,predict,cut):
    band,env = al.preprocess_bandpass_env(raw)
    states,errors = base.run_causal_mono_tracker(t,None,'ICI')

    @lru_cache(None)
    def feature(i):
        return base.extract_click_mono_features(t[i],raw,band,env)

    @lru_cache(None)
    def pair(i,j):
        timing = base.compute_ici_pair_features(t[i],t[j],t,states[i],states[j],errors[j])
        level,spec,_ = base.compute_non_ici_pair_features(feature(i),feature(j))
        return np.concatenate((timing,level,spec))

    for start,initial,truth in blocks:
        ids = [labels[h[0]] for h in initial]
        paths = [[] for _ in range(4)]
        for j in range(start,start+5):
            # For corrected histories scan the reference stream directly.
            corrected = [np.flatnonzero(labels[:j]==a)[-2:][::-1].tolist() for a in ids]
            for arm,calls in enumerate(paths):
                if arm<2:
                    history = [[start+i for i,k in enumerate(calls) if k==s][::-1]+initial[s]
                               for s in (0,1)]
                else:
                    history = corrected
                chosen = OUT
                if all(.05<=t[j]-t[i]<=2.5 for h in history for i in h[:2]):
                    x = np.array([[pair(i,j) for i in h[:2]] for h in history])
                    p = predict(dict(x=x[None],k=np.array([2])))[0,:2]
                    passed = p.max()>cut if arm%2 else p.max()>=.95
                    if passed:
                        chosen = int(p.argmax())
                calls.append(chosen)
        for own,oracle in zip(paths[:2],paths[2:]):
            first = next((i for i in range(5) if own[i]!=truth[i]),5)
            assert own[:first+1]==oracle[:first+1]
            assert (tuple(own)==truth)==(tuple(oracle)==truth)
        yield start, (truth,*map(tuple,paths))


data = fit.read(root/'many')
models = {s:fit.fit(list(data[s].values()),20,'weight') for s in ('BLE','SAV')}
results = {}
for repeat,manifest,sha,cache,folder in (
    (False,al.HOLDOUT_MANIFEST,source/'adeon-listener.sha256','adeonline-data','ADEON'),
    (True,ble.manifest(),ble.source/'audio.sha256','ble-rep','ADEON1152')
):
    hashes = al.load_sha256_map(sha)
    for sp in manifest:
        site,day = ('repeat' if repeat else sp.site),sp.date_utc
        if day not in data[site]:
            continue
        key = Path(sp.filename).stem if repeat else day
        with np.load(root/cache/(key+'.npz'),allow_pickle=False) as record:
            t,labels,q = (record[k] for k in ('times','labels','q'))
        blocks = [r for r in starts(t,labels,q) if len(r[1])==2]
        if blocks:
            raw = al.load_flac_4ch(root/folder/sp.filename,hashes[sp.filename])[:,0].copy()
            model,cut = (models['BLE'],.8061309124177962) if site=='SAV' else (models['SAV'],.9765498087634704)
            for start,result in check_file(t,labels,blocks,raw,model,cut):
                results[site,day,sp.filename,start] = result
assert len(results)==2292
columns = ('truth','baseline','calibrated','baseline_oracle','calibrated_oracle')
with (root/'daytruth-blocks.csv').open() as f:
    for row in csv.DictReader(f):
        key = row['site'],row['date'],row['filename'],int(row['start'])
        assert int(row['k'])==2
        assert results.pop(key)==tuple(tuple(map(int,row[k])) for k in columns)
assert not results
print('Verified four paths on 2,292 blocks and 4,584 paired first-error checks.')

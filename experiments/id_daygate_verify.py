"""Independent date split, scalar feedback and local decision check."""
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

source,root,log = map(Path,sys.argv[1:4])
for name,digest in [
    ('id_many.py','6ecd4cde6a62b619a800c081c4bb78571a2b5804fdfcd0bb48936020ada9d018'),
    ('id_seedmask_verify.py','879d787bed7d5243a393b7b496c2a2756e9dfa9653902e313215ff09e02ae96e')
]:
    assert sha256((source/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(source.resolve()))
from id_seedmask_verify import fit, starts, al, ble, base, OUT


def calibrate(site,days):
    folds = {}
    for hold,test in days.items():
        train = [r for day,r in days.items() if day!=hold]
        predict = fit.fit(train,20,'weight')
        two = test['k']==2
        scores = predict(dict(x=test['x'][two],k=test['k'][two]))[:,:2].max(1)
        folds[hold] = len(scores),scores[test['y'][two]==OUT].tolist()
    pool = sorted(v for n,s in folds.values() for v in s)
    cut = pool[-1-len(pool)//50] if pool else 1.
    folds['all'] = sum(n for n,s in folds.values()),pool
    print(site,len(pool),cut,sum(v>cut for v in pool),flush=True)
    for day,(n,scores) in folds.items():
        calibration[site,day] = n,scores,cut
    return fit.fit(list(days.values()),20,'weight'),cut


def feedback(t,raw,blocks,predict,cut):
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

    def arm(start,initial,calibrated):
        histories = [list(reversed(h)) for h in initial]
        for j in range(start,start+5):
            if any(not .05<=t[j]-t[i]<=2.5 for h in histories for i in h[-2:]):
                yield OUT
                continue
            x = np.array([[pair(i,j) for i in h[:-3:-1]] for h in histories])
            p = predict(dict(x=x[None],k=np.array([2])))[0,:2]
            winner = int(p[1]>p[0])
            accept = p[winner]>cut if calibrated else p[winner]>=.95
            if accept:
                histories[winner].append(j)
            yield winner if accept else OUT

    for j,initial,y in blocks:
        yield j, (y,tuple(arm(j,initial,False)),tuple(arm(j,initial,True)))


table = Path(sys.argv[4]) if len(sys.argv)>4 else Path(__file__).with_name('id-daygate-calibration.csv')
calibration = {}
data = fit.read(root/'many')
models = {}
for site in ('BLE','SAV'):
    models[site] = calibrate(site,data[site])

with (root/'daygate-absent.csv').open() as f:
    scores_by_day = {}
    for row in csv.DictReader(f):
        scores_by_day.setdefault((row['training'],row['held']),[]).append(float(row['score']))
for key,(_,scores,_) in calibration.items():
    if key[1]!='all':
        np.testing.assert_allclose(sorted(scores_by_day.pop(key,[])),sorted(scores),rtol=0,atol=1e-8)
assert not scores_by_day
with table.open() as f:
    for row in csv.DictReader(f):
        n,scores,cut = calibration.pop((row['training'],row['held']))
        assert n==int(row['queries']) and len(scores)==int(row['absent'])
        assert sum(v>cut for v in scores)==int(row['above'])
        assert scores.count(cut)==int(row['equal'])
        assert abs(float(row['cutoff'])-cut)<1e-8
assert not calibration

observed = {}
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
            model = models['BLE' if site=='SAV' else 'SAV']
            for start,result in feedback(t,raw,blocks,*model):
                observed[site,day,sp.filename,start] = result
assert len(observed)==2292
with log.open() as f:
    for row in csv.DictReader(f):
        key = row['site'],row['date'],row['filename'],int(row['start'])
        assert int(row['k'])==2
        assert observed.pop(key)==tuple(tuple(map(int,row[k])) for k in ('truth','baseline','calibrated'))
assert not observed
print('Verified all 2,292 blocks, both trajectories and all calibration folds.')

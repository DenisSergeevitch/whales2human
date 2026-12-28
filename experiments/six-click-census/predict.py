"""Score six-click windows using only the indicated training files per fit."""
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

ENGINE = '2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9'


def spectra(x):
    # Output: one unit vector per click. No time order or loudness.
    f = np.fft.rfft(x,axis=-2)[...,24:144,:]
    bands = np.sqrt(np.sum(abs(f.reshape(*f.shape[:-2],15,8,2))**2,axis=(-2,-1)))
    length = np.linalg.norm(bands,axis=-1,keepdims=True)
    return bands/np.where(length==0,1,length)


def describe(z):
    # Batch x six clicks x band magnitudes.
    d = ((z[:,:,None,:]-z[:,None,:,:])**2).sum(axis=-1)
    i,j = np.triu_indices(6,1)
    pairs = np.sort(d[:,i,j],axis=1)
    cols = [pairs]
    for k in [2,3]:
        cost = [d[:,:,ids].min(axis=2).mean(axis=1)
                for ids in combinations(range(6),k)]
        cols.append(np.min(cost,axis=0))
    return np.column_stack(cols), pairs.mean(axis=1,keepdims=True)


def build(clips, names):
    rng = np.random.default_rng(47025)
    pool = {key:spectra(clips[key][1]) for key in names}
    examples, labels = [], []
    for k in (1,2,3):
        for group in combinations(names,k):
            for _ in range(20):
                parts = [pool[key][rng.choice(len(pool[key]),6//k,replace=False)]
                         for key in group]
                examples.append(np.concatenate(parts))
                labels.append(k)
    x = describe(np.stack(examples))
    return [fit(features,np.array(labels)) for features in x]


def fit(x,y):
    mu,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    z = (x-mu)/sd
    centers = np.array([z[y==j].mean(axis=0) for j in (1,2,3)])
    r = z-centers[y-1]
    return mu,sd,centers,np.linalg.inv(r.T@r/len(z)+.1*np.eye(z.shape[1]))


def classify(model,x):
    mu,sd,centers,metric = model
    diff = centers-(x-mu)/sd
    return 1+int(np.argmin(np.sum((diff@metric)*diff,axis=1)))


def main(folder,engine,blind,output):
    if sha256(engine.read_bytes()).hexdigest()!=ENGINE:
        raise ValueError('engine version')
    clips = run_path(str(engine))['load'](folder)

    @lru_cache(None)
    def train(names):
        assert len(set(names))==len(names)==6 and tuple(sorted(names))==names
        return build(clips,names)

    out = {}
    for i in range(420):
        idx = f'{i:03d}'
        with np.load(blind/(idx+'.npz'), allow_pickle=False) as data:
            models = train(tuple(data['train'].tolist()))
            features = describe(spectra(data['patches'])[None,:,:])
        out[idx] = [classify(model,x) for model,x in zip(models,features)]
    blob = json.dumps(out,indent=0,sort_keys=True)+'\n'
    with output.open('x',encoding='utf-8') as f:
        f.write(blob)
    print(sha256(blob.encode()).hexdigest())


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

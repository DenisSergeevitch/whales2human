"""Waveform, magnitude-only and background comparisons in #1648 order."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import soundfile as sf
import numpy as np


def pulses(raw,times):
    samples = np.rint(times[:,None]*16000).astype(int)+np.arange(-64,64)
    x = raw[samples].astype(float)
    x = (x-x.mean(1,keepdims=True))*np.hanning(128)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)


def correlation(x):
    shifted = np.lib.stride_tricks.sliding_window_view(np.pad(x,((0,0),(16,16))),128,axis=1)
    return (
        (shifted.reshape(-1,128) @ x.T).reshape(len(x),33,len(x)).max(1))


def waveform(name,digest,base,folder):
    path = root/base/name
    assert sha256(path.read_bytes()).hexdigest() == digest
    raw,fs = sf.read(path,dtype='float32')
    assert fs == 16000
    with np.load(root/folder/(Path(name).stem+'.npz')) as z:
        times,labels = z['times'],z['labels']
    for w in range(9):
        t = times-20*w
        seeds = [np.flatnonzero((labels==k)&(t>=2)&(t<7)) for k in np.unique(labels)]
        seeds = [g for g in seeds if len(g)>=5]
        if len(seeds)<2:
            continue
        targets = np.flatnonzero((t>=12.02)&(t<16))
        if not len(targets):
            continue
        idx = np.concatenate(seeds+[targets])
        x = pulses(raw[:,1],times[idx])
        mag = abs(np.fft.fft(x,axis=1,norm='ortho'))
        controls = [correlation(x),mag@mag.T,correlation(pulses(raw[:,1],times[idx]-.05))]
        edges = np.cumsum([0]+list(map(len,seeds)))
        keys = [labels[g[0]] for g in seeds]
        for j,k in enumerate(targets):
            row = []
            for a,b in zip(edges,edges[1:]):
                features = []
                for mat in controls:
                    d = mat[edges[-1]+j,a:b]
                    early = mat[a:b,a:b][np.triu_indices(b-a,1)]
                    features.extend([np.median(d),d.max(),d[-1],np.median(early),early.max()])
                row.append(features)
            y = keys.index(labels[k]) if labels[k] in keys else -1
            yield row,y,False
            if y>=0:
                yield np.delete(row,y,axis=0),-1,True


def extract(names,y,masked,ok):
    result = np.zeros((*ok.shape,15))
    count = 0
    for table,base,folder in [(ble/'id-twoarrays.csv','dual-audio','twoarrays'),
                              (lag/'id-lagtag-interior.csv','dual-interior','twoarrays-interior')]:
        with table.open() as f:
            for r in csv.DictReader(f):
                name = r['first']
                rows = np.flatnonzero(names==name)
                if len(rows):
                    data = waveform(name,r['first_sha256'],base,folder)
                    for i,(features,key,mask) in zip(rows,data,strict=True):
                        assert y[i]==key and masked[i]==mask and len(features)==ok[i].sum()
                        result[i,ok[i]] = features
                        count += 1
    assert count == len(y)
    return result


if __name__ == '__main__':
    source,ble,lag,root,cache,out = map(Path,sys.argv[1:])
    sys.path[:0] = [str(d.resolve()) for d in (source,Path(__file__).parent)]
    import id_longgap as model
    import id_delayfusion_score as scorer
    scorer.model = model
    with np.load(cache) as data:
        extra = extract(data['names'],data['y'],data['masked'],data['ok'])
        np.save(out,extra)
        scorer.score(**data,extra=extra)

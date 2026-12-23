"""Attach mark IDs to the model inputs, without inferring any new outcomes."""
import csv
import gzip
from pathlib import Path
import sys
import numpy as np


def metadata(root,ble,lag):
    seen = set()
    for part,table,folder in [('transfer',ble/'id-twoarrays.csv','twoarrays'),
                              ('interior',lag/'id-lagtag-interior.csv','twoarrays-interior')]:
        with table.open() as f:
            for r in csv.DictReader(f):
                name = r['first']
                day = name.split('.')[1][:8]
                if part=='transfer' and day not in seen:
                    seen.add(day)
                    continue
                with np.load(root/folder/(Path(name).stem+'.npz')) as z:
                    times,labels = z['times'],z['labels']
                for i in range(9):
                    t = times-20*i
                    keys,counts = np.unique(labels[(t>=2)&(t<7)],return_counts=True)
                    seeds = keys[counts>=5].tolist()
                    if len(seeds)<2:
                        continue
                    for j in np.flatnonzero((t>=12.02)&(t<16)):
                        k = int(labels[j])
                        yield part,name,i,t[j],k,False,seeds
                        if k in seeds:
                            yield part,name,i,t[j],k,True,[v for v in seeds if v!=k]


if __name__=='__main__':
    root,ble,lag,cache,receiver,out = map(Path,sys.argv[1:])
    with np.load(cache) as z:
        names,split,masked,y,ok,x = (z[k] for k in ('names','split','masked','y','ok','x'))
    w = np.load(receiver)
    assert w.shape==(*ok.shape,7)
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as f:
        f.write(b'query,split,file,block,seconds,track,masked,truth,seed,logit,available,hit,shift,residual_ms,w1,w2,w3,b1,b2,b3\n')
        for q,row in zip(range(len(y)),metadata(root,ble,lag),strict=True):
            part,name,i,t,k,mask,seeds = row
            assert (part,name,mask)==(split[q],names[q],masked[q])
            assert y[q]==(seeds.index(k) if k in seeds else -1)
            assert np.array_equal(ok[q],np.arange(ok.shape[1])<len(seeds))
            for j,seed in enumerate(seeds):
                values = [q,part,name,i,t,k,int(mask),k if k in seeds else 'outside',seed,
                          x[q,j,0],*x[q,j,1:].astype(int),*w[q,j]]
                f.write((','.join(map(str,values))+'\n').encode())

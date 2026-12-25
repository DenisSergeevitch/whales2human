"""Decode the anonymous audio and two templates only. No labels or seed."""
import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys
import numpy as np


def engine():
    path = Path(sys.argv[2])
    expected = '2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9'
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Expected the reviewed T-2909 engine')
    return run_path(str(path.resolve()))


def replica(x, p, kept):
    for q in reversed(kept):
        if p-q > 1920:
            break
        if p-q < 864:
            continue
        u = x[q-192:q+192].ravel()
        a = np.linalg.norm(u)
        if a == 0:
            continue
        for j in range(p-24,p+25):
            if j < 192 or j+192 > len(x):
                continue
            v = x[j-192:j+192].ravel()
            b = np.linalg.norm(v)
            if .2 <= b/a <= .8 and abs(u @ v) >= .90*a*b:
                return True
    return False


def predict(api, audio, templates):
    peaks, s, m = api['detect'](audio,templates)
    keep, labels = [], []
    for p, label in zip(peaks,m):
        if not replica(audio,p,keep):
            keep.append(p)
            labels.append(label)
    spans = api['spans']
    return dict(raw=peaks, keep=keep, filtered=spans(keep,labels),
                magnitude=spans(peaks,m), stereo=spans(peaks,s),
                first=spans(peaks,[0]*len(peaks)))


if __name__ == '__main__':
    data = Path(sys.argv[1])
    api = engine()
    rows = {}
    for i in range(273):
        name = f'{i:03d}'
        with np.load(data/(name+'.npz'),allow_pickle=False) as case:
            rows[name] = predict(api,case['audio'],case['templates'])
    blob = json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n'
    with Path(sys.argv[3]).open('x',encoding='utf-8') as f:
        f.write(blob)
    print(sha256(blob.encode()).hexdigest())

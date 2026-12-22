"""Compare mono retrieval with conditional stereo references."""
from pathlib import Path
import contextlib
import io
import sys
import numpy as np
folder,src = map(Path,sys.argv[1:3])
wave = "--wave" in sys.argv
sys.path[:0] = [str(Path(__file__).parent),str(src)]
from drift_mono import load, options, select
from id_driftvoice import trials,chosen,drift


def waveform(groups,hist,x):
    for group,marks in zip(groups,hist):
        refs = x[marks[:,None]-54*96000+np.arange(-48,48)]
        refs /= np.maximum(np.linalg.norm(refs,axis=1,keepdims=True),1e-16)
        scored = []
        for _,p,ok in group:
            j = p-54*96000
            w = np.lib.stride_tricks.sliding_window_view(x[j-72:j+72],96)
            unit = w/np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-16)
            score = np.median((refs@unit.T).max(1))
            scored.append((-score,p,ok))
        yield sorted(scored)


def evaluate(path):
    ref = {}
    end = -1
    for a,b,i,j,t in sorted(trials(path),key=lambda r:r[4][r[0][-1]]):
        independent = min(t[a[0]],t[b[0]])>end
        if independent:
            end = max(t[i],t[j])
        ref[tuple(a+b)] = (t[[i,j]],independent)
    with np.load(path) as z:
        times = z['pulses'][:,0].astype(int)
    capture = io.StringIO()
    with contextlib.redirect_stdout(capture):
        list(drift.measure(path))
    audio = None
    for line in capture.getvalue().splitlines():
        fields = line.split()
        if fields[0]!='trial':
            continue
        if audio is None:
            audio = load(path.with_suffix('.flac'),54)
            if wave:
                from scipy import signal
                filtered = signal.sosfilt(signal.butter(4,[3500,24000],fs=96000,
                                                      btype='bandpass',output='sos'),audio[0])
        key = tuple(map(int,fields[2:10]))
        groups = list(options(audio,54,times[list(key)].reshape(2,4)))
        targets,independent = ref.pop(key,(None,False))
        pair = []
        if wave:
            groups = list(waveform(groups,times[list(key)].reshape(2,4),filtered))
        for mode in range(4 if wave else 2):
            joint = bool(mode%2)
            if mode==2:
                groups = [[x for x in g if x[0]<=-.8] for g in groups]
            picks = select(groups,joint)
            pair.append([])
            for k,p in enumerate(picks):
                if targets is None:
                    pair[-1].append([int(bool(p)),0,0,0,0])
                    continue
                masked = select(groups,joint,targets[k])[k]
                pair[-1].append([int(bool(p)),int(p and abs(p[0]-targets[k])<=96 or 0),
                                 int(p and abs(p[0]-targets[1-k])<=96 or 0),
                                 int(bool(masked)),p[1] if p else np.inf])
        yield targets is not None,independent,np.array(pair)
    assert not ref


def report(label,data):
    if not data:
        return
    print(label,len(data),*np.sum([r[2] for r in data],axis=0).astype(int).flatten())


for middle in (False,True):
    rows,excluded = [],[]
    print('middle',middle,'wave wave+spec gated gated+spec' if wave else 'attempts then calls correct other replacement for timing joint matched-timing matched-joint')
    for _,station,name,*_ in chosen(middle):
        path = (folder/name).with_suffix('.npz')
        items = []
        for ok,ind,values in evaluate(path):
            for v in values.transpose(1,0,2):
                if ok:
                    items.append((ind,v))
                else:
                    excluded.append(v[:,0])
        if not items:
            continue
        v = np.stack([x for _,x in items])
        if wave:
            for (ind,_),x in zip(items,v):
                rows.append((drift.day(path.stem),ind,x[:,:4]))
            continue
        cap = int(v[:,:,0].sum(0).min())
        matched = np.zeros_like(v)
        for k in range(2):
            ix = np.argsort(v[:,k,4],kind='stable')[:cap]
            matched[ix,k] = v[ix,k]
        for (ind,_),x,y in zip(items,v,matched):
            rows.append((drift.day(path.stem),ind,np.vstack([x,y])[:,:4]))
    print('excluded attempts and calls',len(excluded),*np.sum(excluded,axis=0).astype(int))
    report('all',rows)
    report('disjoint',[r for r in rows if r[1]])
    for day in sorted({r[0] for r in rows}):
        report(day,[r for r in rows if r[0]==day])

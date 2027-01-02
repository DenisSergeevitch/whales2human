"""Mixing methods from #5644, kept standalone for the #5577 baseline."""
from hashlib import sha256
import numpy as np
from noisy import read_audio
from study import BASE, REFS


def clips(root):
    hashes = {n:h for h,n in (s.split() for s in (BASE/'audio.sha256').read_text().splitlines())}
    def load(name):
        p = root/name
        if sha256(p.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected version of {name}")
        return read_audio(p)
    for (i,j),lag in REFS.items():
        yield i, f"A{i}/B{j}", lag, load(f"sw140a_Coda_{i}.flac"), load(f"sw140b_Coda_{j}.flac")


def paths(x, delay, ratio):
    y = np.zeros_like(x)
    y[delay*60:] = x[:-delay*60]
    return (x+ratio*y)/(1+ratio), (ratio*x+y)/(1+ratio)


def switch(first, last, cut, seconds):
    k = 60*cut
    half = 30000*seconds
    w = np.arange(2*half, dtype=np.float32)/(2*half)
    zone = slice(k-half, k+half)
    out = first.copy()
    out[zone] = (1-w)*first[zone]+w*last[zone]
    out[zone.stop:] = last[zone.stop:]
    return out


def edit(x, cut, ms):
    k = 60*cut
    if ms > 0:
        return np.concatenate([x[:k], np.zeros(ms*60, dtype=x.dtype), x[k:]])
    return np.concatenate([x[:k], x[k-ms*60:]])

"""Build the same four-channel sum at known gains. No sound leaves memory."""
from collections import Counter
from hashlib import file_digest
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from typing import NamedTuple
import csv
import duckdb
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
LOCAL = {
    'adeon/lander.py': '0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643',
    'reheard-level/clips.csv': 'aa7dece4cbf641b6c006e0866616474192503597f70a778d918e33d107c9d895',
    'whale-minutes/recorders.csv': '5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e',
}
FS, DURATION, PAD = 16000, 120, 2
B = 10**.5
COS = np.cos(np.radians(3.))


def verify(path, digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest() != digest:
            raise ValueError(f'Wrong version of {path.name}')


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def checked(audio, tables):
    for name, digest in LOCAL.items():
        verify(HERE.parent/name, digest)
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, name = line.split()
        verify(tables/name, digest)
    panel = rows(HERE/'clips.csv')
    if (len(panel) != 66 or len({r['week'] for r in panel}) != 66 or
            Counter(int(r['pair']) for r in panel) != Counter({i:2 for i in range(1,34)})):
        raise ValueError('Expected 33 distinct pairs from 66 weeks')
    for r in panel:
        r['file'] = audio/Path(r['object']).name
        if r['file'].stat().st_size != int(r['bytes']):
            raise ValueError(r['object'])
        verify(r['file'], r['sha256'])
    spec = spec_from_file_location('lander', HERE.parent/'adeon/lander.py')
    lander = module_from_spec(spec)
    # Numba caches import the module by name on a second run.
    import sys
    sys.modules[spec.name] = lander
    spec.loader.exec_module(lander)
    return lander, panel


def calibration(lander, station):
    r, = [r for r in rows(HERE.parent/'whale-minutes/recorders.csv') if r['recorder']==station]
    corner = int(r['corner'])-1
    ends = [j for j in [1,2,3] if j != corner]+[0]
    arms = np.array([float(r[s])/100 for s in ('x_cm','y_cm','up_cm')])
    return {'T': (lander.VERT[ends]-lander.VERT[corner])/arms[:,None]}


class Peaks(NamedTuple):
    t: np.ndarray  # samples relative to start of central 120 s
    u: np.ndarray  # array direction
    db: np.ndarray
    noise: float

    def subset(self, i):
        return Peaks(self.t[i], self.u[i], self.db[i], self.noise)


def reference(db, tables, row):
    data=db.execute("""
        SELECT second::DOUBLE, x::DOUBLE, y::DOUBLE, up::DOUBLE
        FROM read_parquet(?)
        WHERE recording=? AND whale>=0 AND NOT echo
        ORDER BY second
    """,[str(tables/(row['recorder']+'.parquet')),row['recording']]).fetchall()
    fields = np.array(data)
    t = np.rint(fields[:,0]*FS).astype(int)-int(row['start'])*FS
    keep = (t>=0) & (t<DURATION*FS)
    u = fields[keep,1:]
    u /= np.linalg.norm(u,axis=1)[:,None]
    if keep.sum()!=int(row['marks']) or not np.all(np.isfinite(u)):
        raise ValueError('Check the assigned mark inventory')
    return Peaks(t[keep],u,np.full(len(u), np.nan),np.nan)


def read(row):
    with sf.SoundFile(row['file']) as f:
        if f.samplerate!=FS or f.channels!=4:
            raise ValueError(row['file'].name)
        f.seek((int(row['start'])-PAD)*FS)
        n = (DURATION+2*PAD)*FS
        wave = f.read(n,dtype='float32').T
    if wave.shape != (4,n) or not np.isfinite(wave).all():
        raise ValueError('Invalid clip')
    return wave


def detect(lander, cal, wave):
    d, noise = lander.detect(wave)
    d, u = lander.directions(lander.usable(d).astype('f4'),cal,11.8)
    valid = d[:,8]<4.6
    t = np.rint(d[valid,0].astype(float)*FS).astype(int)-PAD*FS
    floor = float(np.median(noise[PAD:PAD+DURATION]))
    if not 0 < floor < np.inf or np.any(np.diff(t)<128):
        raise ValueError('Check background or peak separation')
    peaks = Peaks(t,u[valid],d[valid,1].astype(float),floor)
    return peaks.subset((t>=0)&(t<DURATION*FS))


def envelope(t, offset=0):
    mask=np.zeros(FS*(DURATION+2*PAD))
    step=np.arange(-64,129)
    distance=np.maximum(0,np.maximum(-32-step,step-96))
    gate=(1+np.cos(np.pi*distance/32))/2
    for centre in t+PAD*FS+offset:
        ix=centre+step
        mask[ix]=np.maximum(mask[ix],gate)
    return mask


def combine(host, pieces, q, r, c):
    # Keep the double-precision temporaries small during repeated redetections.
    wave = np.empty_like(host,dtype='f4')
    for i in range(0,host.shape[1],FS):
        s = slice(i,i+FS)
        wave[:,s] = (host[:,s].astype(float)+(q*r*c)*pieces[:,s])/(1+q*B)
    if not np.isfinite(wave).all() or np.any(np.abs(wave)>1):
        raise ValueError('Invalid signal, would clip')
    return wave


def match(x, y, tolerance=16):
    """Indices into x and y. Nearest time first, ties earlier, then angle."""
    if not len(x.t) or not len(y.t):
        empty = np.empty(0,dtype=int)
        return empty, empty
    right = np.clip(np.searchsorted(y.t,x.t),0,len(y.t)-1)
    left = np.maximum(0,right-1)
    j = np.where(abs(y.t[left]-x.t)<=abs(y.t[right]-x.t),left,right)
    i = np.flatnonzero((abs(x.t-y.t[j])<=tolerance) & ((x.u*y.u[j]).sum(1)>=COS))
    if len(np.unique(j[i]))!=len(i):
        raise ValueError('A peak was reused')
    return i,j[i]

"""Spectral selection checks on one seven-position event. Descriptive ranks."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import runpy

import numpy as np


source = Path(__file__).with_name('seven_repetition.py')
if not __debug__ or source.is_symlink() or sha256(source.read_bytes()).hexdigest() != 'b1978dd1fb93065d4194762ba378e301a8435ae24cb01dc3843f85692199a378':
    raise ValueError('Check reader version')
api = runpy.run_path(str(source))
I, R, EPS, metrics = (api[k] for k in ('INDEX', 'SORTS', 'EPS', 'metrics'))
SIX = np.array(list(permutations(range(6))))
GRID = range(-24, 25)


def raw(audio, times, offset, d=0, l=0):
    return api['clips'](audio, times, offset, d, l)[:, :, :240]


def vectors(z, variant='full'):
    window = 1 if variant == 'box' else np.hanning(240)
    if variant == 'demean':
        z = z - z.mean(axis=2, keepdims=True)
    size = 240 if variant == 'short' else 256
    hz = np.fft.rfftfreq(size, 1/60000)
    # Same closed 2-16 kHz band on both frequency grids.
    cut = (hz >= 2000) & (hz <= 16000)
    assert cut.sum() == (57 if size == 240 else 60)
    p = np.log(abs(np.fft.rfft(z * window, n=size)[..., cut])**2)
    if variant == 'low':
        p = p[:, :, :30]
    if variant == 'high':
        p = p[:, :, 30:]
    if variant == 'frequency':
        x = np.arange(60) - 29.5
        p = ((p @ x) / (x @ x))[..., None] * x
    if variant in ('bands', 'residual'):
        bands = np.repeat(p.reshape(4, 7, 6, 10).mean(axis=-1), 10, axis=-1)
        p = bands if variant == 'bands' else p - bands
    if variant in ('center', 'trend'):
        p = p - p.mean(axis=1, keepdims=True)
        if variant == 'trend':
            x = I - 3
            p -= x[:, None] * ((p * x[:, None]).sum(axis=1) / (x @ x))[:, None, :]
    p -= p.mean(axis=-1, keepdims=True)
    p /= np.linalg.norm(p, axis=-1, keepdims=True)
    assert np.isfinite(p).all()
    return p


def matrix(v):
    return v[:2].mean(axis=0) @ v[2:].mean(axis=0).T


def examine(v):
    m = matrix(v)
    links = [v[i] @ v[j].T for i,j in api['PAIR']]
    assert np.allclose(m, np.mean(links[2:], axis=0), atol=EPS, rtol=0)
    print('rank, diagonal gain, correct in optimum, mutual')
    for (i,j), b in zip(api['PAIR'], links):
        print(api['LABELS'][i], api['LABELS'][j], metrics(b))
    print('same, opposite, combined', metrics(np.mean(links[2:4], axis=0)),
          metrics(np.mean(links[4:], axis=0)), metrics(m))
    gain = m.diagonal() - m.mean(axis=1) - m.mean(axis=0) + m.mean()
    assert abs(gain.mean() - api['advantage'](m)) < EPS
    print('centered contributions', (gain/7).round(8).tolist())
    print('optimal order', (1 + R[m[I,R].sum(axis=1).argmax()]).tolist())
    margins = [(int(i+1), int(j+1), round(float((m[i,i]+m[j,j]-m[i,j]-m[j,i])/7), 8))
               for i,j in combinations(I, 2)]
    print('transpositions', margins)
    # A single nontrivial cycle on any subset, fixing the other positions.
    for size in range(2, 8):
        margins = []
        for subset in combinations(I, size):
            for tail in permutations(subset[1:]):
                x = np.array((subset[0],) + tail)
                margins.append((m[x,x] - m[x,np.roll(x,-1)]).sum()/7)
        print('cycle length, count, ties or better, smallest margin', size,
              len(margins), sum(t<=EPS for t in margins), round(float(min(margins)), 8))
    print('rotation margins', [round(float((m.diagonal()-m[I,(I+k)%7]).mean()), 8)
                                for k in range(1,7)])
    for i in I:
        x = I[I!=i]
        scores = m[x,x[SIX]].mean(axis=1)
        print('omit', i+1, 'rank', np.count_nonzero(scores>=scores[0]-EPS),
              'gain', round(float(scores[0]-scores.mean()), 8))


def ranks(m):
    scores = m[I,R].mean(axis=-1)
    return len(R) - np.searchsorted(np.sort(scores), scores-EPS)


def survey(audio, times, d, l):
    bank = np.stack([vectors(raw(audio, times, x, d, l)) for x in GRID])
    early = bank[:, :2].mean(axis=1)
    late = bank[:, 2:].mean(axis=1)
    # No signal samples of a given recorder in common, even off diagonal.
    gap = times[2:,None,:] - times[:2,:,None] + (l-d)
    matches = {}
    print('sample shifts', d, l)
    for i, j in product(range(len(GRID)), repeat=2):
        a,b = GRID[i],GRID[j]
        m = early[i] @ late[j].T
        shared = int(np.maximum(0,240-abs(gap+60*(b-a))).sum())
        matches[a,b] = ranks(m), shared
        if a==b==3:
            assert metrics(m)[0]==matches[a,b][0][0]
            print('nominal', metrics(m))
    if not d and not l:
        print('common grid rank from -24 to 24', [int(matches[k,k][0][0]) for k in GRID])
        print('overlap D L samples', [(a,b,n) for (a,b),(_,n) in matches.items() if n])
    for name in ('common', 'all', 'disjoint'):
        fields = {k:u for k,(u,s) in matches.items()
                  if name=='all' or (name=='common' and k[0]==k[1]) or (name=='disjoint' and s==0)}
        top = np.min(list(fields.values()), axis=0)
        ref = matches[3,3][0][0]
        print(name, len(fields), 'grid points <=10 <=50',
              *[sum(int(u[0]<=r) for u in fields.values()) for r in (10,50)])
        print('best observed rank', top[0], 'first five windows',
              [key for key,v in fields.items() if v[0]==top[0]][:5])
        print('assignments with minimum rank <=1 <=2 <=10 <=50 <=nominal',
              *[np.count_nonzero(top<=r) for r in (1,2,10,50,ref)])


def main():
    parser = ArgumentParser()
    parser.add_argument('data', type=Path)
    parser.add_argument('--decoder', type=Path, required=True)
    opt = parser.parse_args()
    audio,times = api['access'](opt.data, opt.decoder)
    def clipped(z):
        return (z==-32768) | (z==32767)
    print('full scale indices at -1 ms', np.argwhere(clipped(raw(audio,times,-1))).tolist())
    print('full scale indices at +3 ms', np.argwhere(clipped(raw(audio,times,3))).tolist())
    examine(vectors(raw(audio,times,3)))
    for offset in (3,-21):
        z = raw(audio,times,offset)
        for version in ('full','demean','box','short','low','high','center',
                        'frequency','bands','residual','trend'):
            print(offset, version, metrics(matrix(vectors(z,version))))
    for d,l in [(0,0), *product((-1,1), repeat=2)]:
        survey(audio,times,d,l)


if __name__ == '__main__':
    main()

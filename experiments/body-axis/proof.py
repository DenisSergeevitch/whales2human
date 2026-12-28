"""Reconstruct the original splines in Decimal, then sweep by dot product."""
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from scipy.io import loadmat

OLD = Path(__file__).resolve().parents[1] / 'attached-source'


def marks(root):
    audit = run_path(str(OLD/'audit.py'))
    clocks = audit['pin'](root)
    pairs, focus = audit['parse'](root)
    pressures = audit['pressure'](root,pairs)
    direct = (OLD/'direct.json').read_bytes()
    assert sha256(direct).hexdigest() == '891cb893c7cff4f60558b423c878905ee9be42e07a773dddc499324bd28020ed'
    fit = json.loads(direct)
    step = fit['step']
    start = min((z+rate*seq[0][0])//step for (z,rate),seq in zip(clocks,pressures))
    tracks = [[],[]]
    for x,za,zb in fit['controls_um']:
        for side,(u,z) in enumerate(((-x,za),(x,zb))):
            tracks[side].append((D(u)/10**6,D(z)/10**6))
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['head','pitch'])
    for line,a,c in pairs:
        if line not in focus:
            continue
        b = clocks[1][0]+clocks[1][1]*c
        left,right = [audit['de_boor'](track,t/step-start) for track,t in zip(tracks,(a,b))]
        x,z = audit['sub'](right,left)
        j = round(a/100)
        assert j >= 0
        yield line,float(x),float(z),float(5+D('1.5')*(b-a)),mat['head'][j,0],mat['pitch'][j,0]


def check(root):
    series,x,z,target,h,p = np.array(list(marks(root))).T
    assert len(x)==70 and len(set(series))==16
    assert np.isfinite([x,z,target,h,p]).all()
    fixed = np.abs(np.hypot(x-5,z)-target)
    assert max(fixed)<=1.605
    print('fixed worst',max(fixed))
    rotations = np.arange(3600)*np.pi/1800
    horizontal = x*np.cos(p)*np.cos(rotations[:,None]+h)
    for sign in (-1,1):
        sq = x*x+z*z+25-10*(horizontal+sign*z*np.sin(p))
        error = np.abs(np.sqrt(sq)-target)
        print('sign removed_series_ordinal retained minimax_m max_inside')
        for n,omit in enumerate([None]+sorted(set(series))):
            block = error if omit is None else error[:,series!=omit]
            print(sign,n,block.shape[1],f'{block.max(axis=1).min():.9f}',
                  (block<=1.605).sum(axis=1).max())


if __name__ == '__main__':
    check(Path(sys.argv[1]))

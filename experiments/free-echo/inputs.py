"""Pressure and matched arrival selection from T-3360, commit 92cb69951fc088ea991bb4534062347965cea1da."""
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import raw, sample, S

D = 2*S*10**6    # units in a millisecond. All increments and errors exact.
DIGESTS = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
           '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


class Config(NamedTuple):
    C: int = 1500
    U: int = 10
    V: int = 10
    w: int = 1000       # ms
    error: int = 1000   # mm
    mu: int = 500       # microseconds
    ppm: int = 100
    control: int = 0


BASE = Config()
LOOSE = Config(1450, 20, 20, 11270, 5000, 1000, 200)


def read_depth(directory):
    out = []
    for tag, check in zip('ab', DIGESTS):
        path = Path(directory)/'S06'/f'sw15_090{tag}prh10.mat'
        assert sha256(path.read_bytes()).hexdigest() == check
        src = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
        p = src['p']
        assert src['fs'] == 10 and p.ndim == 1 and np.isfinite(p).all()
        out.append(p)
    return out


def z(p, t, end, cfg):
    i, j = [(t+s*cfg.w*S)//(100*S) for s in (-1, 1)]
    assert 30 < i <= j < min(10*end, len(p))
    a, b = max(0., float(p[i:j+1].max())).as_integer_ratio()
    return cfg.control*1000 or (a*1000+b-1)//b + cfg.error + 101*cfg.V


def points(series, depths, cfg):
    return [((line, k), x, y, z(depths[0], x, 36851, cfg),
             z(depths[1], y, 32423, cfg))
            for line, clicks in series.items() for k, (x, y) in enumerate(clicks, 1)]

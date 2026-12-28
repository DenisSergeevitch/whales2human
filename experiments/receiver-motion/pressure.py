"""Pressure and matched arrival selection from T-3360, commit 92cb69951fc088ea991bb4534062347965cea1da."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import S

D = 2*S*10**6    # units in a millisecond. All increments and errors exact.
DIGESTS = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
           '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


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

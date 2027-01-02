"""Known arrival controls. Only use generated audio for distribution."""
from pathlib import Path
import argparse
import math
import numpy as np
import soundfile as sf
from gate import FS

ARMS = ['internal','different_index','echo','off_grid','weak','noisy',
        'missing','repeat','different','lone']
T = (6000,6060)


def make(i,arm):
    if arm not in ARMS:
        raise ValueError(arm)
    rng = np.random.default_rng(10620+i)
    def pulse():
        h = rng.normal(size=61)*np.hanning(61)
        return .35*h/abs(h).max()
    h = pulse()
    p = (162,195,247,314,391,455)[i%6]
    k = max(6,math.ceil(1080/p)+1)
    raw = rng.normal(0,.015 if arm=='noisy' else .0015,(2,24000))
    g = pulse()
    delays = []
    for side,(x,t) in enumerate(zip(raw,T)):
        def add(d,shape,gain):
            x[t+d-30:t+d+31] += gain*shape
        n = k+int(side==1 and arm=='different_index')
        d = n*p+(round(.38*p) if arm=='off_grid' else 0)
        delays.append(d)
        if arm in ('internal','different_index','missing'):
            for j in range(n+1+2*int(arm=='missing')):
                if arm=='missing' and j in (n-1,n-2):
                    continue
                add(j*p,h,.78**j)
        else:
            for j in range(3):
                add(j*p,h,.78**j)
            if arm=='different':
                add(d,g,.30)
            elif arm=='lone':
                add(d,h,-.30)
            else:
                gain = .03 if arm=='weak' else .30
                for j in range(3):
                    add(d+j*p,h,-gain*.78**j)
    return raw,delays,p


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind',choices=ARMS)
    parser.add_argument('folder',type=Path)
    opt = parser.parse_args()
    opt.folder.mkdir()
    raw,_,_ = make(1,opt.kind)
    for letter,x in zip('AB',raw):
        sf.write(opt.folder/(letter+'.wav'),x,FS,subtype='PCM_24')

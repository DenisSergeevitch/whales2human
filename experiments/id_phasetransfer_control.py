"""Audit native repeated contexts, clipping and query-channel reversal."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import id_phasetransfer as p

p.root = Path(sys.argv[1])
p.m['verify'](p.root)
rows = p.m['load_rows'](p.root/p.m['S19A_NAME'])
p.m['clusters'](rows)
p.joined = p.m['join_clips'](rows)
p.clock = np.concatenate([r['t'] for r in rows])
selected = p.components()
excluded = p.duplicates(selected)
selected = [(i,r) for i,r in selected if i not in excluded]
wave = {}
blocks = defaultdict(list)
w = 1200
clipped,similar = set(),set()
for i,r in selected:
    path = p.root/'S07'/f'{i}.wav'
    assert sf.info(path).subtype=='PCM_16'
    x = p.crop(i)
    if np.max(abs(x))>=.999:
        clipped.add(i)
    if abs(np.corrcoef(x.T)[0,1])>=.99:
        similar.add(i)
    wave[i] = np.rint(x*32768).astype(np.int16)
    for c in (0,1):
        a = wave[i][:,c].astype(np.int64)
        for k in range(0,len(a)-w+1,w):
            b = a[k:k+w]
            if np.ptp(b):
                blocks[b@b].append((i,c,k))

keys = np.array(sorted(blocks))
padded = np.r_[keys,-1]
pairs = set()
for i,x in wave.items():
    for a in x.T:
        u = a.astype(np.int64)
        accum = np.r_[0,np.cumsum(u*u)]
        e = accum[w:]-accum[:-w]
        for k in np.flatnonzero(padded[np.searchsorted(keys,e)]==e):
            for j,c,h in blocks[e[k]]:
                if i!=j and np.array_equal(a[k:k+w],wave[j][h:h+w,c]):
                    pairs.add(tuple(sorted((i,j))))

repeat = {i for pair in pairs for i in pair}
print('native pairs',sorted(pairs),'linked clips',len(repeat))
print('clipped high_r both',len(clipped),len(similar),len(clipped&similar))
print('method crops queries linked top issued agree maskable masked_issue unlinked outside',
      'matched_agree rates(agreement recovery masked outside) pooled then equal crop')
for reverse in (False,True):
    data = [v for i,r in selected if i not in repeat for v in p.process(i,r,reverse)[1]]
    for clean in (False,True):
        skip = (clipped|similar) if clean else set()
        group = [r for r in data if r['clip'] not in skip]
        linked = [r for r in group if r['target']!='']
        print('reverse clean retained_contexts linked_contexts linked_clusters',reverse,clean,
              len(set(wave)-repeat-skip),len({r['clip'] for r in linked}),
              len({r['cluster'] for r in linked}))
        p.report('panel',group)

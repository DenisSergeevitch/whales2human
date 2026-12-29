"""Full rescans on post-score exceptions. Never export event times."""
import csv
from pathlib import Path
import runpy
import sys
import tempfile
import numpy as np

here = Path(__file__).parent
m = runpy.run_path(str(here/'id_clockseven.py'))
old,api,pairs = m['transfer']['load'](Path(sys.argv[1]))
with (here/'id-clockseven.csv').open() as f:
    primary = {(int(r['pair']),r['arm']):r for r in csv.DictReader(f) if r['method']=='union'}
with tempfile.TemporaryDirectory() as tmp:
    binaries = m['build'](tmp)
    for i in [11,31,20]:
        x,y,_,_ = pairs[i]
        for name,z,_ in m['variants'](old,api,i,x,y):
            if name not in (['rival'] if i!=20 else ['first','last','interior']):
                continue
            hits = set()
            for width,exe in binaries.items():
                hits.update(m['full'](old,exe,x,z,width))
            n,edge,veto = m['vote'](hits,x,z)
            r = primary[i,name]
            assert (len(hits),n,int(veto))==tuple(int(r[k]) for k in ('origins','minutes','veto'))
            lags = [api.plant(old,x,y,s+i)[0] for s in ([364100,364200] if i!=20 else [364100])]
            def support(h,receiver,d):
                return len(api.separated(int(x[a]//60) for a,b in h if abs(x[a]-receiver[b]-d)<=2))
            print(i,name,'near each lag',[support(hits,z,d) for d in lags],
                  'winner',[bool(abs(edge-d)<=2) for d in lags])
            if i==20:
                stripped = np.setdiff1d(z,y)
                clean = set()
                for width,exe in binaries.items():
                    clean.update(m['scan'](exe,old.windows(x,width),stripped))
                print('no receiving background, forward only',support(clean,stripped,lags[0]))

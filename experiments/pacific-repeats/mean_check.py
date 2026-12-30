"""Post-review comparison. Known mean estimates and reviewer intervals.
Use the same date resampling and seed as forecast.py for the mean gains.
"""
import numpy as np
from pathlib import Path
import sys
from collections import Counter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import forecast as f
days,_=f.clock.load()
for mode in ('main','single'):
    selected={}
    for d,rows in sorted(days.items()):
        result=f.evaluate(f.timeline(d,rows,mode,Counter()),mode,Counter())
        if result:
            selected[d]=float(result[-1][1])
    v=np.array(list(selected.values()))
    draws=np.random.default_rng(4403).choice(v,(10000,len(v)),replace=True)
    print(mode,len(v),float(v.mean()),np.percentile(draws.mean(1),[2.5,97.5]))
    print('dates per year',list(Counter(d[:4] for d in selected).values()))

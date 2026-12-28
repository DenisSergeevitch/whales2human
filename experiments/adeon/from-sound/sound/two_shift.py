"""after the first score: how far AMAR384 stands from AMAR705 by the fit of two.py (one turn, one shift), dates drawn again. two-whales-1 has our upright of AMAR384, twtheir-whales-1 that of open #2968. usage: two_shift.py whales.csv ... (written by two.py compare)"""
import sys,os; import numpy as np,pandas as pd
from two import fit
LAT,LON=(29.2506,29.25115),(-78.351067,-78.3504); print(f'archive, places of the two landers: {np.hypot((LAT[0]-LAT[1])*110850,(LON[0]-LON[1])*111320*np.cos(np.radians(29.25))):.0f} m apart')
D=lambda w:float(np.hypot(*fit(w)[1][1:3])); rng=np.random.default_rng(3)
for f in sys.argv[1:]:
    for name,w in (('28 October to 16 November',pd.read_csv(f)),('to 4 November',pd.read_csv(f).query('day<20191105'))):
        g=[x for _,x in w.groupby('day')]; B=[D(pd.concat([g[i] for i in rng.integers(0,len(g),len(g))])) for _ in range(500)]
        print(f'{os.path.basename(f)}, {name}: {len(w)} whales on {len(g)} days; shift {D(w):.0f} m, 95% {np.percentile(B,2.5):.0f} to {np.percentile(B,97.5):.0f}')

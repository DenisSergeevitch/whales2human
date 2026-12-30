"""Reproduce the two exploratory readings on the old Steer panel."""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import floor
from floor import t, steer
floor.CAL, floor.TEST, floor.SHIFTS = steer.CAL, steer.TEST, steer.SHIFTS
t.CAL, t.TEST, t.SHIFTS = steer.CAL, steer.TEST, steer.SHIFTS

if __name__=="__main__":
    assert len(set(t.GROUP))==2155
    with Pool(1) as pool:
        cal = floor.panel(pool, floor.CAL,1000)
        data = floor.panel(pool, floor.TEST,1000)
    cuts=np.sort(cal.max(axis=1),axis=0)
    g,h,l=cuts[3919,0],cuts[3799,3],cuts[799,3]
    for q in (h,l,np.clip(data[...,4]/2,l,h)):
        y = np.where((data[...,0]>g) & (data[...,2]>q), data[...,1], -1)
        for f,name in enumerate(('W2','P5')):
            z=y[1000:3000,2+2*f:4+2*f]
            correct=(z==np.array([2*f,2*f+1])).all(axis=1)
            omit=y[:,18+6*f:24+6*f]>=0
            print(name, f"{100*correct.mean():.2f}",f"{100*omit.mean():.2f}",correct.sum(),omit.sum())

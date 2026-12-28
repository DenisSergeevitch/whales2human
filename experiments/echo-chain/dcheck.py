"""Independent circular cost replay. No parent-pass filter."""
from itertools import product
from pathlib import Path
from runpy import run_path
from unittest.mock import patch
import csv
import numpy as np

HERE = Path(__file__).resolve().parent
WIDTH = 24000000
RADIUS = 250000
GRID = np.arange(-2000000,2000001,10000,dtype=np.int64)
OFFSETS = np.arange(100,dtype=np.int64)*240000


def costs(groups,shifts):
    x,y = groups
    base = np.sort((np.subtract.outer(x,y)%WIDTH).ravel())
    d = np.concatenate((base-WIDTH,base,base+WIDTH))
    prefix = np.r_[0,np.cumsum(d)]
    s = shifts%WIDTH
    lo = d.searchsorted(s-RADIUS)
    mid = d.searchsorted(s)
    hi = d.searchsorted(s+RADIUS)
    left = (mid-lo)*(RADIUS-s)+prefix[mid]-prefix[lo]
    right = (hi-mid)*(RADIUS+s)-prefix[hi]+prefix[mid]
    return left+right


def direct(groups,shift):
    return sum(max(0,RADIUS-min((a-b-shift)%WIDTH,(b+shift-a)%WIDTH))
               for a in groups[0] for b in groups[1])


def test(paths):
    def window(start):
        return [[t-start for t in paths.get(k,{}) if start<=t<start+WIDTH] for k in (0,1)]
    early = window(3000000)
    if min(map(len,early))<6:
        return None
    curve = costs(early,GRID)
    minima = GRID[curve==curve.min()]
    shift = int(minima[(len(minima)-1)//2])
    assert direct(early,shift)==curve.min()
    late = window(33000000)
    if min(map(len,late))<6:
        return None
    def warn(origin):
        values = costs(late,OFFSETS+origin)
        assert values[0]==direct(late,origin)
        return int(np.count_nonzero(values<=values[0])<=5)
    return warn(shift),warn(0)


def replay():
    m = run_path(str(HERE/"rate.py"))
    for name,rng in (("original",m["Random"]),("wide",m["Wide"])):
        with patch.object(m["simulate"],"Random",rng):
            for cell in product(("exclusive","two"),(.05,.35),(0,2)):
                rows = [test(m["simulate"].scene(seed,*cell)[0][0]) for seed in range(102256,102384)]
                scored = [r for r in rows if r is not None]
                counts = [r or (0,0) for r in rows]
                flags,zero = map(sum,zip(*counts))
                worst = min if cell[0]=="exclusive" else max
                omitted = worst(flags-a for a,b in counts)
                yield [name,*cell,len(rows),len(scored),flags,zero,scored.count((1,0)),
                       scored.count((0,1)),omitted,f"{omitted/127:.6f}"]


if __name__=="__main__":
    fixture = ([0,1,WIDTH-1,RADIUS],[0,WIDTH-RADIUS])
    shifts = np.array([-1,0,1,RADIUS,WIDTH-1,WIDTH+1])
    assert list(costs(fixture,shifts))==[direct(fixture,int(s)) for s in shifts]
    rows = list(replay())
    with (HERE/"dcheck.csv").open("w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow("intervals regime miss speed n eligible flags zero added removed worst_n worst_rate".split())
        writer.writerows(rows)

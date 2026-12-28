"""Simulate the pairwise #2986 copy screen on the frozen injected streams."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import lag
from lagplant import plants


def reject(a,b):
    # Reimplement @abarsegov's experiments/adeon/neighbours.py copy_share
    edges = np.arange(-2.6,2.604,.004)
    x,y = (np.asarray(z)/1e6 for z in (a,b))
    for start in np.arange(max(x[0],y[0]),min(x[-1],y[-1]),60.):
        for target,other in ((x,y),(y,x)):
            u = target[(target>=start)&(target<start+60)]
            v = other[(other>=start-3)&(other<start+63)]
            if min(len(u),len(v))<20:
                continue
            d = v[:,None]-u
            counts = np.histogram(d[np.abs(d)<2.6],edges)[0]
            if 4*max(counts[:-1]+counts[1:])>=len(u):
                return True
    return False


def main(directory):
    stats = defaultdict(Counter)
    for g,kind,a,b in lag.panels(directory):
        if kind=='context' or lag.test(a,b) is None:
            continue
        for arm,c in [('observed',b),*plants(a,b)]:
            removed = reject(a,c)
            start,stop = max(a[0],c[0]),min(a[-1],c[-1])
            trial = lag.test(*[[x for x in z if start<=x<=stop] for z in (a,c)])
            flagged = bool(trial and trial['flag'])
            stats['development' if g=='2022' else 'spent',arm].update(
                pairs=1,screened=int(removed),flags=int(flagged),
                remaining_flags=int(flagged and not removed))
    with (HERE/'lagscreen.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['panel','arm','pairs','screened','flags','remaining_flags'])
        for key,row in stats.items():
            writer.writerow([*key,*row.values()])


if __name__ == '__main__':
    main(Path(sys.argv[1]))

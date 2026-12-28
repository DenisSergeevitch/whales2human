"""Re-evaluate the necessary screen under the repository posture repair."""
from pathlib import Path
import csv
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))
sensor = runpy.run_path(str(HERE.parents[1]/'tools/s06.py'))


def run(root):
    r,target,_,_,labels = axis['load'](root)
    sample,positive = axis['M']['selected'](root)
    ticks = np.array([round(a[0]/100) for a,b in sample.marks if a[1] in positive])
    m = sensor['loadmat'](root/'sw15_090aprh10.mat', repair=['posture'],
                          variable_names=['head','pitch'], squeeze_me=True)
    windows = sensor['stays']('sw15_090a')
    for shift in (0,-10,10):
        k = ticks+shift
        count = sum(np.count_nonzero((k>=10*a)&(k<10*b)) for a,b,_ in windows)
        assert k.min()>=0 and count<=70
        for sign in (-1,1):
            e = axis['errors'](r,target,m['head'][k],m['pitch'][k],sign)
            assert np.isfinite(e).all()
            omitted = [e[:,labels!=i].max(axis=1).min() for i in sorted(set(labels))]
            yield [shift/10,sign,count,f'{e.max(axis=1).min():.6f}',
                   (e<=1.605).sum(axis=1).max(),f'{min(omitted):.6f}',f'{max(omitted):.6f}']


if __name__ == '__main__':
    rows = list(run(Path(sys.argv[1])))
    with (HERE/'repair.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('shift_s sign repaired best_max_m max_inside omission_low_m omission_high_m'.split())
        out.writerows(rows)

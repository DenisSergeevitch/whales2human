"""Resolve conflicting device votes on the original late windows."""
from pathlib import Path
from runpy import run_path
import sys
import numpy as np


def main(clicks,folder,helper):
    rows = []
    print('date conflicts A_larger A_larger_correct B_larger B_larger_correct ties always_A_correct always_B_correct margin_correct')
    for day,z in run_path(str(helper))['panels'](clicks,folder):
        a,b = z[:,0]
        conflict = (a*b)<0
        a,b = a[conflict],b[conflict]
        left,right = abs(a)>abs(b),abs(b)>abs(a)
        ties = (~(left|right)).sum()
        aw,bw = (left & (a>0)).sum(),(right & (b>0)).sum()
        credit = aw+bw+.5*ties
        assert credit==((a+b)>0).sum()+.5*((a+b)==0).sum()
        row = [len(a),left.sum(),aw,right.sum(),bw,ties,(a>0).sum(),(b>0).sum(),credit]
        print(day,*row)
        rows.append(row)
    x = np.asarray(rows)
    print('pooled',*x.sum(axis=0))
    rates = x[:,-3:]/x[:,:1]
    print('equal date always A, always B, larger',*rates.mean(axis=0))
    gains = rates[:,2:]-rates[:,:2]
    omit = (gains.sum(axis=0)-gains)/(len(gains)-1)
    print('omit gains over A and B, minimum',*omit.min(axis=0),'maximum',*omit.max(axis=0))


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:3]),Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('joint.py'))

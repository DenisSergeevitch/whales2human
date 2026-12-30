"""Direct replay of the support witnesses and an integer millisecond check."""
from argparse import ArgumentParser
from fractions import Fraction
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from capacity import verify, summary, MODES
from history import measure, nearest, jobs, raw


def rounded(task,target,starts):
    previous = -1.
    for s in starts:
        ms = ceil(Fraction(s)*1000)
        while task.edges(ms/1000)[0]<previous:
            ms+=1
        a = ms/1000
        if not task.clean(a) or not nearest(target,measure(task,a),True):
            return False
        previous = task.edges(a)[1]
    return True


def replay(tables,study,path):
    rows = {(int(r['line']),int(r['slot'])):r for r in raw.records(path)}
    totals = dict.fromkeys(MODES,0)
    reached,failed = [],[]
    for task,targets in jobs(tables,study):
        exact,ms = [],[]
        for x in targets:
            if x.Y is None:
                continue
            entry = rows.pop((task.line,x.slot))
            for k in MODES:
                saved = [float.fromhex(s) for s in entry[k].split()]
                verify(task,x,saved,k)
                totals[k]+=len(saved)
                if k=='full':
                    exact.append(len(saved)==3)
                    ms.append(len(saved)==3 and rounded(task,x,saved))
        if exact and all(exact):
            (reached if all(ms) else failed).append(task.line)
    if rows:
        raise ValueError('Unknown directions')
    print('directly verified full / past / clear',*totals.values())
    print('full starts with millisecond witnesses',len(reached),'failed rounding',sorted(failed))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    p.add_argument('study',type=Path)
    a=p.parse_args()
    summary(HERE/'packed.csv')
    replay(a.tables,a.study,HERE/'packed.csv')

"""Fresh synthetic controls for a competing-delay veto."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import tie
from tiefoil import train, P


def trials(i):
    a,end,lag,slope,arms = tie.streams(i)
    for arm,(b,early) in arms.items():
        yield arm,a,b,end,early,None if arm=='foil' else (lag,slope)
    for seconds,p,j in [(101,P,0),(96,P,0)]+[(101,p,j) for p in (P,P+400) for j in (500,5000)]:
        end = seconds*1000000
        a,b = [train(81400+2*i+side,q,j,end) for side,q in enumerate((P,p))]
        label = f'{seconds}-{p}-{j}'
        yield 'clock-'+label,a,[t*tie.S for t in b],end,[2*t<end for t in b],None
        if p==P:  # replacing B makes both B periods identical
            yield 'copy-'+label,a,[(t+100000)*tie.S for t in a],end,[2*t<end for t in a],(100,0)


def main():
    stats = defaultdict(Counter)
    for i in range(1000,1024):
        for label,a,b,end,early,truth in trials(i):
            r = tie.evaluate(a,b,end,early)['new']
            ok = keep = False
            if r['flag']:
                first = [t for t in a if 2*t<end]
                second = [t for t,e in zip(b,early) if e]
                rival = tie.fit(first,second,end,exclude=r['lag'])['new'][0]
                keep = 10*rival < 9*r['train_hits']
                if truth:
                    d = (r['lag']-truth[0])*tie.MS
                    ok = max(abs(d),abs(d+(r['slope']-truth[1])*end))<=tie.TOL
            stats[label].update(n=1,flags=int(r['flag']),correct=int(ok),
                                kept=int(keep),kept_correct=int(ok and keep))
    with (HERE/'tiealias.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['arm','n','flags','correct','kept','kept_correct'])
        for label,c in stats.items():
            out.writerow([label,*c.values()])


if __name__ == '__main__':
    main()

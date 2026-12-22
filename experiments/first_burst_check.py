"""Read the two figures via the independent #344 reader and rescore."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measured_check import raw, gulf, get


def fast(x, t):
    a,b,c,d = [x[t+3*k] for k in range(4)]
    return abs(d-a)>=6 and (a<b<c<d or a>b>c>d)


def check(folder, log):
    chart = raw(folder/'latte.pdf')
    _, marks = gulf(folder/'swss.pdf')
    expected = {}
    for line in log.read_text().splitlines():
        if line.startswith('case '):
            _,a,m,flag,b,u,v,p,_,_ = line.split()
            expected[a,int(m)] = int(flag),b,int(u),int(v),float(p)
    counts = Counter()
    for m in range(675,929):
        z,r = chart[m*60]
        for a in 'ABC':
            if len(z)<3 or min(z.values())<100:
                continue
            try:
                (n,b),(f,c) = sorted((get(r,a,k),k) for k in 'ABC' if k!=a)
                if f-n<100:
                    continue
                tracks = [{t:chart[m*60+60+t][0][k] for t in range(-90,61,3)}
                          for k in (b,c)]
            except KeyError:
                continue
            if any(fast(x,t) for x in tracks for t in range(-39,-8,3)):
                continue
            u,v = [next((t for t in range(0,52,3) if fast(x,t)),99) for x in tracks]
            left,right = [abs(x[0]-x[-9]) for x in tracks]
            flag = int(m in marks[a])
            p = (left>right)-(left<right)
            got = (flag,b,u,v,p)
            ref = expected.pop((a,m),None)
            if got!=ref:
                raise ValueError((a,m,got,ref))
            if not flag:
                continue
            counts['kept'] += 1
            if any(fast(x,t) for x in tracks for t in range(-90,-68,3)):
                counts['pre-minute'] += 1
            if u==v:
                continue
            counts['resolved'] += 1
            counts['near'] += u<v
            if max(u,v)<99:
                counts['both'] += 1
                counts['near both'] += u<v
            counts['pace'] += .5 if p==0 else (p>0)==(u<v)
            t = min(u,v)
            if t<=30+f/1500:
                continue
            counts['late'] += 1
            x = tracks[int(v<u)]
            step = x[t+3]-x[t]
            while t>-90 and (x[t]-x[t-3])*step>0:
                t -= 3
            crossing = any(fast(g,s) for g in tracks for s in (-6,-3))
            survives = t>30+f/1500 and not crossing
            counts['still late'] += survives
            counts['still near'] += survives and u<v
            print('lookback',a,m,min(u,v),t,crossing,survives)
    assert not expected, sorted(expected)
    print(counts)


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))

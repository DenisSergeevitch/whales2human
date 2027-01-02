"""One point and its image, checked against whole-minute lag bands.

Performed by: @weals-theater with OpenAI Codex.
"""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import route as r

C = 1450
V = F(2)
BAND = 140
DIGEST = '3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb'


def depths(path,rows):
    assert sha256(path.read_bytes()).hexdigest()==DIGEST
    with path.open(encoding='utf-8', newline='') as f:
        d = {row['deployment']:int(row['depth_m'])-10 for row in csv.DictReader(f)}
    # The only extra deployment in these pinned tables is the practice set.
    extra, = {row[-1] for row in rows} - d.keys()
    d[extra] = 685-10
    return [d[row[-1]] for row in rows]


def edges(pts):
    # For each pair, the two endpoint pairs of either direction and
    # the endpoints of intersection with the simultaneous-time diagonal.
    for i,p in enumerate(pts):
        times = r.knots(p,30)
        for j in range(i+1):
            q = pts[j]
            other = r.knots(q,30)
            points = [(t-u,r.line(p,t)-r.line(q,u)) for t in times for u in other]
            lo,hi = max(times[0],other[0]),min(times[-1],other[-1])
            if lo<=hi:
                points.extend((0,r.line(p,t)-r.line(q,t)) for t in (lo,hi))
            yield i,j,points


def clearance(p,H,guard):
    d = [r.line(p,t) for t in r.knots(p,30)]
    return max(0,guard-min(d),max(d)+guard-F(20000*H,C))


def speed_table(pts,H,clock,guard):
    # clock is 1-2a. A threshold of None excludes any speed below c.
    for i,j,tests in edges(pts):
        if i==j and clearance(pts[i],H,guard)>BAND:
            yield i,j,None
            continue
        num,den = 0,1
        for dt,dy in tests:
            z = abs(dy)-2*BAND
            if z<=0:
                continue
            d = 20000*abs(dt) + (clock if dt*dy>0 else -clock)*z
            if d<=z:
                num,den = 1,0
                break
            if z*den>num*d:
                num,den=z,d
        yield i,j,F(num*C,den) if den else None


def rate(v,clock):
    return 20000*v/(C-clock*v)


def band_table(pts,H):
    # Direct-arrival convention only, fixed speed.
    up,down = rate(V,1),rate(V,-1)
    for i,j,tests in edges(pts):
        cost = clearance(pts[i],H,0) if i==j else 0
        for dt,dy in tests:
            cap = (up if dt*dy>0 else down)*abs(dt)
            cost = max(cost,(abs(dy)-cap)/2)
        yield i,j,F(cost)


def witness(pts,H,clock,v,error,guard):
    # Interpolate source depth on the emission clock and recompute
    # direct and reflected arrival timestamps from distances.
    times = sorted({t for p in pts for t in r.knots(p,30)})
    lag = []
    for t in times:
        lower = [r.line(p,t)-error for p in pts if abs(t-p[0])<=30]
        lag.append(F(max(guard,max(lower))))
    for j in range(1,len(times)):
        lag[j] = max(lag[j],lag[j-1]-rate(v,-clock)*(times[j]-times[j-1]))
    for j in range(len(times)-2,-1,-1):
        lag[j] = max(lag[j],lag[j+1]-rate(v,clock)*(times[j+1]-times[j]))
    track = []
    for t,y in zip(times,lag):
        assert guard<=y<=F(20000*H,C)-guard
        assert all(abs(r.line(p,t)-y)<=error for p in pts if abs(t-p[0])<=30)
        z = C*y/20000
        emit = t-F(H,C)+clock*y/20000
        direct = emit+(H-z)/C
        reflected = emit+(H+z)/C
        assert 0<=z<=H and 10000*(reflected-direct)==y
        assert ((1+clock)*direct+(1-clock)*reflected)/2==t
        if track:
            start,prev = track[-1]
            assert emit>start and abs(z-prev)<=v*(emit-start)
        track.append((emit,z))


def boundary(tables,score,ceiling):
    cells = sorted({F(0)} | {c for data in tables for i,j,c in data[-1]
                              if c is not None and c<=ceiling})
    a,b = -1,len(cells)
    while a+1<b:
        mid=(a+b)//2
        if score(cells[mid],False)>0:
            a=mid
        else:
            b=mid
    for name,i in [('predecessor',a),('first erasure',b)]:
        if i<0 or i>=len(cells):
            print(name,'none')
            continue
        limit=cells[i]
        value=score(limit,True)
        assert (value>0)==(i==a)
        print(name,limit,'remainder',f'{float(value):+.9f}')


def speed(rows,depth,clock,guard=0,search=True):
    tables=[]
    for row,H in zip(rows,depth,strict=True):
        pts,w = zip(*[(p,x) for p,x in zip(*row[:2]) if x>0]) if any(
                    x>0 for x in row[1]) else ([],[])
        tables.append((pts,w,H,list(speed_table(pts,H,clock,guard))))

    def score(v,verify):
        values=[]
        for row,(pts,w,H,conditions) in zip(rows,tables):
            gain,mask = r.optimum(*r.graph(pts,conditions,v),w)
            values.append(row[3]-row[4]-gain)
            if verify:
                witness([pts[i] for i in r.bits(mask)],H,clock,v,BAND,guard)
        return r.average(values)

    print('clock fraction',F(1-clock,2),'guard ms',guard//10,
          'common shallow depth',len(set(depth))==1)
    print('at 2 m/s',f'{float(score(V,True)):+.9f}')
    if search:
        print('speed boundary in m/s')
        boundary(tables,score,C)


def error(rows,depth):
    tables=[(row[2],H,list(band_table(row[2],H))) for row,H in zip(rows,depth)]
    def score(e,verify):
        values=[]
        for row,(pts,H,conditions) in zip(rows,tables):
            best,mask = r.ratio(pts,*r.graph(pts,conditions,e))
            values.append(best-row[4])
            if verify:
                witness([pts[i] for i in r.bits(mask)],H,1,V,e,0)
        return r.average(values)

    print('selected only at direct arrivals, bound in tenths of a millisecond')
    for e in [0,BAND]:
        print(e,f'{float(score(e,True)):+.9f}')
    boundary(tables,score,BAND)


if __name__ == '__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('Use python -IB geometry.py path/to/new deployments.csv')
    rows = r.panel(Path(sys.argv[1]))
    depth = depths(Path(sys.argv[2]),rows)
    for clock in (1,0,-1):
        speed(rows,depth,clock)
        speed(rows,depth,clock,10,False)
    speed(rows,[430]*len(rows),1,0,False)
    error(rows,depth)

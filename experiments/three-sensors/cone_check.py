"""Independent numerical audit of the T-4935 case-9 calculation.

This check uses the same inputs, heading fit and measured lags as replay.py.
It uses a separate numerical calculation for the primary cone and time bound.
"""
from pathlib import Path
from decimal import Decimal as D, localcontext
import itertools
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import prepare
from lags import measure

J = D(1)
S = D(10)**8
PI = D("3.1415926535897932384626433832795028841971693993751058209749445923")


def trig(angle):
    x = ((D(str(angle))+540) % 360 - 180)*PI/180
    sine, cosine, term = D(0), D(0), J
    for n in range(108):
        if n % 2:
            sine += term
            term *= -x/(n+1)
        else:
            cosine += term
            term *= x/(n+1)
    return sine, cosine


def dot(a, b):
    return sum(i*j for i, j in zip(a, b, strict=True))


def cross(u, v):
    return [u[j-2]*v[j-1]-u[j-1]*v[j-2] for j in range(3)]


def norm(x):
    return dot(x, x).sqrt()


def matrix(site, yaw=0):
    tilt, bearing = ("18.2", "170") if site["device"] == 384 else ("1.7", "125")
    u, v = trig(tilt)
    a, b = trig(bearing)
    w = [u*b, u*a, v]
    e = [J-w[0]**2, -w[0]*w[1], -w[0]*w[2]]
    e = [x/norm(e) for x in e]
    f = cross(w, e)
    # A positive correction here rotates a world bearing counterclockwise
    # relative to nominal. Therefore the device angle of world x decreases.
    s, c = trig(D(str(site["cal"]["angle"]))-yaw)
    x = [c*a+s*b for a, b in zip(e, f)]
    return [x, cross(w, x), w]


def vertices(mm, pulse):
    # Extreme integer 1/16-sample grid endpoints satisfying all three views.
    x, z, y = [(max(g)-8, min(g)+8) for g in zip(*pulse["best"])]
    def segments(i):
        a, b = i
        assert a <= b
        return [(a, b)] if a == b else list(zip(range(a,b), range(a+1,b+1)))
    cells = 0
    out = set()
    for a, b in itertools.product(segments(x), segments(y)):
        if z[0] > a[1]+b[1] or z[1] < a[0]+b[0]:
            continue
        lo = []
        dims = []
        for pair, sign, length in [(a,-1,mm[0]),(b,1,mm[1])]:
            # Convert sample difference / sample frequency to seconds,
            # multiply by 1450 m/s, divide by baseline in metres.
            low, high = sorted(D(t*sign*1450)*1000/16/16000/length for t in pair)
            lo.append(max(D(0), low, -high))
            dims.append((D(math.floor(low*S))/S, D(math.ceil(high*S))/S))
        if dot(lo,lo)>1:
            continue
        cap = D(math.floor((J-dot(lo,lo)).sqrt()*S)+1)/S
        out.update(itertools.product(*dims, (-cap, cap)))
        cells += 1
    return cells, out


def cone(site, pulse):
    m = matrix(site)
    assert max(abs(float(d)-v) for col, raw in zip(m,site["matrix"])
               for d,v in zip(col,raw)) < 1e-14
    count, pts = vertices(site["mm"], pulse)
    points = [(dot(m[0],z), dot(m[1],z)) for z in pts]
    # If contained in an open semicircle, its mean direction is interior.
    # Use a single angular chart centered on this mean, taking both signs.
    a, b = map(sum, zip(*points))
    center = math.degrees(math.atan2(b,a))
    angles = [center + math.degrees(math.atan2(a*y-b*x, a*x+b*y)) for x,y in points]
    assert max(angles)-min(angles)<180
    lo, hi = 1000*min(angles),1000*max(angles)
    mid = round((lo+hi)/2)
    radius = math.ceil(max(hi-mid, mid-lo))+2
    # Evaluate the two supporting half-spaces with 58-digit arithmetic.
    upper = D(mid+radius)/1000
    lower = D(mid-radius)/1000
    u, v = trig(upper)
    l, k = trig(lower)
    assert min(min(u*x-v*y,k*y-l*x) for x,y in points)>D("1e-30")
    s, c = trig(D(mid)/1000)
    q = min(c*x+s*y for x,y in points)
    assert q > 0
    print("device",site["device"],"cells",count,"center/radius mdeg",mid%360000,radius,
          "Q at rounded center",f"{q:.10f}")
    return D(mid%360000)/1000, D(radius)/1000, q


def apart(a,b):
    d = abs(a-b)%360
    return min(d,360-d)


def ranges(cones):
    # Sine law for unsigned interior angles to the inward baseline.
    def domain(c,i):
        center, radius, _ = c
        a = apart(center, 180*i)
        return max(D(0),a-radius-10), min(D(180),a+radius+10)
    (a,b),(c,d) = [domain(x,i) for i,x in enumerate(cones)]
    assert a+c < 180
    b,d = min(180-c,b), min(180-a,d)
    def sn(k):
        return trig(k)[0]
    denom = max(sn(a+c),sn(min(180,b+d)))
    if a+c <= 90 <= b+d:
        denom = J
    return 250*min(sn(c),sn(d))/denom, 250*min(sn(a),sn(b))/denom


def calculate(row, records):
    cones = [[cone(s,p) for p in r["pulses"]] for s,r in zip(row["sites"],records)]
    output = []
    for sign in [1, -1]:
        receiver = 1 if sign==1 else 0
        radii = ranges([z[receiver] for z in cones])
        estimates = []
        for local,r,record in zip(cones,radii,records):
            p,q = local
            phi = max(D(0),apart(p[0],q[0])-p[1]-q[1])
            # Match the planned whole millidegree rounding of the half-angle
            # before evaluating 1-cos(phi) by the cosine directly.
            conservative_angle = D(math.floor(phi*500))/500
            penalty = 1-trig(conservative_angle)[1]
            source_direction = local[1-receiver][2]
            g = D(max(sign*h for h in record["gaps"]))/16
            meters = (D(1450)/1550)**2 * source_direction * penalty * r
            # Work in seconds and metres. Body offset + receiver motion.
            h = (meters - (g+4+25)*D("1.45") - 20)/(1450+20)
            estimates.append(1000*h)
            print("direction",sign,"phi",phi,"R",f"{r:.8f}","gap ms",g,"H ms",f"{1000*h:.8f}")
        output.append(max(estimates))
    print("Numerical minimum (ms)",f"{min(output):.10f}")
    assert 22.485 < min(output) < 22.486


if __name__ == "__main__":
    roster, _ = prepare(*sys.argv[1:])
    with localcontext() as ctx:
        ctx.prec = 58
        row = roster[9]
        calculate(row, measure(row, sys.argv[3]))

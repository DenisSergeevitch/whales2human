"""Two interior receivers, nominal geometry only. All distances in 1/60 sample."""
from math import floor, hypot, isqrt, sqrt
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Enable assertions")
L = 4*9766
R = 10*L
H = F(3*L, 296)
D = 2*H/19
assert H == F(3*L**2, 32*(R-3*L//4))


def bounds(n, w, a):
    """Integer marks. a is four times the fractional position."""
    u,v = max(-w,n*60-w-L), max(n*60-w,-w-L)
    x,y = min(w,n*60+w+L), min(n*60+w,w+L)
    assert abs(v-u)<=L and abs(y-x)<=L
    b16 = 4*((4-a)*R**2+a*(R+v-u)**2)-a*(4-a)*L*L
    # Lower limit u + sqrt(b16)/4 - R - w. Round upward exactly.
    bceil = 1+isqrt(b16-1)
    first = (bceil + 4*(u-R-w)+239)//240
    # Strict upper limit unless the upper corner is axial.
    last = ((4-a)*x+a*y+4*w-int(abs(y-x)<L))//240
    assert -515 <= first <= last <= 515
    return first,last


def distance(r,d,a):
    # Cartesian radius perpendicular to the array, and axial coordinate.
    z = (L**2-d*(2*r+d))/(2*L)
    return hypot(sqrt(max(0,(r-z)*(r+z))),z-a*L/4)


def cartesian(n,w,a):
    """Independent corner search over vertices of the clipped rectangle."""
    corners=set()
    for u in (-w,w):
        for v in (60*n-w,60*n+w,u-L,u+L):
            if abs(v-60*n)<=w and abs(v-u)<=L:
                corners.add((u,v))
    for v in (n*60-w,n*60+w):
        for u in (v-L,v+L):
            if abs(u)<=w:
                corners.add((u,v))
    low=min(u+distance(R,v-u,a)-R for u,v in corners)
    top=max((u+(v-u)*a/4,abs(v-u)==L) for u,v in corners)
    values=[i for i in range(-515,516) if 60*i+w>=low-1e-7
            and (60*i-w<top[0] or (top[1] and 60*i-w==top[0]))]
    assert values==list(range(values[0],values[-1]+1))
    return values[0],values[-1]


def round_mark(r,d,a,phase):
    # phase is measured in ticks. Avoid float ties by comparing squared distances.
    b16 = 4*((4-a)*r**2+a*(r+d)**2)-a*(4-a)*L*L
    near = (isqrt(int(b16))+4*(phase-r+30))//240
    direct = (phase+distance(r,d,a)-r)/60
    assert abs(near-direct)<=.50000001
    if abs(direct % 1 - .5)>1.e-7:
        assert near==floor(direct+.5)
    return near


def control(rows,limit):
    count=0
    for mult in [10,11,20,100]:
        # Use rational d when L*i/100 is fractional.
        for i in range(-100,101):
            r=mult*L
            d=F(i*L,100)
            for phase in range(0,60,6):
                m=[round_mark(r,d,a,phase) for a in [0,1,3,4]]
                k,j,n=[v-m[0] for v in m[1:]]
                (p,q),(u,v)=rows[n]
                assert p<=k<=q and u<=j<=v and abs(2*(j-k)-n)<=limit
                count+=1
    return count


def audit(w):
    # log residuals in samples. Sharpening is a separate, post-plan check.
    limit=int((6*w+D)/60)
    sharper=3
    assert 180 <= 6*w+D*2/(3*sqrt(3)) < 240
    assert (240-6*w)**2*27 > 4*D**2
    rows={}
    total=other=baseline=reject=tight=0
    for n in range(-652,653):
        a,b=[bounds(n,w,h) for h in (1,3)]
        assert [a,b]==[cartesian(n,w,h) for h in (1,3)]
        rows[n]=(a,b)
        total+=a[1]-a[0]+1
        other+=b[1]-b[0]+1
        size=(a[1]-a[0]+1)*(b[1]-b[0]+1)
        baseline+=size
        for threshold in (limit,sharper):
            large=sum(abs(2*(j-k)-n)>threshold
                      for k in range(a[0],a[1]+1) for j in range(b[0],b[1]+1))
            # Independent count: sum overlap lengths at permissible integer differences.
            good=sum(max(0,min(a[1],b[1]-m)-max(a[0],b[0]-m)+1)
                     for m in range((n-threshold+1)//2,(n+threshold)//2+1))
            assert good+large==size
            if threshold==limit:
                reject+=large
            if threshold==sharper:
                tight+=large
            if n==0:
                print("n=0",threshold, a,b, "rejected",large,"of",size)
                assert a[0]<=-5<=a[1] and b[0]<=0<=b[1] and 10>threshold
            if threshold==limit==sharper:
                break
    if w==30:
        assert total==7753
    print("w",w/60,"quarter",total,"three_quarters",other,"baseline",baseline,"limit",limit,
          "rejected",reject,"fraction",round(reject/baseline,6))
    print("post-plan limit",sharper,"rejected",tight,
          "survived controls",control(rows,sharper))
    if w==30:
        print("at least one in five rejected",5*reject>=baseline)


def sharpness_witness():
    """Post-plan. Strict half-sample boxes in samples, checked without floats."""
    length=F(L,60)
    r=10*length
    u=F(46,100)
    v=-345-u
    d=v-u
    assert 0<abs(d)<length
    marks=(0,-90,-264,-345)
    for i,k in zip([0,1,3,4],marks):
        a=F(i,4)
        b2=(1-a)*r*r+a*(r+d)**2-a*(1-a)*length**2
        q=r+k-u
        assert q>F(1,2) and (q-F(1,2))**2<b2<(q+F(1,2))**2
    residual=2*(marks[2]-marks[1])-marks[3]
    assert residual==-3
    print("post-plan strict witness",marks,"residual",residual)


if __name__=="__main__":
    print("continuous guard",round(float(D/60),6),"refined",round(float(D/60)*2/(3*sqrt(3)),6))
    for w in [30,36]:
        audit(w)
    sharpness_witness()

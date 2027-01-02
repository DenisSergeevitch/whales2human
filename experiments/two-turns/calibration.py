"""More stringent speed and clock checks after the first 14 constructions."""
from pathlib import Path
from math import dist, sqrt
from fractions import Fraction as F
import sys
import json

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from verify import inspect, fmt
from kinematics import DATA


def clock():
    """Post hoc necessary limit at 705 from just one base pair and one mark."""
    inst = DATA["instruments"][1]
    assert inst["device"]==705 and inst["mm"][0]==487
    # At the fitted orientation the positive local x axis in global
    # coordinates is the first column. Exact decimals in the input.
    col = [F(str(row[0])) for row in inst["matrix"]]
    e = [col[0]+1,col[1],col[2]]
    assert sum(x*x for x in e)<F(136,1000)**2
    assert sum(x*x for x in col)<F(10001,10000)**2
    # Chord under 10 degrees yaw < .175 even with this norm bound.
    assert F(10001,10000)*F(22,7)/18<F(175,1000)
    # For each 705 mark use all three winners on 23. Triangle
    # inequality gives r705-r384 <= -281 ux. u is the unit vector
    # from 705 to the emitter. All results with fixed rate.
    print("mark  max local x   max negative global x   C lower limit (ms)")
    lower = []
    for n in ("1","3"):
        for j,letter in enumerate("AB"):
            p,q = [DATA[n][i][j] for i in (0,1)]
            lag = max(view[0] for view in q["peaks"])
            dotmax = (F(1,2)-F(lag,16))*F(1500,16000)*F(1000,487)
            negx = dotmax+F(311,1000)
            d = F(max(q["mark"])-min(p["mark"]),16)+DATA["epoch"]*1000
            c = d-4-negx*F(562,3)
            lower.append(c)
            print(letter+n,fmt((dotmax,negx,c)))
    assert lower[0]>-51000 and max(lower)>-51000
    return max(lower)


def extra():
    lower = clock()
    groups = json.loads((ROOT/"ends.json").read_text())
    print("gap signs g1_ms g3_ms vX vY plane_samples sphere_samples mark_ms min_m max_m")
    for h,v,cap in ((50,2,5.181876),(15,4,3.881778)):
        d = groups[str(h)]
        params = dict(yaw=d["par"][:2],clock=d["par"][2])
        C = params["clock"]
        print("target",h,"yaw384 yaw705 C_ms",fmt([*params["yaw"],C]))
        assert lower<C and -51009.4895<C<-50871.5417
        for w,s in zip(d["other"]+[d["near"]],["++","+-","-+","--"],strict=True):
            assert w["pattern"]==s
            values=inspect(params,w,cap if s=="--" else v,margin=h)
            print(h,s,fmt(values))
        # Numerical counter-tests for the same fixed examples.
        for edit in [dict(clock=-51000),dict(yaw=[15,0]),dict(clock=C+1000)]:
            try:
                inspect({**params,**edit},d["other"][0],v,margin=h)
            except AssertionError:
                continue
            raise ValueError(edit)
    print("Nominal clock, excessive yaw and one-second fault rejected")


if __name__=="__main__":
    extra()

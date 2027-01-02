"""Reconstruct local depth clocks on a relative, centisecond grid."""
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

import numpy as np
import rdata

S = 10**13
PINS = ("266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")


def load(clicks, minutes):
    for pin,path in zip(PINS,(clicks,minutes)):
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=pin:
                raise ValueError("Unexpected input")
    table = rdata.read_rda(minutes)["mtab"]
    marks = {"sw19_248a":[],"sw19_248b":[]}
    with clicks.open("rb") as f:
        for line in f:
            if b'"sw19_248' in line:
                _,stamp,name,z = line.split()
                v = Decimal(stamp.decode())*S
                assert v==int(v)
                marks[name[1:-1].decode()].append((int(v),float(z) if z!=b"NA" else np.nan))
    for tag,values in marks.items():
        m = table[table.ind==tag].sort_values("datetime")
        ts = m.datetime.to_numpy(float)
        assert np.median(np.diff(ts))==60
        depths = m.depth_first.to_numpy(float)
        times = np.array([s for s,_ in values],dtype=np.int64)
        unique,idx = np.unique(times,return_index=True)
        yield ts,depths,unique/S,np.array([values[k][1] for k in idx]),np.sort(times)


def residuals(offset,t,d,x,z):
    local = t-offset/100
    j = np.clip(np.searchsorted(x,local),1,len(x)-1)
    span = x[j]-x[j-1]
    mask = (local>=x[0]) & (local<=x[-1]) & (span<3) & (d>50)
    estimate = z[j-1]+(local-x[j-1])*(z[j]-z[j-1])/span
    errors = abs(estimate-d)
    return errors[mask & np.isfinite(errors)]


def fit(inputs,parity):
    times,d,x,z,_ = inputs
    t = times-times[0]
    train = np.ones(len(t),bool) if parity is None else np.arange(len(t))%2==parity
    center = -180000
    for radius,step in ((720000,500),(1000,50),(100,2)):
        def error(offset):
            e = residuals(offset,t[train],d[train],x,z)
            return np.median(e) if len(e)>30 else np.inf
        center = min(range(center-radius,center+radius+1,step),key=error)
    fitted = residuals(center,t[train],d[train],x,z)
    held = residuals(center,t[~train],d[~train],x,z)
    assert len(fitted)>30 and np.median(fitted)<=2
    return center/100,len(fitted),np.median(fitted),len(held),np.median(held) if len(held) else None


def audit(paths):
    a,b = load(*paths)
    t = b[-1]
    windows = t[:len(t)//13*13].reshape(-1,13)
    gaps = np.diff(windows)
    late = windows[:,0]-t[0]>=t[-1]-windows[:,0]
    starts = windows[late & np.all((gaps>=3*S//10)&(gaps<=2*S),axis=1),0]/S
    assert len(starts)==1615
    for label,parity in (("all",None),("even",0),("odd",1)):
        fa,fb = fit(a,parity),fit(b,parity)
        margin = starts[0]+fb[0]+(b[0][0]-a[0][-1])
        click_margin = starts[0]+fb[0]+(b[0][0]-a[0][0])-fa[0]-a[2][-1]
        row = dict(train=label,queries=len(starts),after_minute_s=round(margin,4),
                   after_padding_s=round(margin-60,4),after_click_s=round(click_margin,4))
        for tag,(_,n,med,h,err) in zip("ab",(fa,fb)):
            row.update({tag+"_fit_n":n,tag+"_fit_m":round(med,6),
                        tag+"_held_n":h,tag+"_held_m":round(err,6) if h else ""})
        if parity is None:
            base = (fa[0],fb[0])
        row["a_change_s"] = round(fa[0]-base[0],2)
        row["b_change_s"] = round(fb[0]-base[1],2)
        yield row


if __name__=="__main__":
    rows = list(audit(map(Path,sys.argv[1:])))
    with Path(__file__).with_name("fit.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

"""Construct a candidate in integer units and test the exact equations."""
from math import sqrt


def build(p,init,R,delta=None):
    shift = init.radius_shift if delta is None else delta
    center = sqrt(1-init.k**2)*R
    w = dict(start=p.start,stress=p.stress,fixed=p.fixed,
             reference_um=round(R*1e6),source_um=round(init.k*R*1e6),
             radius_um=[[round((center+float(v))*1e6) for v in x] for x in shift],
             ray=init.ray,depth_adjust_um=[] if p.fixed else [
                 [int(val-round(1000*z)) for val,z in zip(row,tr.pressure)]
                 for row,tr in zip(init.depth,p.tracks)])
    return w

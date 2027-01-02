"""Controlled timing, level, aggregation and probability checks."""
from pathlib import Path
import runpy

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))


def run():
    # Successful alignment at the wider radius only.
    ref = np.array([96000,105600,124800])
    for lag,spread,unique in [(1500,57,1),(1500,58,0),(1632,0,1),(1633,0,0)]:
        ticks = ref+np.array([lag,lag,lag+spread])
        table = (ticks,{x:(100.,False) for x in ticks})
        assert audit["recover"](ref,table,17)[1]==unique
        assert not audit["recover"](ref,table,13)[1]
    # Two competing echo paths, where either alone could recover the sequence.
    copies = np.sort(np.r_[ref-700,ref+700])
    table = (copies,{x:(100.,False) for x in copies})
    assert audit["recover"](ref,table,17)[1]==2
    # A train with all marks found, all levels at threshold, and no shifted marks.
    empty = (np.array([],dtype=int),{})
    truth = (ref,{x:(100.,False) for x in ref})
    rows,errors,count = audit["evidence"](
        [(ref,np.zeros(3),np.full(3,100.))],truth,empty,{ref[0]:96.},{ref[0]:102.},17)
    assert errors==[0.]*3 and count["unique"]==1
    y,other,p,q,shared = audit["group"](rows,"sequence")
    np.testing.assert_equal([y[0],other[0],p[0],shared[0]],[1,0,.125,.5])
    assert 0<q[0]<p[0]
    assert audit["db"](np.full(10,.1))==152
    print("verified radius and span boundaries, competing paths, level and both probability rules")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    run()

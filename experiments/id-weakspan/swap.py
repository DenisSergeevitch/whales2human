"""Optimistic restoration opportunities after the common weak peak guards."""
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
trace = runpy.run_path(str(HERE/"trace.py"))
s = trace["s"]


def possible(ref, pool):
    # Check all time neighbours, since the ceiling allows any guarded match.
    return np.array([np.any((abs(pool.t-t)<=16) & ((pool.u*u).sum(axis=1)>=s.ANGLE))
                     for t,u in zip(ref.t,ref.u)])


def main(tables,audio):
    original = s.candidates
    guarded = None

    def capture(strong,weak):
        nonlocal guarded
        pool = original(strong,weak)
        guarded = pool.take(s.separate(strong,pool))
        return pool

    counts = {}
    with patch.object(s,"candidates",capture):
        for i,side,method,strong,extra,_,_,ref,idx in trace["replay"](tables,audio):
            base = s.sets(ref,idx,strong)[1]
            opening = ~base & s.clean_gaps(ref,strong)[idx[:,:-1]].all(axis=1)
            covered = s.matches(ref,strong) | possible(ref,guarded)
            ceiling = opening & covered[idx].all(axis=1)
            peaks = s.add(strong,extra,np.ones(len(extra.t),bool))
            restored = ~base & s.sets(ref,idx,peaks)[1]
            assert not (restored & ~ceiling).any()
            metrics = [len(base),int((~base).sum()),int(opening.sum()),int(ceiling.sum())]
            rec = counts.setdefault((i,side),metrics)
            assert rec[:4] == metrics
            assert len(rec) == (4 if method=="recent" else 5)
            rec.append(int(restored.sum()))
    published = s.rows(HERE.parent/"weaker-arrivals"/"held-results.csv")
    assert len(counts)==12
    for i,r in enumerate(published,1):
        n,missing,_,_,recent,level = np.add(counts[i,"A"],counts[i,"B"])
        assert [n,n-missing,recent,level] == [int(r[k]) for k in
            ("histories","clean","recent_past_restored","loud_past_restored")]
    print("pair side eligible nonclean gaps_clear ceiling recent_restored level_restored")
    for (i,side),row in sorted(counts.items()):
        print(i,side,*row)
    for side in "AB":
        print("all",side,*np.sum([row for (_,k),row in counts.items() if k==side],axis=0))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

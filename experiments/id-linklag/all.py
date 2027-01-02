"""Recompute strict compulsory ranks for every allowed second row deletion."""
from bisect import bisect_left
from collections import Counter
from contextlib import redirect_stdout
import csv
from pathlib import Path
import runpy
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE.parent/'coda-sequence-links/four_marks.py'))


def ranks(rows, sign):
    tails, lengths = [], {}
    for edge, y in rows:
        v = sign*y
        i = bisect_left(tails, v)
        tails[i:i+1] = [v]
        lengths[edge] = i+1
    return lengths, len(tails)


def forced(rows):
    left,n = ranks(rows,1)
    right,k = ranks(reversed(rows),-1)
    assert n==k
    possible = {e:r for e,r in left.items() if r+right[e]==n+1}
    counts = Counter(possible.values())
    return {e for e,r in possible.items() if counts[r]==1}


def residual(e, mandatory, time):
    near = sorted(mandatory-{e},key=lambda p:(abs(time[p[0]]-time[e[0]]),time[p[0]]))
    if len(near)<3:
        return None
    def lag(p):
        return time[p[1]]-time[p[0]]
    return 1000*abs(lag(e)-median(map(lag,near[:3])))


def results(rows, refs, tag):
    gates, ref, _ = parent['gates'](rows,refs,tag)
    time = {i:r.start for i,r in rows.items() if r.tag[:-1]==tag}
    keys = sorted(gates['four'],key=lambda e:(time[e[0]],-time[e[1]],e))
    edges = [(e,time[e[1]]) for e in keys]
    full = forced(edges)
    assert full==parent['ordered'](keys,time).forced
    original = [residual(e,full,time) for e in full & ref]
    assert None not in original
    for side in (0,1):
        pool = [(e[side],e[1-side]) for e in ref
                if any(z!=e and z[side]==e[side] for z in keys)]
        before, after = set(), set()
        trials = missing = 0
        observed = []
        for query, partner in pool:
            lost = [(e,v) for e,v in edges if partner not in e]
            for other in time.keys()-{query,partner}:
                trials += 1
                required = forced([(e,v) for e,v in lost if other not in e])
                alt = [e for e in required if e[side]==query]
                assert len(alt)<=1
                if alt:
                    kept = [e for e,_ in lost if other not in e]
                    assert required == parent['ordered'](kept,time).forced
                    before.add(query)
                    delta = residual(alt[0],required,time)
                    if delta is None:
                        missing += 1
                    else:
                        observed.append(delta)
                        if delta<=100:
                            after.add(query)
        assert trials==len(pool)*(len(time)-2)
        yield [tag,'AB'[side],len(ref),len(pool),trials,len(before),len(after),
               len(observed)+missing,missing,sum(v<=100 for v in observed),
               min(observed,default=''),max(observed,default=''),len(original),
               sum(v<=100 for v in original),min(original),max(original)]


def main(path):
    with redirect_stdout(None):
        rows, refs, _, _ = parent['panel'].rebuild(path)
    data = [r for tag in parent['DAYS'] for r in results(rows,refs,tag)]
    assert [sum(r[5] for r in data if r[1]==s) for s in 'AB']==[4,4]
    with (HERE/'all.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('date_group query_side references queries_with_rivals trials vulnerable '
                      'survive forced_trials missing passed_trials min_ms max_ms intact_forced '
                      'intact_pass intact_min_ms intact_max_ms').split())
        out.writerows(data)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

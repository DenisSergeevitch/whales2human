"""Hold out each S09 partner from #3032 early selection and orientation."""
from pathlib import Path
import csv
import hashlib
import math
import runpy
import sys

source = Path(sys.argv[1])
for filename, digest in [
    ('score.py', '8d7be66839bbacc9c96da83715111ce39a6ebf6b0b13110bafbc5e5360b6248e'),
    ('plan.md', '5fe4c67b1515c469fbbb861ac52f11710fd544bc1969ad09966a9f75e0990cbe'),
]:
    data = (source / filename).read_bytes().rstrip() + b'\n'
    assert hashlib.sha256(data).hexdigest() == digest
s = runpy.run_path(str(source / 'score.py'))
# The same seven inputs pass the upstream SHA checks in this local Git snapshot.
s['read_inputs'].__globals__['BASE'] = '134c8a46e5189ab56f957459d065f6b47d9ef5fd'
meta, refs, partners, nav = s['read_inputs']()
rate, tol, span = s['RATE'], s['TOL'], s['SPAN']
interval = s['interval']


def audit(day, sec, held):
    start = sec * rate
    ref = meta[day]['ref_buoy']
    used = [b for b in meta[day]['other_buoys'] if b != held]
    assert held != ref
    early = {k: interval(v, start, start + 10 * rate) for k, v in refs[day].items()}
    training = {b: interval(partners[day][b], start - 2*rate, start + 12*rate) for b in used}
    loc = {b: nav[day][b] for b in [ref, *used]}
    choice, reason, _ = s['early_choice'](early, training, loc,
        dict(ref_buoy=ref, other_buoys=used), start, s['match'])
    if choice is None:
        return reason, 0
    a, b, offsets = choice
    assert held not in offsets
    pos = [(nav[day][ref].get(i), nav[day][held].get(i)) for i in range(sec, sec+10)]
    if any(p is None or q is None or not all(map(math.isfinite,p+q)) for p,q in pos):
        return 'missing navigation', 0
    bound = int((max(math.dist(p,q) for p,q in pos)/1474.5 + .005)*rate)
    if bound > 2 * rate:
        return 'lag exceeds guard', 0
    remote = interval(partners[day][held],start-bound,start+12*rate)
    fits = [s['fit_offset'](early[i],remote,bound,s['match'])[0] for i in (a,b)]
    if None in fits:
        return 'held calibration unavailable', 0
    offset = fits[0][0]
    later = [interval(refs[day][i],start+30*rate,start+40*rate) for i in (a,b)]
    if min(map(len,later)) < 5:
        return 'insufficient late clicks', 0
    n = min(sum(tol <= t+offset < span-tol for t in series) for series in later)
    return ('eligible',n) if n >= 5 else ('edge loss',0)


rows = [(day,sec,held,*audit(day,sec,held)) for day in sorted(meta)
        for sec in range(0,240,40) for held in sorted(meta[day]['other_buoys'])]
assert len({r[:2] for r in rows}) == 114
assert len({r[0] for r in rows if r[-1]}) < 6
with Path(__file__).with_name('id-bandnull-buoy.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['date','start_s','held','status','slots_per_label'])
    w.writerows(rows)

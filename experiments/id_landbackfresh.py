"""Audit future timing of initially correct return vetoes."""
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def main(root):
    later = runpy.run_path(str(HERE/'id_landholdtime.py'))
    correct = [q for q in later['replay'](root) if q['nested'] == 'correct']
    beam = runpy.run_path(str(HERE/'id_landbeam.py'))
    m = runpy.run_path(str(HERE/'id_bandnull_approach.py'))
    starts = {(a,b,t): x for t,a,x,b,_ in m['windows']()}
    rows = json.loads((root/'roster.json').read_bytes())
    days = sorted({r['day'] for r in rows})
    for day in days:
        omit = {r[k] for r in rows if r['day'] == day for k in ('a','b')}
        rot = beam['fit']([r for r in rows if omit.isdisjoint([r['a'],r['b']])])
        for q in correct:
            if q['day'] != day:
                continue
            start = starts[q['a'], q['b'], q['t']]
            groups = m['groups'](*m['early'](m['A'], q['a'], start))
            axes = beam['unit']([axis for axis, _ in groups])
            np.testing.assert_allclose(axes[q['i']], beam['unit'](q['x']), atol=1e-10, rtol=0)
            back = rot.T @ beam['unit'](q['ys'][q['j']])
            angles = np.degrees(np.arccos(np.clip(axes @ back, -1, 1)))
            q['keep'] = beam['nearest'](angles)[0] == q['i']
    assert len(correct) == 60 and sum(q['keep'] for q in correct) == 55
    out = csv.writer(sys.stdout, lineterminator='\n')
    fields = ['queries','low_a','low_b_after_a','usable','links','sole']
    out.writerow(['day','decision',*fields])
    for day in ['all', *days]:
        for keep in (False, True):
            group = [q for q in correct if q['keep'] == keep and day in ('all', q['day'])]
            s = later['summary'](group,day,'nested','correct','j')
            out.writerow([day, 'kept' if keep else 'lost', *(s[k] for k in fields)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))

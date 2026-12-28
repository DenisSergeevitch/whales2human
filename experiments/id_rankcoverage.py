"""Explain coverage loss with mutually exclusive attrition counts."""
import csv
from collections import Counter
from pathlib import Path
import runpy
import sys

here = Path(__file__).parent
driver = runpy.run_path(str(here/'id_ranktransfer.py'))
models = driver['models']
counts = {}
for gid,day,n,bout in driver['groups'](sys.argv[1]):
    c = counts.setdefault(day,Counter())
    c.update(groups=1,raw=n,repeated=n-len(bout))
    measured = [r for r in bout if r.values() is not None]
    c.update(incomplete=len(bout)-len(measured))
    passed = {r.a for r,*_ in models['evaluate'](bout)[1]}
    for j,r in enumerate(measured):
        if len(measured)<10:
            key = 'short_group'
        elif j<9:
            key = 'initial_nine'
        elif sum(models['earlier'](s.end,r.start) for s in measured)<9:
            key = 'not_completed'
        elif r.a not in passed:
            key = 'fit_failure'
        else:
            key = 'scored'
        assert (r.a in passed)==(key=='scored')
        c[key] += 1
fields = 'groups raw repeated incomplete short_group initial_nine not_completed fit_failure scored'.split()
counts['all'] = sum(counts.values(),Counter())
with (here/'id-rankcoverage.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['day',*fields])
    for day,c in counts.items():
        assert c['raw']==sum(c[k] for k in fields[2:])
        out.writerow([day,*[c[k] for k in fields]])

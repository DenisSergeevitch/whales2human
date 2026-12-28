"""Apply the two curved-lag programs to the frozen samples."""
from collections import defaultdict
from pathlib import Path
from runpy import run_path
import subprocess
import sys

score = run_path(str(Path(__file__).resolve().with_name('score.py')))
survey, labels = score['read']()
cases = survey + list(score['controls'](survey))
results = score['solve'](sys.argv[1], cases)
assert results == score['solve'](sys.argv[2], cases)
print("Envelope and interval checks agree in all six columns for", len(cases), "pairs")
by = defaultdict(list)
exceptions = []
for c, out in zip(cases,results,strict=True):
    assert len(out) == 6 and all(a<=b for a,b in zip(out[:3],out[3:]))
    by[c.kind].append(out)
    if c.kind in ('survey','July'):
        by[c.minute[:13]].append(out)
    if c.kind in ('survey','July','other-time') and out[3]:
        exceptions.append(c)
print('Group | pairs | D=.012 any50 any30 any15 | D=.024 any50 any30 any15')
for k,v in sorted(by.items()):
    counts = list(map(sum, zip(*v)))
    print(k, len(v), '|', *counts[:3], '|', *counts[3:])

# Post-score diagnostics only. In a donor trial, the ID is that of
# the recipient pair and its original labels are inapplicable.
print('First feasible drift in ms/s, integer grid 12..24, -1 if none')
for c in exceptions:
    line = ' '.join(map(str,[len(c.a),len(c.b),*c.a,*c.b]))+'\n'
    p,n = map(int,subprocess.check_output([sys.argv[2],'--profile'],input=line,text=True).split())
    print(c.kind, c.minute, c.i, c.j, 'positive',p,'negative',n)
    for h in [0,1]:
        x,y = (score['window'](t,h) for t in (c.a,c.b))
        print('  A B needed', len(x), len(y), score['quota'](x,y))
    if c.kind!='other-time':
        u,d = labels[c.minute,c.i]
        v,e = labels[c.minute,c.j]
        print('  direction', u/10000, v/10000, 'pulse ms',d,e)

# Post-score check for possible overlap under the nominal file clock.
names = sorted({c.minute for c in survey if c.kind=='survey'})
near = [(x,y) for x,y in zip(names,names[1:])
        if x[:13]==y[:13] and score['clock'](y)-score['clock'](x)<60000]
drop = {f for pair in near for f in pair}
left = [z for c,z in zip(cases,results) if c.kind=='survey' and c.minute not in drop]
print('Intervals under 60 s in ms', *(score['clock'](y)-score['clock'](x) for x,y in near))
print('Exclude both files',len(drop),'files removed, remaining pairs and counts',
      len(left),*map(sum,zip(*left)))

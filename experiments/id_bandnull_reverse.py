"""Role reversal of a frozen early support audit on the same recorded spans."""
import csv
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import runpy
from types import FunctionType

here = Path(__file__).resolve().parent
script = here/'id_bandnull_approach.py'
assert sha256(script.read_bytes()).hexdigest()=='77d446ce5287364fba6fda64de843e752c6438001fb386e19b82fcf59eeb111d'
m = runpy.run_path(str(script))
a,b = m['A'],m['B']
base = tuple(m['windows']())
assert len(base)==len(set(base))==573
clock_a = m['recordings'](a,0)
clock_b = m['recordings'](b,-51)
for start,fa,x,fb,y in base:
    assert start+51==clock_a[fa][0]+x==clock_b[fb][0]+y
    assert 0<=x<=clock_a[fa][1]-60 and 0<=y<=clock_b[fb][1]-60
day = {(fa,x,fb,y):datetime.fromtimestamp(start,timezone.utc).date().isoformat()
       for start,fa,x,fb,y in base}
assert len(day)==len(base)


def measure(reverse):
    first,second = (b,a) if reverse else (a,b)
    selected,covered = set(),set()
    active = None

    def windows():
        nonlocal active
        for start,fa,x,fb,y in base:
            active = (fa,x,fb,y)
            covered.add(active)
            yield (start,fb,y,fa,x) if reverse else (start,fa,x,fb,y)

    def early(device,name,offset):
        fa,x,fb,y = active
        assert (device,name,offset) in ((a,fa,x),(b,fb,y))
        # The frozen audit requests the second device only after A selection.
        if device==second:
            selected.add(active)
        return m['early'](device,name,offset)

    original = m['audit']
    env = dict(original.__globals__, A=first,B=second,windows=windows,early=early)
    counts,ready = FunctionType(original.__code__,env)()
    hits = {(v,y,u,x) if reverse else (u,x,v,y) for _,u,v,x,y,*_ in ready}
    assert len(ready)==len(hits) and hits<=selected<=covered
    for stage,keys in [('covered',covered),('A_separated',selected),('close_linked',hits)]:
        assert Counter(day[k] for k in keys)==Counter({d:c[stage] for d,c in counts.items() if c[stage]})
    return counts,dict(covered=covered,selected=selected,qualified=hits)


forward,one = measure(False)
with (here/'id-bandnull-approach.csv').open() as f:
    for row in csv.DictReader(f):
        d = row.pop('utc')
        assert all(forward[d][k]==int(v) for k,v in row.items())
back,two = measure(True)
parts = 'covered two_A A_separated two_B any_close_B one_link both_links common_bin close_linked'.split()
out = []
for d in sorted(forward)+['all']:
    row = dict(utc=d)
    for label,totals in [('forward',forward),('reverse',back)]:
        v = totals[d] if d!='all' else sum(totals.values(),Counter())
        row.update({label+'_'+k:v[k] for k in parts})
    for stage in one:
        x,y = [{k for k in t[stage] if d=='all' or day[k]==d} for t in (one,two)]
        p,q = [{(a,b) for a,_,b,_ in keys} for keys in (x,y)]
        row.update({stage+'_shared_windows':len(x&y),stage+'_forward_files':len(p),
                    stage+'_reverse_files':len(q),stage+'_shared_files':len(p&q)})
    out.append(row)
with (here/'id-bandnull-reverse.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
print(out[-1])
print([(r['utc'],r['forward_close_linked'],r['reverse_close_linked']) for r in out[:-1]
       if r['forward_close_linked'] or r['reverse_close_linked']])

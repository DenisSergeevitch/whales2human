"""Audit mark reuse on distinct continuing AMAR705 alternatives."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import json
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def module(name, digest):
    path = HERE/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    return runpy.run_path(str(path))


def match(a,b,lag):
    # Work in half microseconds to preserve medians of even-sized sets.
    residual = 2*(a[:,None]-b[None,:])-int(2*lag)
    x,y = np.where(abs(residual)<=30000)
    assert len(set(x))==len(x)==len(set(y))
    return dict(zip(x,y))


def select(h):
    seen = set()
    for t,a,u,b,v in sorted(h['windows']()):
        day = datetime.fromtimestamp(t,timezone.utc).date().isoformat()
        if day>='2019-11-05' or (a,b) in seen:
            continue
        left = h['groups'](*h['early'](h['A'],a,u))
        if not left:
            continue
        right = h['groups'](*h['early'](h['B'],b,v))
        if len(right)<2:
            continue
        for i,(_,x) in enumerate(left):
            offsets = {}
            for j,(_,y) in enumerate(right):
                hit = h['link'](x,y)
                if hit is not None:
                    offsets[j] = hit[1]
            if len(offsets)>=2:
                seen.add((a,b))
                yield (day,a,b,t,i),u,v,left,right,offsets
                break


def compare(counts, active, contacts, times, offsets):
    flags = set()
    for j,k in combinations(active,2):
        f,g = contacts[j],contacts[k]
        common = f.keys() & g.keys()
        separate = min(len(f)-len(common),len(g)-len(common))>=6
        direct = match(times[j],times[k],offsets[k]-offsets[j])
        consistent = sum(direct.get(f[x])==g[x] for x in common)
        counts.update(pairs=1, first=len(f), second=len(g), shared=len(common),
                      union=len(f.keys() | g.keys()), direct_marks=len(direct),
                      consistent=consistent)
        for key, yes in [('share',bool(common)),('separate',separate),
                         ('direct',len(direct)>=6),('both',separate and len(direct)>=6)]:
            if yes:
                counts[key] += 1
                flags.add(key)
    counts.update('any_'+key for key in flags)


def audit():
    h = module('id_bandnull_approach.py',
               '77d446ce5287364fba6fda64de843e752c6438001fb386e19b82fcf59eeb111d')
    assign = module('id_landholdtime.py',
                    'f5a3d0587d58de722e0f79712375d95a8eeb7836a08efb2eaec9e68fbc5d4521')['assign']
    selected = list(select(h))
    totals = defaultdict(Counter)
    checks = {}
    for key,u,v,left,right,offsets in selected:
        day,a,b,t,i = key
        x = left[i][1]
        ys = [q for _,q in right]
        later = assign(*h['early'](h['A'],a,u+30),np.stack([g for g,_ in left]))[i]
        bs = assign(*h['early'](h['B'],b,v+30),np.stack([g for g,_ in right]))
        early = {j:match(x,ys[j],lag) for j,lag in offsets.items()}
        late = {j:match(later,bs[j],lag) for j,lag in offsets.items()}
        active = [j for j in offsets if len(late[j])>=6]
        checks[key] = [(j,lag,len(early[j]),len(later),len(bs[j]),len(late[j]))
                       for j,lag in offsets.items()]
        for phase, contacts, times in [('early',early,ys), ('late',late,bs)]:
            c = totals[phase,day]
            c.update(queries=1, edges=len(offsets), continuing=len(active), multi=int(len(active)>=2))
            compare(c,active,contacts,times,offsets)

    path = Path(sys.argv[1])/'fork.json'
    if path.exists():
        rows = json.loads(path.read_text())
        ref = {(r['day'],r['a'],r['b'],r['t'],r['i']):
               [tuple(e[k] for k in ('j','lag','n','na','nb','hits')) for e in r['alts']] for r in rows}
        assert len(ref)==len(rows) and ref==checks
        print('Matched fork roster and edge counts')
    fields = ('queries edges continuing multi pairs first second shared union direct_marks consistent '
              'share separate direct both any_share any_separate any_direct any_both').split()
    for phase in ('early','late'):
        days = {d:c for (p,d),c in totals.items() if p==phase}
        for day,c in [('all',sum(days.values(),Counter())),*sorted(days.items())]:
            out = dict(phase=phase,day=day,**{k:c[k] for k in fields})
            for k in ('union','first','second'):
                out['shared_over_'+k] = f"{c['shared']/c[k]:.6f}" if c[k] else ''
            yield out


if __name__ == '__main__':
    data = list(audit())
    with (HERE/'id-landclash.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)

"""Recount T-1144 with direct R row lookups and a forward clock join."""
from bisect import bisect_left
from hashlib import sha256
from pathlib import Path
from statistics import median, mean
import sys

import pandas as pd
import rdata

path = Path(sys.argv[1]) / 'Supplementary_data.Rdata'
assert sha256(path.read_bytes()).hexdigest() == 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
data = rdata.read_rda(path)
m = data['mtab']
m['ok'] = data['fitBool_baseline']
audit = pd.read_csv(sys.argv[2]).set_index('row')
assert audit.index.is_unique
seen = set()
for tags in [('241a','241b'), ('244a','245a'), ('255b','255c'), ('259a','259b')]:
    ids = []
    for a,b in (tags,tags[::-1]):
        A,B = [m[m.ind == 'sw19_'+s] for s in (a,b)]
        times = B.datetime.tolist()
        for j,t in zip(A.index,A.datetime):
            # First B boundary at least two minutes after A minute start.
            i = bisect_left(times,t+120)
            if i >= len(B) or times[i] >= t+180 or i < 6 or j-4 < A.index[0] or j >= A.index[-1]:
                continue
            n = B.index[i]
            if min(m.depth_first[n],m.depth_first[j+1]) < 100:
                continue
            if not m.ok.loc[n-5:n].all() or not m.ok.loc[j-4:j+1].all():
                continue
            k = n-3 if times[i]>t+120 else n-2
            if not m.ok.loc[k-3:k-1].all():
                continue
            ref = median(m.fluken.loc[k-3:k-1])
            if abs(m.fluken[n-1]-ref)<3:
                continue
            r = audit.loc[n]
            assert r.cue == j and r.buzz == m.BUZZ_pres[j] and r['median'] == ref
            assert r.y == int(abs(m.fluken[n]-ref)>1)
            ids.append(n)
    seen.update(ids)
    d = audit.loc[ids]
    print(tags,len(ids),sum(d.y),mean((d.y-d.base)**2),mean((d.y-d['update'])**2))
assert seen == set(audit.index)
print(audit[audit.buzz==1].nsmallest(3,'gain')[['b','cue','y','base','update']])

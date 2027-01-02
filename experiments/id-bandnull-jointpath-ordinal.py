"""Re-evaluate #3201 with all shared click ordinals and the final mark."""
import csv
from math import floor, hypot
from pathlib import Path
import runpy
import shutil
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
old = 'id-bandnull-jointpath'
stem = old + '-ordinal'
# Reuse our original solver and exact event selection. Its outputs stay in scratch.
with TemporaryDirectory() as tmp:
    replay = Path(tmp) / (old + '.py')
    shutil.copyfile(here / replay.name, replay)
    base = runpy.run_path(str(replay))
    for suffix in ('.csv', '-witness.csv'):
        assert (Path(tmp)/(old+suffix)).read_bytes() == (here/(old+suffix)).read_bytes()

t, ici, pressure = (base[k] for k in ('t','ici','pressure'))
anchor = base['anchor']
summary, witnesses = [], []
for chain in base['chains']:
    if len(chain)<3:
        continue
    ids = [i for pair in chain for i in pair]
    length = {i: len(ici[i])+1 for i in ids}
    assert all(length[a]==length[b] for a,b in chain)
    n = min(length.values())
    for mark in [str(j) for j in range(1,n+1)] + ['last']:
        position = {i: length[i] if mark=='last' else int(mark) for i in ids}
        time = {i: t[i]+sum(ici[i][:position[i]-1]) for i in ids}
        depth = {i: max(0.,float(pressure[k][floor(10*time[i])]))
                 for pair in chain for k,i in enumerate(pair)}
        for rev in (0,1):
            data = []
            for a,b in chain:
                owner = base['focal'][b]^rev
                data.append((float((time[b]-time[a]-anchor)*1500),1-2*owner,
                             abs(depth[a]-depth[b]),depth[(a,b)[owner]]))
            lo = max(lag+d-2*h-1.5 for lag,s,d,h in data if s==-1)
            hi = min(lag-d+2*h+1.5 for lag,s,d,h in data if s==1)
            key = dict(first_A=chain[0][0],mark=mark,roles='reversed' if rev else 'listed')
            row = dict(**key,events=len(chain),common_count=n,
                       same_as_last=sum(position[i]==length[i] for i,_ in chain),
                       lower_s=anchor+lo/1500,upper_s=anchor+hi/1500,
                       gap_ms=max(0,lo-hi)/1.5,span_lower_m='',span_upper_m='',offset_s='')
            if lo<=hi:
                lb,ub,(z,pts) = base['bounds'](data,lo,hi)
                assert -1e-8<=ub-lb<=.00900001 and lo<=z<=hi
                # Numerical check for a zero-span witness inside a sub-cm bracket.
                # Preserve the frozen solver output separately.
                row['original_upper_m'] = ub
                if lb==0 and ub>0:
                    for m in range(4097):
                        test = lo+(hi-lo)*m/4096
                        span,proposal = base['best'](base['options'](data,test,test))
                        if span==0:
                            ub,z,pts = span,test,proposal
                            break
                row.update(span_lower_m=lb,span_upper_m=ub,offset_s=anchor+z/1500)
                assert abs(max(pts)[0]-min(pts)[0]-ub)<1e-8
                for (a,b),(H,r) in zip(chain,pts):
                    # Check the emitted witness in seconds with explicit travel times.
                    owner = a if base['focal'][a]!=rev else b
                    own = 2*r*depth[owner]/1500
                    other = hypot(H,depth[a]-depth[b])/1500
                    travel_a,travel_b = (own,other) if owner==a else (other,own)
                    err = 1000*(float(time[b]-time[a])-row['offset_s']-travel_b+travel_a)
                    assert H>=0 and abs(err)<=1+1e-8
                    witnesses.append(dict(**key,A=a,B=b,index=position[a],
                                          sample_A=floor(time[a]*10),sample_B=floor(time[b]*10),
                                          H_m=H,reflected=r,residual_ms=err))
            summary.append(row)

with (here/(old+'.csv')).open() as f:
    first = [x for x in summary if x['mark']=='1']
    archived = list(csv.DictReader(f))
    assert len(first)==len(archived)==6
    for new,prev in zip(first,archived):
        for k in new.keys() & prev.keys():
            assert str(new[k])==prev[k]
for suffix,rows in [('',summary),('-witness',witnesses)]:
    with (here/(stem+suffix+'.csv')).open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
